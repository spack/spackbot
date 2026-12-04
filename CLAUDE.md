# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Spackbot is a GitHub App for the Spack project (`spack/spack` and `spack/spack-packages`), built on aiohttp + gidgethub. It responds to webhook events (PR comments like `@spackbot fix style`, `@spackbot run pipeline`, `@spackbot rebuild everything`; failed `style` check runs; closed PRs) and offloads slow work to RQ workers backed by Redis. User/developer docs live in `docs/docs/`.

## Commands

Lint/format (this is what CI runs in `.github/workflows/main.yml`; black line length is 88, flake8 config in `.flake8`):

```bash
black --check --diff spackbot
flake8 spackbot
```

Local dev stack (requires a `.env` copied from `.env-dummy`, a smee.io URL, a GitHub App private key at `spackbot/spack-bot-develop.private-key.pem`, and optionally `id_spackbot`/`id_spackbot.pub` SSH keys — see `docs/docs/developer-guide/docker-compose.md`):

```bash
docker-compose build
docker-compose up -d && docker-compose restart
docker-compose logs
```

The `spackbot` service bind-mounts `./spackbot`, so a restart picks up code changes; worker containers copy the source and must be rebuilt.

Run the web server directly: `python3 -m spackbot` (listens on `$PORT`, default 8080).

There are currently no test sources in `tests/` (only stale `__pycache__`), and CI does not run tests.

## Architecture

Two runtime processes share the `spackbot` package:

1. **Web service** (`Dockerfile`, `spackbot/__main__.py`): a single `POST /` aiohttp endpoint verifies the webhook signature, obtains a GitHub App installation token (`auth.py`, JWT → installation token, cached), and dispatches the event through `SpackbotRouter` in `routes.py`. The router lazily fetches the package list on first dispatch and ignores comments authored by the bot itself (`helpers.alias_regex`).
2. **RQ workers** (`workers/Dockerfile`, `workers/entrypoint.sh`): run `rq worker` against the queue named by `WORKER_TASK_QUEUE`. Two queues exist — `TASK_QUEUE_SHORT` (style fixes, pipeline triggers) and `TASK_QUEUE_LONG` (S3 mirror copy/prune/reindex/delete). The worker image installs the pinned style toolchain from `workers/style-requirements.txt` (black, flake8, isort, mypy, ruff, etc. used by `spack style`) plus the AWS CLI, and pins GitHub's SSH host key fingerprint.

Request flow: `routes.py` matches the event/comment text → calls a function in `spackbot/handlers/` → the handler either posts a comment directly via `gh` or enqueues a task from `spackbot/workers.py` with `job.meta` carrying the installation `token` and `post_comments_url`. Worker tasks are `async` functions that rebuild a `GitHubAPI` from `job.meta["token"]`; `on_failure` callbacks (`report_style_failure`, `report_pipeline_failure`) post an error comment back to the PR using the same metadata. Anything passed to `enqueue` must be picklable (the gidgethub `Event` is passed whole).

Key modules:
- `helpers.py`: shared config and utilities. `PROJECTS` maps repo name (`spack`, `spack-packages`) to a `SpackProject` with GitLab project URL (overridable via `GITLAB_<REPO>_PROJECT_URL`, e.g. `GITLAB_SPACK_PACKAGES_PROJECT_URL`), upstream SSH URL, etc. Also holds `botname` (`SPACKBOT_NAME`), mirror bucket settings, logger setup (`SPACKBOT_LOG_LEVEL`), `run_command` wrapper around `sh`, and small async HTTP helpers.
- `workers.py`: the long-running tasks. `fix_style_task` clones upstream, fetches the PR branch over SSH, runs the repo's style tool (`bin/spack style --fix` for `spack`; `.ci/style_check.sh --fix` for `spack-packages`, with a shallow `spack` clone in `spack-core/`), and pushes a commit as the PR author. Only the PR author or a repo collaborator may trigger it. `run_pipeline_task` checks write permission, verifies GitLab has synced the `pr<N>_<branch>` branch, and triggers a GitLab pipeline (optionally clearing the PR mirror and setting `SPACK_PRUNE_UNTOUCHED=False` for rebuild-everything). Mirror tasks use boto3/`aws s3` against `PR_BINARIES_MIRROR_BASE_URL`.
- `comments.py`: canned comment bodies (help text, style message, jokes).

Only `spack` and `spack-packages` are treated as pipeline-enabled projects; routes check `event.data["repository"]["name"]` against those names. The PR mirror "graduation" path in `handlers/mirrors.py` is intentionally disabled (`if False and ...`); only mirror deletion runs on PR close.
