"""
Auto Content Generator — Posting Routes
Endpoints for immediate posting and post queue management.
"""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional

from app.database import get_db, Post
from app.services.social_poster import post_to_platform, get_platform_status
from app.services.image_generator import create_post_image

router = APIRouter(prefix="/api/post", tags=["Posting"])


# ── Request Models ─────────────────────────────────────

class PostNowRequest(BaseModel):
    post_id: Optional[int] = Field(None, description="Existing post ID to publish")
    content_text: Optional[str] = Field(None, description="Text to post (if no post_id)")
    topic: str = Field("general", description="Topic for image generation")
    platform: str = Field("instagram", description="Target platform")
    create_image: bool = Field(True, description="Generate image before posting")
    gradient: Optional[str] = None


# ── Endpoints ──────────────────────────────────────────

@router.post("/now")
async def post_now(request: PostNowRequest, db: Session = Depends(get_db)):
    """Post content immediately to a platform."""
    # Get or create post
    if request.post_id:
        post = db.query(Post).get(request.post_id)
        if not post:
            raise HTTPException(status_code=404, detail="Post not found")
        content_text = post.content_text
        image_path = post.image_path
    elif request.content_text:
        content_text = request.content_text
        image_path = None

        # Save as new post
        post = Post(
            topic=request.topic,
            content_type="manual",
            content_text=content_text,
            platform=request.platform,
            status="draft",
        )
        db.add(post)
        db.commit()
        db.refresh(post)
    else:
        raise HTTPException(status_code=400, detail="Either post_id or content_text required")

    # Create image if needed
    if request.create_image and not image_path:
        image_path = create_post_image(
            text=content_text,
            gradient_name=request.gradient,
            topic=request.topic,
        )
        post.image_path = image_path
        db.commit()

    # Post to platform
    result = await post_to_platform(
        platform=request.platform,
        content_text=content_text,
        image_path=image_path,
    )

    # Update post status
    post.platform = request.platform
    post.status = "posted" if result.success else "failed"
    post.posted_at = datetime.utcnow() if result.success else None
    db.commit()

    return {
        "success": result.success,
        "post_id": post.id,
        "platform": result.platform,
        "message": result.message,
        "image_path": image_path,
    }


@router.get("/history")
async def post_history(
    limit: int = 50,
    platform: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """Get posting history."""
    query = db.query(Post).filter(Post.status.in_(["posted", "failed"]))
    if platform:
        query = query.filter(Post.platform == platform)
    posts = query.order_by(Post.posted_at.desc()).limit(limit).all()

    return {"posts": [p.to_dict() for p in posts]}


@router.get("/queue")
async def post_queue(db: Session = Depends(get_db)):
    """Get posts scheduled/queued for posting."""
    posts = (
        db.query(Post)
        .filter(Post.status.in_(["draft", "scheduled"]))
        .order_by(Post.scheduled_at.asc())
        .all()
    )
    return {"queue": [p.to_dict() for p in posts]}


@router.get("/platforms")
async def platforms():
    """Get platform connection status."""
    return get_platform_status()
