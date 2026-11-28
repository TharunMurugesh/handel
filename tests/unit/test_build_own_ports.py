"""New ports and Handel's own implementations behave as the ports promise (ADR-021, ADR-022)."""

from __future__ import annotations

import sys
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from handel.adapters.anchor.files import FileAnchor, sign, verify
from handel.adapters.filesystem.storage import FileStorage
from handel.adapters.fixtures.store import FixtureStore
from handel.adapters.fixtures.wrappers import FixtureLLM, FixtureSpeech
from handel.adapters.geo.straight_line import StraightLineGeo
from handel.adapters.http_transport import HttpxTransport, TransportError
from handel.adapters.llm_self_hosted.openai_compatible import SelfHostedLLM
from handel.adapters.memory.anchor import InMemoryAnchor
from handel.adapters.memory.geo import TableGeo
from handel.adapters.memory.notify import InMemoryNotifier
from handel.adapters.memory.ocr import ScriptedOcr
from handel.adapters.memory.otp import InMemoryOtpDelivery
from handel.adapters.memory.payments import InMemoryPayments, PartnerUnavailableError
from handel.adapters.payments.own import OwnPayments
from handel.adapters.speech_self_hosted.http import SelfHostedSpeech
from handel.config import ModelMode
from handel.domain.model.money import Money
from handel.domain.policy import otp
from handel.domain.rules.distance import GeoPoint
from handel.ports.anchor import AnchorExistsError, AnchorRecord
from handel.ports.llm import LLMRequest, extract
from handel.ports.notify import Notification, NotifyKind
from handel.ports.ocr import OcrLine, OcrResult
from handel.ports.otp import OtpDestination, OtpRoute
from handel.ports.payments import PaymentRejectedError, PaymentsMode, PaymentsUnsupportedError
from handel.ports.storage import ObjectNotFoundError

NOW = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)
TOTAL = Money.rupees(12_500)
FEE = Money.rupees(150)


async def test_escrow_simulator_hold_release_is_idempotent() -> None:
    pay = OwnPayments(PaymentsMode.SIMULATOR)
    order = await pay.create_order("O1", "buyer", "seller", TOTAL, "i-place")
    assert order.partner_ref == "sim-O1"
    await pay.create_order("O1", "buyer", "seller", TOTAL, "i-place")
    await pay.hold("O1", TOTAL, "i-hold")
    first = await pay.release("O1", TOTAL, FEE, "i-rel")
    again = await pay.release("O1", TOTAL, FEE, "i-rel")
    assert first == again
    assert first.protected is True
    assert first.balances.released == TOTAL - FEE
    assert first.journal_ids == ("i-place", "i-hold", "i-rel")


async def test_simulator_refund_and_rejections() -> None:
    pay = OwnPayments(PaymentsMode.SIMULATOR)
    await pay.create_order("O1", "b", "s", TOTAL, "p")
    await pay.hold("O1", TOTAL, "h")
    st = await pay.refund("O1", Money.rupees(500), "r")
    assert st.balances.refunded == Money.rupees(500)
    with pytest.raises(PaymentRejectedError, match="more than is held"):
        await pay.release("O1", TOTAL, FEE, "too-much")
    with pytest.raises(PaymentRejectedError, match="other terms"):
        await pay.create_order("O1", "b", "s", Money.rupees(1), "p")
    with pytest.raises(PaymentRejectedError, match="unknown order"):
        await pay.statement("nope")
    with pytest.raises(PaymentsUnsupportedError):
        await pay.record_payment_proof("O1", TOTAL, "key", "pr", NOW)
    with pytest.raises(PaymentsUnsupportedError):
        await pay.confirm_payment("O1", "pr", "s")


async def test_direct_payment_needs_the_sellers_confirmation() -> None:
    pay = OwnPayments(PaymentsMode.DIRECT)
    await pay.create_order("O2", "buyer", "seller", TOTAL, "p")
    proof = await pay.record_payment_proof("O2", TOTAL, "media/utr.jpg", "proof-1", NOW)
    assert await pay.record_payment_proof("O2", TOTAL, "media/utr.jpg", "proof-1", NOW) == proof
    pending = await pay.statement("O2")
    assert pending.balances.due == TOTAL
    assert [p.proof_id for p in pending.pending_proofs] == ["proof-1"]
    with pytest.raises(PaymentRejectedError, match="receiving seller"):
        await pay.confirm_payment("O2", "proof-1", "buyer")
    done = await pay.confirm_payment("O2", "proof-1", "seller")
    assert done.protected is False
    assert done.balances.direct_paid == TOTAL
    assert done.pending_proofs == ()
    assert (await pay.confirm_payment("O2", "proof-1", "seller")).journal_ids == done.journal_ids


