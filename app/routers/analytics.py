"""
Auto Content Generator — Analytics Routes
Endpoints for dashboard statistics and metrics.
"""
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional

from app.database import get_db, Post, Schedule, Analytics

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/overview")
async def overview(db: Session = Depends(get_db)):
    """Get dashboard overview statistics."""
    total_posts = db.query(Post).count()
    posted = db.query(Post).filter(Post.status == "posted").count()
    drafts = db.query(Post).filter(Post.status == "draft").count()
    failed = db.query(Post).filter(Post.status == "failed").count()
    scheduled = db.query(Post).filter(Post.status == "scheduled").count()
    active_schedules = db.query(Schedule).filter(Schedule.is_active == True).count()

    # Posts this week
    week_ago = datetime.utcnow() - timedelta(days=7)
    weekly_posts = db.query(Post).filter(Post.created_at >= week_ago).count()

    # Posts last week (for growth calc)
    two_weeks_ago = datetime.utcnow() - timedelta(days=14)
    prev_weekly = db.query(Post).filter(
        Post.created_at >= two_weeks_ago,
        Post.created_at < week_ago,
    ).count()
    growth = ((weekly_posts - prev_weekly) / max(prev_weekly, 1)) * 100

    # Platform breakdown
    platform_stats = (
        db.query(Post.platform, func.count(Post.id))
        .filter(Post.status == "posted")
        .group_by(Post.platform)
        .all()
    )

    # Topic breakdown
    topic_stats = (
        db.query(Post.topic, func.count(Post.id))
        .group_by(Post.topic)
        .order_by(func.count(Post.id).desc())
        .limit(10)
        .all()
    )

    # Tone breakdown
    tone_stats = (
        db.query(Post.tone, func.count(Post.id))
        .group_by(Post.tone)
        .all()
    )

    return {
        "total_posts": total_posts,
        "posted": posted,
        "drafts": drafts,
        "failed": failed,
        "scheduled": scheduled,
        "active_schedules": active_schedules,
        "weekly_posts": weekly_posts,
        "weekly_growth": round(growth, 1),
        "platforms": {p: c for p, c in platform_stats if p},
        "top_topics": {t: c for t, c in topic_stats if t},
        "tones": {t: c for t, c in tone_stats if t},
    }


@router.get("/posts")
async def per_post_analytics(
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """Get per-post analytics."""
    posts = (
        db.query(Post)
        .filter(Post.status == "posted")
        .order_by(Post.posted_at.desc())
        .limit(limit)
        .all()
    )

    result = []
    for p in posts:
        analytics = (
            db.query(Analytics)
            .filter(Analytics.post_id == p.id)
            .first()
        )
        entry = p.to_dict()
        if analytics:
            entry["analytics"] = analytics.to_dict()
        else:
            entry["analytics"] = None
        result.append(entry)

    return {"posts": result}


@router.get("/timeline")
async def timeline(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
):
    """Get post count by day for chart visualization."""
    start = datetime.utcnow() - timedelta(days=days)
    posts = (
        db.query(
            func.date(Post.created_at).label("date"),
            func.count(Post.id).label("count"),
        )
        .filter(Post.created_at >= start)
        .group_by(func.date(Post.created_at))
        .order_by(func.date(Post.created_at))
        .all()
    )

    return {
        "timeline": [
            {"date": str(p.date), "count": p.count}
            for p in posts
        ]
    }


@router.get("/platforms")
async def platform_breakdown(db: Session = Depends(get_db)):
    """Get detailed platform breakdown."""
    platforms = (
        db.query(
            Post.platform,
            func.count(Post.id).label("total"),
            func.sum(func.cast(Post.status == "posted", type_=None)).label("posted"),
            func.sum(func.cast(Post.status == "failed", type_=None)).label("failed"),
        )
        .group_by(Post.platform)
        .all()
    )

    return {
        "platforms": [
            {
                "name": p.platform or "unknown",
                "total": p.total,
            }
            for p in platforms
        ]
    }
