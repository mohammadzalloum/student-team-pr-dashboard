from __future__ import annotations

import asyncio
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any, Iterable, Optional

from .config import Settings
from .github_client import GitHubClient
from .models import (
    BranchInfo,
    ChangedFile,
    CheckSummary,
    CommitSummary,
    PullDetail,
    PullOverview,
    ReadinessItem,
    ReadinessResponse,
    RepoConfig,
    RepoSummary,
    ReviewSummary,
    TeamMemberSummary,
    ValidateConfigResponse,
)
from .status_logic import (
    build_pr_labels,
    detect_required_files,
    has_merge_conflict,
    is_stale,
    parse_github_datetime,
    summarize_check_state,
    summarize_review_state,
)


ROLE_BRANCH_HINTS = ("backend", "frontend", "infra")
SECRET_PATTERNS = ("secret", "password", "token", "private_key", "aws_access_key_id")


class DashboardService:
    def __init__(self, client: GitHubClient, settings: Settings) -> None:
        self.client = client
        self.settings = settings

    def resolve_config(
        self,
        owner: Optional[str] = None,
        repo: Optional[str] = None,
        organization: Optional[str] = None,
        base_branch: Optional[str] = None,
    ) -> RepoConfig:
        resolved_owner = owner or organization or self.settings.github_owner or self.settings.github_org
        resolved_repo = repo or self.settings.github_repo
        if not resolved_owner or not resolved_repo:
            raise ValueError("Repository owner and repo are required. Provide them in the form or .env file.")
        return RepoConfig(
            owner=resolved_owner,
            repo=resolved_repo,
            organization=organization or self.settings.github_org,
            base_branch=base_branch or self.settings.github_base_branch or "main",
        )

    async def validate_config(self, config: RepoConfig) -> ValidateConfigResponse:
        repo_data, _ = await self.client.get_repo(config.owner, config.repo)
        return ValidateConfigResponse(
            valid=True,
            message="Repository is reachable.",
            repo_full_name=repo_data.get("full_name"),
            default_branch=repo_data.get("default_branch"),
            private=repo_data.get("private"),
        )

    async def get_summary(self, config: RepoConfig) -> RepoSummary:
        (repo_data, headers), pulls, branches = await asyncio.gather(
            self.client.get_repo(config.owner, config.repo),
            self.client.get_pulls(config.owner, config.repo, state="all"),
            self.client.get_branches(config.owner, config.repo),
        )
        contributors = {self._login(pr.get("user")) for pr in pulls if self._login(pr.get("user"))}
        latest_activity = max((pr.get("updated_at") for pr in pulls if pr.get("updated_at")), default=None)
        return RepoSummary(
            owner=config.owner,
            repo=config.repo,
            full_name=repo_data.get("full_name", f"{config.owner}/{config.repo}"),
            default_branch=repo_data.get("default_branch", config.base_branch),
            open_prs=sum(1 for pr in pulls if pr.get("state") == "open"),
            merged_prs=sum(1 for pr in pulls if pr.get("merged_at")),
            closed_prs=sum(1 for pr in pulls if pr.get("state") == "closed" and not pr.get("merged_at")),
            branches=len(branches),
            contributors=len(contributors),
            latest_activity=latest_activity,
            rate_limit_remaining=self._int_header(headers, "X-RateLimit-Remaining"),
            rate_limit_reset=self._rate_limit_reset(headers.get("X-RateLimit-Reset")),
        )

    async def list_pulls(self, config: RepoConfig) -> list[PullOverview]:
        pulls = await self.client.get_pulls(config.owner, config.repo, state="all", base=None)
        enriched = await asyncio.gather(
            *(self._pull_overview(config, pr.get("number"), list_item=pr) for pr in pulls if pr.get("number"))
        )
        return sorted(enriched, key=lambda pr: pr.updated_at, reverse=True)

    async def get_pull_detail(self, config: RepoConfig, number: int) -> PullDetail:
        pr, files, commits, reviews = await asyncio.gather(
            self.client.get_pull(config.owner, config.repo, number),
            self.client.get_pull_files(config.owner, config.repo, number),
            self.client.get_pull_commits(config.owner, config.repo, number),
            self.client.get_pull_reviews(config.owner, config.repo, number),
        )
        checks = await self._safe_checks(config, pr.get("head", {}).get("sha"))
        overview = self._build_pull_overview(pr, reviews, checks, len(files), len(commits))
        requested = [self._login(user) for user in pr.get("requested_reviewers", []) if self._login(user)]
        requested += [team.get("slug") for team in pr.get("requested_teams", []) if team.get("slug")]
        merge_status = self._merge_status(pr, reviews, checks)
        return PullDetail(
            **overview.dict(),
            body=pr.get("body"),
            reviewers_requested=requested,
            review_decisions=[self._review_summary(review) for review in reviews],
            files=[self._changed_file(file) for file in files],
            commits=[self._commit_summary(commit) for commit in commits],
            checks=[self._check_summary(check) for check in checks],
            comments_count=int(pr.get("comments") or 0) + int(pr.get("review_comments") or 0),
            merged_at=pr.get("merged_at"),
            merge_status=merge_status,
            timeline_summary=self._timeline(pr, reviews, checks),
        )

    async def list_branches(self, config: RepoConfig) -> list[BranchInfo]:
        branches, pulls = await asyncio.gather(
            self.client.get_branches(config.owner, config.repo),
            self.client.get_pulls(config.owner, config.repo, state="open"),
        )
        open_pr_heads = {pr.get("head", {}).get("ref") for pr in pulls}
        branch_infos = await asyncio.gather(
            *(self._branch_info(config, branch, open_pr_heads) for branch in branches)
        )
        return sorted(branch_infos, key=lambda branch: branch.last_commit_date or "", reverse=True)

    async def team_summary(self, config: RepoConfig) -> list[TeamMemberSummary]:
        pulls = await self.client.get_pulls(config.owner, config.repo, state="all")
        branches = await self.client.get_branches(config.owner, config.repo)
        members: dict[str, dict[str, Any]] = defaultdict(
            lambda: {
                "prs_opened": 0,
                "prs_merged": 0,
                "commits": 0,
                "files_changed": 0,
                "latest_activity": None,
                "branches_owned": [],
                "reviews_submitted": 0,
            }
        )

        for pr in pulls:
            author = self._login(pr.get("user"))
            if not author:
                continue
            members[author]["prs_opened"] += 1
            if pr.get("merged_at"):
                members[author]["prs_merged"] += 1
            members[author]["latest_activity"] = self._latest(
                members[author]["latest_activity"],
                pr.get("updated_at"),
            )
            details, commits, reviews = await asyncio.gather(
                self.client.get_pull(config.owner, config.repo, pr["number"]),
                self.client.get_pull_commits(config.owner, config.repo, pr["number"]),
                self.client.get_pull_reviews(config.owner, config.repo, pr["number"]),
            )
            members[author]["commits"] += int(details.get("commits") or len(commits))
            members[author]["files_changed"] += int(details.get("changed_files") or 0)
            for review in reviews:
                reviewer = self._login(review.get("user"))
                if reviewer:
                    members[reviewer]["reviews_submitted"] += 1
                    members[reviewer]["latest_activity"] = self._latest(
                        members[reviewer]["latest_activity"],
                        review.get("submitted_at"),
                    )

        for branch in branches:
            name = branch.get("name", "")
            owner_hint = self._branch_owner_hint(name)
            if owner_hint:
                members[owner_hint]["branches_owned"].append(name)

        return [
            TeamMemberSummary(username=username, **summary)
            for username, summary in sorted(members.items())
        ]

    async def readiness(self, config: RepoConfig) -> ReadinessResponse:
        pulls, branches = await asyncio.gather(
            self.list_pulls(config),
            self.list_branches(config),
        )
        contents = {
            path: await self.client.path_exists(config.owner, config.repo, path, ref=config.base_branch)
            for path in ["README.md", "TEAM.md", "CONTRIBUTING.md", "docker-compose.yml", ".env.example"]
        }
        required_files = detect_required_files(contents)
        role_branches = [branch for branch in branches if any(hint in branch.name.lower() for hint in ROLE_BRANCH_HINTS)]
        role_branch_names = {branch.name for branch in role_branches}
        pr_branch_names = {pr.source_branch for pr in pulls if pr.state == "open"}
        open_pulls = [pr for pr in pulls if pr.state == "open"]

        items = [
            self._readiness_item(
                "role_branches_have_prs",
                "All role branches have PRs",
                bool(role_branch_names) and role_branch_names.issubset(pr_branch_names),
                f"{len(role_branch_names & pr_branch_names)} of {len(role_branch_names)} detected role branches have open PRs.",
            ),
            self._readiness_item(
                "reviewers_requested",
                "Each open PR has review activity or a reviewer requested",
                all(pr.review_state != "needs_review" or "Needs reviewer" not in pr.labels for pr in open_pulls),
                "Open PRs should request at least one reviewer or already have review activity.",
            ),
            self._readiness_item(
                "checks_passed",
                "All required checks passed",
                all(pr.check_state in {"passing", "unknown"} for pr in open_pulls),
                "No open PR should have failing checks.",
            ),
            self._readiness_item(
                "no_conflicts",
                "No unresolved merge conflicts",
                all("Merge conflict" not in pr.labels for pr in open_pulls),
                "Open PRs should be mergeable before submission.",
            ),
            self._readiness_item(
                "readme_updated",
                "README updated",
                required_files["README.md"],
                "README.md should exist at the repository root.",
            ),
            self._readiness_item("team_exists", "TEAM.md exists", required_files["TEAM.md"], "TEAM.md should list team members and roles."),
            self._readiness_item(
                "contributing_exists",
                "CONTRIBUTING.md exists",
                required_files["CONTRIBUTING.md"],
                "CONTRIBUTING.md should describe contribution workflow.",
            ),
            self._readiness_item(
                "compose_exists",
                "docker-compose.yml exists",
                required_files["docker-compose.yml"],
                "docker-compose.yml should help reviewers run the project.",
            ),
            self._readiness_item(
                "env_example_exists",
                ".env.example exists",
                required_files[".env.example"],
                ".env.example should document required environment variables.",
            ),
            self._readiness_item(
                "no_obvious_secrets",
                "No obvious secrets committed",
                await self._no_obvious_secrets(config),
                "Scans tracked file names for common secret indicators.",
            ),
            self._readiness_item(
                "pr_descriptions",
                "PR descriptions are not empty",
                await self._pr_descriptions_present(config, open_pulls),
                "Every open PR should explain what changed.",
            ),
        ]
        return ReadinessResponse(ready=all(item.passed for item in items), items=items)

    async def _pull_overview(
        self,
        config: RepoConfig,
        number: int,
        list_item: Optional[dict[str, Any]] = None,
    ) -> PullOverview:
        pr, reviews = await asyncio.gather(
            self.client.get_pull(config.owner, config.repo, number),
            self.client.get_pull_reviews(config.owner, config.repo, number),
        )
        if list_item:
            pr.setdefault("state", list_item.get("state"))
        checks = await self._safe_checks(config, pr.get("head", {}).get("sha"))
        return self._build_pull_overview(
            pr,
            reviews,
            checks,
            int(pr.get("changed_files") or 0),
            int(pr.get("commits") or 0),
        )

    def _build_pull_overview(
        self,
        pr: dict[str, Any],
        reviews: list[dict[str, Any]],
        checks: list[dict[str, Any]],
        changed_files: int,
        commits_count: int,
    ) -> PullOverview:
        review_state = summarize_review_state(reviews)
        check_state = summarize_check_state(checks)
        return PullOverview(
            number=pr["number"],
            title=pr.get("title") or f"PR #{pr['number']}",
            author=self._login(pr.get("user")) or "unknown",
            source_branch=pr.get("head", {}).get("ref", "unknown"),
            target_branch=pr.get("base", {}).get("ref", "unknown"),
            state=pr.get("state", "unknown"),
            is_draft=bool(pr.get("draft")),
            is_merged=bool(pr.get("merged") or pr.get("merged_at")),
            html_url=pr.get("html_url", ""),
            created_at=pr.get("created_at", ""),
            updated_at=pr.get("updated_at", ""),
            changed_files=changed_files,
            commits_count=commits_count,
            review_state=review_state,
            mergeable_state=pr.get("mergeable_state"),
            check_state=check_state,
            labels=build_pr_labels(pr, reviews, checks),
        )

    async def _branch_info(
        self,
        config: RepoConfig,
        branch: dict[str, Any],
        open_pr_heads: set[str],
    ) -> BranchInfo:
        name = branch.get("name", "")
        commit_sha = branch.get("commit", {}).get("sha", "")
        commit = await self.client.get_commit(config.owner, config.repo, commit_sha)
        commit_data = commit.get("commit", {})
        author_data = commit_data.get("author") or {}
        committer = self._login(commit.get("author")) or author_data.get("name")
        commit_date = author_data.get("date") or (commit_data.get("committer") or {}).get("date")
        ahead_by = None
        behind_by = None
        if name != config.base_branch:
            try:
                compare = await self.client.compare(config.owner, config.repo, config.base_branch, name)
                ahead_by = compare.get("ahead_by")
                behind_by = compare.get("behind_by")
            except Exception:
                ahead_by = None
                behind_by = None
        return BranchInfo(
            name=name,
            last_commit_sha=commit_sha,
            last_commit_date=commit_date,
            last_committer=committer,
            has_open_pr=name in open_pr_heads,
            stale=is_stale(commit_date),
            ahead_by=ahead_by,
            behind_by=behind_by,
            html_url=branch.get("_links", {}).get("html"),
        )

    async def _safe_checks(self, config: RepoConfig, ref: Optional[str]) -> list[dict[str, Any]]:
        if not ref:
            return []
        try:
            return await self.client.get_check_runs(config.owner, config.repo, ref)
        except Exception:
            return []

    async def _no_obvious_secrets(self, config: RepoConfig) -> bool:
        branches = await self.client.get_branches(config.owner, config.repo)
        default_branch = next((branch for branch in branches if branch.get("name") == config.base_branch), None)
        sha = (default_branch or {}).get("commit", {}).get("sha")
        if not sha:
            return True
        commit = await self.client.get_commit(config.owner, config.repo, sha)
        files = commit.get("files") or []
        filenames = [str(file.get("filename", "")).lower() for file in files]
        return not any(any(pattern in name for pattern in SECRET_PATTERNS) for name in filenames)

    async def _pr_descriptions_present(self, config: RepoConfig, pulls: Iterable[PullOverview]) -> bool:
        details = await asyncio.gather(
            *(self.client.get_pull(config.owner, config.repo, pr.number) for pr in pulls)
        )
        return all(bool((detail.get("body") or "").strip()) for detail in details)

    def _merge_status(self, pr: dict[str, Any], reviews: list[dict[str, Any]], checks: list[dict[str, Any]]) -> str:
        if pr.get("merged") or pr.get("merged_at"):
            return "merged"
        if pr.get("draft"):
            return "draft"
        if has_merge_conflict(pr):
            return "blocked_by_conflict"
        if summarize_check_state(checks) == "failing":
            return "blocked_by_checks"
        if summarize_review_state(reviews) != "approved":
            return "needs_review"
        return "ready_to_merge"

    def _timeline(self, pr: dict[str, Any], reviews: list[dict[str, Any]], checks: list[dict[str, Any]]) -> list[str]:
        lines = [
            f"Opened by {self._login(pr.get('user')) or 'unknown'} on {pr.get('created_at', 'unknown date')}.",
            f"Last updated on {pr.get('updated_at', 'unknown date')}.",
        ]
        if reviews:
            lines.append(f"{len(reviews)} review event(s), latest state: {summarize_review_state(reviews)}.")
        if checks:
            lines.append(f"{len(checks)} check run(s), summary: {summarize_check_state(checks)}.")
        if pr.get("merged_at"):
            lines.append(f"Merged on {pr['merged_at']}.")
        return lines

    def _review_summary(self, review: dict[str, Any]) -> ReviewSummary:
        return ReviewSummary(
            reviewer=self._login(review.get("user")) or "unknown",
            state=review.get("state", "UNKNOWN"),
            submitted_at=review.get("submitted_at"),
            html_url=review.get("html_url"),
        )

    def _changed_file(self, file: dict[str, Any]) -> ChangedFile:
        return ChangedFile(
            filename=file.get("filename", ""),
            status=file.get("status", "modified"),
            additions=int(file.get("additions") or 0),
            deletions=int(file.get("deletions") or 0),
            changes=int(file.get("changes") or 0),
            patch=file.get("patch"),
        )

    def _commit_summary(self, commit: dict[str, Any]) -> CommitSummary:
        commit_data = commit.get("commit", {})
        author_data = commit_data.get("author") or {}
        return CommitSummary(
            sha=commit.get("sha", ""),
            message=(commit_data.get("message") or "").splitlines()[0],
            author=self._login(commit.get("author")) or author_data.get("name") or "unknown",
            date=author_data.get("date"),
            html_url=commit.get("html_url"),
        )

    def _check_summary(self, check: dict[str, Any]) -> CheckSummary:
        return CheckSummary(
            name=check.get("name", "check"),
            status=check.get("status", "unknown"),
            conclusion=check.get("conclusion"),
            html_url=check.get("html_url"),
            started_at=check.get("started_at"),
            completed_at=check.get("completed_at"),
        )

    def _readiness_item(self, key: str, label: str, passed: bool, detail: str) -> ReadinessItem:
        return ReadinessItem(key=key, label=label, passed=passed, detail=detail)

    def _login(self, user: Optional[dict[str, Any]]) -> Optional[str]:
        if not user:
            return None
        return user.get("login")

    def _branch_owner_hint(self, branch_name: str) -> Optional[str]:
        parts = [part for chunk in branch_name.split("/") for part in chunk.split("-") if part]
        if len(parts) >= 2 and parts[0] not in ROLE_BRANCH_HINTS:
            return parts[0]
        return None

    def _latest(self, first: Optional[str], second: Optional[str]) -> Optional[str]:
        first_dt = parse_github_datetime(first)
        second_dt = parse_github_datetime(second)
        if not first_dt:
            return second
        if not second_dt:
            return first
        return second if second_dt > first_dt else first

    def _int_header(self, headers: Any, key: str) -> Optional[int]:
        value = headers.get(key)
        if value is None:
            return None
        try:
            return int(value)
        except ValueError:
            return None

    def _rate_limit_reset(self, value: Optional[str]) -> Optional[str]:
        if not value:
            return None
        try:
            return datetime.fromtimestamp(int(value), tz=timezone.utc).isoformat()
        except ValueError:
            return None
