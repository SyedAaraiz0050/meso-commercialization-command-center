"""Small helpers that make cleaning and display behavior consistent across the project."""

from datetime import datetime, timezone
import re
from urllib.parse import urlparse

import pandas as pd


def normalized_text(value: object) -> str:
    """Lowercase and simplify text so organization names can be compared reliably."""
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", str(value or "").lower())).strip()


def website_domain(url: object) -> str:
    """Extract a domain for duplicate detection while treating blank values as unknown."""
    text = str(url or "").strip()
    if not text:
        return ""
    return urlparse(text if "://" in text else f"https://{text}").netloc.lower().removeprefix("www.")


def value_or_empty(value: object) -> str:
    """Turn Pandas missing values into safe empty strings for APIs and Markdown."""
    return "" if pd.isna(value) else str(value)


def utc_now() -> str:
    """Create a timezone-aware timestamp for audit columns."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()
