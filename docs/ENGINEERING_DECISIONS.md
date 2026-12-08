# Engineering decisions

Each part: goal, choice, reason, risk, verification, best practice. The evidence referred to is in
`evidence/MIDTERM_EVIDENCE.md`.

## Git / Review
- **Goal:** every change reaches `main` only through a reviewed pull request with green CI.
- **Choice:** one branch per change (`feature/...`, `experiment/...`), a pull request to `main`, a review from the
  other GitHub account (account A owns the repository, account B is a collaborator with write access), and the merge
  done by the reviewing account, never by the author. Experiment branches (F1, F2) are opened as draft
  PRs and closed without merging.
- **Reason:** a separate review pass catches what was missed while writing: PR #1 got "Request changes" (status `in_progress` not
  tested) and PR #2 got "Request changes" (container ran as root); both were fixed before approval.
- **Risk:** a merge without review or with red CI puts broken code on `main`; a committed `.env` leaks the password.
- **Verification:** PR #1 (author A, merged by B), PR #2 (author B, merged by A) and PR #5 (author A, merged by B),
  each with a review comment and green CI before the merge (E1). The staged files are checked before each commit.
- **Best practice:** small PRs with a description, reviews that name what was checked, no direct pushes to `main`,
  secrets only in ignored files.

## Testing
- **Goal:** prove the API behaves as `docs/API_SPEC.md` says, fast and without a real database.
- **Choice:** pytest with FastAPI's `TestClient`; 11 API tests in `tests/test_tasks_api.py` (create, list order,
  title length limits 1-120, status updates, invalid status, 404 on unknown id, delete) plus the 2 smoke tests. Each
  test gets its own in-memory SQLite database through a dependency override (`tests/conftest.py`). Ruff checks style
  and errors with a line length of 100.
- **Reason:** isolated tests never touch `data/tasks.db` and do not depend on each other or on test order; the
  boundary tests (exactly 120 characters accepted, 121 rejected) catch off-by-one changes.
- **Risk:** a test that only checks the status code misses a wrong body; F1 showed that a changed default
  (`status="done"`) is caught only because the tests also check the body.
- **Verification:** `python -m pytest -v` -> 13 passed, `python -m ruff check .` -> all checks passed, locally and in a
  clean clone (E2); F1 made 2 tests fail locally and in CI (E3).
- **Best practice:** test behaviour from the spec, one reason to fail per test, the same commands locally and in CI.

## CI
- **Goal:** every pull request to `main` and every push to `main` is checked automatically on a clean machine.
- **Choice:** GitHub Actions (`.github/workflows/ci.yml`), one job on `ubuntu-latest`: checkout, Python 3.12, install
  `requirements-dev.txt`, `ruff check .`, `pytest -v`, `docker build`.
- **Reason:** a fresh runner has nothing from a developer's machine, so "works on my PC" problems show up; the same
  commands as the README mean a local pass predicts a CI pass. The Docker build step catches a broken `Dockerfile`
  before it is merged.
- **Risk:** a step that does not run (lint fails first, so tests are skipped) hides further errors; a failing check
  that is merged anyway.
- **Verification:** F1 turned the Tests step red (run #7) and the fix turned it green (run #8); F2 turned the Docker
  build step red (run #9) and the fix turned it green (run #10) (E3, E4).
- **Best practice:** fast pipeline (under a minute here), pinned major versions of actions and Python, required to be
  green before a merge.

## Dockerfile
- **Goal:** a reproducible image that runs the API.
- **Choice:** `python:3.12-slim`; copy `requirements.txt`, then `pip install --no-cache-dir`, then copy `app/`;
  create `data/` for the default SQLite file; run as the non-root user `appuser`; uvicorn on `0.0.0.0:8000`.
  `.dockerignore` keeps `.venv`, `.git`, `*.db`, `.env` and `__pycache__` out of the build context.
- **Reason:** dependencies change rarely, so their layer stays cached and a code change rebuilds only the last layers;
  `0.0.0.0` lets the published port reach the app; a non-root process limits the damage if the app is compromised.
- **Risk:** `RUN pip install` before `COPY requirements.txt` fails the build (F2); a wrong module in `CMD` builds fine
  but the container exits at start (F3); without `data/` the default SQLite file cannot be created.
- **Verification:** `docker build` + `docker run` + `GET /health` = 200 (E5); `docker exec task-api whoami` ->
  `appuser`; CI Docker build green (E4).
- **Best practice:** small official base image, dependencies before code, `.dockerignore`, no secrets in the image,
  non-root user.

## Compose
- **Goal:** start the API and its database together with one command, in the right order.
- **Choice:** `compose.yaml` with two services. `db`: `postgres:17` with a `pg_isready` healthcheck. `api`: built
  from the `Dockerfile`, port `8000:8000`, `DATABASE_URL` built from the `.env` values with host `db`,
  `depends_on: db: condition: service_healthy`.
- **Reason:** the API creates its tables at startup, so it must start only after PostgreSQL accepts connections; the
  service name `db` is resolved by Compose's network DNS.
- **Risk:** a wrong host in `DATABASE_URL` stops the API at startup (F4: `failed to resolve host 'dbx'`); `localhost`
  inside a container is the API container itself.
- **Verification:** `docker compose ps` shows `db` healthy and `api` up; POST and GET `/tasks` work; F4 diagnosed in
  `docker compose logs api` and fixed (E6); the README's Compose section passed in a clean clone.
- **Best practice:** healthchecks instead of fixed waits, service names as hosts, settings from the environment, one
  `compose.yaml` for the whole local stack.

## PostgreSQL
- **Goal:** a real multi-user database for the containerized API, while keeping SQLite for local development and
  tests.
- **Choice:** official `postgres:17` image; the app selects the database from `DATABASE_URL` (SQLAlchemy with
  `psycopg`), SQLite when it is unset. User, password and database name come from `.env`, which is never committed;
  `.env.example` documents the keys with a placeholder. The database port is not published.
- **Reason:** the major version is pinned because `postgres:18` moved its data directory, which would break the
  volume path; an unpublished port means only services on the Compose network can reach the database.
- **Risk:** a committed password; a password change in `.env` after the volume exists is ignored, because
  PostgreSQL sets it only when the volume is first created.
- **Verification:** `git status` does not list `.env` (`.gitignore`); `docker compose ps` shows `5432/tcp` without a
  host mapping; POST and GET `/tasks` through the API (E6).
- **Best practice:** official images with a pinned major version, secrets outside the repository, least exposure of
  database ports.

## Volume
- **Goal:** the tasks survive when containers are removed and recreated.
- **Choice:** the named volume `pgdata` mounted at `/var/lib/postgresql/data`.
- **Reason:** a container's own filesystem is deleted with the container; a named volume is managed by Docker and
  outlives it.
- **Risk:** `docker compose down -v` deletes the volume and all data; Compose names the volume after the project
  folder, so two clones in folders with the same name share one volume.
- **Verification:** POST a task, `docker compose down` (without `-v`), `docker compose up -d`, GET returns the same
  task with id 1 (E6).
- **Best practice:** named volumes for database data, never `down -v` on data you need, backups for anything
  important.
