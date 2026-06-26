# Student Team PR Dashboard

A lightweight GitHub project intelligence dashboard for student teams, instructors, and bootcamp cohorts. It helps teams track pull requests, branch activity, review status, merge readiness, CI checks, repository health, and contribution progress during collaborative coding projects.

The project is built with a **FastAPI backend**, a **Next.js + TypeScript frontend**, and the **GitHub REST API**.

---

## Problem

Student teams working on shared GitHub repositories often split work across role-based branches such as:

```text
backend/api-endpoints
frontend/pages
infra/docker-compose
docs/readme-updates
```

During integration, it becomes difficult to quickly answer:

* Who opened a pull request?
* Which PRs are ready to merge?
* Which PRs are blocked?
* Which PRs need review?
* Which branches are stale?
* Which checks failed?
* Which files changed per PR?
* Which team members contributed?
* Is the repository ready for submission?

GitHub already shows this data, but it is spread across pull requests, branches, checks, commits, reviews, and repository files. This dashboard brings the important signals into one instructor-friendly and team-friendly view.

---

## What Makes This Different From GitHub?

GitHub shows repository activity.
This project summarizes repository readiness.

Instead of only showing raw pull requests, the dashboard adds project-level interpretation:

* Detects stale branches.
* Highlights PRs missing reviewers.
* Shows merge conflicts and failing checks.
* Summarizes team contribution activity.
* Checks whether required project files exist.
* Helps answer: **“Can this team submit now?”**
* Gives a single operational view for training teams and instructors.

This makes the project useful as a workflow intelligence layer on top of GitHub.

---

## GitHub Developer Program Use Case

This project uses the **GitHub REST API** to help student teams and instructors monitor collaborative pull request workflows, review readiness, CI status, branch activity, and repository health during training projects.

The GitHub token is used only by the backend server. The frontend never receives or stores the token.

This makes the project suitable as a GitHub API integration example because it demonstrates a real tool built around GitHub repository data, team collaboration workflows, and project readiness analysis.

---

## Screenshots

### Pull Request Dashboard

The PR dashboard gives instructors and team members a single view of pull requests, authors, source branches, review state, CI/check status, changed files, commits, update time, and direct GitHub links.

![Pull Request Dashboard](docs/screenshots/pr-dashboard.png)

### Team Contribution Summary

The team summary groups contribution activity by member, including opened PRs, merged PRs, commits, files changed, review participation, branch ownership hints, and latest activity.

![Team Contribution Summary](docs/screenshots/team-summary.png)

### Branch Monitoring

The branch monitor shows active repository branches, last commit time, committer, open PR status, stale status, and ahead/behind information.

![Branch Monitoring](docs/screenshots/branch-monitoring.png)

### Submission Readiness Checklist

The readiness checklist analyzes whether a team repository appears ready for submission by checking role branches, PR review activity, checks, merge conflicts, and required repository files.

![Submission Readiness Checklist](docs/screenshots/readiness-checklist.png)

---

## Key Features

### Pull Request Dashboard

View all pull requests in one table with:

* PR title and number
* Author
* Source branch
* Target branch
* Open / closed / merged status
* Draft status
* Review state
* Mergeability
* CI/check status
* Created and updated timestamps
* Changed file count
* Commit count
* Direct GitHub PR link

Status labels help quickly identify:

* Ready to review
* Needs reviewer
* Checks failing
* Merge conflict
* Stale branch
* Merged
* Draft PR

---

### Pull Request Details

Inspect a single PR with:

* Title and description
* Author
* Requested reviewers
* Review decisions
* Changed files
* Commits
* Check status
* Comment count
* Merge status
* Timeline-style summary when available

---

### Team Member Summary

Track team activity by contributor:

* PRs opened
* PRs merged
* Commits
* Files changed
* Latest activity
* Branch ownership hints
* Review participation when available

This helps instructors understand who contributed and where each team member was active.

---

### Branch Monitoring

View repository branches with:

* Branch name
* Last commit date
* Last committer
* Whether the branch has an open PR
* Whether the branch appears stale
* Ahead/behind status when available

A branch is considered stale when it has not been updated for a configurable number of days.

---

### Submission Readiness Checklist

The readiness view checks whether the repository appears ready for team submission.

