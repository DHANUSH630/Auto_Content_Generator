"""
Auto Content Generator — Content Routes
Endpoints for AI content generation.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional

from app.database import get_db, Post
from app.services.ai_engine import generate_content, content_hash
from app.services.variation_engine import VariationEngine
from app.config import TONES, STYLES

router = APIRouter(prefix="/api/content", tags=["Content"])


# ── Request/Response Models ────────────────────────────

class ContentRequest(BaseModel):
    topic: str = Field(..., min_length=1, max_length=200, description="Topic to generate content about")
    content_type: str = Field("quote", description="Type: quote, caption, short_post")
    tone: Optional[str] = Field(None, description="Tone of content")
    style: Optional[str] = Field(None, description="Style of content")
    platform: str = Field("instagram", description="Target platform")
    auto_vary: bool = Field(True, description="Auto-vary tone/style to avoid repetition")


class ContentResponse(BaseModel):
    content_text: str
    content_type: str
    tone: str
    style: str
    content_hash: str
    source: str
    post_id: Optional[int] = None
    is_duplicate: bool = False


# ── Endpoints ──────────────────────────────────────────

@router.post("/generate", response_model=ContentResponse)
async def generate(request: ContentRequest, db: Session = Depends(get_db)):
    """Generate content for a given topic."""
    variation = VariationEngine(db)

    # Auto-vary if requested and no explicit tone/style
    tone = request.tone
    style = request.style
    if request.auto_vary:
        if not tone:
            tone = variation.suggest_tone(request.topic)
        if not style:
            style = variation.suggest_style(request.topic)
    else:
        tone = tone or "inspirational"
        style = style or "quote"

    # Generate content
    result = await generate_content(
        topic=request.topic,
        content_type=request.content_type,
        tone=tone,
        style=style,
        platform=request.platform,
    )

    # Check for duplicates
    is_dup = variation.is_duplicate(result["content_hash"], request.topic)

    # If duplicate, try once more with different params
    if is_dup:
        new_tone = variation.suggest_tone(request.topic)
        new_style = variation.suggest_style(request.topic)
        result = await generate_content(
            topic=request.topic,
            content_type=request.content_type,
            tone=new_tone,
            style=new_style,
            platform=request.platform,
        )
        is_dup = variation.is_duplicate(result["content_hash"], request.topic)

    # Save to database
    post = Post(
        topic=request.topic,
        content_type=result["content_type"],
        content_text=result["content_text"],
        tone=result["tone"],
        style=result["style"],
        platform=request.platform,
        status="draft",
        content_hash=result["content_hash"],
    )
    db.add(post)
    db.commit()
    db.refresh(post)

    return ContentResponse(
        content_text=result["content_text"],
        content_type=result["content_type"],
        tone=result["tone"],
        style=result["style"],
        content_hash=result["content_hash"],
        source=result["source"],
        post_id=post.id,
        is_duplicate=is_dup,
    )


@router.get("/history")
async def get_history(
    limit: int = Query(50, ge=1, le=200),
    topic: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """Get content generation history."""
    query = db.query(Post).order_by(Post.created_at.desc())
    if topic:
        query = query.filter(Post.topic.ilike(f"%{topic}%"))
    posts = query.limit(limit).all()
    return {"posts": [p.to_dict() for p in posts], "total": len(posts)}


@router.get("/topics")
async def get_topics(db: Session = Depends(get_db)):
    """Get list of all topics used and suggestions."""
    used_topics = (
        db.query(Post.topic)
        .distinct()
        .order_by(Post.topic)
        .all()
    )
    used = [t[0] for t in used_topics]

    suggestions = [
        "motivation", "fitness", "technology", "business",
        "mindfulness", "productivity", "leadership", "creativity",
        "health", "finance", "self-improvement", "entrepreneurship",
    ]

    return {
        "used_topics": used,
        "suggestions": [s for s in suggestions if s not in used],
    }


@router.get("/options")
async def get_options():
    """Get available tones and styles."""
    return {
        "tones": TONES,
        "styles": STYLES,
    }


@router.get("/stats")
async def get_topic_stats(topic: str, db: Session = Depends(get_db)):
    """Get generation stats for a specific topic."""
    variation = VariationEngine(db)
    return variation.get_topic_stats(topic)
