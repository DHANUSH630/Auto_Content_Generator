"""
Auto Content Generator — Export Router
CSV export, image download, and batch export endpoints.
"""
import csv
import io
import zipfile
from pathlib import Path
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse, FileResponse
from sqlalchemy.orm import Session

from app.database import get_db, Post
from app.config import IMAGES_DIR

router = APIRouter(prefix="/api/export", tags=["Export"])


@router.get("/posts/csv")
async def export_posts_csv(
    topic: str = None,
    platform: str = None,
    status: str = None,
    db: Session = Depends(get_db),
):
    """Export post history as CSV."""
    query = db.query(Post).order_by(Post.created_at.desc())
    if topic:
        query = query.filter(Post.topic.ilike(f"%{topic}%"))
    if platform:
        query = query.filter(Post.platform == platform)
    if status:
        query = query.filter(Post.status == status)

    posts = query.all()

    # Build CSV in memory
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=[
        "id", "topic", "content_type", "content_text",
        "tone", "style", "platform", "status",
        "posted_at", "created_at",
    ])
    writer.writeheader()
    for p in posts:
        writer.writerow({
            "id": p.id,
            "topic": p.topic,
            "content_type": p.content_type,
            "content_text": p.content_text,
            "tone": p.tone or "",
            "style": p.style or "",
            "platform": p.platform or "",
            "status": p.status,
            "posted_at": p.posted_at.isoformat() if p.posted_at else "",
            "created_at": p.created_at.isoformat() if p.created_at else "",
        })

    output.seek(0)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"posts_export_{timestamp}.csv"

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/image/{filename}")
async def download_image(filename: str):
    """Download a single generated image."""
    filepath = IMAGES_DIR / filename
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(
        str(filepath),
        media_type="image/png",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/images/zip")
async def export_images_zip():
    """Download all generated images as a ZIP archive."""
    image_files = list(IMAGES_DIR.glob("*.png"))
    if not image_files:
        raise HTTPException(status_code=404, detail="No images found to export")

    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for img_path in image_files:
            zf.write(img_path, img_path.name)

    zip_buffer.seek(0)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"images_export_{timestamp}.zip"

    return StreamingResponse(
        iter([zip_buffer.getvalue()]),
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/summary")
async def export_summary(db: Session = Depends(get_db)):
    """Get export summary — file counts, sizes."""
    image_files = list(IMAGES_DIR.glob("*.png"))
    total_size = sum(f.stat().st_size for f in image_files)
    total_posts = db.query(Post).count()

    return {
        "total_posts": total_posts,
        "total_images": len(image_files),
        "total_image_size_mb": round(total_size / (1024 * 1024), 2),
        "images": [
            {
                "filename": f.name,
                "size_kb": round(f.stat().st_size / 1024, 1),
            }
            for f in sorted(image_files, key=lambda x: x.stat().st_mtime, reverse=True)[:20]
        ],
    }