It can flag:

* Missing role branch PRs
* PRs without requested reviewers
* Failed or pending checks
* Merge conflicts
* Missing required files
* Empty PR descriptions
* Possible secret-related file names
* Stale branches

Repository files checked include:

* `README.md`
* `TEAM.md`
* `CONTRIBUTING.md`
* `docker-compose.yml`
* `.env.example`

---

## Tech Stack

### Backend

* Python
* FastAPI
* Pydantic
* HTTPX
* GitHub REST API
* Pytest

### Frontend

* Next.js
* TypeScript
* React
* CSS
* Local storage for repository coordinates only

### DevOps

* Docker
* Docker Compose
* Environment-based configuration
* `.gitignore` protection for secrets and build artifacts

---

## Architecture

```text
student-team-pr-dashboard/
  api/
    main.py              FastAPI routes and API entrypoint
    github_client.py     GitHub REST API wrapper
    models.py            Pydantic request/response models
    services.py          Repository aggregation and readiness logic
    status_logic.py      Testable PR/check/review helper functions
    config.py            Environment-backed settings
    requirements.txt     Python dependencies
    tests/               Backend tests

  web/
    pages/               Next.js pages router
    components/          Shared UI components
    hooks/               Data and configuration hooks
    lib/                 Frontend API client and TypeScript types
    styles/              Global CSS
    package.json         Frontend dependencies and scripts

  docs/
    screenshots/         README screenshots

  .env.example           Safe environment template
  .gitignore             Ignore rules for secrets, caches, and build output
  docker-compose.yml     Local full-stack orchestration
  pytest.ini             Test configuration
  README.md              Project documentation
```

---

## Security Model

The project follows a backend-only token model:

```text
Browser → FastAPI backend → GitHub REST API
```

The frontend never receives:

* `GITHUB_TOKEN`
* private repository credentials
* server environment variables

The backend reads `GITHUB_TOKEN` from the server environment and uses it when calling GitHub API endpoints.

Do not commit `.env`.

---

## Requirements

* Python 3.11+
* Node.js 20.9+
* A GitHub token with read access to the target repository

For private repositories, the token must have permission to read:

* repository metadata
* pull requests
* commits
* checks
* actions runs
* repository contents
* branches

---

## Environment Setup

Copy the example environment file:

```bash
cp .env.example .env
```

Set the required values:

```bash
GITHUB_TOKEN=your_token_here
GITHUB_OWNER=github-owner-or-org
GITHUB_REPO=repository-name
GITHUB_ORG=
GITHUB_BASE_BRANCH=main
GITHUB_API_URL=https://api.github.com
ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

Example local configuration:

```bash
GITHUB_OWNER=mohammadzalloum
GITHUB_REPO=student-team-pr-dashboard
GITHUB_ORG=
GITHUB_BASE_BRANCH=main
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

Never commit `.env`.

---

## Run Backend Locally

From the project root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r api/requirements.txt
```

Load the environment variables and start the API:

```bash
set -a
source .env
set +a

python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

Health checks:

```bash
curl http://localhost:8000/healthz
curl http://localhost:8000/readyz
```

Expected health response:

```json
{"status":"ok"}
```

If `/readyz` returns a missing token message, add `GITHUB_TOKEN` to `.env`, reload the environment variables, and restart the backend.

---

## Run Frontend Locally

Use Node.js 20.9+.

```bash
cd web
npm install
npm run dev
```

Open:

```text
http://localhost:3000
```

The frontend expects the backend API to be running at:

```text
http://localhost:8000
```

---

## Run With Docker Compose

From the project root:

```bash
cp .env.example .env
docker compose up --build
```

Services:

```text
API: http://localhost:8000
Web: http://localhost:3000
```

---

## API Endpoints

### System

```text
GET /healthz
GET /readyz
```

### Repository

```text
GET /api/repo/summary
POST /api/config/validate
```

### Pull Requests

```text
GET /api/pulls
GET /api/pulls/{number}
```

### Branches

```text
GET /api/branches
```

### Team

```text
GET /api/team
```

### Readiness

```text
GET /api/readiness
```

Most repository endpoints accept query parameters:

```text
owner=github-owner
repo=repository-name
organization=optional-org
base_branch=main
```

---

