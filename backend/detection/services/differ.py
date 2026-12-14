"""
Structural differ — section-level HTML diffing engine.
Compares two HTML documents by extracting labeled text sections
and computing similarity ratios using difflib.SequenceMatcher.
Produces a structured diff result with added, removed, and
modified sections plus an overall change_ratio.
"""
import re
from difflib import SequenceMatcher
class StructuralDiffer:
    """
    Compares two HTML pages at the section level.
    Sections are identified by semantic HTML tags (section, article,
    main, div) with their id or class used as a key. Text content
    within each section is compared to determine similarity.
    Usage:
        differ = StructuralDiffer()
        result = differ.diff(old_html, new_html)
        # result = {
        #     "added_sections": [...],
        #     "removed_sections": [...],
        #     "modified_sections": [...],
        #     "change_ratio": 0.15,
        # }
    """
    SIMILARITY_THRESHOLD = 0.95  # Sections with ≥95% similarity are "unchanged"
    def diff(self, old_html: str, new_html: str) -> dict:
        """
        Produce a structured diff between two HTML documents.
        Returns a dict with:
          - added_sections: sections present in new but not old
          - removed_sections: sections present in old but not new
          - modified_sections: sections present in both but with < 95% similarity
          - change_ratio: fraction of total sections that changed
        """
        old_sections = self._extract_sections(old_html)
        new_sections = self._extract_sections(new_html)
        old_keys = set(old_sections.keys())
        new_keys = set(new_sections.keys())
        added = [
            {"key": k, "content": new_sections[k]}
            for k in sorted(new_keys - old_keys)
        ]
        removed = [
            {"key": k, "content": old_sections[k]}
            for k in sorted(old_keys - new_keys)
        ]
        modified = []
        for key in sorted(old_keys & new_keys):
            ratio = SequenceMatcher(
                None, old_sections[key], new_sections[key]
            ).ratio()
            if ratio < self.SIMILARITY_THRESHOLD:
                modified.append(
                    {
                        "key": key,
                        "old": old_sections[key],
                        "new": new_sections[key],
                        "similarity": round(ratio, 4),
                    }
                )
        total = len(old_keys | new_keys) or 1
        changed = len(added) + len(removed) + len(modified)
        return {
            "added_sections": added,
            "removed_sections": removed,
            "modified_sections": modified,
            "change_ratio": round(changed / total, 4),
        }
    # ── private helpers ──────────────────────────────────────────────
    @staticmethod
    def _extract_sections(html: str) -> dict[str, str]:
        """
        Extract labeled text sections from HTML.
        Uses a regex-based approach to find semantic block elements
        and their text content. Each section is keyed by
        'tag:id_or_class' for stable cross-comparison.
        """
        sections: dict[str, str] = {}
        # Match opening tags of semantic elements with optional id/class
        pattern = re.compile(
            r"<(section|article|main|div)"
            r'(?:\s+(?:id=["\']([^"\']*)["\']|class=["\']([^"\']*)["\']))?'
            r"[^>]*>(.*?)</\1>",
            re.IGNORECASE | re.DOTALL,
        )
        for i, match in enumerate(pattern.finditer(html)):
            tag = match.group(1).lower()
            section_id = match.group(2) or ""
            section_class = match.group(3) or ""
            inner_html = match.group(4)
            # Build a stable key from the tag + id/class
            key_suffix = section_id or section_class.split()[0] if section_class else f"block_{i}"
            key = f"{tag}:{key_suffix}"
            # Extract plain text
            text = re.sub(r"<[^>]+>", " ", inner_html)
            text = " ".join(text.split()).strip()
            if text:  # skip empty sections
                sections[key] = text
        return sections