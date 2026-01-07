# Restore Session: ScrapeSpeak / The Daily Chronicle

**Date:** January 7, 2026
**Status:** Deployment Ready (Dockerized)

## Project State
The application is a Flask-based news aggregator that fetches news from BBC (Scraping) and NewsData.io (API), summarizes them using Google Gemini, and generates audio using gTTS. It serves a dark-themed "TechPulse" UI.

### Key Components
1.  **Backend:** Flask (`app/routes/main.py`), Gunicorn (`gunicorn.conf.py`).
2.  **Database:** MongoDB Atlas (Smart updates to save IOPS/Storage).
3.  **Services:**
    *   `NewsDataService`: Fetches Top/Biz/Tech/Sports news. Checks for duplicates before inserting.
    *   `ScraperService`: Scrapes top 5 BBC articles per section. Updates if content changes.
    *   `SummarizerService`: Uses `gemini-pro` to summarize top 5 articles.
    *   `TTSService`: Generates audio and stores it as Base64 in MongoDB for instant playback.
4.  **Frontend:**
    *   `newsdata_home.html`: Dark UI Home.
    *   `newsdata_section.html`: Dark UI Sections.
    *   `index.html`: BBC Audio/Text view with Full Text modal.

## Recent Major Changes
*   **Dockerization:** Added `Dockerfile`, `.dockerignore`, and updated `requirements.txt` to fix SSL handshake errors on Render.
*   **SSL Fix:** implemented robust MongoDB connection logic (Certifi -> Insecure Fallback) in `app/models/mongodb_db.py`.
*   **Optimization:** Limits scraping/summarizing to Top 5 to respect API/DB limits.
*   **Cleanup:** Removed Mediastack services.

## Deployment Instructions (Render)
1.  **Repo:** `pythonAutoWebScraper` (Branch: `main`).
2.  **Runtime:** **Docker** (Crucial for SSL fix).
3.  **Env Vars:**
    *   `MONGO_URI`: (Your Atlas Connection String)
    *   `GEMINI_API_KEY`: (Your Gemini Key)
    *   `NEWS_DATA_API_KEY`: `pub_76b6d85e4a0e4b9f85ce2e400892810f`

## Local Development
To fetch new data manually:
```bash
# Activate venv
source .venv/bin/activate
# Run the updater
python cronjob.py
```

## Next Steps
*   Monitor the new Render deployment (Docker runtime).
*   Verify audio playback works on the live site.
