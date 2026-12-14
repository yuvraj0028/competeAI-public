import logging
from typing import Optional

logger = logging.getLogger(__name__)

class CaptchaDetector:
    """
    Detects if a scraped HTML page contains common CAPTCHA challenges 
    such as Cloudflare, DataDome, PerimeterX, or reCAPTCHA.
    """
    
    SIGNATURES = [
        "cf-browser-verification",
        "captcha-delivery",
        "g-recaptcha",
        "perimeterx",
        "datadome",
        "please verify you are a human",
        "checking your browser before accessing",
        "are you a human?"
    ]

    @classmethod
    def detect(cls, html: Optional[str], status_code: int) -> bool:
        """
        Returns True if a CAPTCHA or bot-detection challenge is detected.
        """
        if status_code in (403, 429) and html is None:
            # Blindly assume a block if we got 403/429 without HTML payload
            return True
            
        if not html:
            return False
            
        html_lower = html.lower()
        for sig in cls.SIGNATURES:
            if sig in html_lower:
                logger.warning(f"CAPTCHA signature detected: {sig}")
                return True
                
        # Also double check high suspicious status codes + small response bounds
        if status_code in (403, 429, 503) and len(html) < 2000:
            logger.warning(f"Suspicious short response with status {status_code}")
            return True
            
        return False
