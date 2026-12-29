import uuid
from pathlib import Path

from app.core.config import get_settings


class LocalStorage:
    """Keeps files on disk. A cloud version would offer the same three methods."""

    def __init__(self, root: Path):
        self.root = root.resolve()

    def _path(self, key: str) -> Path:
        path = (self.root / key).resolve()
        if path.parent != self.root:  # blocks names like ../../secret
            raise ValueError("Invalid storage key")
        return path

    def save(self, data: bytes, extension: str) -> str:
        self.root.mkdir(parents=True, exist_ok=True)
        key = f"{uuid.uuid4().hex}.{extension}"  # never the user's filename
        self._path(key).write_bytes(data)
        return key

    def read(self, key: str) -> bytes:
        return self._path(key).read_bytes()

    def delete(self, key: str) -> None:
        self._path(key).unlink(missing_ok=True)


storage = LocalStorage(get_settings().upload_dir)