from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class CommandSuggestion:
    label: str
    command: str
    reason: str


@dataclass(frozen=True)
class RepoProfile:
    name: str
    root: Path
    tree: list[str]
    languages: dict[str, int]
    package_files: list[str]
    commands: list[CommandSuggestion]
    important_files: list[str]
    total_files: int
    truncated: bool


NOISE_DIRECTORIES = {
    ".git",
    ".hg",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".tox",
    ".venv",
    "__pycache__",
    "build",
    "coverage",
    "dist",
    "node_modules",
    "target",
    "venv",
}

ALLOWED_HIDDEN = {".github", ".env.example"}

PACKAGE_FILES = {
    "Cargo.toml",
    "go.mod",
    "package.json",
    "pyproject.toml",
    "requirements.txt",
}

IMPORTANT_FILENAMES = PACKAGE_FILES | {
    ".env.example",
    "AGENTS.md",
    "CODEX.md",
    "CONTRIBUTING.md",
    "Dockerfile",
    "LICENSE",
    "Makefile",
    "README.md",
    "docker-compose.yml",
}

LANGUAGE_BY_EXTENSION = {
    ".cs": "C#",
    ".css": "Web",
    ".go": "Go",
    ".html": "Web",
    ".java": "Java",
    ".js": "JavaScript/TypeScript",
    ".jsx": "JavaScript/TypeScript",
    ".json": "JSON",
    ".kt": "Kotlin",
    ".md": "Markdown",
    ".php": "PHP",
    ".py": "Python",
    ".rb": "Ruby",
    ".rs": "Rust",
    ".sql": "SQL",
    ".swift": "Swift",
    ".toml": "TOML",
    ".ts": "JavaScript/TypeScript",
    ".tsx": "JavaScript/TypeScript",
    ".yaml": "YAML",
    ".yml": "YAML",
}


def scan_repository(
    root: str | Path,
    *,
    max_files: int = 250,
    max_depth: int = 5,
    include_hidden: bool = False,
) -> RepoProfile:
    """Scan a repository and return a compact profile for onboarding docs."""
    root_path = Path(root).expanduser().resolve()
    if not root_path.exists() or not root_path.is_dir():
        raise ValueError(f"Repository path does not exist or is not a directory: {root_path}")
    if max_files < 1:
        raise ValueError("max_files must be at least 1")
    if max_depth < 1:
        raise ValueError("max_depth must be at least 1")

    tree = [f"{root_path.name}/"]
    files_seen: list[Path] = []
    truncated = False

    def walk(directory: Path, depth: int) -> None:
        nonlocal truncated
        if depth > max_depth:
            truncated = True
            return

        for entry in _visible_entries(directory, include_hidden=include_hidden):
            if entry.is_dir():
                tree.append(f"{'  ' * depth}{entry.name}/")
                if depth == max_depth:
                    truncated = True
                    continue
                walk(entry, depth + 1)
                if len(files_seen) >= max_files:
                    return
                continue

            if not entry.is_file():
                continue
            if len(files_seen) >= max_files:
                truncated = True
                return

            files_seen.append(entry)
            tree.append(f"{'  ' * depth}{entry.name}")

    walk(root_path, 1)

    languages = _detect_languages(root_path, files_seen)
    package_files = _detect_package_files(root_path, files_seen)
    important_files = _detect_important_files(root_path, files_seen)
    commands = _suggest_commands(root_path, package_files)

    return RepoProfile(
        name=root_path.name,
        root=root_path,
        tree=tree,
        languages=languages,
        package_files=package_files,
        commands=commands,
        important_files=important_files,
        total_files=len(files_seen),
        truncated=truncated,
    )


def _visible_entries(directory: Path, *, include_hidden: bool) -> list[Path]:
    entries = []
    for entry in directory.iterdir():
        name = entry.name
        if entry.is_dir() and name in NOISE_DIRECTORIES:
            continue
        if not include_hidden and name.startswith(".") and name not in ALLOWED_HIDDEN:
            continue
        entries.append(entry)
    return sorted(entries, key=lambda item: (not item.is_dir(), item.name.lower()))


