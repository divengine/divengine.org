#!/usr/bin/env python3
"""Builds projects/div/index.html from page.html, the templates and Div's real output.

    php _examples/div/render.php PATH/TO/vendor/autoload.php > _examples/div/out/version.txt
    python3 _examples/div/build.py

Markers in page.html: {{model}}, {{version}}, {{tpl:NAME}} (templates/NAME.tpl),
{{out:NAME}} (out/NAME.txt), {{file:PATH}}. Text is HTML-escaped and the trailing
newline dropped; a marker with nothing behind it stops the build.
"""
import html
import re
from pathlib import Path

here = Path(__file__).resolve().parent
site = here.parent.parent


def text(path: Path) -> str:
    return html.escape(path.read_text(encoding="utf-8").rstrip("\n"), quote=False)


version = (here / "out" / "version.txt").read_text().split()[-1]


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
    raise SystemExit(f"unknown marker {m.group(0)}")


page = re.sub(r"\{\{([a-z]+(?::[\w./-]+)?)\}\}", marker, (here / "page.html").read_text(encoding="utf-8"))
out = site / "projects" / "div" / "index.html"
out.parent.mkdir(exist_ok=True)
out.write_text(page, encoding="utf-8")
print(out.relative_to(site), "Div", version)
