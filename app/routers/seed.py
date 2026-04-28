"""
Auto Content Generator — Seed Router
Populates the database with demo data for portfolio showcase.
"""
import random
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db, Post, Schedule, Analytics
from app.config import TONES, STYLES, PLATFORMS

router = APIRouter(prefix="/api/seed", tags=["Seed"])

SEED_POSTS = [
    # Motivation
    ("motivation", "The only limit to your potential is the story you keep telling yourself.", "inspirational", "quote"),
    ("motivation", "Small daily improvements are the key to staggering long-term results.", "bold", "tip"),
    ("motivation", "✨ Your future self is watching you right now through memories. Make them proud.\n\nDon't let doubt hold you back. Every step forward counts! 💪\n\n#motivation #mindset #growth", "inspirational", "caption"),
    ("motivation", "Discipline is choosing between what you want now and what you want most.", "professional", "quote"),
    ("motivation", "I used to think success was about having all the answers. Now I realize it's about asking the right questions and being brave enough to chase the answers.", "thoughtful", "short_post"),
    ("motivation", "What if everything you want is just on the other side of consistency?", "casual", "question"),
    ("motivation", "🔥 3 things holding you back:\n1. Comparing yourself to others\n2. Waiting for perfect timing\n3. Fear of failure\n\nThe antidote? Just start.", "bold", "listicle"),
    # Fitness
    ("fitness", "Your body can stand almost anything. It's your mind you have to convince.", "bold", "quote"),
    ("fitness", "💪 The pain you feel today will be the strength you feel tomorrow.\n\nTag someone who needs this reminder!\n\n#fitness #workout #gains #health", "inspirational", "caption"),
    ("fitness", "Fitness tip: Progressive overload is the single most important principle for building strength. Add a little more each week.", "professional", "tip"),
    ("fitness", "The only bad workout is the one that didn't happen.", "funny", "quote"),
    ("fitness", "Did you know? Your muscles grow during rest, not during exercise. Sleep 7-9 hours for maximum gains.", "professional", "fact"),
    # Technology
    ("technology", "AI won't replace you. A person using AI will.", "bold", "quote"),
    ("technology", "💡 Tech tip: Learn to read error messages carefully. They almost always tell you exactly what's wrong.\n\n#coding #developer #programming #tech", "professional", "caption"),
    ("technology", "The best way to predict the future is to build it.", "inspirational", "quote"),
    ("technology", "Code is poetry written in logic.", "thoughtful", "quote"),
    ("technology", "Interesting fact: The average smartphone today has more computing power than all of NASA had when they landed on the moon in 1969.", "professional", "fact"),
    # Business
    ("business", "Revenue is vanity, profit is sanity, cash is reality.", "professional", "quote"),
    ("business", "🚀 Build a brand so strong that your reputation arrives before you do.\n\nConsistency + Quality + Time = Authority\n\n#business #entrepreneur #branding", "bold", "caption"),
    ("business", "Your network is your net worth. Invest in relationships as seriously as you invest in skills.", "casual", "short_post"),
    ("business", "Ideas are easy. Execution is everything.", "bold", "quote"),
    ("business", "Business tip: Always know your numbers. Revenue, profit margin, burn rate, and customer acquisition cost should be on your fingertips.", "professional", "tip"),
    # Mindfulness
    ("mindfulness", "Be the energy you want to attract.", "inspirational", "quote"),
    ("mindfulness", "🌿 What if rest isn't laziness, but the foundation of everything you want to create?\n\n#mindfulness #selfcare #mentalhealth", "thoughtful", "caption"),
    ("mindfulness", "You cannot pour from an empty cup. Rest is not a reward — it's maintenance.", "casual", "short_post"),
    ("mindfulness", "Which area of your life needs the most attention right now — mind, body, or relationships?", "thoughtful", "question"),
    # Self-improvement
    ("self-improvement", "Every expert was once a beginner. Every pro was once an amateur. Start now.", "inspirational", "quote"),
    ("self-improvement", "📚 5 habits that changed my life:\n1. Reading 20 minutes daily\n2. Morning journaling\n3. No phone first hour\n4. Weekly planning\n5. Gratitude practice", "casual", "listicle"),
    ("self-improvement", "Growth begins at the edge of your comfort zone. Stay uncomfortable on purpose.", "bold", "short_post"),
]


@router.post("/")
async def seed_data(
    count: int = 30,
    clear_existing: bool = False,
    db: Session = Depends(get_db),
):
    """Seed the database with demo posts and analytics data."""
    if clear_existing:
        db.query(Analytics).delete()
        db.query(Post).delete()
        db.query(Schedule).delete()
        db.commit()

    created_posts = 0
    platforms_cycle = PLATFORMS * 10  # enough to cycle through

    for i, (topic, text, tone, style) in enumerate(SEED_POSTS[:count]):
        platform = platforms_cycle[i % len(PLATFORMS)]
        days_ago = random.randint(0, 30)
        hours_ago = random.randint(0, 23)
        created_at = datetime.utcnow() - timedelta(days=days_ago, hours=hours_ago)
        posted_at = created_at + timedelta(minutes=random.randint(1, 10))

        post = Post(
            topic=topic,
            content_type=style,
            content_text=text,
            tone=tone,
            style=style,
            platform=platform,
            status="posted",
            posted_at=posted_at,
            content_hash=f"seed_{i:04d}",
            created_at=created_at,
        )
        db.add(post)
        db.flush()

        # Add analytics
        analytics = Analytics(
            post_id=post.id,
            platform=platform,
            impressions=random.randint(100, 5000),
            likes=random.randint(10, 500),
            shares=random.randint(1, 80),
            comments=random.randint(0, 60),
            engagement_rate=round(random.uniform(1.5, 8.5), 2),
            created_at=posted_at,
        )
        db.add(analytics)
        created_posts += 1

    # Seed sample schedules
    sample_schedules = [
        ("Daily Motivation", "motivation", "daily", "instagram", "inspirational"),
        ("Tech Tips", "technology", "every_12h", "twitter", "professional"),
        ("Fitness Friday", "fitness", "weekly", "instagram,pinterest", "bold"),
    ]
    for name, topic, freq, platforms, tone in sample_schedules:
        exists = db.query(Schedule).filter(Schedule.name == name).first()
        if not exists:
            db.add(Schedule(
                name=name, topic=topic, frequency=freq,
                platforms=platforms, tone=tone, style="quote",
                is_active=True,
            ))

    db.commit()
    return {
        "success": True,
        "posts_created": created_posts,
        "schedules_seeded": len(sample_schedules),
        "message": "Database seeded successfully! Refresh your dashboard.",
    }


@router.delete("/")
async def clear_seed_data(db: Session = Depends(get_db)):
    """Clear all seeded data."""
    db.query(Analytics).delete()
    db.query(Post).delete()
    db.query(Schedule).delete()
    db.commit()
    return {"success": True, "message": "All data cleared."}
