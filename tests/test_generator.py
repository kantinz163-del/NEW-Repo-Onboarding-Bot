from pathlib import Path

from repo_onboarding_bot.generator import generate_onboarding_report
from repo_onboarding_bot.scanner import CommandSuggestion, RepoProfile


def test_generate_onboarding_report_contains_actionable_sections():
    profile = RepoProfile(
        name="demo",
        root=Path("/repo/demo"),
        tree=["demo/", "  src/", "    app.py", "  README.md"],
        languages={"Python": 2, "Markdown": 1},
        package_files=["pyproject.toml"],
        commands=[
            CommandSuggestion(
                label="Install dependencies",
                command="python -m pip install -e .",
                reason="pyproject.toml is present",
            ),
            CommandSuggestion(
                label="Run tests",
                command="python -m pytest",
                reason="Python project metadata is present",
            ),
        ],
        important_files=["README.md", "pyproject.toml"],
        total_files=3,
        truncated=False,
    )

    report = generate_onboarding_report(profile)

    assert "# Onboarding: demo" in report
    assert "- Repository: `demo`" in report
    assert "/repo/demo" not in report
    assert "## Quick Start" in report
    assert "python -m pip install -e ." in report
    assert "python -m pytest" in report
    assert "## Repository Map" in report
    assert "src/" in report
    assert "## First Contributions" in report
    assert "- [ ] Run the test suite" in report


def test_generate_onboarding_report_notes_when_tree_is_truncated():
    profile = RepoProfile(
        name="large-demo",
        root=Path("/repo/large-demo"),
        tree=["large-demo/", "  file_0.py"],
        languages={"Python": 1},
        package_files=[],
        commands=[],
        important_files=[],
        total_files=1,
        truncated=True,
    )

    report = generate_onboarding_report(profile)

    assert "The repository map was truncated" in report
