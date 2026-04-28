"""
Auto Content Generator — Database Models & Engine
"""
from datetime import datetime
from sqlalchemy import (
    create_engine, Column, Integer, String, Text, DateTime,
    Boolean, Float, ForeignKey
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

from app.config import DATABASE_URL

# ── Engine & Session ───────────────────────────────────
engine = create_engine(DATABASE_URL, echo=False, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ── Models ─────────────────────────────────────────────

class Post(Base):
    """A generated piece of content."""
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    topic = Column(String(200), nullable=False)
    content_type = Column(String(50), nullable=False)       # quote, caption, short_post
    content_text = Column(Text, nullable=False)
    tone = Column(String(50), default="inspirational")
    style = Column(String(50), default="quote")
    image_path = Column(String(500), nullable=True)
    platform = Column(String(50), nullable=True)            # instagram, twitter, pinterest
    status = Column(String(50), default="draft")            # draft, scheduled, posted, failed
    scheduled_at = Column(DateTime, nullable=True)
    posted_at = Column(DateTime, nullable=True)
    content_hash = Column(String(64), nullable=True)        # For duplicate detection
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    analytics = relationship("Analytics", back_populates="post", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "topic": self.topic,
            "content_type": self.content_type,
            "content_text": self.content_text,
            "tone": self.tone,
            "style": self.style,
            "image_path": self.image_path,
            "platform": self.platform,
            "status": self.status,
            "scheduled_at": self.scheduled_at.isoformat() if self.scheduled_at else None,
            "posted_at": self.posted_at.isoformat() if self.posted_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Schedule(Base):
    """A recurring content schedule."""
    __tablename__ = "schedules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    topic = Column(String(200), nullable=False)
    frequency = Column(String(50), default="daily")         # daily, every_12h, every_6h, weekly
    platforms = Column(String(200), default="instagram")     # Comma-separated
    tone = Column(String(50), default="inspirational")
    style = Column(String(50), default="quote")
    post_time = Column(String(10), default="09:00")         # HH:MM format
    is_active = Column(Boolean, default=True)
    last_run = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "topic": self.topic,
            "frequency": self.frequency,
            "platforms": self.platforms.split(",") if self.platforms else [],
            "tone": self.tone,
            "style": self.style,
            "post_time": self.post_time,
            "is_active": self.is_active,
            "last_run": self.last_run.isoformat() if self.last_run else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Analytics(Base):
    """Post analytics / engagement data."""
    __tablename__ = "analytics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False)
    platform = Column(String(50), nullable=False)
    impressions = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    engagement_rate = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    post = relationship("Post", back_populates="analytics")

    def to_dict(self):
        return {
            "id": self.id,
            "post_id": self.post_id,
            "platform": self.platform,
            "impressions": self.impressions,
            "likes": self.likes,
            "shares": self.shares,
            "comments": self.comments,
            "engagement_rate": self.engagement_rate,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


def get_db():
    """Dependency for FastAPI route injection."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables."""
    Base.metadata.create_all(bind=engine)