async def test_direct_mode_rejections() -> None:
    pay = OwnPayments(PaymentsMode.DIRECT)
    await pay.create_order("O3", "b", "s", TOTAL, "p")
    await pay.record_payment_proof("O3", TOTAL, "k", "pr", NOW)
    with pytest.raises(PaymentRejectedError, match="other content"):
        await pay.record_payment_proof("O3", Money.rupees(1), "k", "pr", NOW)
    with pytest.raises(PaymentRejectedError, match="positive amount"):
        await pay.record_payment_proof("O3", Money.zero(), "k", "pr2", NOW)
    with pytest.raises(PaymentRejectedError, match="unknown payment proof"):
        await pay.confirm_payment("O3", "missing", "s")
    for call in (
        pay.hold("O3", TOTAL, "h"),
        pay.release("O3", TOTAL, FEE, "r"),
        pay.refund("O3", TOTAL, "f"),
    ):
        with pytest.raises(PaymentsUnsupportedError):
            await call


def test_partner_mode_is_a_separate_adapter() -> None:
    with pytest.raises(ValueError, match="separate adapter"):
        OwnPayments(PaymentsMode.PARTNER)


async def test_in_memory_payments_can_simulate_an_outage() -> None:
    pay = InMemoryPayments()
    await pay.create_order("O4", "b", "s", TOTAL, "p")
    pay.fail_next = 1
    with pytest.raises(PartnerUnavailableError):
        await pay.hold("O4", TOTAL, "h")
    await pay.hold("O4", TOTAL, "h")
    await pay.refund("O4", Money(100), "r")
    await pay.release("O4", TOTAL - Money(100), FEE, "rel")
    assert [c[0] for c in pay.calls] == ["hold", "hold", "refund", "release"]


async def test_otp_delivery_fake_with_own_codes() -> None:
    delivery = InMemoryOtpDelivery()
    challenge, code = otp.issue("c1", "login", NOW)
    dest = OtpDestination(route=OtpRoute.TELEGRAM, address="tg:42")
    assert await delivery.deliver(dest, code, "login", challenge.id) == "mem-otp-1"
    assert otp.check(challenge, delivery.last_code_for("tg:42"), NOW)[0] is otp.OtpResult.OK
    with pytest.raises(LookupError):
        delivery.last_code_for("tg:0")


async def test_notifier_is_idempotent() -> None:
    notifier = InMemoryNotifier()
    n = Notification(
        kind=NotifyKind.EMAIL, to="owner@example.invalid", body="Sign in", idempotency_key="k"
    )
    first = await notifier.send(n)
    assert (await notifier.send(n)).duplicate and not first.duplicate
    assert len(notifier.sent) == 1


async def test_geo_own_and_table() -> None:
    a = GeoPoint(Decimal("11.0168"), Decimal("76.9558"))
    b = GeoPoint(Decimal("11.1085"), Decimal("77.3411"))
    assert (await StraightLineGeo().distance(a, b)).approx
    table = TableGeo({(a, b): 5_000})
    assert (await table.distance(b, a)).metres == 5_000
    with pytest.raises(LookupError):
        await table.distance(a, a)


async def test_scripted_ocr() -> None:
    ocr = ScriptedOcr()
    ocr.add(
        b"img",
        OcrResult(lines=(OcrLine(text="GSTIN 33ABCDE1234F1Z5"), OcrLine(text="x")), engine="fake"),
    )
    assert (await ocr.read(b"img", "image/jpeg")).text == "GSTIN 33ABCDE1234F1Z5\nx"
    with pytest.raises(LookupError):
        await ocr.read(b"other", "image/jpeg")


def record(seq: int, event: int, head: str) -> AnchorRecord:
    return AnchorRecord(seq=seq, last_event_id=event, head_hash=head, anchored_at=NOW)


async def test_in_memory_anchor_is_write_once() -> None:
    anchor = InMemoryAnchor()
    await anchor.put(record(1, 10, "aa"))
    with pytest.raises(AnchorExistsError):
        await anchor.put(record(1, 11, "bb"))
    assert [r.seq for r in await anchor.list()] == [1]


async def test_file_anchor_write_once_replicated_signed(tmp_path: Path) -> None:
    key = b"anchor-test-key"
    anchor = FileAnchor(tmp_path / "primary", key, replica=tmp_path / "replica")
    assert await anchor.list() == []
    signed = await anchor.put(record(1, 10, "h10"))
    await anchor.put(record(2, 20, "h20"))
    assert signed.signature
    assert (tmp_path / "replica" / "anchor-000000000001.json").exists()
    with pytest.raises(AnchorExistsError):
        await anchor.put(record(1, 10, "forged"))
    stored = await anchor.list()
    assert verify(stored, {10: "h10", 20: "h20"}, key).ok


async def test_anchor_verify_catches_a_rewritten_chain() -> None:
    key = b"k"
    good = [sign(record(1, 10, "h10"), key), sign(record(2, 20, "h20"), key)]
    forged = good[0].model_copy(update={"head_hash": "other"})
    check = verify([forged, good[1]], {20: "rewritten"}, key)
    assert not check.ok
    assert check.problems == ("anchor 1: bad signature", "anchor 2: chain differs at event 20")
    assert verify(good[:1], {}, key).problems == ("anchor 1: event 10 is missing",)


