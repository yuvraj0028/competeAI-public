import hashlib
import re
from bs4 import BeautifulSoup, Comment
from snapshots.constants import NON_CONTENT_ELEMENTS


class ContentHasher:
    """
    Multi-level hashing for different comparison needs.
    Used to detect content-only, structural, and sectional changes.
    """
    
    @staticmethod
    def compute_full_hash(raw_html: str) -> str:
        """
        Primary content hash. Normalized to ignore volatile elements (scripts, styles, ads).
        Used for deduplication and core change detection.
        """
        soup = BeautifulSoup(raw_html, 'lxml')
        
        # 1. Remove non-content volatile elements
        for selector in NON_CONTENT_ELEMENTS:
            for tag in soup.select(selector):
                tag.decompose()
        
        # 2. Remove comments
        for comment in soup.find_all(string=lambda t: isinstance(t, Comment)):
            comment.extract()
        
        # 3. Normalize text content
        text = soup.get_text(separator=' ', strip=True)
        # remove multiple spaces and make lowercase for robust comparison
        normalized = ' '.join(text.split()).lower()
        
        # 4. Remove common dynamic strings (timestamps, long hex tokens)
        normalized = re.sub(r'\b\d{10,13}\b', '', normalized)  # unix timestamps
        normalized = re.sub(r'[a-f0-9]{32,}', '', normalized)   # hashes/tokens
        
        return hashlib.sha256(normalized.encode('utf-8')).hexdigest()
