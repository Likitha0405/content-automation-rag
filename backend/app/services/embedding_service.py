from functools import lru_cache

from app.core.config import get_settings
from app.models.document import EMBEDDING_SIZE


@lru_cache
def get_model():
    """Load the model once, the first time it is needed."""
    from sentence_transformers import SentenceTransformer  # slow import

    return SentenceTransformer(get_settings().embedding_model, device="cpu")


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts or any(not text.strip() for text in texts):
        raise ValueError("Cannot embed empty text")
    vectors = get_model().encode(texts, batch_size=32, normalize_embeddings=True)
    if vectors.shape[1] != EMBEDDING_SIZE:
        raise ValueError(f"The model must produce {EMBEDDING_SIZE} numbers per text")
    return vectors.tolist()