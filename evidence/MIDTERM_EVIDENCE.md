# Midterm evidence

Repository: https://github.com/GalaxyzxTM/task-api-starter . The project was done by one student working from two
GitHub accounts: account A owns the repository, account B is a collaborator with write access. Each pull request has
one account as author and the other as reviewer and merger. Screenshots are in `evidence/screenshots/`. F3 and F4 are local experiments only; they were never run
in GitHub Actions.

| Evidence | Link / screenshot | Date | Account | What does it prove? |
|---|---|---|---|---|
| E1 PR + review | [PR #1](https://github.com/GalaxyzxTM/task-api-starter/pull/1), [PR #2](https://github.com/GalaxyzxTM/task-api-starter/pull/2), [PR #5](https://github.com/GalaxyzxTM/task-api-starter/pull/5) | 2026-12-02, 12-07, 12-08 | A and B | Different authors, real reviews, the reviewer merges after green CI |
| E2 Local tests | `E2_local_tests_clean.png` | 2026-12-08 | A | pytest 13 passed and ruff clean, in a clean clone |
| E3 Failed CI | [run #7](https://github.com/GalaxyzxTM/task-api-starter/actions/runs/47836326556) (F1), [run #9](https://github.com/GalaxyzxTM/task-api-starter/actions/runs/48077933096) (F2) | 2026-12-07, 12-08 | A (F1), B (F2) | CI stops a broken test and a broken Docker build |
| E4 Fixed green CI | [run #8](https://github.com/GalaxyzxTM/task-api-starter/actions/runs/48073274609) (F1), [run #10](https://github.com/GalaxyzxTM/task-api-starter/actions/runs/48081921225) (F2) | 2026-12-08 | A (F1), B (F2) | Each failure was fixed by a commit and CI turned green |
| E5 Docker build + health | `E5_build_run_health.png`, `E5_F3_logs.png` | 2026-12-07 | B | The image builds and runs; F3 diagnosed from the logs |
| E6 Compose API + PostgreSQL | `E6_compose_up_ps.png`, `E6_compose_persistence.png`, `E6_F4_*.png` | 2026-12-08 | A | API + PostgreSQL run together, data survives `down`/`up`, F4 diagnosed and fixed |

## E1 - Pull requests with review

### PR #1 - API tests (author A, reviewer and merger B)
- Date / Account: 2026-12-02 / A (author), B (reviewer)
- Link: https://github.com/GalaxyzxTM/task-api-starter/pull/1 ; CI runs
  [#1](https://github.com/GalaxyzxTM/task-api-starter/actions/runs/46825912746),
  [#2](https://github.com/GalaxyzxTM/task-api-starter/actions/runs/46840569923),
  [#3 on main](https://github.com/GalaxyzxTM/task-api-starter/actions/runs/46843361507)
- Result: B reviewed with "Request changes": status `in_progress` was not tested (inline comment).
- Root cause: the update tests covered `done` and an invalid status, but not `in_progress`.
- Fix: commit `ef3066b` "Test that status in_progress is accepted and saved" (A).
- Verification: 13 passed locally, CI run #2 green; B approved and merged (merge commit `07474fe`), CI on main green.
- Screenshots: `E1_PR1_review.png`, `E1_PR1_merged.png`

### PR #2 - Dockerfile (author B, reviewer and merger A)
- Date / Account: 2026-12-07 / B (author), A (reviewer)
- Link: https://github.com/GalaxyzxTM/task-api-starter/pull/2 ; CI runs
  [#4](https://github.com/GalaxyzxTM/task-api-starter/actions/runs/47826272908),
  [#5](https://github.com/GalaxyzxTM/task-api-starter/actions/runs/47831125114)
- Result: CI green, but A reviewed with "Request changes": the container ran as root (inline comment on the
  `Dockerfile`).
- Root cause: the image had no `USER`, so uvicorn ran as root.
- Fix: commit `2badd1d` adds `appuser`, gives it `data/`, and sets `USER appuser` (B).
- Verification: `docker exec task-api whoami` -> `appuser`, `GET /health` 200, CI run #5 green; A approved and merged
  (merge commit `06c536e`).
- Screenshots: `E1_PR2_review.png`, `E1_PR2_merged.png`

### PR #5 - Docker Compose with PostgreSQL (author A, reviewer and merger B)
- Date / Account: 2026-12-08 / A (author), B (reviewer)
- Link: https://github.com/GalaxyzxTM/task-api-starter/pull/5 ; CI run
  https://github.com/GalaxyzxTM/task-api-starter/actions/runs/48097554170
- Result: CI green in 28 s; B approved with a review comment (host `db`, healthcheck, volume, unpublished database
  port, no `.env` in the diff) and merged (merge commit `a8566d9`).
- Root cause / Fix: none needed.
- Verification: "merged" status on the PR, CI green before the merge.
- Screenshots: `E1_PR5_approved.png`, `E1_PR5_review_merged.png`

## E2 - Local tests and lint
- Date / Account: 2026-11-29 (first run), 2026-12-08 (clean clone) / A
- Command: `python -m pytest -v`, `python -m ruff check .` in the project root with the venv active (Ubuntu on WSL2,
  Python 3.12.3)
- Result: first run 12 passed (13 after the PR #1 review added a test); clean clone 13 passed, 1 warning (a deprecation warning from the third-party test client); ruff "All checks passed!".
- Root cause: in the clean clone, the first attempt failed with `/usr/bin/python: No module named pytest`: the venv
  was not active in that terminal.
- Fix: `source .venv/bin/activate` (already in the README's run steps and troubleshooting).
- Verification: the same run passed with the venv active.
- Screenshots: `E2_local_tests_clean.png` (clean clone); earlier run: `E2_local_tests_lint.png`,
  `E2_local_tests_lint_commands.png`

## E3 - Failed CI

### F1 - failing API test
- Date / Account: 2026-12-07 / A
- Link: https://github.com/GalaxyzxTM/task-api-starter/actions/runs/47836326556 (run #7, draft PR #3)
- Result: Tests (pytest) failed: `test_create_task_starts_as_todo` and `test_update_rejects_invalid_status`,
  `assert 'done' == 'todo'`; 2 failed, 11 passed (same locally). The Docker build step was skipped.
- Root cause: commit `b2ba13b` changed the initial status in `create_task` (`app/main.py`) from `"todo"` to `"done"`,
  against the spec "new tasks start as todo".
- Fix: see E4.
- Verification: see E4.
- Screenshots: `E3_F1_local_red.png`, `E3_F1_pr_red.png`, `E3_F1_red_ci.png`, `E3_F1_red_ci_tests.png`

### F2 - failing Docker build
- Date / Account: 2026-12-08 / B
- Link: https://github.com/GalaxyzxTM/task-api-starter/actions/runs/48077933096 (run #9, draft PR #4)
- Result: the Docker build step failed at `[3/6] RUN pip install`: `ERROR: Could not open requirements file:
  [Errno 2] No such file or directory: 'requirements.txt'`, exit code 1 (same locally).
- Root cause: commit `4bf1c52` moved `RUN pip install -r requirements.txt` before `COPY requirements.txt .`; each
  Dockerfile instruction sees only what earlier instructions put in the image.
- Fix: see E4.
- Verification: see E4.
- Screenshots: `E3_F2_local_red.png`, `E3_F2_pr_red.png`, `E3_F2_red_ci.png`

## E4 - Fixes and green CI
- F1 - Date / Account: 2026-12-08 / A. Fix: commit `f3a3ad7` "Fix F1: new tasks start as todo again". Result: 13
  passed locally. Verification: run #8 green (lint, tests, Docker build):
  https://github.com/GalaxyzxTM/task-api-starter/actions/runs/48073274609 . PR #3 closed without merging; the
  experiment branch is kept. Screenshots: `E4_F1_local_green.png`, `E4_F1_local_push.png`, `E4_F1_green_ci.png`,
  `E4_F1_pr_closed.png`
- F2 - Date / Account: 2026-12-08 / B. Fix: commit `b4df578` "Fix F2: copy requirements.txt before installing
  dependencies". Result: local `docker build` finished. Verification: run #10 green, all 6 build steps:
  https://github.com/GalaxyzxTM/task-api-starter/actions/runs/48081921225 . PR #4 closed without merging; the
  experiment branch is kept. Screenshots: `E4_F2_local_green.png`, `E4_F2_pr_green.png`, `E4_F2_green_ci.png`

Run URLs: #1 46825912746, #2 46840569923, #3 46843361507 (PR #1); #4 47826272908, #5 47831125114 (PR #2);
#7 47836326556 (F1 red), #8 48073274609 (F1 green); #9 48077933096 (F2 red), #10 48081921225 (F2 green);
48097554170 (PR #5). All under https://github.com/GalaxyzxTM/task-api-starter/actions/runs/ .

## E5 - Docker build, run and F3 (local)
- Date / Account: 2026-12-07 / B
- Command: `docker build -t task-api:local .`, `docker run -d --rm --name task-api -p 8000:8000 task-api:local`,
  `docker ps`, `curl -i http://127.0.0.1:8000/health`, `docker logs task-api`
- Result: the first run exited with `sqlite3.OperationalError: unable to open database file`. After the fix: `GET
  /health` -> `HTTP/1.1 200 OK`, `{"status":"ok"}`.
- Root cause: the default database is `./data/tasks.db`; the image had no `data/` folder, and SQLite creates the file
  but not its folder.
- Fix: the `Dockerfile` creates `data/` (`mkdir -p data`).
- F3 (local experiment, never committed): `CMD` changed to `app.mainx:app`. `docker ps` empty, `docker ps -a`
  `Exited (3)`, curl `(7) Couldn't connect to server`, `docker logs`: `Error loading ASGI app. Could not import module
  "app.mainx"`. Cause: the build does not check that the module exists; only the start fails. Fix: `CMD` back to
  `app.main:app`.
- Verification: rebuild, run, `GET /health` 200 (12:50:20 GMT); the README's Docker section passed again in a clean
  clone on 2026-12-08.
- Screenshots: `E5_build_run_health.png`, `E5_F3_logs.png`

## E6 - Compose with API + PostgreSQL, persistence and F4 (local)
- Date / Account: 2026-12-08 / A
- Command: `cp .env.example .env` (own password), `docker compose up -d --build`, `docker compose ps`, `POST /tasks`
  "Persist me", `GET /tasks`, `docker compose down` (without `-v`), `docker compose ps`, `docker compose up -d`,
  `GET /tasks`
- Result: `db` healthy before `api` started; `api` on `0.0.0.0:8000`, `db` on `5432/tcp` only (not published); POST
  201, GET 200; after `down`/`up` with new containers, GET still returned
  `[{"id":1,"title":"Persist me","status":"todo"}]`: the data lives in the volume `pgdata`.
- F4 (local experiment, never committed): the host in `DATABASE_URL` changed from `db` to `dbx`. `docker compose logs
  api`: `failed to resolve host 'dbx': [Errno -5] No address associated with hostname`, then `Application startup
  failed. Exiting.`
- Root cause: Compose's network DNS knows only the service names (`db`, `api`); the API creates its tables at startup,
  so without a database it does not start. (`localhost` would also fail: inside a container it is the container
  itself.)
- Fix: host back to `db`.
- Verification: `api` up, logs `Application startup complete.`, POST "After F4 fix" 201 (id 2), GET 200 with both
  tasks. The README's Compose section passed again in a clean clone (new volume, first task id 1).
- Screenshots: `E6_compose_up_ps.png`, `E6_compose_persistence.png`, `E6_F4_up_ps_logs.png`, `E6_F4_logs.png`,
  `E6_F4_fixed.png`

## Division of responsibility
| Student | Branch / PR | Main contribution | Partner's component I can explain |
|---|---|---|---|
| Account A (owner) | feature/api-tests (PR #1), experiment/f1-test-failure (PR #3), feature/compose-postgres (PR #5), docs/final-docs | API tests, F1, Compose + PostgreSQL + volume, F4, final docs; reviewed and merged PR #2 | n/a: one student, both accounts |
| Account B (collaborator) | feature/dockerfile (PR #2), experiment/f2-docker-build (PR #4) | Dockerfile + .dockerignore, F3, F2; reviewed and merged PR #1 and PR #5 | n/a: one student, both accounts |
