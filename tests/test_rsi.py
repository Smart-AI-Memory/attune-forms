"""The visual review command retains its baseline and evidence across rounds."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import attune_forms.rsi as rsi


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "attune_forms.rsi", *map(str, args)],
        env={**os.environ, "PYTHONPATH": str(Path(rsi.__file__).resolve().parents[1])},
        capture_output=True,
        text=True,
        check=True,
    )


def test_cli_reviews_production_renders_and_preserves_the_baseline(tmp_path):
    reference = tmp_path / "light & dark.png"
    reference.write_bytes(b"reference snapshot")
    review = tmp_path / "review"
    start = run_cli("start", review, "--reference", reference)
    baseline = (review / "preview.html").read_bytes()
    assert b'id="tpl-session-contract"' in baseline
    assert b'id="tpl-all-controls"' in baseline
    assert b"prefers-color-scheme" in baseline
    assert Path(start.stdout.strip()) == review / "index.html"
    assert "light%20%26%20dark.png" in (review / "index.html").read_text()
    reference.unlink()

    for n in (1, 2):
        result = run_cli("iterate", review, "--note", f"  Revise focus <{n}>  ")
        page = Path(result.stdout.strip())
        assert page == review / f"round-{n:03d}" / "index.html"
        assert f"  Revise focus &lt;{n}&gt;  " in page.read_text()
        assert "../preview.html" in page.read_text()
        assert (page.parent / "preview.html").is_file()
    assert "../round-001/index.html" in page.read_text()
    assert (review / "preview.html").read_bytes() == baseline
    assert (review / "references" / "001-light & dark.png").read_bytes() == b"reference snapshot"


def test_failures_preserve_review_and_allow_retry(tmp_path, monkeypatch):
    review = tmp_path / "review"
    missing = tmp_path / "missing.png"
    assert rsi.main(["start", str(review), "--reference", str(missing)]) == 1
    assert not review.exists()
    assert rsi.main(["iterate", str(review), "--note", "Update spacing"]) == 1
    missing.write_bytes(b"example")
    assert rsi.main(["start", str(review), "--reference", str(missing)]) == 0
    assert rsi.main(["start", str(review), "--reference", str(missing)]) == 1
    assert rsi.main(["iterate", str(review), "--note", "  "]) == 1

    def fail(**kwargs):
        raise OSError("render interrupted")

    with monkeypatch.context() as patch:
        patch.setattr(rsi, "preview_page", fail)
        assert rsi.main(["iterate", str(review), "--note", "Check spacing"]) == 1
    assert not (review / "round-001").exists()
    opened = []
    monkeypatch.setattr(rsi.webbrowser, "open", opened.append)
    assert rsi.main(["iterate", str(review), "--note", "Check spacing", "--open"]) == 0
    assert opened == [(review / "round-001" / "index.html").as_uri()]
