"""GitHub API integration and repository validation module."""

import os
import re
from typing import Optional, Tuple, Dict, Any, List
import requests

from open_contribution.models import RepoValidationResult

GITHUB_URL_REGEX = re.compile(
    r"^(?:https?://)?(?:www\.)?github\.com/([a-zA-Z0-9_.-]+)/([a-zA-Z0-9_.-]+?)(?:\.git)?(?:/.*)?$"
)
SHORT_REPO_REGEX = re.compile(r"^([a-zA-Z0-9_.-]+)/([a-zA-Z0-9_.-]+)$")


def parse_github_url(url_input: str) -> Optional[Tuple[str, str]]:
    """Extract (owner, repo) from a GitHub URL or owner/repo string.

    Returns None if the input is not a valid GitHub repository reference.
    """
    cleaned = url_input.strip()
    match = GITHUB_URL_REGEX.match(cleaned)
    if match:
        return match.group(1), match.group(2)
    match_short = SHORT_REPO_REGEX.match(cleaned)
    if match_short:
        return match_short.group(1), match_short.group(2)
    return None


class GitHubClient:
    """Client for interacting with the GitHub REST API with rate limit and error handling."""

    BASE_URL = "https://api.github.com"

    def __init__(self, token: Optional[str] = None):
        self.session = requests.Session()
        token = token or os.getenv("GITHUB_TOKEN")
        self.session.headers.update(
            {
                "Accept": "application/vnd.github.v3+json",
                "User-Agent": "Open-Contribution-CLI",
            }
        )
        if token:
            self.session.headers["Authorization"] = f"token {token}"

    def _get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any] | List[Any]]:
        url = f"{self.BASE_URL}{path}"
        try:
            resp = self.session.get(url, params=params, timeout=10)
            if resp.status_code == 200:
                return resp.json()
            elif resp.status_code in (403, 429):
                raise PermissionError("GitHub API rate limit exceeded. Set GITHUB_TOKEN environment variable.")
            return None
        except requests.RequestException:
            return None

    def validate_repository(self, url_input: str) -> RepoValidationResult:
        """Perform comprehensive automated validation of a GitHub repository."""
        parsed = parse_github_url(url_input)
        if not parsed:
            return RepoValidationResult(
                url=url_input,
                error_message="Invalid GitHub repository URL format. Example: https://github.com/owner/repo",
            )

        owner, repo_name = parsed
        canonical_url = f"https://github.com/{owner}/{repo_name}"
        result = RepoValidationResult(url=canonical_url, owner=owner, repo=repo_name)

        # 1. Fetch Repository Details
        repo_data = self._get(f"/repos/{owner}/{repo_name}")
        if not repo_data or not isinstance(repo_data, dict):
            result.error_message = f"Repository '{owner}/{repo_name}' not found or is private."
            return result

        result.exists = True
        result.is_reachable = True
        result.is_public = not repo_data.get("private", True)
        result.is_archived = repo_data.get("archived", False)
        result.description = repo_data.get("description") or ""
        result.primary_language = repo_data.get("language") or ""
        result.stars = repo_data.get("stargazers_count", 0)
        result.forks = repo_data.get("forks_count", 0)
        result.watchers = repo_data.get("subscribers_count", 0)
        result.open_issues = repo_data.get("open_issues_count", 0)
        result.has_default_branch = bool(repo_data.get("default_branch"))
        result.issues_enabled = repo_data.get("has_issues", False)
        result.topics = repo_data.get("topics", [])

        owner_info = repo_data.get("owner", {})
        result.is_organization = owner_info.get("type") == "Organization"

        pushed_at = repo_data.get("pushed_at") or repo_data.get("updated_at")
        if pushed_at:
            result.latest_update = pushed_at.split("T")[0]

        license_info = repo_data.get("license")
        if license_info and isinstance(license_info, dict):
            result.has_license = True
            result.license_name = license_info.get("name") or license_info.get("spdx_id") or "Open Source License"

        # 2. Check README
        readme_data = self._get(f"/repos/{owner}/{repo_name}/readme")
        if readme_data and isinstance(readme_data, dict) and "name" in readme_data:
            result.has_readme = True

        # 3. Check Files (CONTRIBUTING, CODE_OF_CONDUCT, LICENSE fallback)
        contents = self._get(f"/repos/{owner}/{repo_name}/contents")
        root_files = []
        if contents and isinstance(contents, list):
            root_files = [f.get("name", "").lower() for f in contents if isinstance(f, dict)]

        # Check root files
        if any(f.startswith("readme") for f in root_files):
            result.has_readme = True

        if any(f.startswith("license") or f.startswith("copying") for f in root_files):
            result.has_license = True

        if any("contributing" in f for f in root_files):
            result.has_contributing = True

        if any("code_of_conduct" in f or "code-of-conduct" in f for f in root_files):
            result.has_code_of_conduct = True

        # Check .github folder if present and files not yet found
        if not (result.has_contributing and result.has_code_of_conduct):
            github_contents = self._get(f"/repos/{owner}/{repo_name}/contents/.github")
            if github_contents and isinstance(github_contents, list):
                github_files = [f.get("name", "").lower() for f in github_contents if isinstance(f, dict)]
                if any("contributing" in f for f in github_files):
                    result.has_contributing = True
                if any("code_of_conduct" in f or "code-of-conduct" in f for f in github_files):
                    result.has_code_of_conduct = True

        # 4. Check Good First Issues
        if result.issues_enabled:
            # Query for open issues labeled 'good first issue' or 'good-first-issue'
            for label in ["good first issue", "good-first-issue"]:
                issues = self._get(
                    f"/repos/{owner}/{repo_name}/issues",
                    params={"labels": label, "state": "open", "per_page": 5},
                )
                if issues and isinstance(issues, list) and len(issues) > 0:
                    result.has_good_first_issues = True
                    result.good_first_issues_count = len(issues)
                    break

        return result
