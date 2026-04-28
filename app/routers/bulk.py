"""
Auto Content Generator — Bulk Generation Router
Generate and create images for multiple posts at once.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional
import asyncio

from app.database import get_db, Post
from app.services.ai_engine import generate_content
from app.services.image_generator import create_post_image
from app.services.variation_engine import VariationEngine

router = APIRouter(prefix="/api/bulk", tags=["Bulk"])


class BulkRequest(BaseModel):
    topic: str = Field(..., min_length=1, max_length=200)
    count: int = Field(5, ge=2, le=10, description="Number of posts to generate (2–10)")
    platform: str = Field("instagram")
    create_images: bool = Field(True, description="Also create images for each post")
    vary_tones: bool = Field(True, description="Auto-vary tone for each post")
    vary_styles: bool = Field(True, description="Auto-vary style for each post")


@router.post("/generate")
async def bulk_generate(request: BulkRequest, db: Session = Depends(get_db)):
    """Generate multiple content variations for a topic at once."""
    variation = VariationEngine(db)
    results = []
    errors = []

    for i in range(request.count):
        try:
            params = variation.get_varied_params(request.topic) if request.vary_tones else {}
            result = await generate_content(
                topic=request.topic,
                content_type=params.get("style", "quote"),
                tone=params.get("tone", "inspirational"),
                style=params.get("style", "quote"),
                platform=request.platform,
            )

            # Save post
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
            db.flush()

            entry = {
                "post_id": post.id,
                "content_text": result["content_text"],
                "tone": result["tone"],
                "style": result["style"],
                "image_path": None,
            }

            # Create image if requested
            if request.create_images:
                try:
                    image_path = create_post_image(
                        text=result["content_text"],
                        topic=request.topic,
                    )
                    post.image_path = image_path
                    entry["image_path"] = image_path
                    from pathlib import Path
                    entry["image_filename"] = Path(image_path).name
                except Exception as img_err:
                    entry["image_error"] = str(img_err)

            results.append(entry)
            # Small pause to avoid hammering APIs
            await asyncio.sleep(0.1)

        except Exception as e:
            errors.append({"index": i, "error": str(e)})

    db.commit()

    return {
        "success": True,
        "topic": request.topic,
        "requested": request.count,
        "generated": len(results),
        "posts": results,
        "errors": errors,
    }
