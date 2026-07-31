"""Unit tests for README parser and automated table insertion."""

import pytest
from pathlib import Path
from open_contribution.models import ProjectEntry
from open_contribution.readme import (
    insert_project_into_readme,
    parse_markdown_table_row,
    normalize_repo_url,
    DuplicateProjectError,
    InvalidReadmeFormatError,
)

SAMPLE_README_WITH_PLACEHOLDER = """# 🚀 Open Contribution

## 📚 Projects

| Project | Description | Tech Stack | Difficulty | Contribution | Good First Issues | Repository |
|---------|-------------|------------|------------|--------------|-------------------|------------|
| _No projects yet — be the first to submit one!_ | | | | | | |

---

## 🎯 Goals
"""

SAMPLE_README_WITH_PROJECTS = """# 🚀 Open Contribution

## 📚 Projects

| Project | Description | Tech Stack | Difficulty | Contribution | Good First Issues | Repository |
|---------|-------------|------------|------------|--------------|-------------------|------------|
| Zebra App | Fast app | Python | 🟢 Beginner | 💻 Code | ✅ | https://github.com/org/zebra |

---
"""


def test_normalize_repo_url():
    assert normalize_repo_url("https://github.com/user/repo.git/") == "https://github.com/user/repo"
    assert normalize_repo_url("github.com/user/repo") == "https://github.com/user/repo"


def test_parse_markdown_table_row():
    row = "| My Project | Awesome | Python | 🟢 Beginner | 💻 Code | ✅ | https://github.com/user/proj |"
    entry = parse_markdown_table_row(row)
    assert entry is not None
    assert entry.name == "My Project"
    assert entry.repository == "https://github.com/user/proj"

    placeholder = "| _No projects yet — be the first to submit one!_ | | | | | | |"
    assert parse_markdown_table_row(placeholder) is None


def test_insert_project_replaces_placeholder_and_sorts(tmp_path: Path):
    readme_file = tmp_path / "README.md"
    readme_file.write_text(SAMPLE_README_WITH_PLACEHOLDER, encoding="utf-8")

    entry1 = ProjectEntry(
        name="Beta Tool",
        description="Cool tool",
        tech_stack="Rust",
        difficulty="🟡 Intermediate",
        contribution="💻 Code",
        good_first_issues="✅",
        repository="https://github.com/org/beta",
    )
    insert_project_into_readme(readme_file, entry1)

    updated_text = readme_file.read_text(encoding="utf-8")
    assert "_No projects yet" not in updated_text
    assert "Beta Tool" in updated_text

    entry2 = ProjectEntry(
        name="Alpha Core",
        description="First tool",
        tech_stack="Go",
        difficulty="🟢 Beginner",
        contribution="💻 Code",
        good_first_issues="✅",
        repository="https://github.com/org/alpha",
    )
    insert_project_into_readme(readme_file, entry2)

    updated_text2 = readme_file.read_text(encoding="utf-8")
    lines = updated_text2.splitlines()
    alpha_idx = next(i for i, l in enumerate(lines) if "Alpha Core" in l)
    beta_idx = next(i for i, l in enumerate(lines) if "Beta Tool" in l)
    assert alpha_idx < beta_idx  # Alphabetical sorting check!


def test_insert_duplicate_project_raises_error(tmp_path: Path):
    readme_file = tmp_path / "README.md"
    readme_file.write_text(SAMPLE_README_WITH_PROJECTS, encoding="utf-8")

    duplicate_entry = ProjectEntry(
        name="Zebra App",
        description="Another zebra",
        tech_stack="Python",
        difficulty="🟢 Beginner",
        contribution="💻 Code",
        good_first_issues="✅",
        repository="https://github.com/org/zebra",
    )
    with pytest.raises(DuplicateProjectError):
        insert_project_into_readme(readme_file, duplicate_entry)
