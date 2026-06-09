# Job Portal Backend

A lightweight backend for a job portal application. Provides APIs for user authentication, job management, applications, file uploads, and background services like scoring, matchmaking, and email notifications.

**Main tech**: Python, FastAPI (assumed), SQLAlchemy, Alembic, Docker (optional)

**Repository structure**

- app/ - application package
  - main.py - application entrypoint
  - api/ - route handlers (e.g., `auth.py`)
  - core/ - configuration and database setup
  - crud/ - CRUD modules for domain logic
  - models/ - SQLAlchemy models
  - schemas/ - Pydantic schemas
  - services/ - background and helper services (scoring, matchmaking, email, S3 integration, etc.)
- alembic/ - database migrations
- requirements.txt - Python dependencies
- static/uploads/ - uploaded files

## Features

- Authentication endpoints
- Job posting and management
- Application submission and management
- File upload handling (resumes, attachments)
- Background services: scoring, matchmaking, email sending
- Database migrations with Alembic

## Prerequisites

- Python 3.10+ (or compatible 3.x)
- PostgreSQL (or configured DB in core/config.p`)

## Quickstart (local, virtualenv)

1. Create and activate a virtual environment:

powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

2. Install dependencies:
3. 
pip install -r requirements.txt

4. Create a .env or set environment variables used by core/config.py (DB connection, secrets).

5. Run database migrations:

alembic upgrade head

5. Start the app (assumes FastAPI/Uvicorn and entrypoint at app.main:app):

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

Visit http://localhost:8000 (or the documented API docs at /docs or /redoc) to explore endpoints.

## Database migrations

Alembic is used to manage schema changes. Add new migration revisions when models change:

alembic revision --autogenerate -m "describe change"
alembic upgrade head

## File uploads

Uploaded files are stored under static/uploads/. Ensure the folder is writable by the application process and properly backing up or mounting in Docker deployments.

## Services

Key background utilities live in app/services/:

- score.py — scoring logic for candidate/job matches
- matchmaking.py / finilize_match.py — matching candidates to jobs
- email.py — sending notification emails
- s3.py — S3 file interactions


## Contributing

- Follow the repository style and add tests for new features.
- Run migrations and ensure they are included in alembic/versions.

## Troubleshooting

- If migrations fail, ensure DB is reachable and credentials are correct.
- Check core/config.py for environment-driven configuration.

