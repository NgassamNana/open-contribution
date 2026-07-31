"""Quality analysis engine for repository health and compliance reporting."""

from open_contribution.models import RepoValidationResult, QualityReport


def evaluate_repository_quality(validation: RepoValidationResult) -> QualityReport:
    """Evaluate repository quality, calculate a health score (0-100), and produce actionable feedback."""
    report = QualityReport(validation=validation)

    if not validation.exists or validation.error_message:
        report.quality_score = 0
        report.grade = "F"
        report.failed_checks.append("Repository exists and is accessible")
        if validation.error_message:
            report.recommendations.append(validation.error_message)
        return report

    score = 0
    passed = []
    failed = []
    missing_files = []
    recommendations = []

    # Critical Checks (70 pts total)
    if validation.exists and validation.is_reachable:
        score += 15
        passed.append("Repository exists and is reachable")
    else:
        failed.append("Repository reachable")

    if validation.is_public:
        score += 15
        passed.append("Repository is public")
    else:
        failed.append("Repository is public")
        recommendations.append("Make repository public to participate in Open Contribution.")

    if not validation.is_archived:
        score += 10
        passed.append("Repository is active (not archived)")
    else:
        failed.append("Repository is active (currently archived)")
        recommendations.append("Archived repositories cannot accept new contributions.")

    if validation.has_readme:
        score += 15
        passed.append("README file detected")
    else:
        failed.append("README file missing")
        missing_files.append("README.md")
        recommendations.append("Add a README.md explaining the project purpose and setup.")

    if validation.has_license:
        score += 15
        passed.append("License file detected")
    else:
        failed.append("License file missing")
        missing_files.append("LICENSE")
        recommendations.append("Add an OSI-approved LICENSE file (e.g. MIT, Apache-2.0).")

    # Important Infrastructure (10 pts total)
    if validation.has_default_branch:
        score += 5
        passed.append("Default branch configured")
    else:
        failed.append("Default branch check failed")

    if validation.issues_enabled:
        score += 5
        passed.append("GitHub Issues enabled")
    else:
        failed.append("GitHub Issues disabled")
        recommendations.append("Enable GitHub Issues to allow community task tracking.")

    # Community & Documentation Best Practices (20 pts total)
    if validation.has_contributing:
        score += 5
        passed.append("CONTRIBUTING.md guidelines detected")
    else:
        failed.append("CONTRIBUTING.md missing")
        missing_files.append("CONTRIBUTING.md")
        recommendations.append("Add CONTRIBUTING.md with instructions on how to contribute.")

    if validation.has_code_of_conduct:
        score += 5
        passed.append("CODE_OF_CONDUCT.md detected")
    else:
        failed.append("CODE_OF_CONDUCT.md missing")
        missing_files.append("CODE_OF_CONDUCT.md")
        recommendations.append("Add CODE_OF_CONDUCT.md to foster a welcoming community.")

    if validation.has_good_first_issues:
        score += 5
        passed.append(f"Good First Issues detected ({validation.good_first_issues_count} active)")
    else:
        failed.append("No 'good first issue' labels found")
        recommendations.append("Tag beginner-friendly issues with the 'good first issue' label.")

    if validation.description:
        score += 3
        passed.append("Repository description provided")
    else:
        failed.append("Repository description missing")
        recommendations.append("Add a clear repository description on GitHub.")

    if validation.topics:
        score += 2
        passed.append(f"GitHub topics configured ({', '.join(validation.topics[:4])})")
    else:
        failed.append("No GitHub topics specified")
        recommendations.append("Add topics to your repository settings for easier discovery.")

    report.quality_score = min(score, 100)
    report.passed_checks = passed
    report.failed_checks = failed
    report.missing_files = missing_files
    report.recommendations = recommendations

    # Assign Letter Grade
    if report.quality_score >= 90:
        report.grade = "A+ (Excellent)"
    elif report.quality_score >= 80:
        report.grade = "A (Great)"
    elif report.quality_score >= 70:
        report.grade = "B (Good)"
    elif report.quality_score >= 50:
        report.grade = "C (Needs Improvement)"
    else:
        report.grade = "F (Fails Requirements)"

    return report
