from datetime import datetime, timedelta, timezone

from api.status_logic import (
    build_pr_labels,
    detect_required_files,
    has_failing_checks,
    has_merge_conflict,
    has_missing_reviewers,
    is_ready_to_merge,
    is_stale,
    summarize_check_state,
    summarize_review_state,
)


def iso_days_ago(days: int) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()


def test_is_stale_after_threshold() -> None:
    assert is_stale(iso_days_ago(4), days=3)
    assert not is_stale(iso_days_ago(1), days=3)


def test_review_summary_prioritizes_changes_requested() -> None:
    reviews = [
        {"user": {"login": "sam"}, "state": "APPROVED"},
        {"user": {"login": "lee"}, "state": "CHANGES_REQUESTED"},
    ]
    assert summarize_review_state(reviews) == "changes_requested"


def test_check_summary_detects_failure_and_pending() -> None:
    assert has_failing_checks([{"status": "completed", "conclusion": "failure"}])
    assert summarize_check_state([{"status": "queued", "conclusion": None}]) == "pending"
    assert summarize_check_state([{"status": "completed", "conclusion": "success"}]) == "passing"


def test_ready_to_merge_requires_open_approved_and_no_conflict() -> None:
    pr = {"state": "open", "draft": False, "mergeable": True, "mergeable_state": "clean"}
    reviews = [{"user": {"login": "teacher"}, "state": "APPROVED"}]
    checks = [{"status": "completed", "conclusion": "success"}]
    assert is_ready_to_merge(pr, reviews, checks)


def test_labels_cover_missing_reviewer_conflict_and_stale() -> None:
    pr = {
        "state": "open",
        "draft": False,
        "mergeable": False,
        "mergeable_state": "dirty",
        "updated_at": iso_days_ago(5),
        "requested_reviewers": [],
    }
    labels = build_pr_labels(pr, [], [{"status": "completed", "conclusion": "failure"}])
    assert "Needs reviewer" in labels
    assert "Checks failing" in labels
    assert "Merge conflict" in labels
    assert "Stale branch" in labels
    assert has_missing_reviewers(pr)
    assert has_merge_conflict(pr)


def test_detect_required_files() -> None:
    result = detect_required_files({"README.md": True, ".env.example": False})
    assert result["README.md"]
    assert not result[".env.example"]
