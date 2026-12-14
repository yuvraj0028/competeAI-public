"""
Appwrite storage client — centralized file storage service.

Wraps the Appwrite Python SDK to provide a clean interface for
uploading, downloading, and deleting HTML snapshot files.
All other services use this client instead of direct SDK calls.
"""

import uuid

from django.conf import settings

from auth_service.logger import get_logger
from compete_ai.exceptions import AppwriteStorageError

logger = get_logger(__name__)

class AppwriteStorageClient:
    """
    Thin wrapper around the Appwrite Storage SDK.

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
        except ImportError:
            raise AppwriteStorageError(
                "appwrite package is not installed. "
                "Run: pip install appwrite"
            )
        except Exception as e:
            raise AppwriteStorageError(
                f"Failed to initialize Appwrite client: {e}"
            )

    def upload_html(
        self,
        content: str,
        org_id: int,
        competitor_id: int,
        url_id: int,
    ) -> str:
        """
        Upload an HTML snapshot to Appwrite Storage.

        Args:
            content: Raw HTML string.
            org_id: Organization ID (used in file path).
            competitor_id: Competitor ID.
            url_id: MonitoredURL ID.

        Returns:
            The Appwrite file ID, which is stored in PageSnapshot.s3_key
            (field retained for backward compatibility, now holds the
            Appwrite file ID).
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
        except Exception as e:
            logger.error(
                "Appwrite upload failed",
                extra={"error": str(e), "org_id": org_id},
            )
            raise AppwriteStorageError(f"Upload failed: {e}")

    def download_html(self, file_id: str) -> str:
        """
        Download an HTML file from Appwrite Storage.

        Args:
            file_id: The Appwrite file ID.

        Returns:
            The raw HTML content as a string.
        """
        storage = self._get_storage()
        try:
            result = storage.get_file_download(
                bucket_id=settings.APPWRITE_BUCKET_ID,
                file_id=file_id,
            )
            # SDK returns bytes
            if isinstance(result, bytes):
                return result.decode("utf-8")
            return str(result)
        except Exception as e:
            logger.error(
                "Appwrite download failed",
                extra={"file_id": file_id, "error": str(e)},
            )
            raise AppwriteStorageError(f"Download failed: {e}")

    def delete_file(self, file_id: str) -> None:
        """
        Delete a file from Appwrite Storage.

        Args:
            file_id: The Appwrite file ID.
        """
        storage = self._get_storage()
        try:
            storage.delete_file(
                bucket_id=settings.APPWRITE_BUCKET_ID,
                file_id=file_id,
            )
            logger.info("File deleted from Appwrite", extra={"file_id": file_id})
        except Exception as e:
            logger.warning(
                "Appwrite delete failed",
                extra={"file_id": file_id, "error": str(e)},
            )
            raise AppwriteStorageError(f"Delete failed: {e}")


# ── Module-level singleton ───────────────────────────────────────────
# Use this in services to avoid creating multiple clients.
appwrite_storage = AppwriteStorageClient()
