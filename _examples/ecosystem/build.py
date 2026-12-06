#!/usr/bin/env python3
"""Builds projects/ecosystem/index.html, the map of how the Divengine projects relate.

Every project and every relation of the page is in the tables below, and nowhere else: the
map (an SVG), the list of relations with their sources and the data ecosystem.js reads are
all made from them. A relation is one of four kinds:

  dependency    declared in a published release (composer.json, pyproject.toml)
  integration   one project works with another without requiring it as a package
  combination   projects that can be used together, as their own documentation says
  development   on a main branch only, or planned: not in any release yet

Each relation names its source: a file at a release tag or at a fixed commit, never a
moving branch. When a release or a main branch changes, check the relation again and
update CHECKED.

    python3 _examples/ecosystem/build.py

It stops if a line of the map crosses a project it does not join, or if page.html holds an
unknown marker.
"""
import html
import json
import math
import re
from pathlib import Path

here = Path(__file__).resolve().parent
site = here.parent.parent

CHECKED = "6 December 2026"
GH = "https://github.com/divengine"

TURBODOO_MAIN = "6944bb5dbe52f01f3d510e3c219e7299f165260b"  # 5 Dec 2026
TURBOPS_MAIN = "0e6e883aa0051a7fa9e671f55d2a99c0b7fca896"   # 3 Dec 2026
MATRIX_MAIN = "9eb6db870d54e21be230ba0b453eb104279f1690"    # 7 Jan 2026

# id: name, what it is, status (the catalog's labels), release, page or repository, x, y, note
W, H = 150, 50
NODES = {
    "turbodoo": ("turbodoo", "IDE for Odoo", "active", "v0.1.0", "../turbodoo/", 110, 80,
                 "Its release, v0.1.0, is built on Textual alone. Its main branch is built on TurboFrame "
                 "v0.3.0, which no release of turbodoo includes yet. Some of its files are adapted from "
                 "divide; it does not depend on divide."),
    "divide": ("divide", "IDE for generators", "active", "v0.12.0", "../divide/", 420, 80,
               "Built on TurboFrame. It renders with the Div of your project, runs Runner's Flows with "
               "Runner's own command line and has Dialector built in."),
    "dialector": ("Dialector", "Dialect creator", "preview", "no release", "../dialector/", 720, 80,
                  "A web app that creates Div dialects. divide has its own Dialector (Tools > Dialector)."),
    "studio": ("Divengine Studio", "Engineering context platform", "early", "no release", "https://divengine.com", 935, 80,
               "A self-hosted platform on Drupal 11, in development. Its main branch requires no other "
               "Divengine project. How it relates to the rest will be studied in a later iteration, so "
               "the map draws no line to it yet."),
    "turboframe": ("TurboFrame", "Terminal app framework", "active", "v0.3.0", "../turboframe/", 110, 250,
                   "The framework divide is built on. turbodoo's main branch and Turbops' plans use it too."),
    "runner": ("Runner", "Flow engine", "active", "v0.3.0", "../runner/", 330, 260,
               "Runs Flows written in YAML. It requires only PHP."),
    "div": ("Div", "Template engine", "active", "v6.1.4", "../div/", 600, 260,
            "Requires Functions. divide renders with it; Dialector creates its dialects."),
    "matrix": ("Matrix", "Spreadsheet logic", "released", "v1.3.0", "../matrix/", 530, 560,
               "Release 1.3.0 requires only PHP. Its main branch adds Functions. Its README says it works "
               "with Div, Ways, Nodes, AjaxMap and ORM, none of which it requires."),
    "turbops": ("Turbops", "Infrastructure workspace", "early", "planning", f"{GH}/turbops", 110, 420,
                "Planned: nothing manages a server yet. Its windows will use TurboFrame."),
    "functions": ("Functions", "Utility functions", "released", "v1.0.1", "../functions/", 820, 400,
                  "Requires only PHP. Div requires it; Matrix's main branch too, and Ways uses it in its tests."),
    "nodes": ("Nodes", "File-based database", "released", "v2.0.0", "../nodes/", 150, 560,
              "Requires only PHP. divide's documentation names it as a library a generator may use."),
    "ways": ("Ways", "Routing and control", "active", "v2.5.0", "../ways/", 330, 560,
             "Requires only PHP (Functions only for its own tests). divide's documentation names it as a "
             "library a generator may use."),
    "orm": ("ORM", "Object mapping", "released", "v1.0.0", "../orm/", 730, 560,
            "Requires PHP with PDO."),
    "ajaxmap": ("AjaxMap", "PHP from JavaScript", "released", "v1.3.0", f"{GH}/ajaxmap", 910, 560,
                "Version 1.3.0 evaluates what the browser sends (unserialize and eval on the server, eval "
                "in the browser): have it reviewed for security before using it in production."),
    "pyvault": ("pyvault", "Code knowledge graph", "released", "v1.0.3", "../pyvault/", 95, 690,
                "A Python tool that works on its own."),
    "laze": ("Laze", "Lazy values", "released", "v1.1.1", "../laze/", 265, 690,
             "Requires only PHP."),
    "enum": ("Enum", "Class-based enums", "released", "v1.0.2", "../enum/", 435, 690,
             "Requires only PHP."),
    "mirror": ("Mirror", "Remote classes", "preview", "no release", f"{GH}/mirror", 605, 690,
               "Requires only PHP. No release yet."),
    "csmapper": ("C# Mapper", "Code generator", "preview", "no release", f"{GH}/csmapper", 775, 690,
                 "A C# command line tool that works on its own. No release yet."),
    "nodered": ("PHP Function", "Node-RED node", "early", "experimental", f"{GH}/node-red-contrib-php-function", 945, 690,
                "PHP Function for Node-RED: experimental, works on its own."),
}

