"""
Change detection orchestrator — the 3-layer detection pipeline.
Layer 1: Hash comparison (fast path — handled upstream in SnapshotService).
Layer 2: Structural diff (StructuralDiffer).
Layer 3: Severity classification based on change_ratio thresholds.
AI semantic diff (Gemini) is a future extension; a placeholder is left
in the pipeline for when the AI module is implemented.
"""
from auth_service.logger import get_logger
from compete_ai.storage import appwrite_storage, AppwriteStorageError
from detection.models import ChangeEvent
from detection.services.differ import StructuralDiffer
from snapshots.models import PageSnapshot

logger = get_logger(__name__)
# ── severity thresholds ──────────────────────────────────────────────
MINOR_THRESHOLD = 0.01   # < 1% change → log only, no event
LOW_THRESHOLD = 0.05     # 1%–5% → LOW severity (1-3)
MEDIUM_THRESHOLD = 0.15  # 5%–15% → MEDIUM severity (4-6)
# > 15% → HIGH severity (7-10)
class DetectionService:
    """
    Orchestrates change detection between two snapshots.
    Usage:
        service = DetectionService()
        event = service.detect_changes(new_snapshot_id)
        if event:
            # A meaningful change was detected
            ...
    """
    def __init__(self):
        self.differ = StructuralDiffer()
    def detect_changes(self, snapshot_id: int) -> ChangeEvent | None:
        """
        Run the detection pipeline for a new snapshot.
        Steps:
          1. Find the previous snapshot for the same URL.
          2. If no previous snapshot exists, skip (first scrape).
          3. Run structural diff.
          4. Classify severity based on change_ratio.
          5. Create ChangeEvent if the change is meaningful.
        Returns:
            ChangeEvent if a meaningful change was detected, else None.
        """
        try:
            current = PageSnapshot.objects.select_related(
                "monitored_url", "competitor"
            ).get(pk=snapshot_id)
        except PageSnapshot.DoesNotExist:
            logger.error(
                "Snapshot not found for detection",
                extra={"snapshot_id": snapshot_id},
            )
            return None
        # Find the previous snapshot for the same URL
        previous = (
            PageSnapshot.objects.filter(
                monitored_url=current.monitored_url,
                scraped_at__lt=current.scraped_at,
            )
            .order_by("-scraped_at")
            .first()
        )
        if previous is None:
            logger.info(
                "First snapshot for URL — creating INITIAL event",
                extra={"snapshot_id": snapshot_id},
            )
            event = ChangeEvent.objects.create(
                organization_id=current.organization_id,
                competitor_id=current.competitor_id,
                monitored_url=current.monitored_url,
                current_snapshot=current,
                previous_snapshot=None,
                change_type=ChangeEvent.ChangeType.INITIAL,
                severity=5,  # Moderate severity for initial setup
                change_ratio=1.0,  # 100% new data
                affected_sections=["all"],
                ai_status=ChangeEvent.AiStatus.PENDING,
            )
            return event
        # ── Layer 1: hash comparison (fast path) ─────────────────────
        if current.content_hash == previous.content_hash:
            logger.debug(
                "Hash match — no change",
                extra={"snapshot_id": snapshot_id},
            )
            return None
        # ── Layer 2: structural diff ─────────────────────────────────
        old_html = self._get_html_content(previous)
        new_html = self._get_html_content(current)
        diff_result = self.differ.diff(old_html, new_html)
        change_ratio = diff_result["change_ratio"]
        # ── Layer 3: severity classification ─────────────────────────
        if change_ratio < MINOR_THRESHOLD:
            logger.info(
                "Minor change below threshold — skipping event",
                extra={
                    "snapshot_id": snapshot_id,
                    "change_ratio": change_ratio,
                },
            )
            return None
        severity = self._classify_severity(change_ratio)
        affected_keys = (
            [s["key"] for s in diff_result["added_sections"]]
            + [s["key"] for s in diff_result["removed_sections"]]
            + [s["key"] for s in diff_result["modified_sections"]]
        )
        # Determine AI status — skip for low severity, pending for higher
        ai_status = ChangeEvent.AiStatus.SKIPPED
        if change_ratio >= LOW_THRESHOLD:
            ai_status = ChangeEvent.AiStatus.PENDING
        event = ChangeEvent.objects.create(
            organization_id=current.organization_id,
            competitor_id=current.competitor_id,
            monitored_url=current.monitored_url,
            current_snapshot=current,
            previous_snapshot=previous,
            change_type=ChangeEvent.ChangeType.STRUCTURAL,
            severity=severity,
            change_ratio=change_ratio,
            affected_sections=affected_keys,
            raw_diff=diff_result,
            ai_status=ai_status,
        )
        logger.info(
            "Change event created",
            extra={
                "event_id": event.pk,
                "severity": severity,
                "change_ratio": change_ratio,
                "affected_count": len(affected_keys),
                "org_id": current.organization_id,
            },
        )
        return event
    # ── private helpers ──────────────────────────────────────────────
    @staticmethod
    def _classify_severity(change_ratio: float) -> int:
        """
        Map a change_ratio to a severity score (1–10).
        Thresholds are defined at module level for easy tuning.
        """
        if change_ratio < LOW_THRESHOLD:
            # 1%–5% → severity 1–3
            return max(1, int(change_ratio / LOW_THRESHOLD * 3))
        elif change_ratio < MEDIUM_THRESHOLD:
            # 5%–15% → severity 4–6
            normalized = (change_ratio - LOW_THRESHOLD) / (MEDIUM_THRESHOLD - LOW_THRESHOLD)
            return 4 + int(normalized * 2)
        else:
            # > 15% → severity 7–10
            normalized = min((change_ratio - MEDIUM_THRESHOLD) / 0.35, 1.0)
            return 7 + int(normalized * 3)
    @staticmethod
    def _get_html_content(snapshot: PageSnapshot) -> str:
        """
        Retrieve raw HTML for a snapshot from Appwrite Storage.
        Falls back to reconstructed HTML from extracted_data
        if the file ID is missing or download fails.
        """
        file_id = snapshot.s3_key  # now stores Appwrite file ID
        if file_id:
            try:
                return appwrite_storage.download_html(file_id)
            except AppwriteStorageError:
                logger.warning(
                    "Appwrite download failed — using extracted_data fallback",
                    extra={"snapshot_id": snapshot.pk, "file_id": file_id},
                )
        # Fallback: reconstruct from extracted_data
        data = snapshot.extracted_data or {}
        parts = []
        title = data.get("title", "")
        if title:
            parts.append(f"<title>{title}</title>")
        for heading in data.get("headings", []):
            level = heading.get("level", 2)
            parts.append(f"<h{level}>{heading.get('text', '')}</h{level}>")
        return "\n".join(parts) if parts else ""

