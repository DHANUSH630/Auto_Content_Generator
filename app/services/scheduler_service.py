"""
Auto Content Generator — Scheduler Service
Manages APScheduler for automated content posting.
"""
import logging
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from sqlalchemy.orm import Session

from app.config import DATA_DIR
from app.database import SessionLocal, Schedule, Post
from app.services.ai_engine import generate_content
from app.services.image_generator import create_post_image
from app.services.social_poster import post_to_platform

logger = logging.getLogger(__name__)

# ── Scheduler Setup ────────────────────────────────────
jobstores = {
    "default": SQLAlchemyJobStore(url=f"sqlite:///{DATA_DIR / 'jobs.sqlite'}")
}

scheduler = AsyncIOScheduler(jobstores=jobstores, timezone="UTC")


# ── Frequency Mapping ─────────────────────────────────
FREQUENCY_MAP = {
    "daily": {"hours": 24},
    "every_12h": {"hours": 12},
    "every_6h": {"hours": 6},
    "weekly": {"weeks": 1},
    "every_hour": {"hours": 1},  # For testing
}


# ── Scheduled Job Handler ─────────────────────────────

async def _execute_schedule(schedule_id: int):
    """
    Execute a scheduled content generation + posting job.
    This is the function that APScheduler calls.
    """
    db = SessionLocal()
    try:
        schedule = db.query(Schedule).get(schedule_id)
        if not schedule or not schedule.is_active:
            logger.info(f"Schedule {schedule_id} is inactive or not found, skipping.")
            return

        logger.info(f"Executing schedule: {schedule.name} (topic={schedule.topic})")

        # Generate content
        result = await generate_content(
            topic=schedule.topic,
            content_type=schedule.style,
            tone=schedule.tone,
            style=schedule.style,
        )

        # Create image
        image_path = create_post_image(
            text=result["content_text"],
            topic=schedule.topic,
        )

        # Post to each platform
        platforms = schedule.platforms.split(",") if schedule.platforms else ["instagram"]
        for platform in platforms:
            platform = platform.strip()
            post_result = await post_to_platform(
                platform=platform,
                content_text=result["content_text"],
                image_path=image_path,
            )

            # Save post record
            post = Post(
                topic=schedule.topic,
                content_type=result["content_type"],
                content_text=result["content_text"],
                tone=result["tone"],
                style=result["style"],
                image_path=image_path,
                platform=platform,
                status="posted" if post_result.success else "failed",
                posted_at=datetime.utcnow() if post_result.success else None,
                content_hash=result["content_hash"],
            )
            db.add(post)

            logger.info(
                f"  → {platform}: {'✓' if post_result.success else '✗'} {post_result.message}"
            )

        # Update last_run
        schedule.last_run = datetime.utcnow()
        db.commit()

    except Exception as e:
        logger.error(f"Schedule {schedule_id} execution failed: {e}")
        db.rollback()
    finally:
        db.close()


# ── Public API ─────────────────────────────────────────

def add_schedule_job(schedule: Schedule):
    """Register a schedule with APScheduler."""
    freq = FREQUENCY_MAP.get(schedule.frequency, {"hours": 24})

    job_id = f"schedule_{schedule.id}"

    # Remove existing job if any
    try:
        scheduler.remove_job(job_id)
    except Exception:
        pass

    scheduler.add_job(
        _execute_schedule,
        "interval",
        id=job_id,
        args=[schedule.id],
        replace_existing=True,
        **freq,
    )
    logger.info(f"Registered schedule job: {job_id} ({schedule.frequency})")


def remove_schedule_job(schedule_id: int):
    """Remove a schedule from APScheduler."""
    job_id = f"schedule_{schedule_id}"
    try:
        scheduler.remove_job(job_id)
        logger.info(f"Removed schedule job: {job_id}")
    except Exception:
        pass


def pause_schedule_job(schedule_id: int):
    """Pause a schedule job."""
    job_id = f"schedule_{schedule_id}"
    try:
        scheduler.pause_job(job_id)
    except Exception:
        pass


def resume_schedule_job(schedule_id: int):
    """Resume a paused schedule job."""
    job_id = f"schedule_{schedule_id}"
    try:
        scheduler.resume_job(job_id)
    except Exception:
        pass


def get_all_jobs() -> list:
    """Get info about all scheduled jobs."""
    jobs = scheduler.get_jobs()
    return [
        {
            "id": job.id,
            "name": job.name,
            "next_run": job.next_run_time.isoformat() if job.next_run_time else None,
            "pending": job.pending,
        }
        for job in jobs
    ]


def load_active_schedules():
    """Load all active schedules from DB and register with APScheduler."""
    db = SessionLocal()
    try:
        schedules = db.query(Schedule).filter(Schedule.is_active == True).all()
        for sched in schedules:
            add_schedule_job(sched)
        logger.info(f"Loaded {len(schedules)} active schedules")
    finally:
        db.close()


def start_scheduler():
    """Start the APScheduler."""
    if not scheduler.running:
        scheduler.start()
        load_active_schedules()
        logger.info("Scheduler started")


def shutdown_scheduler():
    """Shutdown the APScheduler gracefully."""
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler shutdown")