STATUS = {"active": "Active", "released": "Released", "preview": "No release yet", "early": "In development"}

KINDS = {
    "dependency": ("Dependency", "Declared in a published release: one project requires the other."),
    "integration": ("Integration", "Works with the other project, without requiring it as a package."),
    "combination": ("Combination", "Can be used together, as the projects' own documentation says."),
    "development": ("In development", "Only on a main branch, or planned: in no release yet."),
}

# from, to, kind, what it is, source text, source link, bend of the line (0 is straight)
EDGES = [
    ("divide", "turboframe", "dependency", "is built on TurboFrame v0.3.0",
     "divide v0.12.0, pyproject.toml: turboframe @ v0.3.0", f"{GH}/divide/blob/v0.12.0/pyproject.toml", 0),
    ("div", "functions", "dependency", "requires Functions 1.x",
     "Div v6.1.4, composer.json: divengine/functions ^1.0", f"{GH}/div/blob/v6.1.4/composer.json", 0),
    ("divide", "div", "integration", "renders and checks templates with the Div installed in your project",
     "divide v0.12.0, README: rendering needs php and Div in your project", f"{GH}/divide/blob/v0.12.0/README.md", 0),
    ("divide", "runner", "integration", "runs Flows with Runner's own command line (Runner 0.2), and simulates them (Runner 0.3)",
     "divide v0.12.0, README: Runner Flows", f"{GH}/divide/blob/v0.12.0/README.md", 0),
    ("divide", "dialector", "integration", "has Dialector built in: Tools > Dialector, validated by Div",
     "divide v0.12.0, README: Your own dialects", f"{GH}/divide/blob/v0.12.0/README.md", 0),
    ("dialector", "div", "integration", "creates the dialects Div reads",
     "Div v6.1.4, README: dialects, linked to Dialector", f"{GH}/div/blob/v6.1.4/README.md", 0),
    ("runner", "div", "combination", "and Div make a generator: a Runner Flow orders the stages and Div renders the code",
     "divide v0.12.0, examples/generator: requires Div ^6.1 and Runner ^0.3", f"{GH}/divide/tree/v0.12.0/examples/generator", 0),
    ("div", "nodes", "combination", "can be combined with Nodes in a generator, to keep its data; divide's documentation leaves that role undecided",
     "divide v0.12.0, README", f"{GH}/divide/blob/v0.12.0/README.md", 0),
    ("div", "ways", "combination", "can be combined with Ways in a generator, for control points and rules; divide's documentation leaves that role undecided",
     "divide v0.12.0, README", f"{GH}/divide/blob/v0.12.0/README.md", 0),
    ("matrix", "div", "combination", "works with Div, says its README",
     "Matrix v1.3.0, README", f"{GH}/matrix/blob/v1.3.0/README.md", 0),
    ("matrix", "ways", "combination", "works with Ways, says its README",
     "Matrix v1.3.0, README", f"{GH}/matrix/blob/v1.3.0/README.md", 0),
    ("matrix", "nodes", "combination", "works with Nodes, says its README",
     "Matrix v1.3.0, README", f"{GH}/matrix/blob/v1.3.0/README.md", -90),
    ("matrix", "orm", "combination", "works with ORM, says its README",
     "Matrix v1.3.0, README", f"{GH}/matrix/blob/v1.3.0/README.md", 0),
    ("matrix", "ajaxmap", "combination", "works with AjaxMap, says its README (mind AjaxMap's security warning)",
     "Matrix v1.3.0, README", f"{GH}/matrix/blob/v1.3.0/README.md", 90),
    ("turbodoo", "turboframe", "development", "'s main branch is built on TurboFrame v0.3.0; its release v0.1.0 is not",
     "turbodoo main (5 Dec), pyproject.toml: turboframe @ 8d0a3a4, the commit of v0.3.0",
     f"{GH}/turbodoo/blob/{TURBODOO_MAIN}/pyproject.toml", 0),
    ("turbops", "turboframe", "development", "'s windows are planned on TurboFrame: its optional tui extra pins v0.2.1",
     "Turbops main (3 Dec), pyproject.toml: turboframe @ 75dbdee, the commit of v0.2.1",
     f"{GH}/turbops/blob/{TURBOPS_MAIN}/pyproject.toml", 0),
    ("matrix", "functions", "development", "'s main branch requires Functions 1.x; its release 1.3.0 does not",
     "Matrix main (7 Jan), composer.json: divengine/functions ^1.0", f"{GH}/matrix/blob/{MATRIX_MAIN}/composer.json", 0),
]


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def sentence(a: str, what: str) -> str:
    """The relation as a sentence that starts with the project's name."""
    return NODES[a][0] + ("" if what.startswith("'") else " ") + what


