"""The release version and public overview stay synchronized.

pyproject.toml is the source of truth; the plugin manifest and the
marketplace manifest and MCP launcher must match it exactly. The README must present
the current version in its public ``What's new`` heading.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib  # pytest's TOML reader on Python 3.10

ROOT = Path(__file__).resolve().parents[1]


def _pyproject_version() -> str:
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^version = "([^"]+)"$', text, flags=re.MULTILINE)
    assert match, "pyproject.toml has no version line"
    return match.group(1)


def test_plugin_manifest_matches_pyproject() -> None:
    plugin = json.loads((ROOT / "plugin/.claude-plugin/plugin.json").read_text(encoding="utf-8"))
    assert plugin["version"] == _pyproject_version()


def test_plugin_mcp_launcher_pins_release_version() -> None:
    config = json.loads((ROOT / "plugin/.mcp.json").read_text(encoding="utf-8"))
    server = config["mcpServers"]["attune-forms"]
    project_arg = "${CLAUDE_PLUGIN_ROOT}"
    assert server == {
        "command": "uv",
        "args": [
            "run",
            "--directory",
            project_arg,
            "--project",
            project_arg,
            "--frozen",
            "--isolated",
            "--no-dev",
            "--no-build",
            "--no-config",
            "--no-python-downloads",
            f"{project_arg}/server/main.py",
        ],
    }
    project = ROOT / "plugin"
    entry = (project / "server/main.py").read_text(encoding="utf-8")
    assert "# /// script" not in entry
    manifest = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))
    assert "build-system" not in manifest
    version = _pyproject_version()
    assert manifest["project"]["dependencies"] == [f"attune-forms[mcp]=={version}"]

    lock = tomllib.loads((project / "uv.lock").read_text(encoding="utf-8"))
    assert lock["requires-python"] == manifest["project"]["requires-python"]
    (forms,) = [package for package in lock["package"] if package["name"] == "attune-forms"]
    assert forms["version"] == version
    for package in lock["package"]:
        if package["name"] == manifest["project"]["name"]:
            continue
        assert package["source"] == {"registry": "https://pypi.org/simple"}
        assert package["wheels"], package["name"]
        for wheel in package["wheels"]:
            assert re.fullmatch(r"sha256:[0-9a-f]{64}", wheel["hash"]), wheel["url"]


def test_marketplace_manifest_matches_pyproject() -> None:
    market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    version = _pyproject_version()
    assert market["metadata"]["version"] == version
    assert all(p["version"] == version for p in market["plugins"])


def test_readme_whats_new_matches_pyproject() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert f"## What's new in {_pyproject_version()}" in readme


def test_readme_pinned_examples_match_pyproject() -> None:
    """The pinned-install examples must name the current version.

    A pin is a hand-maintained claim, and hand-maintained claims rot: a
    README showing `==0.14.0` after 0.16.0 ships teaches a reader to pin
    the wrong release. Every `attune-forms...==X.Y.Z` in the README moves
    with pyproject, which the release prep already touches.
    """
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    version = _pyproject_version()
    pins = re.findall(r"attune-forms(?:\[mcp\])?==([0-9][^'\"\s]*)", readme)

    assert pins, "the README documents no pinned install"
    stale = sorted({pin for pin in pins if pin != version})
    assert not stale, f"README pins {stale}; pyproject says {version}"
