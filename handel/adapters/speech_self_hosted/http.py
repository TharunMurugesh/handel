"""Speech adapter for Handel's own self-hosted Indic ASR and TTS service (REL-03).

Handel runs open speech models behind a small service of its own with two endpoints:

- ``POST {base}/v1/stt`` ``{"audio_b64", "mime", "language_hint"}`` →
  ``{"text", "language", "confidence", "english_gloss"}``
- ``POST {base}/v1/tts`` ``{"text", "language"}`` → ``{"audio_b64"}``

Wrap it in ``FixtureSpeech`` to record and replay in CI.
"""

from __future__ import annotations

import base64

from handel.adapters.http_transport import HttpxTransport, JsonTransport, TransportError
from handel.ports.speech import Transcript


class SelfHostedSpeech:
    provider = "self_hosted"

    def __init__(self, base_url: str, transport: JsonTransport | None = None) -> None:
        if not base_url:
            raise ValueError("self-hosted speech needs a base URL")
        self.base = base_url.rstrip("/")
        self.transport = transport or HttpxTransport()

    async def stt(self, audio: bytes, mime: str, language_hint: str | None = None) -> Transcript:
        data = await self.transport.post_json(
            f"{self.base}/v1/stt",
            {
                "audio_b64": base64.b64encode(audio).decode(),
                "mime": mime,
                "language_hint": language_hint,
            },
        )
        try:
            return Transcript.model_validate(data)
        except ValueError as exc:
            raise TransportError("self-hosted STT returned an unexpected body") from exc

    async def tts(self, text: str, language: str) -> bytes:
        data = await self.transport.post_json(
            f"{self.base}/v1/tts", {"text": text, "language": language}
        )
        try:
            return base64.b64decode(data["audio_b64"], validate=True)
        except (KeyError, ValueError) as exc:
            raise TransportError("self-hosted TTS returned an unexpected body") from exc
