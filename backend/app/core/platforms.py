import re
from dataclasses import dataclass

from app.core.config import get_settings


@dataclass(frozen=True)
class Platform:
    name: str
    max_chars: int
    max_hashtags: int
    style: str


PLATFORMS = {
    "instagram": Platform("Instagram", 2200, 5,
        "An engaging caption with a strong first line under 125 characters, short lines, "
        "and a warm call-to-action."),
    "facebook": Platform("Facebook", 5000, 3,
        "A community-focused post of 2 to 4 short paragraphs that invites comments."),
    "linkedin": Platform("LinkedIn", 3000, 5,
        "A professional, educational post with a clear opening insight, short paragraphs "
        "and no slang."),
    "x": Platform("X", get_settings().x_char_limit, 2,
        "One concise, clear message with no filler."),
}


def clean_hashtags(tags: list[str], limit: int) -> list[str]:
    result, seen = [], set()
    for tag in tags:
        word = re.sub(r"[\s#.,!?;:'\"()\-]+", "", tag)
        if word and word.lower() not in seen:
            seen.add(word.lower())
            result.append(f"#{word}")
    return result[:limit]


def compose(content: str, call_to_action: str, hashtags: list[str]) -> str:
    """The full text as it would be posted."""
    parts = [content.strip(), call_to_action.strip(), " ".join(hashtags)]
    return "\n\n".join(part for part in parts if part)


def post_length(platform: str, text: str) -> int:
    if platform != "x":
        return len(text)
    # X counts a link as 23, and many symbols (including emoji and ₹) as 2
    text = re.sub(r"https?://\S+", "x" * 23, text)
    light = ((0, 4351), (8192, 8205), (8208, 8223), (8242, 8247))
    return sum(1 if any(a <= ord(c) <= b for a, b in light) else 2 for c in text)