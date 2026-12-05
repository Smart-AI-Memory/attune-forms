"""Authoring preview for stored form templates (spec R5.4).

Renders every stored template — cast with its ``example_slots`` (R5.3)
through :func:`~attune_forms.template_store.form_from_template` — into
ONE standalone HTML page via the PRODUCTION widget renderer,
:func:`~attune_forms.widget.form_to_widget_html`. Nothing is re-drawn
here: the page is the renderer's own output inside a small host shell
that supplies the design-system variables a live host would (light and
dark), plus a ``sendPrompt`` stub that prints the payload the widget
posts. A template edit is therefore seen exactly as users will see it —
the ratified preview discipline (a preview that duplicates render logic
drifts from the real surface and proves nothing).

Preview casts are NOT adoption signal: form telemetry is suppressed for
the duration of the render so the ``form_build`` meter keeps counting
real forms only.

Usage::

    python -m attune_forms.preview --open            # every template
    python -m attune_forms.preview session-contract  # named ones
    attune-forms-preview --out docs/preview.html     # console script

Copyright 2026 Smart-AI-Memory
Licensed under Apache 2.0
"""

from __future__ import annotations

import argparse
import html
import os
import sys
import webbrowser
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from pathlib import Path

from attune_forms.bridge import FormValidationError, form_from_dict
from attune_forms.models import FormSchema
from attune_forms.reference_form import REFERENCE_FORM
from attune_forms.template_store import (
    form_from_template,
    list_templates,
    template_example_slots,
)
from attune_forms.theme import host_palette_css, token
from attune_forms.widget import form_to_widget_html


@contextmanager
def _telemetry_off() -> Iterator[None]:
    """Suppress form telemetry while preview casts run (restored after)."""
    previous = os.environ.get("ATTUNE_FORMS_TELEMETRY")
    os.environ["ATTUNE_FORMS_TELEMETRY"] = "0"
    try:
        yield
    finally:
        if previous is None:
            del os.environ["ATTUNE_FORMS_TELEMETRY"]
        else:
            os.environ["ATTUNE_FORMS_TELEMETRY"] = previous


def _section(name: str, form: FormSchema, slots: dict[str, str], message: str) -> str:
    widget = form_to_widget_html(form, message)
    slot_rows = "".join(
        f"<li><code>{{{html.escape(k)}}}</code> = {html.escape(v)}</li>"
        for k, v in sorted(slots.items())
    )
    details = (
        f"<details><summary>Example values</summary><ul>{slot_rows}</ul></details>" if slots else ""
    )
    return (
        f'<section class="afp-section" id="tpl-{html.escape(name)}">\n'
        f'<div class="afp-widget">{widget}</div>\n'
        f'<div class="afp-tools">{details}'
        '<details class="afp-payload"><summary>Posted payload</summary>'
        "<pre data-payload>Submit the form to see its payload.</pre></details></div>\n"
        "</section>\n"
    )


def preview_page(
    names: Iterable[str] | None = None, *, message: str = "", include_reference: bool = False
) -> str:
    """Return one standalone HTML page previewing the stored templates.

    Args:
        names: Template names to include (default: every stored template,
            in :func:`list_templates` order).
        message: Optional prompt rendered above each form, as an agent
            would pass it.
        include_reference: Also render the package example covering every control type.

    Raises:
        FormValidationError: An unknown name, a template without
            ``example_slots``, or a cast that fails validation — every
            problem listed, exactly as the MCP tools would report it.
    """
    selected = list(names) if names is not None else list_templates()
    if not selected and not include_reference:
        raise FormValidationError(["no templates to preview"])
    with _telemetry_off():
        parts = []
        for name in selected:
            slots = template_example_slots(name)
            parts.append(_section(name, form_from_template(name, slots), slots, message))
        if include_reference:
            selected.append("all-controls")
            parts.append(_section("all-controls", form_from_dict(REFERENCE_FORM), {}, message))
        sections = "".join(parts)
    nav = "".join(
        f'<li><a href="#tpl-{html.escape(n)}"><code>{html.escape(n)}</code></a></li>'
        for n in selected
    )
    navigation = f'<nav aria-label="Forms"><ul>{nav}</ul></nav>' if len(selected) > 1 else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Attune Forms preview</title>
<style>
:root {{ color-scheme:light; {host_palette_css("light")} }}
:root[data-theme="dark"] {{ color-scheme:dark; {host_palette_css("dark")} }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ color-scheme:dark; {host_palette_css("dark")} }} }}
body {{ margin:0; font:1rem/1.5 {token("typography.body")}; color:var(--text-primary); background:var(--surface-1); }}
.afp-top {{ background:var(--surface-panel); border-bottom:1px solid var(--border); }}
.afp-bar,main {{ max-width:48rem; margin:auto; padding:0 clamp(1rem,4vw,2rem); }}
.afp-bar {{ display:flex; align-items:center; justify-content:space-between; gap:.75rem; min-height:4rem; }}
.afp-bar h1 {{ margin:0; font:700 1.125rem/1.25 {token("typography.heading")}; letter-spacing:-.02em; }}
.afp-theme {{ min-height:2.5rem; padding:.4rem .8rem; color:var(--text-primary); background:var(--surface-panel);
  font-family:inherit; font-size:.875rem; font-weight:600; cursor:pointer; border:1px solid var(--border); border-radius:.5rem; }}
