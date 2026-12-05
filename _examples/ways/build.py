#!/usr/bin/env python3
"""Builds projects/ways/index.html from page.html, the example app and what run.py saved.

Run run.py first (see README.md). Markers in page.html:
  {{version}}      the Ways version that ran
  {{file:PATH}}    a file of this folder
  {{cli:N}}        the Nth command line of out/cli.json: "$ command" and what it printed
  {{http:N}}       the Nth request of out/http.json: "METHOD /path" and the body
  {{direct}}       out/direct.txt
  {{qcmd:N}}, {{qout:N}}  the quick start's Nth command and its output
Text is HTML-escaped and the trailing newline dropped. An unknown marker, a missing file,
or output made with another Ways version than composer.json pins stops the build.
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
out = here / "out"


def esc(s: str) -> str:
    return html.escape(s.rstrip("\n"), quote=False)


version = (out / "version.txt").read_text().strip()
pinned = json.loads((here / "composer.json").read_text())["require"]["divengine/ways"]
if version != pinned:
    raise SystemExit(f"out/ was made with Ways {version}, composer.json pins {pinned}: run run.py again")

cli = json.loads((out / "cli.json").read_text())
http = json.loads((out / "http.json").read_text())
quick = json.loads((out / "quickstart.json").read_text())


def marker(m: re.Match) -> str:
    kind, _, arg = m.group(1).partition(":")
    if kind == "version":
        return version
    if kind == "file":
        return esc((here / arg).read_text(encoding="utf-8"))
    if kind == "cli":
        run = cli[int(arg)]
        return esc(f"$ {run['cmd']}\n{run['out']}")
    if kind == "http":
        r = http[int(arg)]
        body = r["body"] if r["body"] else "(empty body: no control point matched)\n"
        return esc(f"{r['method']} {r['path']}  ->  {r['status']}\n{body}")
    if kind == "direct":
        return esc((out / "direct.txt").read_text())
    if kind == "qcmd":
        return esc(quick["cli"][int(arg)]["cmd"])
    if kind == "qout":
        return esc(quick["cli"][int(arg)]["out"])
    raise SystemExit(f"unknown marker {m.group(0)}")


page = re.sub(r"\{\{([a-z]+(?::[\w./-]+)?)\}\}", marker, (here / "page.html").read_text(encoding="utf-8"))
page = highlight.apply(page)
target = site / "projects" / "ways" / "index.html"
target.parent.mkdir(exist_ok=True)
target.write_text(page, encoding="utf-8")
print(target.relative_to(site), "Ways", version)
