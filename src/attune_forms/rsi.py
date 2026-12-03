"""Capture a baseline and review successive renders of the Attune Forms gallery."""

from __future__ import annotations

import argparse
import html
import shutil
import sys
import tempfile
import webbrowser
from pathlib import Path
from urllib.parse import quote

from attune_forms.bridge import FormValidationError
from attune_forms.preview import preview_page
from attune_forms.tokens import token


def _review_page(number: int, images: list[str], note: str) -> str:
    prefix = "../" if number else ""
    title = f"Round {number}" if number else "Baseline"
    references = []
    for name in images:
        url = f"{prefix}references/{quote(name)}"
        label = html.escape(name.split("-", 1)[1])
        references.append(f'<a href="{url}"><img src="{url}" alt="">{label}</a>')

    def gallery(label: str, url: str) -> str:
        return (
            f'<section><h2><a href="{url}">{label}</a></h2>'
            f'<iframe src="{url}" title="{label}"></iframe></section>'
        )

    panels = gallery("Baseline preview", prefix + "preview.html")
    previous = ""
    if number:
        panels += gallery("Current preview", "preview.html")
        prior = "../index.html" if number == 1 else f"../round-{number - 1:03d}/index.html"
        previous = f'<p><a href="{prior}">Previous review</a></p>'
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Attune Forms visual review</title>
<style>
:root {{color-scheme:light dark;font:100%/1.5 {token("typography.body")};
color:light-dark({token("color.light.neutral_text")},{token("color.dark.neutral_text")});
background:light-dark({token("color.light.surface")},{token("color.dark.surface")});
--line:light-dark({token("color.light.border")},{token("color.dark.border")})}}
a {{color:light-dark({token("color.light.action")},{token("color.dark.action")});text-underline-offset:.2em}}
a:focus-visible {{outline:2px solid currentColor;outline-offset:3px}}
h1,h2 {{font-family:{token("typography.heading")}}}
body {{max-width:100rem;margin:auto;padding:clamp(1rem,3vw,3rem)}}
h1,h2,p {{margin:.5rem 0}} h2 {{font-size:1.15rem}}
.refs,.panels {{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,28rem),1fr))}}
.refs {{grid-template-columns:repeat(auto-fill,minmax(min(100%,15rem),1fr))}}
.refs a {{overflow-wrap:anywhere}}
.refs img {{border:1px solid var(--line);border-radius:{token("radius.control")};box-sizing:border-box;display:block;max-width:100%;height:8rem;object-fit:contain;object-position:left}}
iframe {{width:100%;height:65vh;box-sizing:border-box;border:1px solid var(--line);border-radius:{token("radius.panel")}}}
.note {{white-space:pre-wrap;overflow-wrap:anywhere}}
</style>
<main><h1>Attune Forms visual review · {title}</h1>
{f'<p class="note">{html.escape(note)}</p>' if note else ""}{previous}
<h2>Reference screenshots</h2><div class="refs">{"".join(references)}</div>
<p>Compare spacing, typography, controls, and selected states in light and dark mode.
Open a preview at full width, then at a narrow width. Tab through the controls and submit an example.</p>
<div class="panels">{panels}</div></main></html>
"""


def _capture(args: argparse.Namespace) -> Path:
    root = args.directory.expanduser().resolve()
    note = getattr(args, "note", "")
    if args.action == "start":
        if root.exists():
            raise ValueError(f"choose a new review directory: {root}")
        for path in args.reference:
            if not path.is_file() or path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
                raise ValueError(f"expected a PNG, JPEG, or WebP reference screenshot: {path}")
        number, target = 0, root
    else:
        if not (root / "preview.html").is_file() or not (root / "references").is_dir():
            raise ValueError(f"start a baseline in a new review directory first: {root}")
        if not note.strip():
            raise ValueError("describe the visual finding and the change in --note")
        number = 1
        while (root / f"round-{number:03d}").exists():
            number += 1
        target = root / f"round-{number:03d}"

    # Publish a complete round in one rename. A failed render or competing run
    # leaves the baseline and all completed rounds intact.
    with tempfile.TemporaryDirectory(dir=target.parent) as scratch:
        stage = Path(scratch) / "capture"
        stage.mkdir()
        if number == 0:
            refs = stage / "references"
            refs.mkdir()
            for i, path in enumerate(args.reference, 1):
                shutil.copyfile(path, refs / f"{i:03d}-{path.name}")
        else:
            refs = root / "references"
        images = sorted(path.name for path in refs.iterdir() if path.is_file() and "-" in path.name)
        (stage / "preview.html").write_text(preview_page(include_reference=True), encoding="utf-8")
        (stage / "index.html").write_text(_review_page(number, images, note), encoding="utf-8")
        stage.rename(target)
    return target / "index.html"


def main(argv: list[str] | None = None) -> int:
    """Run a local, repeatable visual review with the production form renderer."""
    parser = argparse.ArgumentParser(prog="attune-forms-rsi", description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    start = actions.add_parser("start", help="capture a baseline before editing")
    start.add_argument(
        "--reference",
        type=Path,
        action="append",
        required=True,
        help="Attune reference screenshot (PNG, JPEG, or WebP); repeat for each image",
    )
    iterate = actions.add_parser("iterate", help="capture the current preview after an edit")
    iterate.add_argument("--note", required=True, help="describe the visual finding and the change")
    for action in (start, iterate):
        action.add_argument("directory", type=Path, help="review directory")
        action.add_argument("--open", action="store_true", help="open the review in your browser")
    args = parser.parse_args(argv)
    try:
        page = _capture(args)
    except (FormValidationError, ValueError, OSError) as exc:
        print(f"visual review failed: {exc}", file=sys.stderr)
        return 1
    print(page)
    if args.open:
        webbrowser.open(page.as_uri())
    return 0


if __name__ == "__main__":
    sys.exit(main())