.afp-theme:hover {{ border-color:var(--primary); }}
main {{ padding-top:1.25rem; }}
nav ul {{ display:flex; gap:.5rem 1rem; flex-wrap:wrap; list-style:none; padding:0; margin:0 0 1.25rem; }}
a {{ color:var(--primary); text-underline-offset:.22em; }}
code,pre {{ font-family:{token("typography.mono")}; }}
.afp-section {{ margin:0 0 2rem; scroll-margin:1rem; }}
.afp-widget {{ border-radius:{token("radius.panel")}; box-shadow:0 4px 16px rgb(11 28 48 / 7%); }}
.afp-tools {{ margin:.75rem .25rem 0; font-size:.875rem; color:var(--text-muted); }}
.afp-tools details {{ margin:.35rem 0; }}
summary {{ width:fit-content; cursor:pointer; }}
.afp-tools ul {{ margin:.4rem 0; }}
.afp-payload pre {{ white-space:pre-wrap; overflow-wrap:anywhere; padding:.75rem; color:var(--text-primary);
  background:var(--surface-2); border:1px solid var(--border); border-radius:.5rem; }}
:is(a,summary,.afp-theme):focus-visible {{ outline:3px solid var(--focus-ring); outline-offset:2px; }}
</style>
</head>
<body>
<header class="afp-top"><div class="afp-bar">
<h1>Attune Forms preview</h1>
<button type="button" class="afp-theme" id="afp-theme">Switch theme</button>
</div></header>
<main>{navigation}
{sections}</main>
<script>
(function () {{
  var root = document.documentElement;
  var themeButton = document.getElementById("afp-theme");
  var scheme = window.matchMedia("(prefers-color-scheme: dark)");
  function isDark() {{
    return root.dataset.theme ? root.dataset.theme === "dark" : scheme.matches;
  }}
  function updateThemeButton() {{
    themeButton.textContent = isDark() ? "Use light theme" : "Use dark theme";
  }}
  themeButton.addEventListener("click", function () {{
    root.dataset.theme = isDark() ? "light" : "dark";
    updateThemeButton();
  }});
  scheme.addEventListener("change", updateThemeButton);
  updateThemeButton();
  // The widget posts its answers through the host's global sendPrompt;
  // here it lands in the nearest section's payload pane instead.
  window.sendPrompt = function (text) {{
    var active = document.activeElement;
    var section = active && active.closest ? active.closest(".afp-section") : null;
    var pane = (section || document).querySelector("[data-payload]");
    if (pane) {{ pane.textContent = text; pane.closest("details").open = true; }}
  }};
}})();
</script>
</body>
</html>
"""


def write_preview(path: str | os.PathLike[str], names: Iterable[str] | None = None) -> Path:
    """Write :func:`preview_page` to ``path`` and return the resolved path.

    The path must end in ``.html`` and its parent must be an existing
    directory (no directory creation, no other suffixes — the only thing
    this writes is the preview page).
    """
    target = Path(path).expanduser().resolve()
    if target.suffix.lower() != ".html":
        raise ValueError(f"preview path must end in .html: {target}")
    if not target.parent.is_dir():
        raise ValueError(f"preview directory does not exist: {target.parent}")
    if target.exists() and not target.is_file():
        raise ValueError(f"preview path is not a file: {target}")
    target.write_text(preview_page(names), encoding="utf-8")
    return target


def main(argv: list[str] | None = None) -> int:
    """Console-script entry point (``attune-forms-preview``)."""
    parser = argparse.ArgumentParser(
        prog="attune-forms-preview",
        description="Render stored form templates through the production widget renderer.",
    )
    parser.add_argument("names", nargs="*", help="template names (default: all)")
    parser.add_argument("--out", default="attune-forms-preview.html", help="output .html path")
    parser.add_argument("--open", action="store_true", help="open the page in a browser")
    parser.add_argument("--list", action="store_true", help="list stored templates and exit")
    args = parser.parse_args(argv)
    if args.list:
        print("\n".join(list_templates()))
        return 0
    try:
        target = write_preview(args.out, args.names or None)
    except (FormValidationError, ValueError, OSError) as exc:
        problems = getattr(exc, "problems", [str(exc)])
        print("preview failed:\n  " + "\n  ".join(problems), file=sys.stderr)
        return 1
    print(target)
    if args.open:
        webbrowser.open(target.as_uri())
    return 0


if __name__ == "__main__":
    sys.exit(main())