## GitHub API Usage

The backend uses GitHub REST endpoints such as:

```text
GET /repos/{owner}/{repo}/pulls
GET /repos/{owner}/{repo}/pulls/{pull_number}
GET /repos/{owner}/{repo}/pulls/{pull_number}/files
GET /repos/{owner}/{repo}/pulls/{pull_number}/commits
GET /repos/{owner}/{repo}/pulls/{pull_number}/reviews
GET /repos/{owner}/{repo}/branches
GET /repos/{owner}/{repo}/commits/{ref}
GET /repos/{owner}/{repo}/contents/{path}
GET /repos/{owner}/{repo}/commits/{ref}/check-runs
```

REST is used first because the required PR, branch, commit, content, and check data is available through GitHub REST endpoints. GraphQL can be added later for richer review decision and branch protection data.

---

## Status Logic

Core helper functions live in:

```text
api/status_logic.py
```

Important helpers include:

```text
is_stale(updated_at, days=3)
has_missing_reviewers(pr)
has_failing_checks(checks)
has_merge_conflict(pr)
is_ready_to_merge(pr, reviews, checks)
summarize_review_state(reviews)
summarize_check_state(checks)
detect_required_files(repo_contents)
```

These functions are isolated from GitHub API calls so they can be tested with simple mocked data.

---

## Testing

### Backend Tests

From the project root:

```bash
source .venv/bin/activate
python -m pytest api/tests/ -v
```

### Frontend Checks

```bash
cd web
npm install
npm run lint
npm run build
```

### Quick Full Check

```bash
python -m pytest api/tests/ -v
cd web
npm run lint
npm run build
```

---

## Error Handling

The backend and frontend handle common failure cases:

* Missing `GITHUB_TOKEN`
* Invalid repository owner or name
* Private repository without sufficient token access
* GitHub rate limits
* Network failures
* Empty pull request lists
* Empty branch lists
* GitHub API errors
* Missing required repository files

The UI displays user-friendly messages without exposing secrets.

---

## Example Workflow

1. Instructor or student enters repository owner and name.
2. Backend validates access using the GitHub API.
3. Dashboard loads PR, branch, check, and contributor data.
4. The readiness page summarizes blockers.
5. The team uses the checklist to fix missing reviews, failed checks, stale branches, or missing files.
6. Once ready, the team can submit or merge with more confidence.

---

## Design Decisions

### Backend-only GitHub token

The GitHub token stays on the server to reduce the risk of exposing repository credentials in the browser.

### No database by default

The first version uses live GitHub API calls so the setup stays simple and the dashboard reflects current repository state.

### REST API first

GitHub REST endpoints cover the core data required by this project. GraphQL can be added later only where it provides clear value.

### Testable status logic

Readiness and status helpers are pure functions, making them easy to test without network calls or GitHub credentials.

### Frontend local storage only for repository coordinates

The frontend may remember repository owner/name/base branch, but it does not store secrets.

---

## Current Limitations

* GitHub API rate limits may apply for large repositories.
* Some review and branch protection details may require GitHub GraphQL or additional API permissions.
* Ahead/behind data may be limited depending on endpoint usage and repository state.
* The first version does not store historical project analytics.
* The first version is optimized for one repository at a time.

---

## Future Improvements

* Optional local JSON cache with TTL to reduce GitHub API usage.
* GitHub GraphQL support for richer review decisions and branch protection data.
* Instructor-created team rosters for more reliable role ownership detection.
* Exportable readiness reports as Markdown or PDF.
* GitHub webhook ingestion for near-real-time updates.
* Frontend Playwright smoke tests.
* Multi-repository instructor dashboard.
* Readiness score with weighted blockers.
* AI-generated PR risk summaries.
* Suggested reviewer recommendations based on changed files and contribution history.

---

## Repository Hygiene

Before pushing to GitHub, make sure these files are not tracked:

```bash
git ls-files | grep -E '(^|/)(node_modules|\.next|__pycache__)(/|$)|(^|/)\.env$'
```

The command should print nothing.

Tracked dependency files should include:

```text
api/requirements.txt
web/package.json
web/package-lock.json
```

Do not commit:

```text
.env
node_modules/
.next/
.venv/
__pycache__/
```

---

## License

MIT
