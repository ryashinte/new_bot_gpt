"""OpenAI Chat Completions integration."""
from openai import AsyncOpenAI

from config import settings
from config.constants import (
    TARIFF_FREE,
    TARIFF_GPT_4,
    TARIFF_GPT_5,
    OPENAI_MODEL,
    TARIFF_LIMITS,
    STYLE_BRIEF,
)


class OpenAIService:
    """Chat Completions with model and max_tokens per tariff."""

    def __init__(self):
        self._client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    def _model(self, tariff: str) -> str:
        return OPENAI_MODEL.get(tariff, OPENAI_MODEL[TARIFF_FREE])

    def _max_chars(self, tariff: str) -> int:
        limits = TARIFF_LIMITS.get(tariff, TARIFF_LIMITS[TARIFF_FREE])
        return limits[1]

    def _save_context(self, tariff: str) -> bool:
        limits = TARIFF_LIMITS.get(tariff, TARIFF_LIMITS[TARIFF_FREE])
        return limits[2]

    async def chat(
        self,
        tariff: str,
        user_message: str,
        history: list[dict[str, str]] | None = None,
        response_style: str = "detailed",
    ) -> str:
        """
        Send user message and optional history; return assistant reply.
        Response is truncated to tariff's max_output_chars.
        """
        model = self._model(tariff)
        max_chars = self._max_chars(tariff)

        system_content = (
            "Отвечай кратко и по делу."
            if response_style == STYLE_BRIEF
            else "Отвечай развёрнуто и структурированно, с примерами где уместно."
        )

        messages = [{"role": "system", "content": system_content}]
        if history:
            for role, content in history:
                messages.append({"role": role, "content": content})
        messages.append({"role": "user", "content": user_message})

        # Approximate max_tokens: ~4 chars per token for Russian
        max_tokens = max(100, (max_chars // 3) + 50)

        response = await self._client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=0.7,
        )
        content = response.choices[0].message.content or ""
        if len(content) > max_chars:
            content = content[:max_chars].rsplit(" ", 1)[0] or content[:max_chars]
        return content