def test_file_anchor_needs_a_key(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="signing key"):
        FileAnchor(tmp_path, b"")


async def test_file_storage_roundtrip(tmp_path: Path) -> None:
    store = FileStorage(tmp_path)
    meta = await store.put(b"photo-bytes", "image/jpeg")
    assert await store.get(meta.key) == b"photo-bytes"
    assert store.meta(meta.key) == meta
    await store.delete(meta.key)
    with pytest.raises(ObjectNotFoundError):
        await store.get(meta.key)
    with pytest.raises(ObjectNotFoundError):
        store.meta(meta.key)
    with pytest.raises(ObjectNotFoundError):
        await store.get("../../etc/passwd")


class FakeTransport:
    def __init__(self, reply: dict[str, Any]) -> None:
        self.reply = reply
        self.calls: list[tuple[str, dict[str, Any], dict[str, str] | None]] = []

    async def post_json(
        self, url: str, payload: dict[str, Any], headers: dict[str, str] | None = None
    ) -> dict[str, Any]:
        self.calls.append((url, payload, headers))
        return self.reply


CHAT_REPLY = {
    "model": "open-model-q4",
    "choices": [{"message": {"content": '{"material": "MS sheet", "quantity_kg": 2000}'}}],
    "usage": {"prompt_tokens": 40, "completion_tokens": 12},
}


async def test_self_hosted_llm_extracts_through_the_port(tmp_path: Path) -> None:
    from pydantic import BaseModel

    class NeedDraft(BaseModel):
        material: str
        quantity_kg: int

    transport = FakeTransport(CHAT_REPLY)
    llm = SelfHostedLLM(
        "http://llm:8000/v1/",
        "open-model",
        system_prompts={"extract_need": "Return JSON."},
        transport=transport,
        api_key="local",
    )
    req = LLMRequest(task="extract_need", prompt_version="v1", input_text="2 ton MS sheet")
    recording = FixtureLLM(FixtureStore(tmp_path), ModelMode.RECORD, llm)
    need = await extract(recording, req, NeedDraft)
    assert need.quantity_kg == 2000
    url, payload, headers = transport.calls[0]
    assert url == "http://llm:8000/v1/chat/completions"
    assert payload["messages"][0] == {"role": "system", "content": "Return JSON."}
    assert payload["response_format"] == {"type": "json_object"}
    assert headers == {"Authorization": "Bearer local"}
    replay = FixtureLLM(FixtureStore(tmp_path), ModelMode.REPLAY)
    assert (await extract(replay, req, NeedDraft)) == need
    assert len(transport.calls) == 1


async def test_self_hosted_llm_sends_images_and_rejects_bad_bodies() -> None:
    transport = FakeTransport(CHAT_REPLY)
    llm = SelfHostedLLM("http://llm/v1", "m", transport=transport)
    resp = await llm.complete(LLMRequest(task="extract_quote_image", prompt_version="v1"), b"img")
    assert resp.provider == "self_hosted" and resp.input_tokens == 40
    content = transport.calls[0][1]["messages"][0]["content"]
    assert content[1]["image_url"]["url"].startswith("data:image/jpeg;base64,")
    assert transport.calls[0][2] is None
    bad = SelfHostedLLM("http://llm/v1", "m", transport=FakeTransport({"choices": []}))
    with pytest.raises(TransportError):
        await bad.complete(LLMRequest(task="t", prompt_version="v1"))
    with pytest.raises(ValueError):
        SelfHostedLLM("", "m")


async def test_self_hosted_speech_record_and_replay(tmp_path: Path) -> None:
    stt_reply = {"text": "rendu ton sheet", "language": "ta-IN", "confidence": 0.9}
    speech = SelfHostedSpeech("http://speech:9000/", transport=FakeTransport(stt_reply))
    rec = FixtureSpeech(FixtureStore(tmp_path), ModelMode.RECORD, speech)
    transcript = await rec.stt(b"ogg", "audio/ogg", "ta-IN")
    assert transcript.text == "rendu ton sheet"
    rep = FixtureSpeech(FixtureStore(tmp_path), ModelMode.REPLAY)
    assert await rep.stt(b"ogg", "audio/ogg", "ta-IN") == transcript
    tts = SelfHostedSpeech("http://speech:9000", transport=FakeTransport({"audio_b64": "T0dH"}))
    assert await tts.tts("Sari", "ta-IN") == b"OGG"


async def test_self_hosted_speech_rejects_bad_bodies() -> None:
    with pytest.raises(TransportError):
        await SelfHostedSpeech("http://s", transport=FakeTransport({"language": 1})).stt(
            b"a", "audio/ogg"
        )
    with pytest.raises(TransportError):
        await SelfHostedSpeech("http://s", transport=FakeTransport({})).tts("x", "ta-IN")
    with pytest.raises(ValueError):
        SelfHostedSpeech("")


async def test_httpx_transport_explains_a_missing_extra(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "httpx", None)
    with pytest.raises(TransportError, match="selfhosted extra"):
        await HttpxTransport().post_json("http://x", {})
