# 🚀 Auto Content Generator

**AI-Powered Content Automation System** — Generate, design, and auto-publish social media content.

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)
![OpenAI](https://img.shields.io/badge/AI-OpenAI%20GPT-orange)
![SQLite](https://img.shields.io/badge/DB-SQLite-lightgrey)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🧠 **AI Content Generation** | Generate quotes, captions, tips, listicles using OpenAI GPT (or demo templates) |
| 🖼️ **Image Creator** | Auto-generate Instagram-style 1080x1080 post images with 12 gradient presets |
| ⚡ **Bulk Generation** | Generate 2–10 content variations at once with auto-varied tones/styles |
| #️⃣ **Hashtag Generator** | Platform-optimized hashtags (Instagram 30, Twitter 5, Pinterest 20) |
| 📅 **Auto Scheduling** | Schedule daily/hourly auto-posting with APScheduler + SQLite persistence |
| 📤 **Multi-Platform Posting** | Post to Instagram, Twitter/X, Pinterest (demo mode + API-ready) |
| 🔄 **Smart Variation Engine** | Avoids repetition with tone/style rotation and content hashing |
| 📊 **Analytics Dashboard** | Track posts, platforms, growth metrics with Chart.js visualizations |
| 📥 **Export** | Download post history as CSV, images as ZIP |
| 🌱 **Seed Data** | One-click demo data population for portfolio showcasing |
| ⌨️ **Keyboard Shortcuts** | Ctrl+Enter to generate, R to refresh |

---

## 🛠️ Tech Stack

- **Backend**: Python + FastAPI (20+ API endpoints)
- **AI**: OpenAI API (gpt-4o-mini) with demo mode fallback
- **Images**: Pillow (PIL) with Poppins + Playfair Display fonts
- **Scheduling**: APScheduler + SQLite persistence
- **Database**: SQLite + SQLAlchemy
- **Frontend**: HTML + CSS (glassmorphism dark theme) + JS + Chart.js
- **Responsive**: Mobile-ready with 768px/480px breakpoints

---

## 🚀 Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/AutoContentGenerator.git
cd AutoContentGenerator

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate   # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run (one-click)
start.bat
# OR manually:
python -m uvicorn app.main:app --reload --port 8000
```

Open **http://localhost:8000** → Click "🌱 Seed Data" to populate demo data.

---

## 📁 Project Structure

```
AutoContentGenerator/
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── config.py             # Settings & configuration
│   ├── database.py           # SQLAlchemy models (Post, Schedule, Analytics)
│   ├── routers/              # API endpoints
│   │   ├── content.py        # Content generation
│   │   ├── images.py         # Image creation
│   │   ├── scheduler.py      # Schedule management
│   │   ├── posting.py        # Social media posting
│   │   ├── analytics.py      # Dashboard analytics
│   │   ├── hashtags.py       # Hashtag generation
│   │   ├── bulk.py           # Bulk generation
│   │   ├── export.py         # CSV/ZIP export
│   │   └── seed.py           # Demo data seeding
│   ├── services/             # Business logic
│   │   ├── ai_engine.py      # OpenAI integration
│   │   ├── image_generator.py # Pillow image creation
│   │   ├── hashtag_service.py # Hashtag banks & logic
│   │   ├── variation_engine.py # Anti-repetition
│   │   ├── scheduler_service.py # APScheduler management
│   │   └── social_poster.py  # Platform posting
│   └── utils/
│       └── helpers.py        # Shared utilities
├── static/                   # Dashboard frontend (HTML/CSS/JS)
├── assets/fonts/             # Poppins + Playfair Display TTF
├── output/                   # Generated images & post JSONs
├── data/                     # SQLite database
├── start.bat                 # One-click startup
└── requirements.txt          # Pinned dependencies
```

---

## 🎯 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/content/generate` | POST | Generate AI content |
| `/api/content/topics` | GET | Get topic suggestions |
| `/api/images/create` | POST | Create post image |
| `/api/images/gallery` | GET | List generated images |
| `/api/hashtags/generate` | GET | Generate hashtags |
| `/api/bulk/generate` | POST | Bulk generate posts |
| `/api/schedules/` | POST/GET | Manage schedules |
| `/api/post/now` | POST | Post immediately |
| `/api/analytics/overview` | GET | Dashboard stats |
| `/api/export/posts/csv` | GET | Export CSV |
| `/api/export/images/zip` | GET | Download all images |
| `/api/seed/` | POST | Seed demo data |

Full Swagger docs at: `http://localhost:8000/docs`

---

## 📝 Demo Mode

The app runs in **demo mode** by default (`DEMO_MODE=true` in `.env`):
- Content generated from 40+ built-in templates
- Posts saved locally as JSON files instead of being published
- All features work for testing and portfolio demonstration

To switch to **live mode**: add your OpenAI API key to `.env` and set `DEMO_MODE=false`.

---

## 📄 License

MIT
