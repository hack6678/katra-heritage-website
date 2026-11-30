# Katra — Heritage & Yatra Guide

A responsive full-stack tourism / pilgrimage guide for Katra, built with FastAPI, SQLite, semantic HTML, CSS, and vanilla JavaScript.

## Run locally
1. Python 3.10+ recommended.
2. In this directory:
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   pip install -r requirements.txt
   uvicorn app:app --reload
   ```
3. Visit http://127.0.0.1:8000. Interactive API docs: http://127.0.0.1:8000/docs.

The SQLite database `katra.db` is created and seeded automatically at first run.

## API
- `GET /api/health` — health check
- `GET /api/categories` — filter options
- `GET /api/places?category=...&search=...` — list/filter/search
- `POST /api/calculate-yatra` — estimate budget and packing checklist
- `GET /api/reviews` — latest guestbook posts
- `POST /api/reviews` — add guestbook post

## Notes before production deployment
- The content is based on devotional/local traditions and is written with caveats where dates or details vary. Verify distances, elevations, stories, timings and travel conditions with local/official sources before publishing.
- Planner costs are example estimates, not official tariffs or live availability.
- For public deployment, add rate limiting, CSRF protection (if auth is added), moderation/spam controls, strict security headers, logging, backups, HTTPS, environment-based configuration and a managed hosting/database strategy.
- Images and Google Fonts are remote assets. Replace with licensed/optimized local assets for production if required.
