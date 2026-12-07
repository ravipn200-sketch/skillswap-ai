import logging
from typing import Any, Dict, List
import httpx
from fastapi import status

from app.core.config import get_settings
from app.core.exceptions import AppException

logger = logging.getLogger(__name__)


class BaseAIProvider:
    """Replaceable AI provider interface."""

    async def generate_chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.5,
        max_tokens: int = 900,
    ) -> Dict[str, Any]:
        raise NotImplementedError


class OpenAICompatibleProvider(BaseAIProvider):
    """Async OpenAI-compatible chat completions provider using httpx."""

    def __init__(self, api_key: str, model: str, base_url: str, timeout_seconds: int) -> None:
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds

    async def generate_chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.5,
        max_tokens: int = 900,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
                response = await client.post(url, headers=headers, json=payload)
        except httpx.TimeoutException as exc:
            logger.warning("AI provider request timed out after %ss", self.timeout_seconds)
            raise AppException(
                message="The AI provider timed out. Please try again in a moment.",
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                error_code="AI_PROVIDER_TIMEOUT",
            ) from exc
        except httpx.HTTPError as exc:
            logger.warning("AI provider network error: %s", type(exc).__name__)
            raise AppException(
                message="Unable to reach the AI provider right now.",
                status_code=status.HTTP_502_BAD_GATEWAY,
                error_code="AI_PROVIDER_UNREACHABLE",
            ) from exc

        if response.status_code == 429:
            raise AppException(
                message="AI provider rate limit reached. Please wait a moment and retry.",
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                error_code="AI_PROVIDER_RATE_LIMITED",
            )
        if response.status_code >= 400:
            logger.warning("AI provider returned HTTP %d", response.status_code)
            raise AppException(
                message="The AI provider could not complete this request.",
                status_code=status.HTTP_502_BAD_GATEWAY,
                error_code="AI_PROVIDER_ERROR",
            )

        data = response.json()
        choice = (data.get("choices") or [{}])[0]
        content = (choice.get("message") or {}).get("content", "").strip()
        usage = data.get("usage") or {}
        return {
            "content": content,
            "model": data.get("model", self.model),
            "token_usage": {
                "prompt_tokens": int(usage.get("prompt_tokens", 0)),
                "completion_tokens": int(usage.get("completion_tokens", 0)),
                "total_tokens": int(usage.get("total_tokens", 0)),
            },
        }


def _resolve_provider_endpoint(api_key: str, provider_name: str, model: str, base_url: str) -> tuple[str, str]:
    """Resolve OpenAI-compatible base URL and model for OpenAI, Gemini, Groq, or custom endpoints."""
    provider = (provider_name or "").strip().lower()
    cleaned_key = (api_key or "").strip()
    default_openai_url = "https://api.openai.com/v1"

    if provider == "gemini" or (cleaned_key.startswith("AIza") and base_url.rstrip("/") == default_openai_url):
        if "gemini" in (model or "").lower() and model.lower() not in ("gemini-2.0-flash",):
            resolved_model = model
        else:
            resolved_model = "gemini-flash-lite-latest"
        return "https://generativelanguage.googleapis.com/v1beta/openai", resolved_model

    if provider == "groq" or (cleaned_key.startswith("gsk_") and base_url.rstrip("/") == default_openai_url):
        resolved_model = model if model and model != "gpt-4o-mini" else "llama-3.3-70b-versatile"
        return "https://api.groq.com/openai/v1", resolved_model

    return base_url, model


def get_ai_provider() -> BaseAIProvider:
    """Return configured AI provider or raise 503 if credentials are missing."""
    settings = get_settings()
    if not settings.is_ai_configured:
        raise AppException(
            message=(
                "AI provider credentials are not configured on the server. "
                "Add AI_API_KEY in backend/.env to enable AI Tutor, Roadmap Generation, and AI Quizzes."
            ),
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            error_code="AI_PROVIDER_NOT_CONFIGURED",
        )
    resolved_url, resolved_model = _resolve_provider_endpoint(
        api_key=settings.AI_API_KEY,
        provider_name=settings.AI_PROVIDER,
        model=settings.AI_MODEL,
        base_url=settings.AI_BASE_URL,
    )
    return OpenAICompatibleProvider(
        api_key=settings.AI_API_KEY,
        model=resolved_model,
        base_url=resolved_url,
        timeout_seconds=settings.AI_TIMEOUT_SECONDS,
    )
