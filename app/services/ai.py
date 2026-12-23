import httpx

from app.core.config import Settings

TELEGRAM_MAX_MESSAGE_LENGTH = 4096


class AiError(Exception):
    def __init__(self, message: str, status_code: int = 502) -> None:
        super().__init__(message)
        self.status_code = status_code


class OllamaService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def _chat_url(self) -> str:
        base = self._settings.ollama_base_url.rstrip("/")
        return f"{base}/api/chat"

    async def generate_reply(self, text: str) -> str:
        payload = {
            "model": self._settings.ollama_model,
            "messages": [{"role": "user", "content": text}],
            "stream": False,
        }
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(self._chat_url(), json=payload)
        except httpx.RequestError as exc:
            raise AiError(f"Failed to reach Ollama: {exc}") from exc

        if not response.is_success:
            raise AiError(f"Ollama returned HTTP {response.status_code}")

        try:
            data = response.json()
        except ValueError as exc:
            raise AiError("Ollama returned invalid JSON") from exc

        message = data.get("message") if isinstance(data, dict) else None
        content = message.get("content") if isinstance(message, dict) else None
        if not isinstance(content, str) or not content.strip():
            raise AiError("Ollama returned an empty reply")

        reply = content.strip()
        if len(reply) > TELEGRAM_MAX_MESSAGE_LENGTH:
            return reply[: TELEGRAM_MAX_MESSAGE_LENGTH - 1] + "…"
        return reply
