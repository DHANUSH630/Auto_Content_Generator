"""
Auto Content Generator — Configuration
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ── Paths ──────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
BACKGROUNDS_DIR = ASSETS_DIR / "backgrounds"
OUTPUT_DIR = BASE_DIR / "output"
IMAGES_DIR = OUTPUT_DIR / "images"
POSTS_DIR = OUTPUT_DIR / "posts"
DATA_DIR = BASE_DIR / "data"
STATIC_DIR = BASE_DIR / "static"

# Ensure directories exist
for d in [IMAGES_DIR, POSTS_DIR, DATA_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── App Settings ───────────────────────────────────────
APP_NAME = os.getenv("APP_NAME", "AutoContentGenerator")
DEBUG = os.getenv("DEBUG", "true").lower() == "true"
DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() == "true"

# ── AI Provider ────────────────────────────────────────
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
AI_MODEL = os.getenv("AI_MODEL", "gpt-4o-mini")

# ── Social Media Tokens ───────────────────────────────
INSTAGRAM_ACCESS_TOKEN = os.getenv("INSTAGRAM_ACCESS_TOKEN", "")
TWITTER_API_KEY = os.getenv("TWITTER_API_KEY", "")
TWITTER_API_SECRET = os.getenv("TWITTER_API_SECRET", "")
TWITTER_ACCESS_TOKEN = os.getenv("TWITTER_ACCESS_TOKEN", "")
TWITTER_ACCESS_SECRET = os.getenv("TWITTER_ACCESS_SECRET", "")
PINTEREST_ACCESS_TOKEN = os.getenv("PINTEREST_ACCESS_TOKEN", "")

# ── Database ───────────────────────────────────────────
DATABASE_URL = f"sqlite:///{DATA_DIR / 'content.db'}"

# ── Image Generation ──────────────────────────────────
IMAGE_WIDTH = 1080
IMAGE_HEIGHT = 1080
IMAGE_QUALITY = 95

# ── Content Tones & Styles ─────────────────────────────
TONES = ["inspirational", "funny", "professional", "casual", "bold", "thoughtful"]
STYLES = ["quote", "tip", "story", "question", "fact", "listicle"]
PLATFORMS = ["instagram", "twitter", "pinterest"]

# ── Gradient Presets (RGB tuples) ──────────────────────
GRADIENT_PRESETS = {
    "sunset": [(255, 94, 77), (255, 154, 0)],
    "ocean": [(0, 82, 156), (0, 186, 188)],
    "forest": [(17, 100, 60), (80, 180, 80)],
    "neon": [(131, 58, 180), (253, 29, 29)],
    "midnight": [(15, 12, 41), (48, 43, 99)],
    "lavender": [(150, 100, 220), (220, 150, 255)],
    "fire": [(255, 65, 54), (255, 175, 0)],
    "arctic": [(60, 145, 230), (180, 230, 255)],
    "rose": [(190, 40, 100), (255, 130, 170)],
    "gold": [(180, 130, 20), (255, 210, 80)],
    "deep_space": [(10, 10, 40), (50, 20, 80)],
    "emerald": [(0, 120, 80), (0, 220, 130)],
}
