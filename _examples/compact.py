#!/usr/bin/env python3
"""Runs the examples of a compact project page and builds the page.

A compact page (projects/<name>/) shows a few real examples of one library. Its folder
_examples/<name>/ holds:
  composer.json   requires divengine/<name> at one exact version
  examples/*.php  one script per example, each loading vendor/autoload.php
                  (a file they share, such as orm/connect.php, sits next to examples/)
  page.html       the page, with the markers below

    python3 _examples/compact.py run <name>     runs every example, saves out/<example>.txt
    python3 _examples/compact.py build <name>   writes projects/<name>/index.html

run stops if vendor/ holds another version than composer.json pins, or if an example
exits with an error or writes to stderr. build stops on an unknown marker, a missing
file, or out/ made with another version. Markers in page.html:
  {{version}}     the version that ran
  {{file:PATH}}   a file of the folder, such as examples/lazy.php
  {{out:NAME}}    what examples/NAME.php printed
Text is HTML-escaped and the trailing newline dropped. Code blocks with data-lang are
highlighted by highlight.py. A new page starts as a copy of _examples/laze/page.html:
hero with a .pl-seq illustration, example cards (.pl-mech), install, links.
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

examples = Path(__file__).resolve().parent
site = examples.parent
sys.path.insert(0, str(examples))
import highlight  # noqa: E402


def pinned(folder: Path, name: str) -> str:
    return json.loads((folder / "composer.json").read_text())["require"][f"divengine/{name}"]


def run(folder: Path, name: str) -> None:
    installed = json.loads((folder / "vendor" / "composer" / "installed.json").read_text())
    version = {p["name"]: p["version"] for p in installed["packages"]}[f"divengine/{name}"].lstrip("v")
    if version != pinned(folder, name):
        raise SystemExit(f"vendor/ has {name} {version}, composer.json pins {pinned(folder, name)}: run composer install")
    out = folder / "out"
    out.mkdir(exist_ok=True)
    scripts = sorted((folder / "examples").glob("*.php"))
    for script in scripts:
        r = subprocess.run(["php", str(script.relative_to(folder))], cwd=folder,
                           capture_output=True, text=True, timeout=60, env={"PATH": "/usr/bin:/bin:/usr/local/bin"})
        if r.returncode or r.stderr:
            raise SystemExit(f"{script.name} failed: {r.stderr or r.returncode}")
        (out / f"{script.stem}.txt").write_text(r.stdout)
    (out / "version.txt").write_text(version + "\n")
    print(name, version, "-", len(scripts), "examples")


def build(folder: Path, name: str) -> None:
    out = folder / "out"
    version = (out / "version.txt").read_text().strip()
    if version != pinned(folder, name):
        raise SystemExit(f"out/ was made with {name} {version}, composer.json pins {pinned(folder, name)}: run it again")

    def esc(s: str) -> str:
        return html.escape(s.rstrip("\n"), quote=False)

    def marker(m: re.Match) -> str:
        kind, _, arg = m.group(1).partition(":")
        if kind == "version":
            return version
        if kind == "file":
            return esc((folder / arg).read_text(encoding="utf-8"))
        if kind == "out":
            return esc((out / f"{arg}.txt").read_text(encoding="utf-8"))
        raise SystemExit(f"unknown marker {m.group(0)}")

    page = re.sub(r"\{\{([a-z]+(?::[\w./-]+)?)\}\}", marker, (folder / "page.html").read_text(encoding="utf-8"))
    page = highlight.apply(page)
    target = site / "projects" / name / "index.html"
    target.parent.mkdir(exist_ok=True)
    target.write_text(page, encoding="utf-8")
    print(target.relative_to(site), name, version)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("run", "build"):
        raise SystemExit(__doc__)
    action, name = sys.argv[1], sys.argv[2]
    folder = examples / name
    (run if action == "run" else build)(folder, name)
