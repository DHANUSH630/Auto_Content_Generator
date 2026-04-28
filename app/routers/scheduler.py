"""
Auto Content Generator — Scheduler Routes
Endpoints for managing content schedules.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional

from app.database import get_db, Schedule
from app.services.scheduler_service import (
    add_schedule_job, remove_schedule_job,
    pause_schedule_job, resume_schedule_job,
    get_all_jobs, _execute_schedule,
)

router = APIRouter(prefix="/api/schedules", tags=["Schedules"])


# ── Request Models ─────────────────────────────────────

class ScheduleCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    topic: str = Field(..., min_length=1, max_length=200)
    frequency: str = Field("daily", description="daily, every_12h, every_6h, weekly")
    platforms: str = Field("instagram", description="Comma-separated platforms")
    tone: str = Field("inspirational")
    style: str = Field("quote")
    post_time: str = Field("09:00", description="HH:MM format")


class ScheduleUpdate(BaseModel):
    name: Optional[str] = None
    topic: Optional[str] = None
    frequency: Optional[str] = None
    platforms: Optional[str] = None
    tone: Optional[str] = None
    style: Optional[str] = None
    post_time: Optional[str] = None
    is_active: Optional[bool] = None


# ── Endpoints ──────────────────────────────────────────

@router.post("/")
async def create_schedule(request: ScheduleCreate, db: Session = Depends(get_db)):
    """Create a new content schedule."""
    schedule = Schedule(
        name=request.name,
        topic=request.topic,
        frequency=request.frequency,
        platforms=request.platforms,
        tone=request.tone,
        style=request.style,
        post_time=request.post_time,
        is_active=True,
    )
    db.add(schedule)
    db.commit()
    db.refresh(schedule)

    # Register with APScheduler
    add_schedule_job(schedule)

    return {"success": True, "schedule": schedule.to_dict()}


@router.get("/")
async def list_schedules(db: Session = Depends(get_db)):
    """List all schedules."""
    schedules = db.query(Schedule).order_by(Schedule.created_at.desc()).all()
    jobs = get_all_jobs()
    return {
        "schedules": [s.to_dict() for s in schedules],
        "active_jobs": jobs,
    }


@router.get("/{schedule_id}")
async def get_schedule(schedule_id: int, db: Session = Depends(get_db)):
    """Get a specific schedule."""
    schedule = db.query(Schedule).get(schedule_id)
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")
    return schedule.to_dict()


@router.put("/{schedule_id}")
async def update_schedule(
    schedule_id: int,
    request: ScheduleUpdate,
    db: Session = Depends(get_db),
):
    """Update an existing schedule."""
    schedule = db.query(Schedule).get(schedule_id)
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    # Update fields
    for field, value in request.model_dump(exclude_none=True).items():
        setattr(schedule, field, value)
    db.commit()
    db.refresh(schedule)

    # Re-register with scheduler
    if schedule.is_active:
        add_schedule_job(schedule)
    else:
        remove_schedule_job(schedule.id)

    return {"success": True, "schedule": schedule.to_dict()}


@router.delete("/{schedule_id}")
async def delete_schedule(schedule_id: int, db: Session = Depends(get_db)):
    """Delete a schedule."""
    schedule = db.query(Schedule).get(schedule_id)
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    remove_schedule_job(schedule.id)
    db.delete(schedule)
    db.commit()

    return {"success": True, "message": f"Schedule {schedule_id} deleted"}


@router.post("/{schedule_id}/trigger")
async def trigger_schedule(schedule_id: int, db: Session = Depends(get_db)):
    """Manually trigger a schedule to run now."""
    schedule = db.query(Schedule).get(schedule_id)
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    await _execute_schedule(schedule_id)
    return {"success": True, "message": f"Schedule {schedule_id} triggered"}


@router.post("/{schedule_id}/pause")
async def pause_schedule(schedule_id: int, db: Session = Depends(get_db)):
    """Pause a schedule."""
    schedule = db.query(Schedule).get(schedule_id)
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    schedule.is_active = False
    db.commit()
    pause_schedule_job(schedule_id)

    return {"success": True, "message": f"Schedule {schedule_id} paused"}


@router.post("/{schedule_id}/resume")
async def resume_schedule(schedule_id: int, db: Session = Depends(get_db)):
    """Resume a paused schedule."""
    schedule = db.query(Schedule).get(schedule_id)
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    schedule.is_active = True
    db.commit()
    resume_schedule_job(schedule_id)

    return {"success": True, "message": f"Schedule {schedule_id} resumed"}
