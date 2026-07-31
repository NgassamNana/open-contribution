"""Data models for Open Contribution repository validation and project submission."""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


class DifficultyLevel(str, Enum):
    """Supported project difficulty levels."""

    BEGINNER = "🟢 Beginner"
    INTERMEDIATE = "🟡 Intermediate"
    ADVANCED = "🔴 Advanced"

    @classmethod
    def from_str(cls, val: str) -> "DifficultyLevel":
        val_lower = val.lower()
        if "beginner" in val_lower or "easy" in val_lower:
            return cls.BEGINNER
        elif "advanced" in val_lower or "hard" in val_lower:
            return cls.ADVANCED
        return cls.INTERMEDIATE


class ContributionType(str, Enum):
    """Supported contribution categories."""

    CODE = "💻 Code"
    DESIGN = "🎨 Design"
    DOCUMENTATION = "📖 Documentation"
    TESTING = "🧪 Testing"
    TRANSLATION = "🌍 Translation"
    COMMUNITY = "📢 Community"


@dataclass
class RepoValidationResult:
    """GitHub repository automated validation findings."""

    url: str
    owner: str = ""
    repo: str = ""
    exists: bool = False
    is_public: bool = False
    is_reachable: bool = False
    is_archived: bool = False
    has_readme: bool = False
    has_license: bool = False
    has_default_branch: bool = False
    issues_enabled: bool = False
    has_contributing: bool = False
    has_code_of_conduct: bool = False
    topics: List[str] = field(default_factory=list)
    has_good_first_issues: bool = False
    good_first_issues_count: int = 0
    primary_language: str = ""
    description: str = ""
    stars: int = 0
    forks: int = 0
    watchers: int = 0
    open_issues: int = 0
    is_organization: bool = False
    latest_update: str = ""
    license_name: str = ""
    error_message: Optional[str] = None

    @property
    def is_valid_submission(self) -> bool:
        """Determines if repository meets baseline requirements for entry into Open Contribution."""
        return (
            self.exists
            and self.is_public
            and self.is_reachable
            and not self.is_archived
            and self.has_readme
            and self.has_license
        )


@dataclass
class QualityReport:
    """Repository quality evaluation score and detailed checks."""

    validation: RepoValidationResult
    quality_score: int = 0  # 0-100
    grade: str = "F"
    passed_checks: List[str] = field(default_factory=list)
    failed_checks: List[str] = field(default_factory=list)
    missing_files: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


@dataclass
class ProjectEntry:
    """Represents a project row in the README directory table."""

    name: str
    description: str
    tech_stack: str
    difficulty: str
    contribution: str
    good_first_issues: str
    repository: str

    def to_markdown_row(self) -> str:
        """Formats the entry as a GitHub Markdown table row."""
        return (
            f"| {self.name} | {self.description} | {self.tech_stack} | "
            f"{self.difficulty} | {self.contribution} | {self.good_first_issues} | {self.repository} |"
        )
