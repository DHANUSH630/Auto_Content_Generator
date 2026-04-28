"""
Auto Content Generator — Image Routes
Endpoints for image creation and management.
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional
from pathlib import Path

from app.database import get_db, Post
from app.services.image_generator import (
    create_post_image,
    get_available_gradients,
    get_available_layouts,
)

router = APIRouter(prefix="/api/images", tags=["Images"])


# ── Request Models ─────────────────────────────────────

class ImageRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Text to render on image")
    topic: str = Field("", description="Topic for filename and hashtag")
    gradient: Optional[str] = Field(None, description="Gradient preset name")
    layout: str = Field("centered", description="Layout: centered, top, bottom")
    brand_text: str = Field("AutoContentGen", description="Brand watermark")
    width: int = Field(1080, ge=500, le=2000)
    height: int = Field(1080, ge=500, le=2000)
    post_id: Optional[int] = Field(None, description="Link to existing post")


class ImageFromPostRequest(BaseModel):
    post_id: int = Field(..., description="Post ID to create image from")
    gradient: Optional[str] = None
    layout: str = "centered"


# ── Endpoints ──────────────────────────────────────────

@router.post("/create")
async def create_image(request: ImageRequest, db: Session = Depends(get_db)):
    """Create a post image from text."""
    try:
        image_path = create_post_image(
            text=request.text,
            gradient_name=request.gradient,
            layout=request.layout,
            brand_text=request.brand_text,
            size=(request.width, request.height),
            topic=request.topic,
        )

        # Update post if linked
        if request.post_id:
            post = db.query(Post).get(request.post_id)
            if post:
                post.image_path = image_path
                db.commit()

        return {
            "success": True,
            "image_path": image_path,
            "filename": Path(image_path).name,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image creation failed: {str(e)}")


@router.post("/from-post")
async def create_image_from_post(request: ImageFromPostRequest, db: Session = Depends(get_db)):
    """Create an image from an existing post's content."""
    post = db.query(Post).get(request.post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    try:
        image_path = create_post_image(
            text=post.content_text,
            gradient_name=request.gradient,
            layout=request.layout,
            topic=post.topic,
        )
        post.image_path = image_path
        db.commit()

        return {
            "success": True,
            "image_path": image_path,
            "filename": Path(image_path).name,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image creation failed: {str(e)}")


@router.get("/file/{filename}")
async def get_image_file(filename: str):
    """Serve a generated image file."""
    from app.config import IMAGES_DIR
    filepath = IMAGES_DIR / filename
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(str(filepath), media_type="image/png")


@router.get("/templates")
async def get_templates():
    """Get available image templates (gradients and layouts)."""
    return {
        "gradients": get_available_gradients(),
        "layouts": get_available_layouts(),
    }


@router.get("/gallery")
async def get_gallery(limit: int = 20, db: Session = Depends(get_db)):
    """Get recently generated images."""
    posts = (
        db.query(Post)
        .filter(Post.image_path.isnot(None))
        .order_by(Post.created_at.desc())
        .limit(limit)
        .all()
    )
    return {
        "images": [
            {
                "post_id": p.id,
                "topic": p.topic,
                "content_text": p.content_text[:100],
                "image_path": p.image_path,
                "filename": Path(p.image_path).name if p.image_path else None,
                "created_at": p.created_at.isoformat() if p.created_at else None,
            }
            for p in posts
        ]
    }
