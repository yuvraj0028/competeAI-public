"""
Snapshot storage backends — centralized file storage service.

Provides a common interface for uploading/downloading/deleting raw HTML
snapshot files. Local disk is the default so the core monitoring loop works
out of the box with no external cloud account; Appwrite is opt-in.
"""

import uuid
from pathlib import Path

from django.conf import settings

from auth_service.logger import get_logger
from compete_ai.exceptions import AppwriteStorageError

logger = get_logger(__name__)

# Backwards-compatible alias for existing imports.
StorageBackendError = AppwriteStorageError


class LocalDiskStorageClient:
    """Store snapshot HTML files on the local filesystem."""

    def __init__(self, root: str | Path | None = None):
        self.root = Path(root or settings.STORAGE_LOCAL_PATH).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def _resolve_key(self, file_id: str) -> Path:
        """Resolve a stored key safely inside the storage root."""
        target = (self.root / file_id).resolve()
        if not target.is_relative_to(self.root):
            raise AppwriteStorageError("Invalid snapshot file key")
        return target

    def upload_html(
        self,
        content: str,
        org_id: int,
        competitor_id: int,
        url_id: int,
    ) -> str:
        """Write HTML to disk and return the relative key stored in PageSnapshot.s3_key."""
        relative = Path(
            f"org{org_id}/comp{competitor_id}/url{url_id}/{uuid.uuid4().hex}.html"
        )
        target = self._resolve_key(str(relative))
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
            return relative.as_posix()
        except OSError as exc:
            logger.error(
                "Local snapshot write failed",
                extra={"error": str(exc), "url_id": url_id},
            )
            raise AppwriteStorageError(f"Local upload failed: {exc}") from exc

    def download_html(self, file_id: str) -> str:
        """Read HTML back from disk."""
        target = self._resolve_key(file_id)
        try:
            return target.read_text(encoding="utf-8")
        except OSError as exc:
            raise AppwriteStorageError(f"Local download failed: {exc}") from exc

    def delete_file(self, file_id: str) -> None:
        """Delete a snapshot file from disk."""
        target = self._resolve_key(file_id)
        try:
            target.unlink(missing_ok=True)
        except OSError as exc:
            logger.warning(
                "Local snapshot delete failed",
                extra={"error": str(exc), "file_id": file_id},
            )
            raise AppwriteStorageError(f"Local delete failed: {exc}") from exc


class AppwriteStorageClient:
    """
    Appwrite Storage client (optional backend).

    Lazily initializes the Appwrite client on first use so that
    import-time failures don't break the Django app if the SDK
    is not yet installed or credentials are missing.
    """

    def __init__(self):
        self._client = None
        self._storage = None

    def _get_storage(self):
        """Lazily initialize and return the Appwrite Storage service."""
        if self._storage is not None:
            return self._storage
        try:
            from appwrite.client import Client
            from appwrite.services.storage import Storage

            client = Client()
            client.set_endpoint(settings.APPWRITE_ENDPOINT)
            client.set_project(settings.APPWRITE_PROJECT_ID)
            client.set_key(settings.APPWRITE_API_KEY)

            self._client = client
            self._storage = Storage(client)
            return self._storage
        except ImportError as exc:
            raise AppwriteStorageError(
                "appwrite package is not installed. "
                "Run: pip install appwrite"
            ) from exc
        except Exception as exc:
            raise AppwriteStorageError(
                f"Failed to initialize Appwrite client: {exc}"
            ) from exc

    def upload_html(
        self,
        content: str,
        org_id: int,
        competitor_id: int,
        url_id: int,
    ) -> str:
        """
        Upload an HTML snapshot to Appwrite Storage.

        Returns:
            The Appwrite file ID, stored in PageSnapshot.s3_key.
        """
        from appwrite.input_file import InputFile
        from appwrite.id import ID

        storage = self._get_storage()
        file_id = ID.unique()
        file_bytes = content.encode("utf-8")

        try:
            result = storage.create_file(
                bucket_id=settings.APPWRITE_BUCKET_ID,
                file_id=file_id,
                file=InputFile.from_bytes(
                    file_bytes,
                    filename=f"org{org_id}/comp{competitor_id}/url{url_id}/{uuid.uuid4().hex[:8]}.html",
                ),
            )
            logger.info(
                "File uploaded to Appwrite",
                extra={
                    "file_id": result["$id"],
                    "org_id": org_id,
                    "size_bytes": len(file_bytes),
                },
            )
            return result["$id"]
        except Exception as exc:
            logger.error(
                "Appwrite upload failed",
                extra={"error": str(exc), "org_id": org_id},
            )
            raise AppwriteStorageError(f"Upload failed: {exc}") from exc

    def download_html(self, file_id: str) -> str:
        """Download an HTML file from Appwrite Storage."""
        storage = self._get_storage()
        try:
            result = storage.get_file_download(
                bucket_id=settings.APPWRITE_BUCKET_ID,
                file_id=file_id,
            )
            if isinstance(result, bytes):
                return result.decode("utf-8")
            return str(result)
        except Exception as exc:
            raise AppwriteStorageError(f"Download failed: {exc}") from exc

    def delete_file(self, file_id: str) -> None:
        """Delete a file from Appwrite Storage."""
        storage = self._get_storage()
        try:
            storage.delete_file(
                bucket_id=settings.APPWRITE_BUCKET_ID,
                file_id=file_id,
            )
        except Exception as exc:
            logger.warning(
                "Appwrite delete failed",
                extra={"error": str(exc), "file_id": file_id},
            )
            raise AppwriteStorageError(f"Delete failed: {exc}") from exc


def get_storage_client():
    """Return the configured snapshot storage backend (local by default)."""
    backend = getattr(settings, "STORAGE_BACKEND", "local").lower()
    if backend == "appwrite":
        return AppwriteStorageClient()
    if backend in ("local", "disk", "filesystem"):
        return LocalDiskStorageClient()
    raise AppwriteStorageError(f"Unknown STORAGE_BACKEND: {backend}")


# ── Module-level singleton ───────────────────────────────────────────
storage = get_storage_client()
# Kept for backwards compatibility with existing imports.
appwrite_storage = storage
