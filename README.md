# 🧠 TalentScan AI

A clean, working resume intelligence system: upload a resume, get back
structured data (name, email, skills, experience, education), match it
against job descriptions, and explore analytics across all saved resumes.

> 📖 New here? Read **GUIDE.md** first — it walks through running the project
> step-by-step (dry run) and pushing it to GitHub, written in simple language.

## Features

- **Parsing** — extract structured data from PDF / DOCX / TXT resumes
- **Streamlit UI** (`src/main.py`) — upload, browse, match, and view analytics, all in the browser
- **REST API** (`src/api.py`, FastAPI) — programmatic access for parsing, search, matching, analytics
- **Analytics engine** (`src/analytics.py`) — top skills, top titles, timeline, talent pool breakdown, similar candidates
- **Webhooks** (`src/webhooks.py`) — get notified at your own URL when a resume is parsed, deleted, or matched
- **Email reports** (`src/email_report.py`) — optional SMTP-based candidate/weekly summaries
- **SQLite database** — zero external setup required
- **Test suite** — pytest, covering parser, skills, matcher, database, analytics, webhooks
- **Docker + Docker Compose** — run UI and API as separate containers
- **CI** — GitHub Actions workflow that lints and tests on every push/PR

## Project Structure

```
talentscan-ai/
├── src/
│   ├── __init__.py
│   ├── config.py          # all settings (paths, limits, optional SMTP) in one place
│   ├── logger.py          # logging setup (console + logs/app.log)
│   ├── parser.py          # core resume parsing engine
│   ├── skills.py          # skill extraction & categorization
│   ├── matcher.py         # job-description matching
│   ├── export.py          # JSON / CSV export
│   ├── database.py        # SQLite persistence
│   ├── analytics.py       # dashboard metrics, similar candidates, talent pool stats
│   ├── webhooks.py        # event-notification system
│   ├── email_report.py    # optional SMTP email reports
│   ├── api.py              # FastAPI REST API
│   └── main.py              # Streamlit app (the UI)
├── tests/
│   ├── test_parser.py
│   ├── test_skills.py
│   ├── test_matcher.py
│   ├── test_database.py
│   ├── test_analytics.py
│   └── test_webhooks.py
├── data/
│   └── skills.json        # skill keyword database (edit this to add new skills)
├── .github/workflows/ci.yml
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── requirements-dev.txt
├── Makefile
├── pytest.ini
├── .env.example
├── .gitignore
├── GUIDE.md                # ⭐ step-by-step run + GitHub upload guide
└── README.md
```

## Quick Start

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt -r requirements-dev.txt

streamlit run src/main.py         # UI         -> http://localhost:8501
uvicorn src.api:app --reload      # API (optional, separate terminal) -> http://localhost:8000/docs

pytest tests/ -v --cov=src        # run tests
```

Or with `make`: `make install`, `make run`, `make api`, `make test`.

## Run with Docker

```bash
docker compose up -d --build
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/v1/parse` | Upload and parse a resume |
| GET | `/api/v1/resumes` | List saved resumes |
| GET | `/api/v1/resumes/{id}` | Get one resume |
| DELETE | `/api/v1/resumes/{id}` | Delete a resume |
| GET | `/api/v1/search?q=` | Search resumes |
| POST | `/api/v1/match` | Match a resume against a job description |
| GET | `/api/v1/analytics` | Dashboard metrics |
| GET | `/api/v1/analytics/similar/{id}` | Candidates with overlapping skills |
| GET | `/api/v1/analytics/talent-pool` | Education-level breakdown |
| POST | `/api/v1/webhooks/register` | Register a webhook URL |
| POST | `/api/v1/email/resume-report` | Email a resume summary (needs SMTP config) |

## License
MIT
