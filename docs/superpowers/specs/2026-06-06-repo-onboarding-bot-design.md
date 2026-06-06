# Repo Onboarding Bot Design

## Goal

Build a fast, dependency-light CLI that scans a local repository and generates a useful `ONBOARDING.md` first draft for new contributors.

## Recommended Approach

Use a pure Python command-line app. This is the fastest publishable version because it avoids hosting, API keys, and background services while still solving a real onboarding problem.

## User Experience

A maintainer runs:

```bash
repo-onboarding-bot . --output ONBOARDING.md
```

The tool writes a Markdown guide with a repository overview, quick-start commands, a compact repository map, key files, and a first-contribution checklist.

## Architecture

- `repo_onboarding_bot.scanner` reads the repository tree and creates a `RepoProfile`.
- `repo_onboarding_bot.generator` renders the profile into Markdown.
- `repo_onboarding_bot.cli` parses command-line arguments and writes the output.

The scanner ignores common noise directories such as `.git`, `node_modules`, `__pycache__`, `dist`, and `.venv`. It detects common package files and suggests commands for Python, Node.js, Rust, and Go projects.

## Error Handling

Invalid paths and invalid scan limits return a clear CLI error. Broken or unreadable `package.json` files are ignored instead of failing the scan.

## Testing

Tests cover repository scanning, command detection, Markdown generation, truncated tree messaging, and CLI file output.

## Non-Goals

The first version does not clone GitHub URLs, call AI APIs, or update pull requests automatically. Those are good follow-up features after the local CLI proves useful.
