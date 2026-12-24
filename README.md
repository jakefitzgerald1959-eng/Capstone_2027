# Capstone 2027 Backend (BE106)

Flask backend for tournament and event deliverables (plaques, keychains, orders) for authenticated makers.

## Setup
git clone https://github.com/jakefitzgerald1959-eng/Capstone_2027.git
cd Capstone_2027
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
$env:FLASK_APP = "capstone_app:create_app"
flask run --host 127.0.0.1 --port 5000

Verify: GET http://127.0.0.1:5000/health

## Environment Variables
- DATABASE_URL: SQLAlchemy connection string (Postgres or local SQLite).
- JWT_SECRET: Signing secret for JWTs (required outside dev/testing; set in .env).

## Migrations
Planned with Flask-Migrate (Alembic) in later units; no migrations/ folder yet.

## Branching Note
Feature branches off master, pushed to GitHub, merged with --no-ff.
