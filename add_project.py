#!/usr/bin/env python3
"""Open Contribution CLI entrypoint.

Run `python add_project.py` to interactively add an open source project to the directory.
"""

import sys
from open_contribution.github import GitHubClient
from open_contribution.ui import CLIInterface


def main() -> int:
    """Main CLI entrypoint."""
    ui = CLIInterface()
    github_client = GitHubClient()

    try:
        ui.print_banner()
        validation, quality_report = ui.prompt_github_url(github_client)
        ui.display_quality_report(quality_report)
        entry = ui.prompt_project_details(validation, quality_report)
        success = ui.confirm_and_save(entry)
        return 0 if success else 1
    except (KeyboardInterrupt, EOFError):
        ui.console.print("\n[yellow]Operation cancelled by user.[/yellow]")
        return 130
    except Exception as e:
        ui.console.print(f"\n[bold red]An unexpected error occurred:[/bold red] {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
