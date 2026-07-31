"""Unit tests for repository quality analysis engine."""

from open_contribution.models import RepoValidationResult
from open_contribution.quality import evaluate_repository_quality


def test_evaluate_repository_quality_excellent():
    res = RepoValidationResult(
        url="https://github.com/fastapi/fastapi",
        owner="fastapi",
        repo="fastapi",
        exists=True,
        is_public=True,
        is_reachable=True,
        is_archived=False,
        has_readme=True,
        has_license=True,
        has_default_branch=True,
        issues_enabled=True,
        has_contributing=True,
        has_code_of_conduct=True,
        has_good_first_issues=True,
        good_first_issues_count=5,
        description="FastAPI framework, high performance",
        topics=["python", "api", "framework"],
    )
    report = evaluate_repository_quality(res)
    assert report.quality_score >= 90
    assert "A+" in report.grade
    assert len(report.missing_files) == 0


def test_evaluate_repository_quality_missing_files():
    res = RepoValidationResult(
        url="https://github.com/owner/bare-repo",
        owner="owner",
        repo="bare-repo",
        exists=True,
        is_public=True,
        is_reachable=True,
        is_archived=False,
        has_readme=True,
        has_license=True,
        has_contributing=False,
        has_code_of_conduct=False,
    )
    report = evaluate_repository_quality(res)
    assert "CONTRIBUTING.md" in report.missing_files
    assert "CODE_OF_CONDUCT.md" in report.missing_files
    assert report.quality_score < 90
