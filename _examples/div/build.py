#!/usr/bin/env python3
"""Builds projects/div/index.html from page.html, the templates and Div's real output.

Run render.php and trace.php first (see README.md). Markers in page.html:
{{model}}, {{version}}, {{tpl:NAME}} (templates/NAME.tpl), {{out:NAME}} (out/NAME.txt),
{{file:PATH}}, {{trace:N}} (the Nth state of the main engine in out/meta-trace.json). Text is HTML-escaped and the trailing
newline dropped. An unknown marker, a missing file, or output made with another Div
version than composer.json pins stops the build.
"""
import html
import json
import re
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
import highlight  # noqa: E402  (_examples/highlight.py)
site = here.parent.parent


def text(path: Path) -> str:
    return html.escape(path.read_text(encoding="utf-8").rstrip("\n"), quote=False)


version = (here / "out" / "version.txt").read_text().strip()
pinned = json.loads((here / "composer.json").read_text())["require"]["divengine/div"]
if version != pinned:
    raise SystemExit(f"out/ was made with Div {version}, composer.json pins {pinned}: run render.php and trace.php again")

trace = json.loads((here / "out" / "meta-trace.json").read_text(encoding="utf-8"))
states = [s["src"] for s in trace["states"]]  # trace.php leaves out Div's internal placeholder step
if len(states) != 3 or states[-1] != trace["output"] or states[0] != (here / "templates" / "meta.tpl").read_text():
    raise SystemExit("meta-trace.json does not show template, intermediate state, result: check trace.php")


def marker(m: re.Match) -> str:
    kind, _, name = m.group(1).partition(":")
    if kind == "version":
        return version
    if kind == "model":
        return text(here / "model.json")
    if kind == "tpl":
        return text(here / "templates" / f"{name}.tpl")
    if kind == "out":
        return text(here / "out" / f"{name}.txt")
    if kind == "file":
        return text(here / name)
    if kind == "trace":
        return html.escape(states[int(name)].rstrip("\n"), quote=False)
    raise SystemExit(f"unknown marker {m.group(0)}")


page = re.sub(r"\{\{([a-z]+(?::[\w./-]+)?)\}\}", marker, (here / "page.html").read_text(encoding="utf-8"))
page = highlight.apply(page)
out = site / "projects" / "div" / "index.html"
out.parent.mkdir(exist_ok=True)
out.write_text(page, encoding="utf-8")
print(out.relative_to(site), "Div", version)
