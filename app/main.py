"""
Auto Content Generator — FastAPI Application Entry Point
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from app.config import APP_NAME, DEBUG, STATIC_DIR, IMAGES_DIR
from app.database import init_db
from app.services.scheduler_service import start_scheduler, shutdown_scheduler

# ── Logging ────────────────────────────────────────────
logging.basicConfig(
    level=logging.DEBUG if DEBUG else logging.INFO,
    format="%(asctime)s │ %(levelname)-7s │ %(name)s │ %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("AutoContentGen")


# ── Lifespan ───────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    logger.info("🚀 Starting Auto Content Generator...")
    init_db()
    logger.info("✅ Database initialized")
    start_scheduler()
    logger.info("✅ Scheduler started")
    logger.info(f"🌐 Dashboard: http://localhost:8000")
    yield
    shutdown_scheduler()
    logger.info("👋 Shutting down...")


# ── App ────────────────────────────────────────────────

app = FastAPI(
    title=APP_NAME,
    description="AI-Powered Content Automation System",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Static Files ───────────────────────────────────────
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
app.mount("/output/images", StaticFiles(directory=str(IMAGES_DIR)), name="images")

# ── Routers ────────────────────────────────────────────
from app.routers import content, images, scheduler, posting, analytics, seed, export, hashtags, bulk

app.include_router(content.router)
app.include_router(images.router)
app.include_router(scheduler.router)
app.include_router(posting.router)
app.include_router(analytics.router)
app.include_router(seed.router)
app.include_router(export.router)
app.include_router(hashtags.router)
app.include_router(bulk.router)


# ── Root → Dashboard ──────────────────────────────────

@app.get("/")
async def root():
    """Serve the dashboard."""
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok", "app": APP_NAME, "version": "1.0.0"}
