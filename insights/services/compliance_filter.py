import logging
import re

logger = logging.getLogger(__name__)

FORBIDDEN_TERMS = [
    "XIU",
    "VCN",
    "VFV",
    "RY",
    "TD",
    "BMO",
    "Scotiabank",
    "CIBC",
    "Wealthsimple",
    "Moka",
    "KOHO",
]

_REPLACEMENTS = {
    "Wealthsimple": "a third-party platform",
    "Moka": "a third-party platform",
    "KOHO": "a third-party platform",
    "Scotiabank": "a major financial institution",
    "CIBC": "a major financial institution",
    "BMO": "a major financial institution",
    "TD": "a major financial institution",
    "RY": "a major financial institution",
    "XIU": "a broad-market fund",
    "VCN": "a broad-market fund",
    "VFV": "a broad-market fund",
}


def sanitize_output(text: str) -> str:
    if not text:
        return text

    original = text

    for term in FORBIDDEN_TERMS:
        replacement = _REPLACEMENTS.get(term, "a generic provider")
        pattern = re.compile(rf"\b{re.escape(term)}\b", flags=re.IGNORECASE)
        text = pattern.sub(replacement, text)

    if text != original:
        logger.warning("compliance_filter_triggered")

    return text
