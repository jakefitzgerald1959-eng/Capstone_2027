# Auth & Authorization Notes (Capstone_2027)

- Workspace: C:\Projects\Capstone_2027 (.venv, PYTHONPATH=".\")
- Database: instance/dev_env_3.db (Flask-Migrate / SQLAlchemy)
- Auth: Bearer HS256 JWT via @jwt_required -> 401 {"error":"missing or invalid token"}
- Admin guard: DB User.role lookup -> 403 {"error":"forbidden"}
- Verified checks: GET /auth/ping, GET /profile, PATCH /profile (401/200), GET /admin/ping (401/403/200)
