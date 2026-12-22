"""
Snapshot service — content hashing, deduplication, and snapshot storage.

Implements the snapshot storage pipeline:
  1. Normalize and hash HTML content (SHA-256).
  2. Compare with the latest snapshot for dedup.
  3. Upload to the configured storage backend and store full snapshot,
     or create a lightweight ScrapeCheck.
  4. Extract structured metadata from the HTML.
"""

import hashlib
import re

from auth_service.logger import get_logger
from compete_ai.storage import storage, AppwriteStorageError
from scraping.models import MonitoredURL
from snapshots.models import PageSnapshot, ScrapeCheck
from snapshots.hasher import ContentHasher

logger = get_logger(__name__)


class SnapshotService:
    """
    Handles snapshot creation with content-aware deduplication
    and configured file storage.
    """

    # ── public API ───────────────────────────────────────────────────

    def store_snapshot(
        self,
        monitored_url: MonitoredURL,
        raw_html: str,
        http_status: int,
        response_time_ms: int = 0,
        scrape_job=None,
    ) -> tuple[PageSnapshot, bool]:
        """
        Store a scrape result, deduplicating against the latest snapshot.

        If the content is new, the raw HTML is uploaded to the configured
        storage backend and the returned file key is stored in PageSnapshot.

        Returns:
            (snapshot, is_new): The snapshot object and whether it's new.
        """
        content_hash = ContentHasher.compute_full_hash(raw_html)

        latest = (
            PageSnapshot.objects.filter(monitored_url=monitored_url)
            .order_by("-scraped_at")
            .first()
        )

        # ── dedup: content unchanged ─────────────────────────────────
        if latest and latest.content_hash == content_hash:
            ScrapeCheck.objects.create(
                monitored_url=monitored_url,
                content_hash=content_hash,
            )
            logger.info(
                "Snapshot deduped — no change",
                extra={
                    "url_id": monitored_url.pk,
                    "hash": content_hash[:12],
                },
            )
            return latest, False

        # ── upload to storage backend ────────────────────────────────
        file_id = ""
        try:
            file_id = storage.upload_html(
                content=raw_html,
                org_id=monitored_url.organization_id,
                competitor_id=monitored_url.competitor_id,
                url_id=monitored_url.pk,
            )
        except AppwriteStorageError:
            logger.warning(
                "Snapshot file upload failed — storing snapshot without file",
                extra={"url_id": monitored_url.pk},
            )

        # ── new snapshot ─────────────────────────────────────────────
        extracted = self.extract_structured_data(raw_html)

        snapshot = PageSnapshot.objects.create(
            organization_id=monitored_url.organization_id,
            competitor_id=monitored_url.competitor_id,
            monitored_url=monitored_url,
            content_hash=content_hash,
            s3_key=file_id,  # storage backend file ID / relative key
            extracted_data=extracted,
            http_status=http_status,
            response_time_ms=response_time_ms,
            page_size_bytes=len(raw_html.encode("utf-8")),
            word_count=extracted.get("word_count", 0),
            is_changed=True,
            scrape_job=scrape_job,
        )

        logger.info(
            "New snapshot stored",
            extra={
                "snapshot_id": snapshot.pk,
                "url_id": monitored_url.pk,
                "hash": content_hash[:12],
                "file_id": file_id,
                "org_id": monitored_url.organization_id,
            },
        )
        return snapshot, True


    # ── metadata extraction ──────────────────────────────────────────

    @staticmethod
    def extract_structured_data(raw_html: str) -> dict:
        """
        Extract lightweight structured metadata from raw HTML using BeautifulSoup.

        Returns a dict with title, meta_description, headings,
        and word_count.
        """
        from bs4 import BeautifulSoup
        
        soup = BeautifulSoup(raw_html, "lxml")
        data: dict = {}

        # Title
        data["title"] = str(soup.title.string).strip() if (soup.title and soup.title.string) else ""

        # Meta description
        meta_desc = soup.find("meta", attrs={"name": "description"})
        if not meta_desc:
            meta_desc = soup.find("meta", attrs={"property": "og:description"})
        
        # Use str() to resolve AttributeValueList issue if present, check for get()
        data["meta_description"] = ""
        if meta_desc and isinstance(meta_desc, dict) and meta_desc.get("content"):
             data["meta_description"] = str(meta_desc["content"]).strip()
        elif meta_desc and hasattr(meta_desc, "get") and meta_desc.get("content"):
             data["meta_description"] = str(meta_desc.get("content")).strip()

        # Headings
        headings = []
        for tag in soup.find_all(re.compile("^h[1-6]$")):
            headings.append({
                "level": int(tag.name[1]),
                "text": tag.get_text(strip=True)
            })
        data["headings"] = headings

        # Word count
        text = soup.get_text(separator=" ", strip=True)
        data["word_count"] = len(text.split())

        return data
