"""Unit tests for GitHub URL parsing and validation client."""

import pytest
from open_contribution.github import parse_github_url, GitHubClient
from open_contribution.models import RepoValidationResult


def test_parse_github_url_valid_formats():
    assert parse_github_url("https://github.com/fastapi/fastapi") == ("fastapi", "fastapi")
    assert parse_github_url("http://github.com/django/django.git") == ("django", "django")
    assert parse_github_url("github.com/psf/black") == ("psf", "black")
    assert parse_github_url("torvalds/linux") == ("torvalds", "linux")
    assert parse_github_url("https://github.com/vllm-project/vllm/tree/main") == ("vllm-project", "vllm")


def test_parse_github_url_invalid_formats():
    assert parse_github_url("https://gitlab.com/user/project") is None
    assert parse_github_url("invalid-url-string") is None
    assert parse_github_url("https://github.com/incomplete") is None


def test_validation_result_is_valid_submission():
    valid_res = RepoValidationResult(
        url="https://github.com/owner/repo",
        exists=True,
        is_public=True,
        is_reachable=True,
        is_archived=False,
        has_readme=True,
        has_license=True,
    )
    assert valid_res.is_valid_submission is True

    archived_res = RepoValidationResult(
        url="https://github.com/owner/repo",
        exists=True,
        is_public=True,
        is_reachable=True,
        is_archived=True,
        has_readme=True,
        has_license=True,
    )
    assert archived_res.is_valid_submission is False