def _detect_languages(root: Path, files: Iterable[Path]) -> dict[str, int]:
    languages: dict[str, int] = {}
    for file_path in files:
        name = file_path.name
        suffix = file_path.suffix.lower()
        language = LANGUAGE_BY_EXTENSION.get(suffix)
        if name == "Dockerfile":
            language = "Docker"
        if name == "package.json":
            _increment(languages, "JavaScript/TypeScript")
        if name in {"pyproject.toml", "requirements.txt"}:
            _increment(languages, "Python")
        if name == "Cargo.toml":
            _increment(languages, "Rust")
        if name == "go.mod":
            _increment(languages, "Go")
        if language:
            _increment(languages, language)

    return dict(sorted(languages.items(), key=lambda item: (-item[1], item[0])))


def _detect_package_files(root: Path, files: Iterable[Path]) -> list[str]:
    matches = []
    for file_path in files:
        if file_path.name in PACKAGE_FILES:
            matches.append(file_path.relative_to(root).as_posix())
    return sorted(matches)


def _detect_important_files(root: Path, files: Iterable[Path]) -> list[str]:
    matches = []
    for file_path in files:
        if file_path.name in IMPORTANT_FILENAMES:
            matches.append(file_path.relative_to(root).as_posix())
    return sorted(matches)


def _suggest_commands(root: Path, package_files: list[str]) -> list[CommandSuggestion]:
    suggestions: list[CommandSuggestion] = []
    package_file_names = {Path(path).name for path in package_files}

    if "package.json" in package_file_names:
        suggestions.append(
            CommandSuggestion("Install dependencies", "npm install", "package.json is present")
        )
        scripts = _read_package_json_scripts(root / "package.json")
        if "dev" in scripts:
            suggestions.append(CommandSuggestion("Start dev server", "npm run dev", "dev script exists"))
        if "test" in scripts:
            suggestions.append(CommandSuggestion("Run tests", "npm test", "test script exists"))
        if "build" in scripts:
            suggestions.append(CommandSuggestion("Build project", "npm run build", "build script exists"))

    if "pyproject.toml" in package_file_names:
        suggestions.append(
            CommandSuggestion(
                "Install package",
                "python -m pip install -e .",
                "pyproject.toml is present",
            )
        )
        suggestions.append(
            CommandSuggestion("Run tests", "python -m pytest", "Python project metadata is present")
        )
    elif "requirements.txt" in package_file_names:
        suggestions.append(
            CommandSuggestion(
                "Install dependencies",
                "python -m pip install -r requirements.txt",
                "requirements.txt is present",
            )
        )
        suggestions.append(
            CommandSuggestion("Run tests", "python -m pytest", "Python dependency file is present")
        )

    if "Cargo.toml" in package_file_names:
        suggestions.append(CommandSuggestion("Build", "cargo build", "Cargo.toml is present"))
        suggestions.append(CommandSuggestion("Run tests", "cargo test", "Cargo.toml is present"))

    if "go.mod" in package_file_names:
        suggestions.append(CommandSuggestion("Run tests", "go test ./...", "go.mod is present"))
        suggestions.append(CommandSuggestion("Run app", "go run .", "go.mod is present"))

    if (root / "Makefile").exists():
        suggestions.append(CommandSuggestion("Inspect tasks", "make help", "Makefile is present"))

    return _dedupe_commands(suggestions)


def _read_package_json_scripts(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return {}
    scripts = data.get("scripts")
    if not isinstance(scripts, dict):
        return {}
    return {str(key): str(value) for key, value in scripts.items()}


def _dedupe_commands(commands: Iterable[CommandSuggestion]) -> list[CommandSuggestion]:
    seen = set()
    deduped = []
    for command in commands:
        if command.command in seen:
            continue
        seen.add(command.command)
        deduped.append(command)
    return deduped


def _increment(values: dict[str, int], key: str) -> None:
    values[key] = values.get(key, 0) + 1
