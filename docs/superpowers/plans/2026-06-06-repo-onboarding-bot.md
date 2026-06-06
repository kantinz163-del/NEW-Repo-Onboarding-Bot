# Repo Onboarding Bot Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Python CLI that scans a repository and writes a practical `ONBOARDING.md` guide.

**Architecture:** Keep the system split into scanner, generator, and CLI modules. The scanner returns a structured profile, the generator renders Markdown, and the CLI connects arguments to file output.

**Tech Stack:** Python 3.10+, standard library, pytest for tests, GitHub Actions for CI.

---

### File Structure

- Create: `repo_onboarding_bot/scanner.py` for repository profiling and command suggestions.
- Create: `repo_onboarding_bot/generator.py` for Markdown generation.
- Create: `repo_onboarding_bot/cli.py` for command-line usage.
- Create: `tests/test_scanner.py`, `tests/test_generator.py`, and `tests/test_cli.py`.
- Create: `pyproject.toml`, `README.md`, `.github/workflows/ci.yml`, `.gitignore`, `LICENSE`, and `examples/ONBOARDING.md`.

### Task 1: Scanner

**Files:**
- Test: `tests/test_scanner.py`
- Create: `repo_onboarding_bot/scanner.py`

- [x] **Step 1: Write failing scanner tests**

Tests create a temporary repo with `pyproject.toml`, `package.json`, `README.md`, source files, `.git`, and `node_modules`. Expected behavior: ignore noise directories, detect Python and JavaScript/TypeScript, find important files, suggest `python -m pytest`, `npm run dev`, and `npm test`.

- [x] **Step 2: Run tests to verify failure**

Run: `python -m pytest -q`
Expected: collection fails because `repo_onboarding_bot.scanner` does not exist.

- [x] **Step 3: Implement scanner**

Define `CommandSuggestion`, `RepoProfile`, and `scan_repository()`. Build a compact tree, detect language/package signals, suggest common commands, and mark large scans as truncated.

- [x] **Step 4: Verify scanner tests pass**

Run: `python -m pytest -q`
Expected: scanner tests pass.

### Task 2: Markdown Generator

**Files:**
- Test: `tests/test_generator.py`
- Create: `repo_onboarding_bot/generator.py`

- [x] **Step 1: Write failing generator tests**

Tests build a `RepoProfile` and assert the report includes `# Onboarding`, `## Quick Start`, setup commands, `## Repository Map`, and the first-contribution checklist.

- [x] **Step 2: Implement generator**

Render a Markdown guide with at-a-glance metadata, quick-start commands, repository map, key files, and first contributions.

- [x] **Step 3: Verify generator tests pass**

Run: `python -m pytest -q`
Expected: generator tests pass.

### Task 3: CLI

**Files:**
- Test: `tests/test_cli.py`
- Create: `repo_onboarding_bot/cli.py`

- [x] **Step 1: Write failing CLI test**

Test calls `main([repo_path, "--output", output_path])` and expects a written Markdown file.

- [x] **Step 2: Implement CLI**

Use `argparse` with `path`, `--output`, `--max-files`, `--max-depth`, and `--include-hidden`. Print to stdout when output is `-`.

- [x] **Step 3: Verify CLI tests pass**

Run: `python -m pytest -q`
Expected: all tests pass.

### Task 4: Publishable Project Shell

**Files:**
- Create: `pyproject.toml`
- Create: `README.md`
- Create: `.github/workflows/ci.yml`
- Create: `.gitignore`
- Create: `LICENSE`
- Create: `examples/ONBOARDING.md`

- [x] **Step 1: Add package metadata and console script**

Expose `repo-onboarding-bot = repo_onboarding_bot.cli:main`.

- [x] **Step 2: Add README and example**

Document install, usage, detected signals, tests, and roadmap. Generate an example onboarding guide from this repository.

- [x] **Step 3: Add CI**

Run tests on Python 3.10, 3.11, and 3.12.

### Task 5: Verification and Publish

**Files:**
- All project files

- [ ] **Step 1: Run full test suite**

Run: `python -m pytest -q`
Expected: all tests pass.

- [ ] **Step 2: Check git diff**

Run: `git status --short` and inspect created files.

- [ ] **Step 3: Commit**

Run: `git add -A` then `git commit -m "feat: add repo onboarding bot"`.

- [ ] **Step 4: Push**

Run: `git push -u origin main`.
