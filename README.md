# Task API

A small FastAPI service for managing tasks (create, list, update, delete), with tests and lint, a Docker image,
Docker Compose with PostgreSQL, and a GitHub Actions CI pipeline that runs on every pull request to `main`.

The API itself is described in `docs/API_SPEC.md`, the main design choices in `docs/ENGINEERING_DECISIONS.md`, and
the course evidence in `evidence/MIDTERM_EVIDENCE.md`.

## 1. Prerequisites
- Ubuntu on WSL2, or Linux. Run every command below in its terminal, from the project root.
- Git.
- Python 3.12 with venv support (CI and the Docker image use 3.12). On Ubuntu:
  `sudo apt install python3 python3-venv`. Check with `python3 --version`.
- Docker with Compose v2, for sections 4 and 5. Check with `docker --version` and `docker compose version`.

## 2. Local run
```bash
git clone https://github.com/GalaxyzxTM/task-api-starter.git
cd task-api-starter
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs and http://127.0.0.1:8000/health . Stop the server with Ctrl+C.

Without `DATABASE_URL` the app uses SQLite: the first run creates `data/tasks.db`.

Optional sample data, in a second terminal in the project root with the venv active: `python -m app.seed`
(repeat runs add no duplicates).

API examples (server running):
```bash
curl -i http://127.0.0.1:8000/health
curl -i http://127.0.0.1:8000/tasks
curl -i -X POST http://127.0.0.1:8000/tasks -H 'Content-Type: application/json' -d '{"title":"Review PR"}'
curl -i -X PATCH http://127.0.0.1:8000/tasks/1 -H 'Content-Type: application/json' -d '{"status":"done"}'
curl -i -X DELETE http://127.0.0.1:8000/tasks/1
```
`PATCH` and `DELETE` on id 1 work only if task 1 exists; check the ids with `GET /tasks`.

## 3. Tests and lint
With the venv active, from the project root:
```bash
python -m pytest -v
python -m ruff check .
```
CI runs the same two commands, so a local pass predicts a CI pass. The tests keep their data in an in-memory
SQLite database, so they never write tasks to `data/tasks.db`.

## 4. Docker build and run
```bash
docker build -t task-api:local .
docker run -d --rm --name task-api -p 8000:8000 task-api:local
docker ps
curl -i http://127.0.0.1:8000/health
docker logs task-api
docker stop task-api
```
The image runs the API with SQLite inside the container; the data is lost when the container stops. For a database
that keeps its data, use Compose (section 5).

## 5. Docker Compose (API + PostgreSQL)
```bash
cp .env.example .env        # then set your own POSTGRES_PASSWORD in .env (letters and digits)
docker compose up -d --build
docker compose ps           # db = (healthy), api = Up
curl -i -X POST http://127.0.0.1:8000/tasks -H 'Content-Type: application/json' -d '{"title":"Persist me"}'
curl -i http://127.0.0.1:8000/tasks
docker compose down         # stops and removes the containers; the data stays in the volume
```
- `db`: official `postgres:17`, healthcheck with `pg_isready`, data in the named volume `pgdata`. Its port is not
  published; only the API reaches it, on the Compose network.
- `api`: built from the `Dockerfile`, on port 8000. It connects to host `db` (the service name) and starts only
  after `db` is healthy.
- `.env` holds the real password and is never committed (`.gitignore`, `.dockerignore`); `.env.example` lists the
  settings with a placeholder.
- `docker compose up -d` after `down` brings back the same data. `docker compose down -v` also **deletes the volume
  and all tasks**.

## 6. Troubleshooting
- `ModuleNotFoundError`: activate the venv (`source .venv/bin/activate`), install the requirements, run from the
  project root.
- `python3 -m venv` fails with "ensurepip is not available": install `python3-venv` (section 1).
- Port 8000 busy: stop the earlier server or container (`Ctrl+C`, `docker stop task-api`, `docker compose down`), or
  use another port (`--port 8001` locally, `-p 8001:8000` with Docker).
- `curl: (56) Connection reset` or `(7) Couldn't connect` right after starting a container: the API is still
  starting; wait a few seconds. If it persists, read the logs (`docker logs task-api` / `docker compose logs api`).
- A container exits at once: read its logs; the cause is in the last lines of the traceback.
- Compose `api` does not start, logs show `failed to resolve host`: the host in `DATABASE_URL` must be `db`, the
  service name. Inside a container, `localhost` is the container itself.
- Compose `password authentication failed`: PostgreSQL sets the password only when the volume is first created.
  After changing `POSTGRES_PASSWORD`, reset with `docker compose down -v` (this deletes the data).
- `/health` returns 200 but tasks fail: `/health` only shows the API is running; it does not check the database.
- `404` on update/delete: that task id does not exist; create a task first.

## 7. Reproduce from a clean clone
To check that the project needs nothing beyond this repository, in a new empty folder:
1. Clone and enter the project (section 2, first two lines).
2. Create the venv, install, and run the tests and lint (sections 2 and 3).
3. Build and run the image, check `/health` (section 4).
4. Copy `.env.example` to `.env`, set a password, and run Compose (section 5).

If a fresh Compose run should not reuse data from an earlier clone with the same folder name, clone into a folder
with another name (`git clone <url> other-name`): Compose names its volume after the folder.

### Running the app with PostgreSQL outside Docker
Run a PostgreSQL service separately and set `DATABASE_URL` before starting the app:
```bash
export DATABASE_URL='postgresql+psycopg://taskuser:YOUR_PASSWORD@localhost:5432/taskdb'
python -m uvicorn app.main:app --reload
```
Never commit credentials or `.env`.
