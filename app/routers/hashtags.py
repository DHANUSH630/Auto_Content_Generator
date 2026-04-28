"""
Auto Content Generator — Hashtag Router
API endpoints for hashtag generation.
"""
from fastapi import APIRouter, Query
from app.services.hashtag_service import (
    generate_hashtags,
    format_hashtags_for_platform,
    PLATFORM_LIMITS,
)

router = APIRouter(prefix="/api/hashtags", tags=["Hashtags"])


@router.get("/generate")
async def get_hashtags(
    topic: str = Query(..., description="Content topic"),
    platform: str = Query("instagram", description="Target platform"),
    count: int = Query(None, description="Number of hashtags"),
    include_universal: bool = Query(True),
):
    """Generate hashtags for a topic and platform."""
    tags = generate_hashtags(
        topic=topic,
        platform=platform,
        count=count,
        include_universal=include_universal,
    )
    formatted = format_hashtags_for_platform(tags, platform)
    return {
        "hashtags": tags,
        "formatted": formatted,
        "count": len(tags),
        "platform": platform,
        "platform_limit": PLATFORM_LIMITS.get(platform, 15),
    }


@router.get("/platforms")
async def get_platform_limits():
    """Get hashtag limits per platform."""
    return {"limits": PLATFORM_LIMITS}
