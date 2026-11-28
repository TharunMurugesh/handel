"""LLM adapter for a self-hosted open-weight model behind an OpenAI-compatible server (REL-02).

The model runs on Handel's own infrastructure (for example vLLM or Ollama, both serving
``/v1/chat/completions``). This adapter keeps no business logic: it sends the prompt and
returns text, and ``ports.llm.extract`` validates the answer against the schema as for any
provider. Wrap it in ``FixtureLLM`` to record and replay in CI.
"""

from __future__ import annotations

import base64
from typing import Any

from handel.adapters.http_transport import HttpxTransport, JsonTransport, TransportError
from handel.ports.llm import LLMRequest, LLMResponse


class SelfHostedLLM:
    provider = "self_hosted"

    def __init__(
        self,
        base_url: str,
        model: str,
        system_prompts: dict[str, str] | None = None,
        transport: JsonTransport | None = None,
        api_key: str = "",
    ) -> None:
        if not base_url or not model:
            raise ValueError("a self-hosted LLM needs a base URL and a model name")
        self.url = base_url.rstrip("/") + "/chat/completions"
        self.model = model
        self.system_prompts = dict(system_prompts or {})
        self.transport = transport or HttpxTransport()
        self.api_key = api_key

    def _payload(self, request: LLMRequest, image: bytes | None) -> dict[str, Any]:
        content: list[dict[str, Any]] = [{"type": "text", "text": request.input_text or ""}]
        if image is not None:
            data = base64.b64encode(image).decode()
            content.append(
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{data}"}}
            )
        messages: list[dict[str, Any]] = []
        system = self.system_prompts.get(request.task)
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": content})
        payload: dict[str, Any] = {"model": self.model, "messages": messages, "temperature": 0}
        if request.output_schema:
            payload["response_format"] = {"type": "json_object"}
        return payload

    async def complete(self, request: LLMRequest, image: bytes | None = None) -> LLMResponse:
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else None
        data = await self.transport.post_json(self.url, self._payload(request, image), headers)
        try:
            text = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise TransportError("self-hosted LLM returned an unexpected body") from exc
        usage = data.get("usage") or {}
        return LLMResponse(
            text=str(text),
            provider=self.provider,
            model=str(data.get("model", self.model)),
            input_tokens=int(usage.get("prompt_tokens", 0)),
            output_tokens=int(usage.get("completion_tokens", 0)),
        )
