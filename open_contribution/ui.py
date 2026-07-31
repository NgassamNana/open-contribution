"""Rich Terminal User Interface and interactive CLI flow for Open Contribution."""

from typing import List, Optional
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.prompt import Prompt, Confirm
from rich.style import Style

from open_contribution.models import (
    DifficultyLevel,
    ContributionType,
    ProjectEntry,
    RepoValidationResult,
    QualityReport,
)
from open_contribution.github import GitHubClient
from open_contribution.quality import evaluate_repository_quality
from open_contribution.readme import insert_project_into_readme, DuplicateProjectError


class CLIInterface:
    """Rich terminal user interface manager."""

    def __init__(self, console: Optional[Console] = None):
        self.console = console or Console()

    def print_banner(self) -> None:
        """Display the large application title banner."""
        title = Text()
        title.append("🚀 ", style="bold magenta")
        title.append("Open Contribution", style="bold cyan")
        
        banner = Panel(
            Text.assemble(
                ("Open Contribution\n", "bold cyan style=reverse"),
                ("Directory of open source projects looking for contributors\n", "italic dim white"),
            ),
            subtitle="[bold green]Interactive Project Submission[/bold green]",
            border_style="cyan",
            expand=False,
            padding=(1, 4),
        )
        self.console.print()
        self.console.print(banner)
        self.console.print()

    def prompt_github_url(self, github_client: GitHubClient) -> Tuple[RepoValidationResult, QualityReport]:
        """Prompt user for repository URL and validate it automatically."""
        while True:
            self.console.print("[bold yellow]Q: GitHub repository URL?[/bold yellow]")
            url_input = Prompt.ask("[cyan]>[/cyan]").strip()

            if not url_input:
                self.console.print("[red]❌ Repository URL cannot be empty. Please try again.[/red]\n")
                continue

            with self.console.status("[bold cyan]Validating repository with GitHub API...[/bold cyan]", spinner="dots"):
                validation = github_client.validate_repository(url_input)
                quality_report = evaluate_repository_quality(validation)

            if not validation.exists or validation.error_message or not validation.is_valid_submission:
                self.console.print("\n[bold red]❌ Repository Validation Failed![/bold red]")
                if validation.error_message:
                    self.console.print(f"[red]Error: {validation.error_message}[/red]")
                elif not validation.is_public:
                    self.console.print("[red]Error: Repository must be public.[/red]")
                elif validation.is_archived:
                    self.console.print("[red]Error: Repository is archived.[/red]")
                elif not validation.has_readme:
                    self.console.print("[red]Error: Repository must contain a README file.[/red]")
                elif not validation.has_license:
                    self.console.print("[red]Error: Repository must contain an open source LICENSE.[/red]")
                self.console.print()
                
                if not Confirm.ask("Would you like to try another repository URL?", default=True):
                    raise SystemExit(1)
                self.console.print()
                continue

            self.console.print(f"\n[bold green]✔ Repository found: {validation.owner}/{validation.repo}[/bold green]\n")
            return validation, quality_report

    def display_quality_report(self, report: QualityReport) -> None:
        """Render a styled repository quality analysis report."""
        val = report.validation
        
        # Header Info Table
        info_table = Table(show_header=False, box=None, padding=(0, 2))
        info_table.add_row("[bold grey70]Repository:[/bold grey70]", f"[bold white]{val.owner}/{val.repo}[/bold white]")
        info_table.add_row("[bold grey70]Description:[/bold grey70]", val.description or "[italic dim]No description[/italic dim]")
        info_table.add_row("[bold grey70]Primary Language:[/bold grey70]", val.primary_language or "N/A")
        info_table.add_row("[bold grey70]Stars / Forks:[/bold grey70]", f"⭐ {val.stars}  |  🍴 {val.forks}  |  👀 {val.watchers}")
        info_table.add_row("[bold grey70]License:[/bold grey70]", f"⚖️  {val.license_name or 'Detected'}")
        info_table.add_row("[bold grey70]Last Updated:[/bold grey70]", f"📅 {val.latest_update or 'N/A'}")

        # Quality Checks Table
        checks_table = Table(title="Validation & Health Checks", show_header=True, header_style="bold blue")
        checks_table.add_column("Status", width=8, justify="center")
        checks_table.add_column("Check Requirement")

        for item in report.passed_checks:
            checks_table.add_row("🟢 PASS", f"[green]{item}[/green]")
        for item in report.failed_checks:
            checks_table.add_row("🔴 FAIL", f"[yellow]{item}[/yellow]")

        score_color = "green" if report.quality_score >= 80 else "yellow" if report.quality_score >= 60 else "red"

        summary_panel = Panel(
            info_table,
            title="[bold cyan]📦 Repository Summary[/bold cyan]",
            border_style="cyan",
        )
        
        score_panel = Panel(
            Text.assemble(
                ("Overall Quality Score: ", "bold white"),
                (f"{report.quality_score}/100 ", f"bold {score_color}"),
                (f"[{report.grade}]", f"bold {score_color}"),
            ),
            border_style=score_color,
        )

        self.console.print(summary_panel)
        self.console.print(checks_table)
        self.console.print(score_panel)

        if report.missing_files:
            self.console.print(f"[bold yellow]⚠️  Missing Recommended Files:[/bold yellow] {', '.join(report.missing_files)}")
        if report.recommendations:
            self.console.print("[bold blue]💡 Recommendations for Maintainers:[/bold blue]")
            for rec in report.recommendations:
                self.console.print(f"  • {rec}")
        self.console.print()

    def prompt_project_details(
        self, validation: RepoValidationResult, quality_report: QualityReport
    ) -> ProjectEntry:
        """Guide the user step by step through entering project information."""
        self.console.print("[bold cyan]--- Project Information Setup ---[/bold cyan]\n")

        # 1. Project Name
        default_name = validation.repo
        self.console.print(f"[bold yellow]Q: Project Name[/bold yellow] [dim](default: {default_name})[/dim]")
        name_input = Prompt.ask("[cyan]>[/cyan]", default=default_name).strip()

        # 2. Description
        default_desc = validation.description
        self.console.print(f"\n[bold yellow]Q: Description[/bold yellow] [dim](short summary)[/dim]")
        if default_desc:
            self.console.print(f"[dim]Detected: {default_desc}[/dim]")
        desc_input = Prompt.ask("[cyan]>[/cyan]", default=default_desc).strip()
        if not desc_input:
            desc_input = "Awesome open source project welcoming contributors."

        # 3. Tech Stack
        detected_stack = []
        if validation.primary_language:
            detected_stack.append(validation.primary_language)
        for t in validation.topics[:3]:
            if t.lower() != validation.primary_language.lower():
                detected_stack.append(t.title())
        default_stack = ", ".join(detected_stack) if detected_stack else "Python"

        self.console.print(f"\n[bold yellow]Q: Tech Stack[/bold yellow] [dim](comma-separated, e.g. React, TypeScript, FastAPI)[/dim]")
        if default_stack:
            self.console.print(f"[dim]Suggested: {default_stack}[/dim]")
        tech_input = Prompt.ask("[cyan]>[/cyan]", default=default_stack).strip()

        # 4. Difficulty Level
        self.console.print("\n[bold yellow]Q: Difficulty Level[/bold yellow]")
        self.console.print("  [1] 🟢 Beginner (Great for first-time contributors)")
        self.console.print("  [2] 🟡 Intermediate (Requires familiar skills)")
        self.console.print("  [3] 🔴 Advanced (Requires complex domain knowledge)")
        
        diff_choice = Prompt.ask("[cyan]>[/cyan]", choices=["1", "2", "3"], default="1")
        if diff_choice == "1":
            difficulty = DifficultyLevel.BEGINNER.value
        elif diff_choice == "3":
            difficulty = DifficultyLevel.ADVANCED.value
        else:
            difficulty = DifficultyLevel.INTERMEDIATE.value

        # 5. Contribution Types
        self.console.print("\n[bold yellow]Q: Contribution Types[/bold yellow]")
        self.console.print("Select all that apply by entering numbers separated by commas (e.g. 1,3):")
        types_map = {
            "1": ContributionType.CODE.value,
            "2": ContributionType.DESIGN.value,
            "3": ContributionType.DOCUMENTATION.value,
            "4": ContributionType.TESTING.value,
            "5": ContributionType.TRANSLATION.value,
            "6": ContributionType.COMMUNITY.value,
        }
        for k, v in types_map.items():
            self.console.print(f"  [{k}] {v}")

        contrib_choices_raw = Prompt.ask("[cyan]>[/cyan]", default="1,3").strip()
        chosen_types = []
        for part in contrib_choices_raw.split(","):
            part_clean = part.strip()
            if part_clean in types_map:
                chosen_types.append(types_map[part_clean])
        if not chosen_types:
            chosen_types = [ContributionType.CODE.value]
        contribution_str = ", ".join(chosen_types)

        # 6. Good First Issues
        default_gfi = validation.has_good_first_issues
        gfi_status_text = "Yes (Found on GitHub)" if default_gfi else "No"
        self.console.print(f"\n[bold yellow]Q: Are there 'Good First Issues' available?[/bold yellow] [dim](Detected: {gfi_status_text})[/dim]")
        has_gfi = Confirm.ask("[cyan]>[/cyan]", default=default_gfi)
        gfi_symbol = "✅" if has_gfi else "❌"

        # Construct Project Entry
        entry = ProjectEntry(
            name=name_input,
            description=desc_input,
            tech_stack=tech_input,
            difficulty=difficulty,
            contribution=contribution_str,
            good_first_issues=gfi_symbol,
            repository=validation.url,
        )

        return entry

    def confirm_and_save(self, entry: ProjectEntry, readme_path: str = "README.md") -> bool:
        """Display entry summary and write to README upon user confirmation."""
        self.console.print("\n[bold cyan]--- Proposed Directory Entry ---[/bold cyan]")
        
        summary_table = Table(show_header=False, box=None)
        summary_table.add_row("[bold grey70]Project Name:[/bold grey70]", f"[bold white]{entry.name}[/bold white]")
        summary_table.add_row("[bold grey70]Description:[/bold grey70]", entry.description)
        summary_table.add_row("[bold grey70]Tech Stack:[/bold grey70]", entry.tech_stack)
        summary_table.add_row("[bold grey70]Difficulty:[/bold grey70]", entry.difficulty)
        summary_table.add_row("[bold grey70]Contribution Types:[/bold grey70]", entry.contribution)
        summary_table.add_row("[bold grey70]Good First Issues:[/bold grey70]", entry.good_first_issues)
        summary_table.add_row("[bold grey70]Repository URL:[/bold grey70]", entry.repository)

        self.console.print(Panel(summary_table, border_style="green", title="[bold green]Ready to Add[/bold green]"))

        if not Confirm.ask("\nAdd this project to README.md?", default=True):
            self.console.print("[yellow]Operation cancelled by user.[/yellow]\n")
            return False

        try:
            insert_project_into_readme(readme_path, entry)
            self.console.print("\n[bold green]🎉 Success! Project added to README.md directory automatically.[/bold green]\n")
            return True
        except DuplicateProjectError as e:
            self.console.print(f"\n[bold red]❌ Duplicate Entry Error:[/bold red] {e}\n")
            return False
        except Exception as e:
            self.console.print(f"\n[bold red]❌ Failed to update README.md:[/bold red] {e}\n")
            return False
