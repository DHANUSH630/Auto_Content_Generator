"""
Auto Content Generator — Variation Engine
Prevents duplicate/repetitive content by tracking hashes and varying parameters.
"""
import random
from sqlalchemy.orm import Session

from app.database import Post
from app.config import TONES, STYLES


class VariationEngine:
    """Ensures content variety and prevents duplication."""

    def __init__(self, db: Session, window_size: int = 50):
        self.db = db
        self.window_size = window_size

    def get_recent_hashes(self, topic: str = None) -> set:
        """Get content hashes from recent posts to avoid duplicates."""
        query = self.db.query(Post.content_hash).order_by(Post.created_at.desc())
        if topic:
            query = query.filter(Post.topic == topic)
        recent = query.limit(self.window_size).all()
        return {h[0] for h in recent if h[0]}

    def is_duplicate(self, content_hash: str, topic: str = None) -> bool:
        """Check if content with this hash was recently generated."""
        return content_hash in self.get_recent_hashes(topic)

    def suggest_tone(self, topic: str = None) -> str:
        """Suggest a tone that hasn't been used recently for this topic."""
        recent_tones = (
            self.db.query(Post.tone)
            .filter(Post.topic == topic)
            .order_by(Post.created_at.desc())
            .limit(5)
            .all()
        )
        used = [t[0] for t in recent_tones]

        # Prefer tones not recently used
        available = [t for t in TONES if t not in used]
        if available:
            return random.choice(available)
        return random.choice(TONES)

    def suggest_style(self, topic: str = None) -> str:
        """Suggest a style that hasn't been used recently for this topic."""
        recent_styles = (
            self.db.query(Post.style)
            .filter(Post.topic == topic)
            .order_by(Post.created_at.desc())
            .limit(5)
            .all()
        )
        used = [s[0] for s in recent_styles]

        available = [s for s in STYLES if s not in used]
        if available:
            return random.choice(available)
        return random.choice(STYLES)

    def get_varied_params(self, topic: str = None) -> dict:
        """Get a complete set of varied parameters for content generation."""
        return {
            "tone": self.suggest_tone(topic),
            "style": self.suggest_style(topic),
        }

    def get_topic_stats(self, topic: str) -> dict:
        """Get generation statistics for a topic."""
        total = self.db.query(Post).filter(Post.topic == topic).count()
        tone_counts = {}
        for tone in TONES:
            count = (
                self.db.query(Post)
                .filter(Post.topic == topic, Post.tone == tone)
                .count()
            )
            if count > 0:
                tone_counts[tone] = count

        style_counts = {}
        for style in STYLES:
            count = (
                self.db.query(Post)
                .filter(Post.topic == topic, Post.style == style)
                .count()
            )
            if count > 0:
                style_counts[style] = count

        return {
            "topic": topic,
            "total_posts": total,
            "tone_distribution": tone_counts,
            "style_distribution": style_counts,
        }
