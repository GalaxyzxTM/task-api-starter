# AI usage log

An AI coding assistant was used in this project for:
- Drafting code and configuration: API tests, Dockerfile, .dockerignore, CI workflow, compose.yaml, .env.example.
- Drafting documentation: README, docs/ENGINEERING_DECISIONS.md, evidence/MIDTERM_EVIDENCE.md.
- Explaining errors during the failure experiments (F1-F4) and suggesting fixes.

How I verified the work:
- I ran the Git commands that change the repository (branch, commit, push, merge) and all test, lint and Docker runs
  in my own terminals; all outputs in the evidence come from those runs.
- I read each change before committing it (git diff, the PR's Files changed tab).
- Tests and lint pass locally and in CI; every change reached main through a reviewed PR with green CI.
- Each failure (F1-F4) was reproduced, diagnosed from its logs, fixed and re-checked.
- I checked the README by running it in a clean clone.
