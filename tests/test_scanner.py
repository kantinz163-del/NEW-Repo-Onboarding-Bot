import json

from repo_onboarding_bot.scanner import scan_repository


def test_scan_repository_builds_profile_and_ignores_noise(tmp_path):
    (tmp_path / "pyproject.toml").write_text("[project]\nname = \"demo\"\n", encoding="utf-8")
    (tmp_path / "package.json").write_text(
        json.dumps({"scripts": {"dev": "vite", "test": "vitest run"}}),
        encoding="utf-8",
    )
    (tmp_path / "README.md").write_text("# Demo\n", encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "app.py").write_text("print('hi')\n", encoding="utf-8")
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "config").write_text("[core]\n", encoding="utf-8")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "leftpad.js").write_text("", encoding="utf-8")

    profile = scan_repository(tmp_path, max_files=25, max_depth=4)

    assert profile.name == tmp_path.name
    assert "Python" in profile.languages
    assert "JavaScript/TypeScript" in profile.languages
    assert "README.md" in profile.important_files
    assert "pyproject.toml" in profile.package_files
    assert "package.json" in profile.package_files
    assert any(command.command == "python -m pytest" for command in profile.commands)
    assert any(command.command == "npm run dev" for command in profile.commands)
    assert any(command.command == "npm test" for command in profile.commands)
    assert any("src/" in line for line in profile.tree)
    assert any("app.py" in line for line in profile.tree)
    assert all(".git" not in line for line in profile.tree)
    assert all("node_modules" not in line for line in profile.tree)


def test_scan_repository_marks_large_trees_as_truncated(tmp_path):
    for index in range(6):
        (tmp_path / f"file_{index}.py").write_text("print('x')\n", encoding="utf-8")

    profile = scan_repository(tmp_path, max_files=3, max_depth=3)

    assert profile.total_files == 3
    assert profile.truncated is True


def test_scan_repository_keeps_root_files_when_directory_depth_is_truncated(tmp_path):
    (tmp_path / "deep").mkdir()
    (tmp_path / "deep" / "nested").mkdir()
    (tmp_path / "README.md").write_text("# Demo\n", encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text("[project]\nname = \"demo\"\n", encoding="utf-8")

    profile = scan_repository(tmp_path, max_files=10, max_depth=1)

    assert profile.truncated is True
    assert "README.md" in profile.important_files
    assert "pyproject.toml" in profile.package_files
    assert any("README.md" in line for line in profile.tree)