def box(n: str):
    x, y = NODES[n][5], NODES[n][6]
    return x - W / 2, y - H / 2, x + W / 2, y + H / 2


def clip(cx, cy, tx, ty):
    """Where the line from a node's centre towards (tx, ty) leaves the node, plus a gap."""
    dx, dy = tx - cx, ty - cy
    s = min((W / 2 + 6) / abs(dx) if dx else math.inf, (H / 2 + 6) / abs(dy) if dy else math.inf)
    return cx + dx * s, cy + dy * s


def curve(a: str, b: str, bend: float):
    ax, ay, bx, by = NODES[a][5], NODES[a][6], NODES[b][5], NODES[b][6]
    mx, my = (ax + bx) / 2, (ay + by) / 2
    length = math.hypot(bx - ax, by - ay)
    qx, qy = mx - (by - ay) / length * bend, my + (bx - ax) / length * bend
    x1, y1 = clip(ax, ay, qx, qy)
    x2, y2 = clip(bx, by, qx, qy)
    return (x1, y1), (qx, qy), (x2, y2)


def point(p0, q, p1, t):
    return tuple((1 - t) ** 2 * p0[i] + 2 * (1 - t) * t * q[i] + t * t * p1[i] for i in (0, 1))


def check_crossings():
    for a, b, kind, *_rest, bend in EDGES:
        p0, q, p1 = curve(a, b, bend)
        for n in NODES:
            if n in (a, b):
                continue
            x1, y1, x2, y2 = box(n)
            for i in range(1, 100):
                x, y = point(p0, q, p1, i / 100)
                if x1 - 4 < x < x2 + 4 and y1 - 4 < y < y2 + 4:
                    raise SystemExit(f"the line {a} - {b} crosses {n}: change its bend or move a project")


