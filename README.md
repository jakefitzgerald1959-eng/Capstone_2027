# Capstone 2027 Backend (BE106)

Flask backend for tournament and event deliverables (plaques, keychains, orders) for authenticated makers.

## Setup (Local Virtualenv)
git clone https://github.com/jakefitzgerald1959-eng/Capstone_2027.git
cd Capstone_2027
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
$env:FLASK_APP = "wsgi:app"
flask run --host 127.0.0.1 --port 5000

Verify: GET http://127.0.0.1:5000/health

## Docker Compose Deployment (Local / Dev-Prod Parity)
1. Clone and enter the project:
   git clone https://github.com/jakefitzgerald1959-eng/Capstone_2027.git
   cd Capstone_2027
2. Create `.env` from `.env.example` (save as UTF-8 without BOM) and set `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `DATABASE_URL` (using host `db` and `postgresql+psycopg://...`), and `JWT_SECRET`.
3. Start the stack (`web` maps `5001:8000` by default to avoid colliding with a local dev server or standalone container on `5000`):
   docker compose up --build -d
4. Run database migrations inside `web`:
   docker compose exec -e FLASK_APP=wsgi:app web flask db upgrade
5. Verify health:
   curl.exe -i -s http://127.0.0.1:5001/health
   Expected: HTTP/1.1 200 OK and {"status":"ok"}.
6. Quick auth check (PowerShell temp ASCII JSON file avoids quote mangling):
   $bodyFile = Join-Path $env:TEMP "capstone_auth.json"
   '{"email":"test@example.com","password":"ChangeMe123!"}' | Set-Content -Path $bodyFile -Encoding ASCII -NoNewline
   curl.exe -i -s -X POST -H "Content-Type: application/json" --data-binary "@$bodyFile" http://127.0.0.1:5001/auth/register
   curl.exe -i -s -X POST -H "Content-Type: application/json" --data-binary "@$bodyFile" http://127.0.0.1:5001/auth/login
   Remove-Item $bodyFile -ErrorAction SilentlyContinue
7. Shut down the stack (data stays in the named `capstone_2027_pgdata` volume):
   docker compose down

## Environment Variables
- POSTGRES_DB: Postgres database name for the `db` service.
- POSTGRES_USER: Postgres username for the `db` service.
- POSTGRES_PASSWORD: Postgres password for the `db` service (local `.env` only; never commit).
- DATABASE_URL: SQLAlchemy connection string (e.g. `postgresql+psycopg://USER:PASSWORD@db:5432/DBNAME` in Compose, or SQLite locally).
- JWT_SECRET: Signing secret for JWTs (required outside dev/testing; set in `.env`).

## Migrations
Managed with Flask-Migrate (Alembic) under `migrations/`. Apply pending revisions in Compose with:
docker compose exec -e FLASK_APP=wsgi:app web flask db upgrade

## Branching Note
Feature branches off master, pushed to GitHub, merged with --no-ff.