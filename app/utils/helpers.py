"""
Auto Content Generator — Utility Helpers
"""
import random
import string
from datetime import datetime


def generate_id(prefix: str = "", length: int = 8) -> str:
    """Generate a short unique ID."""
    chars = string.ascii_lowercase + string.digits
    rand = "".join(random.choices(chars, k=length))
    return f"{prefix}_{rand}" if prefix else rand


def format_datetime(dt: datetime) -> str:
    """Format datetime for API responses."""
    if not dt:
        return None
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def truncate_text(text: str, max_length: int = 280) -> str:
    """Truncate text to max length, adding ellipsis if needed."""
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."


def sanitize_topic(topic: str) -> str:
    """Clean and normalize a topic string."""
    return topic.strip().lower().replace("  ", " ")
