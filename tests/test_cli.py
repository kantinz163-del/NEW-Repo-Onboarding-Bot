from repo_onboarding_bot.cli import main


def test_cli_writes_onboarding_file(tmp_path):
    (tmp_path / "pyproject.toml").write_text("[project]\nname = \"demo\"\n", encoding="utf-8")
    output = tmp_path / "ONBOARDING.md"

    exit_code = main([str(tmp_path), "--output", str(output)])

    assert exit_code == 0
    assert output.exists()
    assert "# Onboarding:" in output.read_text(encoding="utf-8")
