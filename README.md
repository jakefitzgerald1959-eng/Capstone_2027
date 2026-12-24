# Capstone 2027 Backend (BE106)

Flask backend for managing commissioned tournament and event deliverables (plaques, keychains, and orders) for authenticated award makers.

## Setup

    git clone https://github.com/jakefitzgerald1959-eng/Capstone_2027.git
    cd Capstone_2027
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    Copy-Item .env.example .env
    $env:FLASK_APP = "capstone_app:create_app"
    flask run --host 127.0.0.1 --port 5000

Verify the server with `GET http://127.0.0.1:5000/health`.

## Environment Variables

Copy `.env.example` to `.env` before running the app (`.env` is git-ignored and must never be committed):

- `DATABASE_URL` — SQLAlchemy connection string (for example, `postgresql://user:password@host:5432/dbname` or a local SQLite URI for development/testing).
- `JWT_SECRET` — Signing secret for JSON Web Tokens. Required outside development and testing configs; set a strong random value in `.env`.

## Migrations

Database schema migrations are planned with Flask-Migrate (Alembic) in upcoming units. No `migrations/` directory is initialized yet; once added, commands will follow the standard `flask db init`, `flask db migrate`, and `flask db upgrade` workflow.

## Branching Note
Work happens on short-lived feature branches off the primary branch.

## Git Workflow
Short-lived branches are pushed to GitHub and merged into master with --no-ff.

## GitHub Branch Flow
Feature branches are pushed to GitHub for review and merged into master.
