from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Iterable, Mapping, Optional


FAILURE_CONCLUSIONS = {
    "failure",
    "timed_out",
    "cancelled",
    "action_required",
    "startup_failure",
    "stale",
}


def parse_github_datetime(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    normalized = value.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def is_stale(updated_at: Optional[str], days: int = 3) -> bool:
    updated = parse_github_datetime(updated_at)
    if updated is None:
        return False
    now = datetime.now(timezone.utc)
    return (now - updated).days >= days


def has_missing_reviewers(pr: Mapping[str, Any]) -> bool:
    requested = pr.get("requested_reviewers") or []
    requested_teams = pr.get("requested_teams") or []
    draft = bool(pr.get("draft"))
    return not draft and len(requested) == 0 and len(requested_teams) == 0


def has_failing_checks(checks: Iterable[Mapping[str, Any]]) -> bool:
    for check in checks:
        conclusion = check.get("conclusion")
        status = check.get("status")
        if conclusion in FAILURE_CONCLUSIONS:
            return True
        if status == "failure":
            return True
    return False


def has_merge_conflict(pr: Mapping[str, Any]) -> bool:
    mergeable = pr.get("mergeable")
    mergeable_state = pr.get("mergeable_state")
    return mergeable is False or mergeable_state in {"dirty", "unknown", "blocked"}


def summarize_review_state(reviews: Iterable[Mapping[str, Any]]) -> str:
    latest_by_user: dict[str, str] = {}
    for review in reviews:
        user = review.get("user") or {}
        login = user.get("login") or review.get("author") or "unknown"
        state = str(review.get("state") or "").upper()
        if state:
            latest_by_user[login] = state

    states = set(latest_by_user.values())
    if "CHANGES_REQUESTED" in states:
        return "changes_requested"
    if "APPROVED" in states:
        return "approved"
    if states:
        return "commented"
    return "needs_review"


def summarize_check_state(checks: Iterable[Mapping[str, Any]]) -> str:
    check_list = list(checks)
    if not check_list:
        return "unknown"
    if has_failing_checks(check_list):
        return "failing"
    if any(check.get("status") != "completed" for check in check_list):
        return "pending"
    if all(check.get("conclusion") in {"success", "neutral", "skipped"} for check in check_list):
        return "passing"
    return "unknown"


def is_ready_to_merge(
    pr: Mapping[str, Any],
    reviews: Iterable[Mapping[str, Any]],
    checks: Iterable[Mapping[str, Any]],
) -> bool:
    return (
        not pr.get("draft")
        and pr.get("state") == "open"
        and not has_merge_conflict(pr)
        and summarize_review_state(reviews) == "approved"
        and summarize_check_state(checks) in {"passing", "unknown"}
    )


def detect_required_files(contents: Mapping[str, bool]) -> dict[str, bool]:
    required = [
        "README.md",
        "TEAM.md",
        "CONTRIBUTING.md",
        "docker-compose.yml",
        ".env.example",
    ]
    return {name: bool(contents.get(name)) for name in required}


def build_pr_labels(
    pr: Mapping[str, Any],
    reviews: Iterable[Mapping[str, Any]],
    checks: Iterable[Mapping[str, Any]],
    stale_days: int = 3,
) -> list[str]:
    review_state = summarize_review_state(reviews)
    check_state = summarize_check_state(checks)
    labels: list[str] = []

    if pr.get("draft"):
        labels.append("Draft PR")
    if pr.get("merged"):
        labels.append("Merged")
    if review_state == "needs_review" and has_missing_reviewers(pr):
        labels.append("Needs reviewer")
    elif review_state == "needs_review":
        labels.append("Ready to review")
    if check_state == "failing":
        labels.append("Checks failing")
    if has_merge_conflict(pr):
        labels.append("Merge conflict")
    if is_stale(pr.get("updated_at"), stale_days) and pr.get("state") == "open":
        labels.append("Stale branch")
    if is_ready_to_merge(pr, reviews, checks):
        labels.append("Ready to merge")
    return labels
