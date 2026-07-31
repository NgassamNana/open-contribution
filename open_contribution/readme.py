"""README parser and automated Markdown table updater for Open Contribution."""

from pathlib import Path
import re
from typing import List, Tuple, Optional, Set
from open_contribution.models import ProjectEntry


class DuplicateProjectError(ValueError):
    """Raised when attempting to add a project that already exists in the directory."""
    pass


class InvalidReadmeFormatError(ValueError):
    """Raised when README.md structure or table format is missing or invalid."""
    pass


def normalize_repo_url(url: str) -> str:
    """Normalize GitHub repository URL for duplicate matching."""
    cleaned = url.strip().lower()
    if cleaned.endswith(".git"):
        cleaned = cleaned[:-4]
    cleaned = cleaned.rstrip("/")
    if cleaned.startswith("http://"):
        cleaned = "https://" + cleaned[7:]
    elif not cleaned.startswith("https://"):
        cleaned = "https://" + cleaned
    return cleaned


def parse_markdown_table_row(line: str) -> Optional[ProjectEntry]:
    """Parse a Markdown table line into a ProjectEntry if valid."""
    cleaned = line.strip()
    if not (cleaned.startswith("|") and cleaned.endswith("|")):
        return None

    cells = [c.strip() for c in cleaned.split("|")[1:-1]]
    if len(cells) != 7:
        return None

    name, desc, tech, diff, contrib, gfi, repo = cells
    if "no projects yet" in name.lower() or "_no projects yet" in name.lower():
        return None

    return ProjectEntry(
        name=name,
        description=desc,
        tech_stack=tech,
        difficulty=diff,
        contribution=contrib,
        good_first_issues=gfi,
        repository=repo,
    )


def insert_project_into_readme(
    readme_path: str | Path,
    new_entry: ProjectEntry,
) -> str:
    """Inserts a new ProjectEntry into README.md while maintaining alphabetical order and formatting.

    Returns the updated README content string.
    Raises DuplicateProjectError if project URL or name already exists.
    Raises InvalidReadmeFormatError if README structure or table is missing.
    """
    path = Path(readme_path)
    if not path.exists():
        raise FileNotFoundError(f"README file not found at: {readme_path}")

    content = path.read_text(encoding="utf-8")
    lines = content.splitlines()

    table_header_idx: Optional[int] = None
    table_sep_idx: Optional[int] = None

    for i, line in enumerate(lines):
        if "| Project | Description | Tech Stack |" in line:
            table_header_idx = i
            if i + 1 < len(lines) and "|---" in lines[i + 1]:
                table_sep_idx = i + 1
            break

    if table_header_idx is None or table_sep_idx is None:
        raise InvalidReadmeFormatError(
            "Could not locate project table header in README.md. Expected '| Project | Description | Tech Stack | ...'"
        )

    # Locate existing project rows
    table_start_idx = table_sep_idx + 1
    table_end_idx = table_start_idx

    existing_entries: List[ProjectEntry] = []
    seen_urls: Set[str] = set()
    seen_names: Set[str] = set()

    normalized_new_url = normalize_repo_url(new_entry.repository)
    normalized_new_name = new_entry.name.strip().lower()

    for i in range(table_start_idx, len(lines)):
        line = lines[i].strip()
        if not line.startswith("|"):
            table_end_idx = i
            break
        
        parsed_entry = parse_markdown_table_row(line)
        if parsed_entry:
            parsed_url = normalize_repo_url(parsed_entry.repository)
            parsed_name = parsed_entry.name.strip().lower()

            if parsed_url == normalized_new_url:
                raise DuplicateProjectError(f"Project repository '{new_entry.repository}' already exists in README.md!")

            if parsed_name == normalized_new_name:
                raise DuplicateProjectError(f"Project with name '{new_entry.name}' already exists in README.md!")

            existing_entries.append(parsed_entry)
            seen_urls.add(parsed_url)
            seen_names.add(parsed_name)
        
        table_end_idx = i + 1

    # Add new entry and sort alphabetically by name (case-insensitive)
    all_entries = existing_entries + [new_entry]
    all_entries.sort(key=lambda e: e.name.strip().lower())

    # Build new table lines
    new_table_lines = [entry.to_markdown_row() for entry in all_entries]

    # Reassemble README file
    before_table = lines[:table_start_idx]
    after_table = lines[table_end_idx:]

    updated_lines = before_table + new_table_lines + after_table
    updated_content = "\n".join(updated_lines)
    if content.endswith("\n") and not updated_content.endswith("\n"):
        updated_content += "\n"

    path.write_text(updated_content, encoding="utf-8")
    return updated_content
