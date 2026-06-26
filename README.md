# Student Team PR Dashboard

A lightweight dashboard for student teams and instructors to track GitHub pull requests, branch activity, review status, merge readiness, CI checks, and contribution progress during collaborative coding projects.

## Purpose

Bootcamp and training teams often work from role branches such as `backend`, `frontend`, and `infra`. This project gives instructors and students a single operational view of which pull requests are open, ready, blocked, stale, merged, or missing review.

## Developer Program Positioning

This project uses the GitHub API to help student teams track collaborative PR workflows, review readiness, and repository health during training projects.

## Features

- Repository configuration through `.env` or the frontend form.
- PR overview with title, number, author, branches, review state, mergeability, checks, changed files, commits, and direct GitHub links.
- PR detail pages with reviewers, review decisions, changed files, commits, checks, comments count, merge status, and timeline summary.
- Team contribution summary with PRs opened, PRs merged, commits, files changed, branch ownership hints, and review participation.
- Branch monitoring with last commit date, committer, stale status, open PR status, and ahead/behind counts.
- Readiness checklist for role branch PRs, reviewers, checks, conflicts, required files, empty PR descriptions, and obvious secret-name indicators.
- Secure backend-only GitHub token usage.
- FastAPI tests for status logic and API basics.

## Architecture

```text
student-team-pr-dashboard/
  api/
    main.py              FastAPI routes
    github_client.py     GitHub REST API wrapper
    models.py            Pydantic response models
    services.py          Aggregation and readiness logic
    status_logic.py      Testable PR/check/review helpers
    config.py            Environment-backed settings
    tests/
  web/
    pages/               Next.js pages router
    components/          Shared UI components
    hooks/               Data/config hooks
    lib/                 API client and TypeScript types
    styles/              Global CSS
  .env.example
  docker-compose.yml
```

The frontend never receives `GITHUB_TOKEN`. Browser requests go to FastAPI, and FastAPI calls GitHub REST endpoints with the token from the server environment.

## Requirements

- Python 3.11+
- Node.js 20.9+
- A GitHub token with read access to the target repository

For private repositories, the token must have permission to read repository metadata, pull requests, commits, checks, contents, and actions runs.

## Environment

Copy the sample file and fill in real values:

```bash
cp .env.example .env
```

Important variables:

```bash
GITHUB_TOKEN=your_token_here
GITHUB_OWNER=github-owner-or-org
GITHUB_REPO=repository-name
GITHUB_BASE_BRANCH=main
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

Do not commit `.env`.

## Run Backend

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r api/requirements.txt
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

Health checks:

```bash
curl http://localhost:8000/healthz
curl http://localhost:8000/readyz
```

## Run Frontend

```bash
cd web
npm install
npm run dev
```

Open `http://localhost:3000`.

## Run With Docker

```bash
cp .env.example .env
docker compose up --build
```

API: `http://localhost:8000`

Web: `http://localhost:3000`

## Tests

Backend:

```bash
pip install -r api/requirements.txt
pytest
```

Frontend smoke checks:

```bash
cd web
npm install
npm run build
```

## API Endpoints

- `GET /healthz`
- `GET /readyz`
- `GET /api/repo/summary`
- `GET /api/pulls`
- `GET /api/pulls/{number}`
- `GET /api/branches`
- `GET /api/team`
- `GET /api/readiness`
- `POST /api/config/validate`

Most repository endpoints accept query parameters:

```text
owner=github-owner
repo=repository-name
organization=optional-org
base_branch=main
```

## GitHub API Usage

The backend uses GitHub REST endpoints including:

- `GET /repos/{owner}/{repo}/pulls`
- `GET /repos/{owner}/{repo}/pulls/{pull_number}`
- `GET /repos/{owner}/{repo}/pulls/{pull_number}/files`
- `GET /repos/{owner}/{repo}/pulls/{pull_number}/commits`
- `GET /repos/{owner}/{repo}/pulls/{pull_number}/reviews`
- `GET /repos/{owner}/{repo}/branches`
- `GET /repos/{owner}/{repo}/commits/{ref}`
- `GET /repos/{owner}/{repo}/contents/{path}`
- `GET /repos/{owner}/{repo}/commits/{ref}/check-runs`

## Status Logic

Core helper functions live in `api/status_logic.py`:

- `is_stale(updated_at, days=3)`
- `has_missing_reviewers(pr)`
- `has_failing_checks(checks)`
- `has_merge_conflict(pr)`
- `is_ready_to_merge(pr, reviews, checks)`
- `summarize_review_state(reviews)`
- `summarize_check_state(checks)`
- `detect_required_files(repo_contents)`

## Error Handling

The API returns friendly errors for:

- missing `GITHUB_TOKEN`
- invalid repository owner/name
- private repositories without token access
- GitHub rate limits
- network failures
- empty PR or branch lists
- GitHub API failures

The UI renders these messages without exposing server secrets.

## Screenshots

Add screenshots here after connecting the dashboard to a real student repository:

- Dashboard overview
- PR detail
- Branch monitor
- Readiness checklist

## Design Decisions

- REST API first because the required PR, branch, commit, content, and check data is available through GitHub REST endpoints.
- No database initially so teams see live repository state and the setup stays small.
- Pydantic response models keep API contracts explicit and beginner-readable.
- Status logic is isolated in pure helper functions so it can be tested without GitHub access.
- The frontend uses local storage only for repository coordinates, never for secrets.

## Future Improvements

- Optional local JSON cache with TTL to reduce GitHub rate-limit pressure.
- GraphQL review decision support for richer branch protection and review requirements.
- Instructor-created team rosters for more reliable branch ownership.
- Exportable readiness reports.
- Webhook ingestion for near-real-time updates.
- Playwright smoke tests for the frontend.

## License

MIT
