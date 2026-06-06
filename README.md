# Repo Onboarding Bot

Generate a practical `ONBOARDING.md` guide for a repository in seconds.

Repo Onboarding Bot scans a local repo, ignores noisy folders like `.git` and `node_modules`, detects common project signals, suggests setup/test commands, and writes a contributor-friendly Markdown guide.

## Why This Exists

New contributors often lose time on the same first questions:

- What is in this repo?
- Which files matter first?
- How do I install dependencies?
- How do I run tests?
- What is a safe first contribution?

This tool creates a useful first draft so maintainers can publish onboarding docs quickly and improve them over time.

## Install

```bash
python -m pip install -e .
```

For development:

```bash
python -m pip install -e ".[dev]"
```

## Usage

Generate `ONBOARDING.md` for the current repository:

```bash
repo-onboarding-bot . --output ONBOARDING.md
```

Print the report instead of writing a file:

```bash
repo-onboarding-bot . --output -
```

Scan a different repo:

```bash
repo-onboarding-bot ../some-project --output ../some-project/ONBOARDING.md
```

Tune scan size:

```bash
repo-onboarding-bot . --max-files 500 --max-depth 7
```

## What It Detects

- Repository tree, with common noise directories skipped
- Language signals from file extensions and package files
- Key files such as `README.md`, `pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`, `Makefile`, and `CONTRIBUTING.md`
- Quick-start commands for Python, Node.js, Rust, and Go projects
- A first-contribution checklist

## Example

See [`examples/ONBOARDING.md`](examples/ONBOARDING.md) for an onboarding guide generated from this repository.

## Development

Run the tests:

```bash
python -m pytest -q
```

Project layout:

```text
repo_onboarding_bot/
  cli.py        # argparse entry point
  scanner.py    # repository scanning and command detection
  generator.py  # Markdown rendering
tests/
  test_cli.py
  test_generator.py
  test_scanner.py
```

## Roadmap

- Optional GitHub URL cloning mode
- JSON output for integrations
- GitHub Action wrapper
- More framework-specific command detection

## License

MIT
