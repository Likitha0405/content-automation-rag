from google import genai
from google.genai import errors, types

from app.core.config import get_settings

settings = get_settings()
client = genai.Client(
    api_key=settings.gemini_api_key.get_secret_value(),
    http_options=types.HttpOptions(timeout=settings.gemini_timeout_seconds * 1000),
)

try:
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents="Reply with one short sentence saying you are ready.",
        config=types.GenerateContentConfig(
            max_output_tokens=settings.gemini_max_output_tokens,
            thinking_config=types.ThinkingConfig(
                thinking_level=settings.gemini_thinking_level
            ),
        ),
    )
    print("Model:", settings.gemini_model)
    print("Reply:", response.text)
except errors.APIError as error:
    print("Gemini error:", error.code, error.message)