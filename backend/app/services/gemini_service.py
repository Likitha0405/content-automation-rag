import importlib
import logging
import time
from functools import lru_cache

from google import genai
from google.genai import errors, types

from app.core.config import get_settings
from app.core.errors import ServiceError

logger = logging.getLogger("app.gemini")

ATTEMPTS_PER_MODEL = 2
RETRY_WAIT_SECONDS = 2
BUSY = "The AI service is busy. Try again in a minute"


def _network_errors(name: str) -> tuple:
    """The SDK uses httpx or httpx2, depending on its version."""
    found = []
    for library in ("httpx", "httpx2"):
        try:
            found.append(getattr(importlib.import_module(library), name))
        except ImportError:
            pass
    return tuple(found)


TIMEOUTS = _network_errors("TimeoutException")
NETWORK_ERRORS = _network_errors("HTTPError")


@lru_cache
def get_client() -> genai.Client:
    settings = get_settings()
    key = settings.gemini_api_key.get_secret_value()
    if not key:
        raise ServiceError(503, "The AI service is not configured")
    timeout_ms = settings.gemini_timeout_seconds * 1000
    return genai.Client(api_key=key, http_options=types.HttpOptions(timeout=timeout_ms))


def _config(system_instruction: str, schema=None, max_tokens=None) -> types.GenerateContentConfig:
    settings = get_settings()
    return types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=settings.gemini_temperature,
        max_output_tokens=max_tokens or settings.gemini_max_output_tokens,
        thinking_config=types.ThinkingConfig(thinking_level=settings.gemini_thinking_level),
        response_mime_type="application/json" if schema else None,
        response_schema=schema,
    )


def _read_answer(response) -> str:
    text = (response.text or "").strip()
    if not text:
        raise ServiceError(502, "The AI service returned no answer. Try rephrasing")
    candidates = response.candidates or []
    if candidates and candidates[0].finish_reason == types.FinishReason.MAX_TOKENS:
        text += "\n\n(The answer was cut off because it reached the length limit.)"
    return text


def generate(system_instruction: str, prompt: str, schema=None, max_tokens=None) -> str:
    """Return Gemini's answer, or raise ServiceError. Never makes up a reply.

    We never pass Google's 401/403 on to the browser, because our frontend
    would think the user's own login had expired.
    """
    settings = get_settings()
    client = get_client()
    models = list(dict.fromkeys([settings.gemini_model, settings.gemini_fallback_model]))
    failure = ServiceError(503, BUSY)

    for model in filter(None, models):
        for attempt in range(1, ATTEMPTS_PER_MODEL + 1):
            try:
                response = client.models.generate_content(
                    model=model, contents=prompt, config=_config(system_instruction, schema, max_tokens)
                )
                return _read_answer(response)
            except errors.APIError as error:
                logger.warning("Gemini %s failed with code %s", model, error.code)
                message = str(error.message).lower()
                if error.code in (401, 403) or "api key" in message:
                    raise ServiceError(503, "The AI service key was rejected. Contact the admin")
                if error.code == 400 and "token" in message:
                    raise ServiceError(413, "The request is too long for the AI model")
                if error.code == 429:
                    failure = ServiceError(429, "AI usage limit reached. Try again later")
                    break  # the other model has its own limit
                if error.code == 404:
                    failure = ServiceError(503, "The configured AI model is not available")
                    break
                if error.code < 500:
                    raise ServiceError(502, "The AI service rejected the request")
                failure = ServiceError(503, BUSY)
            except TIMEOUTS:
                logger.warning("Gemini %s timed out", model)
                failure = ServiceError(504, "The AI service took too long. Try again")
            except NETWORK_ERRORS as error:
                logger.warning("Gemini %s network error: %s", model, type(error).__name__)
                failure = ServiceError(503, "Cannot reach the AI service. Check the connection")
            if attempt < ATTEMPTS_PER_MODEL:
                time.sleep(RETRY_WAIT_SECONDS)

    raise failure