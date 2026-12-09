"""The frozen plugin launcher preserves Forms project preferences."""

import runpy
from pathlib import Path

from attune_forms import keyboard_mode_enabled, mcp_server

ENTRY = Path(__file__).resolve().parents[1] / "plugin/server/main.py"


def test_launcher_reads_the_host_project_preference(tmp_path, monkeypatch):
    plugin = tmp_path / "plugin"
    plugin.mkdir()
    project = tmp_path / "project with spaces"
    project.mkdir()
    (project / "attune-forms.config.json").write_text('{"keyboard_mode": true}', encoding="utf-8")
    monkeypatch.chdir(plugin)
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(project))
    monkeypatch.delenv("ATTUNE_FORMS_KEYBOARD_MODE", raising=False)
    monkeypatch.delenv("ATTUNE_KEYBOARD_MODE", raising=False)
    seen = []
    monkeypatch.setattr(
        mcp_server, "main", lambda: seen.append((Path.cwd(), keyboard_mode_enabled()))
    )

    runpy.run_path(str(ENTRY), run_name="__main__")

    assert seen == [(project.resolve(), True)]


def test_launcher_without_a_host_project_keeps_its_working_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
    seen = []
    monkeypatch.setattr(mcp_server, "main", lambda: seen.append(Path.cwd()))

    runpy.run_path(str(ENTRY), run_name="__main__")

    assert seen == [tmp_path.resolve()]
