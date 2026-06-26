from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field


class RepoConfig(BaseModel):
    owner: str
    repo: str
    organization: Optional[str] = None
    base_branch: str = "main"


class ValidateConfigRequest(RepoConfig):
    pass


class ValidateConfigResponse(BaseModel):
    valid: bool
    message: str
    repo_full_name: Optional[str] = None
    default_branch: Optional[str] = None
    private: Optional[bool] = None


class ErrorResponse(BaseModel):
    detail: str


class CheckSummary(BaseModel):
    name: str
    status: str
    conclusion: Optional[str] = None
    html_url: Optional[str] = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None


class ReviewSummary(BaseModel):
    reviewer: str
    state: str
    submitted_at: Optional[str] = None
    html_url: Optional[str] = None


class ChangedFile(BaseModel):
    filename: str
    status: str
    additions: int = 0
    deletions: int = 0
    changes: int = 0
    patch: Optional[str] = None


class CommitSummary(BaseModel):
    sha: str
    message: str
    author: str
    date: Optional[str] = None
    html_url: Optional[str] = None


class PullOverview(BaseModel):
    number: int
    title: str
    author: str
    source_branch: str
    target_branch: str
    state: str
    is_draft: bool = False
    is_merged: bool = False
    html_url: str
    created_at: str
    updated_at: str
    changed_files: int = 0
    commits_count: int = 0
    review_state: str
    mergeable_state: Optional[str] = None
    check_state: str
    labels: list[str] = Field(default_factory=list)


class PullDetail(PullOverview):
    body: Optional[str] = None
    reviewers_requested: list[str] = Field(default_factory=list)
    review_decisions: list[ReviewSummary] = Field(default_factory=list)
    files: list[ChangedFile] = Field(default_factory=list)
    commits: list[CommitSummary] = Field(default_factory=list)
    checks: list[CheckSummary] = Field(default_factory=list)
    comments_count: int = 0
    merged_at: Optional[str] = None
    merge_status: str
    timeline_summary: list[str] = Field(default_factory=list)


class BranchInfo(BaseModel):
    name: str
    last_commit_sha: str
    last_commit_date: Optional[str] = None
    last_committer: Optional[str] = None
    has_open_pr: bool = False
    stale: bool = False
    ahead_by: Optional[int] = None
    behind_by: Optional[int] = None
    html_url: Optional[str] = None


class TeamMemberSummary(BaseModel):
    username: str
    prs_opened: int = 0
    prs_merged: int = 0
    commits: int = 0
    files_changed: int = 0
    latest_activity: Optional[str] = None
    branches_owned: list[str] = Field(default_factory=list)
    reviews_submitted: int = 0


class ReadinessItem(BaseModel):
    key: str
    label: str
    passed: bool
    detail: str


class ReadinessResponse(BaseModel):
    ready: bool
    items: list[ReadinessItem]


class RepoSummary(BaseModel):
    owner: str
    repo: str
    full_name: str
    default_branch: str
    open_prs: int
    merged_prs: int
    closed_prs: int
    branches: int
    contributors: int
    latest_activity: Optional[str] = None
    rate_limit_remaining: Optional[int] = None
    rate_limit_reset: Optional[str] = None


class RepoContentPresence(BaseModel):
    path: str
    exists: bool


class GitHubAPIMessage(BaseModel):
    message: str
    documentation_url: Optional[str] = None
    raw: dict[str, Any] = Field(default_factory=dict)
