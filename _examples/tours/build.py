#!/usr/bin/env python3
"""Builds the guided tours of the ecosystem: projects/ecosystem/<name>/index.html.

A tour's folder, _examples/tours/<name>/, holds page.html and what it quotes. Markers:
  {{file:PATH}}         a file of the folder, such as out/model.json
  {{lines:PATH:A-B}}    lines A to B of it, counted from 1
Text is HTML-escaped and the trailing newline dropped; code blocks with data-lang are
highlighted by ../highlight.py. Real runs are made by the folder's run.sh, which writes out/.

    python3 _examples/tours/build.py model-driven
    python3 _examples/tours/build.py terminal-apps

The steps of a tour (.tour-step) name the parts of its diagram they light up (data-parts)
and the links that carry something (data-links); projects/ecosystem/tour.js plays them.
It stops on an unknown marker, a missing file, or a step that names a part or link the
diagram does not have.
"""
import html
import re
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
site = here.parent.parent
sys.path.insert(0, str(here.parent))
import highlight  # noqa: E402


def build(name: str) -> None:
    folder = here / name

    def esc(s: str) -> str:
        return html.escape(s.rstrip("\n"), quote=False)

    def marker(m: re.Match) -> str:
        kind, _, arg = m.group(1).partition(":")
        if kind == "file":
            return esc((folder / arg).read_text(encoding="utf-8"))
        if kind == "lines":
            path, _, span = arg.rpartition(":")
            a, b = (int(n) for n in span.split("-"))
            lines = (folder / path).read_text(encoding="utf-8").splitlines()
            if b > len(lines):
                raise SystemExit(f"{path} has {len(lines)} lines, not {b}")
            return esc("\n".join(lines[a - 1:b]))
        raise SystemExit(f"unknown marker {m.group(0)}")

    page = re.sub(r"\{\{([a-z]+:[\w./:-]+)\}\}", marker, (folder / "page.html").read_text(encoding="utf-8"))
    if "{{" in page:
        raise SystemExit("a marker was left: " + page[page.index("{{"):][:40])
    parts = set(re.findall(r'data-part="([\w-]+)"', page))
    links = set(re.findall(r'data-link="([\w-]+)"', page))
    for kind, known in (("parts", parts), ("links", links)):
        for used in re.findall(rf'data-{kind}="([\w -]*)"', page):
            for item in used.split():
                if item not in known:
                    raise SystemExit(f"a step names {kind[:-1]} {item!r}, which the diagram does not have")
    page = highlight.apply(page)
    target = site / "projects" / "ecosystem" / name / "index.html"
    target.parent.mkdir(exist_ok=True)
    target.write_text(page, encoding="utf-8")
    print(target.relative_to(site))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    build(sys.argv[1])
