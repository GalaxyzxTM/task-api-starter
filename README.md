# Task API — uniform course starter (v1)

This is the **starting point**, not a complete midterm solution. Work in pairs; preserve commit/PR evidence.

## Prerequisites
Python 3.11+; Git; Ubuntu on WSL2 or Linux; Docker for later assignment steps.
Run all shell commands from the project root in Ubuntu; use VS Code for editing.

## First run (Ubuntu terminal)
```bash
cd task-api-starter
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload
```
Visit http://127.0.0.1:8000/docs and http://127.0.0.1:8000/health .
First run creates `data/tasks.db` (SQLite). Stop server with Ctrl+C.

## Seed data (optional)
In a *second* terminal inside the root, with venv active:
```bash
python -m app.seed
```
Seed is idempotent based on title; repeats do not add duplicates.

## Test / lint (baseline only)
```bash
python -m pytest -v
python -m ruff check .
```
There are only **two smoke tests**. You must add >=4 meaningful tests for M3.

## API examples (server must be running)
```bash
curl -i http://127.0.0.1:8000/health
curl -i http://127.0.0.1:8000/tasks
curl -i -X POST http://127.0.0.1:8000/tasks -H 'Content-Type: application/json' -d '{"title":"Review PR"}'
curl -i -X PATCH http://127.0.0.1:8000/tasks/1 -H 'Content-Type: application/json' -d '{"status":"done"}'
curl -i -X DELETE http://127.0.0.1:8000/tasks/1
```
`PATCH` and `DELETE` on id 1 work only if id 1 exists. Check IDs via GET /tasks.

## Docker Compose (API + PostgreSQL)
Requires Docker with Compose v2 (`docker compose version`). From the project root:
```bash
cp .env.example .env        # then set your own POSTGRES_PASSWORD in .env (letters and digits)
docker compose up -d --build
docker compose ps           # db = (healthy), api = Up
curl -i -X POST http://127.0.0.1:8000/tasks -H 'Content-Type: application/json' -d '{"title":"Persist me"}'
curl -i http://127.0.0.1:8000/tasks
```
- `db`: official `postgres:17`, healthcheck with `pg_isready`, data in the named volume `pgdata`. Its port is not
  published; only the API reaches it, on the Compose network.
- `api`: built from the `Dockerfile`, on port 8000. It connects to host `db` (the service name) and starts only
  after `db` is healthy.
- `docker compose down` removes the containers and keeps the data; `docker compose up -d` brings it back.
  `docker compose down -v` also **deletes the volume and all tasks**.
- PostgreSQL sets the password only when the volume is first created. After changing `POSTGRES_PASSWORD`, reset with
  `docker compose down -v` (this deletes the data).
- API does not start: `docker compose logs api`. `failed to resolve host` = wrong host in `DATABASE_URL` (must be `db`).
- `/health` only shows the API is running; it does not check the database. Use `POST`/`GET /tasks` for that.

## PostgreSQL without Compose
Run a PostgreSQL service separately and set `DATABASE_URL` in the Ubuntu shell before starting the app:
```bash
export DATABASE_URL='postgresql+psycopg://taskuser:YOUR_PASSWORD@localhost:5432/taskdb'
python -m uvicorn app.main:app --reload
```
Host `localhost` is suitable when PostgreSQL is accessible at that address from the running process. **Inside an API Compose container, use the PostgreSQL service name** (e.g., `db`) as the host; `localhost` points back to the API container. Never commit credentials or `.env`.

## Assignment work deliberately NOT provided
No Dockerfile, no `compose.yaml`, no GitHub Actions workflow, and no completed PR/review history. Students create these and document E1–E6.

## Common problems
- `ModuleNotFoundError`: activate venv, install requirements, run from project root.
- DB file error: ensure `data/` exists and working directory is the repository root.
- Port busy: stop earlier server (`Ctrl+C`) or choose another port (`--port 8001`).
- PostgreSQL connection refused: DB server not running/URL/host/port incorrect; SQLite works without PostgreSQL.
- `404` on update/delete: ID does not exist; create a task first.

Refer to `docs/API_SPEC.md` and `evidence/MIDTERM_EVIDENCE.md`.