def svg() -> str:
    out = []
    out.append('<svg class="eco-svg" viewBox="0 0 1040 740" role="group" aria-labelledby="map-title map-hint">')
    out.append('<defs>')
    for kind in KINDS:
        out.append(f'<marker id="arrow-{kind}" class="eco-arrow eco-arrow--{kind}" viewBox="0 0 10 10" refX="8" refY="5" '
                   'markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" /></marker>')
    out.append('</defs>')
    out.append('<text class="eco-band" x="20" y="636">Each of these works on its own</text>')
    out.append('<line class="eco-band-line" x1="20" y1="648" x2="1020" y2="648" />')
    out.append('<g class="eco-edges">')
    for i, (a, b, kind, what, _src, _url, bend) in enumerate(EDGES):
        p0, q, p1 = curve(a, b, bend)
        d = f"M{p0[0]:.1f} {p0[1]:.1f} Q{q[0]:.1f} {q[1]:.1f} {p1[0]:.1f} {p1[1]:.1f}"
        marker = '' if kind == "combination" else f' marker-end="url(#arrow-{kind})"'
        out.append(f'<path class="eco-edge eco-edge--{kind}" d="{d}" data-from="{a}" data-to="{b}" data-kind="{kind}"'
                   f' style="--i: {i}"{marker}><title>{esc(sentence(a, what))}</title></path>')
    out.append('</g>')
    out.append('<g class="eco-nodes">')
    for i, (n, (name, kind, status, release, _url, x, y, _note)) in enumerate(NODES.items()):
        label = f"{name}, {kind}, {STATUS[status].lower()}, {release}"
        out.append(f'<g class="eco-node eco-node--{status}" data-node="{n}" transform="translate({x - W / 2:.0f} {y - H / 2:.0f})"'
                   f' style="--i: {i}" tabindex="0" role="button" aria-pressed="false" aria-label="{esc(label)}">')
        out.append(f'<rect width="{W}" height="{H}" rx="12" />')
        out.append(f'<text class="eco-name" x="14" y="22">{esc(name)}</text>')
        out.append(f'<text class="eco-meta" x="14" y="39">{esc(release)}</text>')
        out.append('</g>')
    out.append('</g>')
    out.append('</svg>')
    return "\n".join(out)


def relations() -> str:
    out = []
    for kind, (title, meaning) in KINDS.items():
        edges = [e for e in EDGES if e[2] == kind]
        out.append(f'<div class="eco-rel eco-rel--{kind}" data-reveal>')
        out.append(f'<h3><span class="eco-swatch eco-swatch--{kind}" aria-hidden="true"></span>{title} '
                   f'<span class="eco-count">{len(edges)}</span></h3>')
        out.append(f'<p>{meaning}</p>')
        out.append('<ul>')
        for a, _b, _k, what, src, url, _bend in edges:
            out.append(f'<li>{esc(sentence(a, what))}. '
                       f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(src)}</a></li>')
        out.append('</ul>')
        out.append('</div>')
    return "\n".join(out)


def data() -> str:
    nodes = {n: {"name": v[0], "kind": v[1], "status": v[2], "statusLabel": STATUS[v[2]], "release": v[3],
                 "url": v[4], "note": v[7]} for n, v in NODES.items()}
    edges = [{"from": a, "to": b, "kind": k, "sentence": sentence(a, w), "source": s, "url": u}
             for a, b, k, w, s, u, _ in EDGES]
    kinds = {k: v[0] for k, v in KINDS.items()}
    text = json.dumps({"nodes": nodes, "edges": edges, "kinds": kinds}, ensure_ascii=False, separators=(",", ":"))
    return text.replace("</", "<\\/")


def build() -> None:
    check_crossings()
    counts = {k: sum(1 for e in EDGES if e[2] == k) for k in KINDS}
    values = {"map": svg(), "relations": relations(), "data": data(), "checked": CHECKED,
              "projects": str(len(NODES)), "edges": str(len(EDGES)),
              **{f"count:{k}": str(v) for k, v in counts.items()}}

    def marker(m: re.Match) -> str:
        if m.group(1) not in values:
            raise SystemExit(f"unknown marker {m.group(0)}")
        return values[m.group(1)]

    page = re.sub(r"\{\{([a-z]+(?::[a-z]+)?)\}\}", marker, (here / "page.html").read_text(encoding="utf-8"))
    target = site / "projects" / "ecosystem" / "index.html"
    target.parent.mkdir(exist_ok=True)
    target.write_text(page, encoding="utf-8")
    print(target.relative_to(site), len(NODES), "projects,", len(EDGES), "relations")


if __name__ == "__main__":
    build()
