#!/usr/bin/env python3
"""Runs the examples of a compact project page and builds the page.

A compact page (projects/<name>/) shows a few real examples of one library. Its folder
_examples/<name>/ holds:
  composer.json   requires divengine/<name> at one exact version
  examples/*.php  one script per example, each loading vendor/autoload.php
                  (a file they share, such as orm/connect.php, sits next to examples/)
  page.html       the page, with the markers below
A Python tool has requirements.txt instead (one line: package==version, or package @ the
URL of a release's wheel, for a tool that is not on PyPI), installed in
.venv/ (python3 -m venv .venv; .venv/bin/pip install -r requirements.txt), and its
examples are examples/*.sh, run by bash with .venv/bin first on the PATH.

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


PATH = "/usr/bin:/bin:/usr/local/bin"


def python_tool(folder: Path) -> bool:
    return (folder / "requirements.txt").exists()


def requirement(folder: Path) -> tuple[str, str]:
    """The package and version of requirements.txt: package==version, or package @ URL, the
    version then read from the wheel's file name (package-version-...whl, a #sha256= after it)."""
    line = (folder / "requirements.txt").read_text().strip()
    if " @ " in line:
        dist, url = line.split(" @ ")
        return dist, url.split("#")[0].rsplit("/", 1)[1].split("-")[1]
    dist, version = line.split("==")
    return dist, version


def pinned(folder: Path, name: str) -> str:
    if python_tool(folder):
        return requirement(folder)[1]
    return json.loads((folder / "composer.json").read_text())["require"][package(folder, name)]


def package(folder: Path, name: str) -> str:
    """divengine/<name>, or the one divengine package required, for a page about
    something that is not itself a package (dialector/ pins Div, the engine its dialects
    are for)."""
    require = json.loads((folder / "composer.json").read_text())["require"]
    if f"divengine/{name}" in require:
        return f"divengine/{name}"
    found = [p for p in require if p.startswith("divengine/")]
    if len(found) != 1:
        raise SystemExit(f"{folder}/composer.json must require divengine/{name} or one divengine package")
    return found[0]


def installed(folder: Path, name: str) -> str:
    if python_tool(folder):
        dist = requirement(folder)[0].replace("-", "_")
        found = sorted((folder / ".venv").glob(f"lib/python*/site-packages/{dist}-*.dist-info"))
        return found[0].name[len(dist) + 1:-len(".dist-info")] if found else "nothing"
    data = json.loads((folder / "vendor" / "composer" / "installed.json").read_text())
    return {p["name"]: p["version"] for p in data["packages"]}[package(folder, name)].lstrip("v")


def run(folder: Path, name: str) -> None:
    version = installed(folder, name)
    if version != pinned(folder, name):
        raise SystemExit(f"{name} {version} is installed, {pinned(folder, name)} is pinned: install it again")
    out = folder / "out"
    out.mkdir(exist_ok=True)
    if python_tool(folder):
        scripts = sorted((folder / "examples").glob("*.sh"))
        command, path = "bash", f"{folder / '.venv' / 'bin'}:{PATH}"
    else:
        scripts = sorted((folder / "examples").glob("*.php"))
        command, path = "php", PATH
    for script in scripts:
        r = subprocess.run([command, str(script.relative_to(folder))], cwd=folder,
                           capture_output=True, text=True, timeout=60, env={"PATH": path})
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
