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

On small screens the page shows, instead of the map, one project at a time (see cards()): a
card per project with its relations by kind, each linking to the related project's card.

It also writes the "In the ecosystem" block of every project page of the site (see connect()):
its relations from the same tables, a link that opens the map with the project chosen
(../ecosystem/?project=<id>#map) and the guided tours it takes part in.

It stops if a line of the map crosses a project it does not join, if page.html holds an
unknown marker, or if a project page lacks its block's markers.
"""
import html
import json
import math
import re
from pathlib import Path

here = Path(__file__).resolve().parent
site = here.parent.parent

CHECKED = "21 December 2026"
GH = "https://github.com/divengine"

MATRIX_MAIN = "9eb6db870d54e21be230ba0b453eb104279f1690"    # 7 Jan 2026

# id: name, what it is, status (the catalog's labels), release, page or repository, x, y, note
W, H = 150, 50
NODES = {
    "turbodoo": ("turbodoo", "IDE for Odoo", "active", "v0.4.0", "../turbodoo/", 110, 80,
                 "Its release, v0.4.0, is built on TurboFrame v0.7.0, whose console runs its Odoo shell. "
                 "Some of its files are adapted from "
                 "divide; it does not depend on divide."),
    "divide": ("divide", "IDE for generators", "active", "v0.17.0", "../divide/", 420, 80,
               "The IDE of the Divengine ecosystem, built on TurboFrame. It renders with the Div of your project, "
               "runs Runner's Flows with Runner's own command line, reads and debugs Ways projects, views and edits "
               "Nodes databases and has Dialector built in."),
    "dialector": ("Dialector", "Dialect creator", "preview", "no release", "../dialector/", 720, 80,
                  "A web app that creates Div dialects. divide has its own Dialector (Tools > Dialector)."),
    "studio": ("Divengine Studio", "Engineering context platform", "early", "no release", "../studio/", 935, 80,
               "A self-hosted platform on Drupal 11, in development. Its main branch requires no other "
               "Divengine project. How it relates to the rest will be studied in a later iteration, so "
               "the map draws no line to it yet."),
    "turboframe": ("TurboFrame", "Terminal app framework", "active", "v0.8.1", "../turboframe/", 110, 250,
                   "The framework divide, turbodoo and Turbops are built on."),
    "runner": ("Runner", "Flow engine", "active", "v0.3.0", "../runner/", 330, 260,
               "Runs Flows written in YAML. It requires only PHP."),
    "div": ("Div", "Template engine", "active", "v6.1.4", "../div/", 600, 260,
            "Requires Functions. divide renders with it; Dialector creates its dialects."),
    "matrix": ("Matrix", "Spreadsheet logic", "released", "v1.3.0", "../matrix/", 530, 560,
               "Release 1.3.0 requires only PHP. Its main branch adds Functions. Its README says it works "
               "with Div, Ways, Nodes, AjaxMap and ORM, none of which it requires."),
    "turbops": ("Turbops", "Infrastructure workspace", "early", "v0.0.8", "../turbops/", 110, 420,
                "Early: a list of servers, each opened in a TurboFrame console over SSH, local consoles, a "
                "health panel, saved commands and an audit record."),
    "functions": ("Functions", "Utility functions", "released", "v1.0.1", "../functions/", 820, 400,
                  "Requires only PHP. Div requires it; Matrix's main branch too, and Ways uses it in its tests."),
    "nodes": ("Nodes", "File-based database", "released", "v3.0.1", "../nodes/", 150, 560,
              "Requires only PHP. divide shows and edits its databases, shows its objects in the debugger and helps to write its calls."),
    "ways": ("Ways", "Routing and control", "active", "v2.6.1", "../ways/", 330, 560,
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
    ("divide", "turboframe", "dependency", "is built on TurboFrame v0.8.2",
     "divide v0.17.0, pyproject.toml: turboframe @ v0.8.2", f"{GH}/divide/blob/v0.17.0/pyproject.toml", 0),
    ("div", "functions", "dependency", "requires Functions 1.x",
     "Div v6.1.4, composer.json: divengine/functions ^1.0", f"{GH}/div/blob/v6.1.4/composer.json", 0),
    ("divide", "div", "integration", "renders and checks templates with the Div installed in your project",
     "divide v0.17.0, README: rendering needs php and Div in your project", f"{GH}/divide/blob/v0.17.0/README.md", 0),
    ("divide", "runner", "integration", "runs Flows with Runner's own command line (Runner 0.2), and simulates them (Runner 0.3)",
     "divide v0.17.0, README: Runner Flows", f"{GH}/divide/blob/v0.17.0/README.md", 0),
    ("divide", "dialector", "integration", "has Dialector built in: Tools > Dialector, validated by Div",
     "divide v0.17.0, README: Your own dialects", f"{GH}/divide/blob/v0.17.0/README.md", 0),
    ("dialector", "div", "integration", "creates the dialects Div reads",
     "Div v6.1.4, README: dialects, linked to Dialector", f"{GH}/div/blob/v6.1.4/README.md", 0),
    ("runner", "div", "combination", "and Div make a generator: a Runner Flow orders the stages and Div renders the code",
     "divide v0.17.0, examples/generator: requires Div ^6.1 and Runner ^0.3", f"{GH}/divide/tree/v0.17.0/examples/generator", 0),
    ("div", "nodes", "combination", "can be combined with Nodes in a project, to keep its data",
     "divide v0.17.0, README", f"{GH}/divide/blob/v0.17.0/README.md", 0),
    ("divide", "nodes", "integration", "shows and edits a project's Nodes databases from their files and draws their relations (Tools > Nodes), helps write its calls in the PHP editor, and shows its objects in the debugger (Debug > Divengine libraries)",
     "divide v0.17.0, release note", f"{GH}/divide/blob/v0.17.0/releases/0.17.0.md", -200),
    ("div", "ways", "combination", "can be combined with Ways in a project, for control points and rules",
     "divide v0.17.0, README", f"{GH}/divide/blob/v0.17.0/README.md", 0),
    ("divide", "ways", "integration", "reads a project's ways from its code (Tools > Ways) and shows what Ways registered in its debugger (Debug > Divengine libraries)",
     "divide v0.15.0, release note", f"{GH}/divide/blob/v0.15.0/releases/0.15.0.md", -60),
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
    ("turbodoo", "turboframe", "dependency", "is built on TurboFrame v0.7.0 and its console",
     "turbodoo v0.4.0, pyproject.toml: turboframe[lsp,web,console] @ 1757c01, the commit of v0.7.0",
     f"{GH}/turbodoo/blob/v0.4.0/pyproject.toml", 0),
    ("turbops", "turboframe", "dependency", "is built on TurboFrame v0.7.0 and its console",
     "Turbops v0.0.8, pyproject.toml: turboframe[console] @ 1757c01, the commit of v0.7.0",
     f"{GH}/turbops/blob/v0.0.8/pyproject.toml", 0),
    ("matrix", "functions", "development", "'s main branch requires Functions 1.x; its release 1.3.0 does not",
     "Matrix main (7 Jan), composer.json: divengine/functions ^1.0", f"{GH}/matrix/blob/{MATRIX_MAIN}/composer.json", 0),
]


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def sentence(a: str, what: str) -> str:
    """The relation as a sentence that starts with the project's name."""
    name = NODES[a][0]
    if what.startswith("'s ") and name.endswith("s"):
        what = "'" + what[2:]  # Turbops' windows, not Turbops's
    return name + ("" if what.startswith("'") else " ") + what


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

# Each project page of the site (projects/<id>/) has a block with its relations, a link that opens the
# map with the project chosen, and the guided tours it takes part in. build() rewrites the block, between
# START and END, in the page's source (_examples/<id>/page.html, when there is one) and in the built page,
# so the page's own generator does not need to run again.
TOURS = {
    "model-driven": ("Model-driven development", "A real generator with divide, Div, Runner and Dialector.",
                     ("divide", "div", "runner", "dialector")),
    "terminal-apps": ("Terminal applications with TurboFrame",
                      "divide, turbodoo and Turbops, each as far along as it really is.",
                      ("divide", "turboframe", "turbodoo", "turbops")),
}
# Projects without lines on the map because their relations have not been studied yet: they do not
# "work on their own", they are simply not drawn.
UNSTUDIED = {"studio": "Divengine Studio's main branch requires no other Divengine project. How it relates "
                       "to the rest will be studied later, so the map draws no line to it yet."}
START = "<!-- connect: written by _examples/ecosystem/build.py from its tables, edit them there -->"
END = "<!-- /connect -->"
# Said next to a project's name wherever a page lists it.
WARNINGS = {"ajaxmap": "needs a security review before production"}
# What a list of projects is called on a page, by kind, for the project that uses (0) and that is used (1).
NAMES = {("dependency", 0): "Requires", ("dependency", 1): "Required by",
         ("integration", 0): "Works with", ("integration", 1): "Works with",
         ("combination", 0): "Can be combined with", ("combination", 1): "Can be combined with"}


def connect(n: str) -> str:
    name = NODES[n][0]
    mine = [e for e in EDGES if n in (e[0], e[1])]
    pad = " " * 8
    rows = []
    for kind in ("dependency", "integration", "combination"):
        for side in (0, 1):
            others = []
            for e in mine:
                if e[2] == kind and e[side] == n:
                    o = e[1 - side]
                    if o not in others:
                        others.append(o)
            label = NAMES[(kind, side)]
            if not others:
                continue
            if rows and rows[-1][0] == label and rows[-1][1] == kind:
                rows[-1][2].extend(o for o in others if o not in rows[-1][2])
            else:
                rows.append((label, kind, others))
    out = [START,
           '<section class="pl-section" id="connect" aria-labelledby="connect-title">',
           '  <div class="pl-connect" data-reveal>',
           '    <div class="pl-connect-text">',
           '      <p class="eyebrow">In the ecosystem</p>',
           f'      <h2 id="connect-title">How {esc(name)} connects</h2>']
    if rows:
        out.append('      <dl class="pl-connect-list">')
        for label, kind, others in rows:
            links = []
            for o in others:
                url = NODES[o][4]
                ext = "" if url.startswith("../") else ' target="_blank" rel="noopener"'
                warn = f" ({WARNINGS[o]})" if o in WARNINGS else ""
                links.append(f'<a href="{esc(url)}"{ext}>{esc(NODES[o][0])}</a>{warn}')
            out.append(f'        <div><dt><span class="eco-swatch eco-swatch--{kind}" aria-hidden="true"></span>'
                       f'{label}</dt><dd>{", ".join(links)}</dd></div>')
        out.append('      </dl>')
    dev = [e for e in mine if e[2] == "development"]
    if dev:
        out.append('      <ul class="pl-connect-dev">')
        for a, _b, _k, what, *_ in dev:
            out.append(f'        <li><span class="eco-swatch eco-swatch--development" aria-hidden="true"></span>'
                       f'<span>{html.escape(sentence(a, what), quote=False)}.</span></li>')
        out.append('      </ul>')
    if not mine and n in UNSTUDIED:
        out.append(f'      <p>{esc(UNSTUDIED[n])}</p>')
    elif not mine:
        out.append(f'      <p>{esc(name)} works on its own: it requires no other Divengine project, and none requires it.</p>')
    out += ['    </div>',
            '    <div class="pl-connect-links">',
            f'      <a class="button button-primary" href="../ecosystem/?project={n}#map">See {esc(name)} on the map</a>']
    for slug, (title, text, members) in TOURS.items():
        if n in members:
            out += [f'      <a class="pl-cat-item pl-cat-item--page" href="../ecosystem/{slug}/">',
                    '        <span class="pl-cat-kind">Guided tour</span>',
                    f'        <strong>{esc(title)}</strong>',
                    f'        <span>{esc(text)}</span>',
                    '      </a>']
    out += ['    </div>', '  </div>', '</section>', END]
    return "\n".join(pad + line for line in out)


def write_connect() -> None:
    block = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    for n, v in NODES.items():
        if not v[4].startswith("../"):
            continue
        text = connect(n).strip()
        files = [here.parent / n / "page.html", here.parent / n / "pages" / "index.html",
                 site / "projects" / n / "index.html"]
        for f in files:
            if not f.exists():
                continue
            page = f.read_text(encoding="utf-8")
            if len(block.findall(page)) != 1:
                raise SystemExit(f"{f.relative_to(site)} needs one connect block, between {START} and {END}")
            f.write_text(block.sub(lambda m: text, page), encoding="utf-8")
            print(f.relative_to(site))


# Small screens get the map as one project at a time (.eco-mobile, styled in project.css and driven by
# ecosystem.js): a list of every project, then a card per project with its relations grouped by kind,
# each one linking to the related project's card. Without JavaScript every card is listed, one after the
# other, and the links jump between them.
def related(n: str):
    """The relations of a project, grouped as the pages show them: (label, kind, [(other, edge)])."""
    groups = []
    for kind in KINDS:
        for side in (0, 1):
            label = NAMES.get((kind, side), "In development")
            items = [(e[1 - side], e) for e in EDGES if e[2] == kind and e[side] == n]
            if not items:
                continue
            if groups and groups[-1][0] == label and groups[-1][1] == kind:
                groups[-1][2].extend(items)
            else:
                groups.append((label, kind, items))
    return groups


def cards() -> str:
    pad = " " * 14
    out = ['<div class="eco-mobile" id="projects" role="region" aria-labelledby="mobile-title">',
           '  <div class="eco-pick" id="eco-index">',
           '    <h3 id="mobile-title">One project at a time</h3>',
           '    <p class="eco-mobile-hint">Choose a project to see what it relates to, grouped by kind, and '
           'follow a relation to the project at its other end.</p>',
           '    <p class="eco-pick-field" hidden><label for="eco-pick">Project</label>',
           '      <select id="eco-pick">',
           '        <option value="">Choose a project</option>']
    for n, v in NODES.items():
        out.append(f'        <option value="{n}">{esc(v[0])} ({esc(v[1])})</option>')
    out += ['      </select></p>',
            '    <ul class="eco-index" aria-label="Every project">']
    for n, v in NODES.items():
        out.append(f'      <li><a class="eco-chip eco-chip--{v[2]}" href="#project-{n}" data-go="{n}">'
                   f'<strong>{esc(v[0])}</strong><span>{esc(v[1])}</span></a></li>')
    out += ['    </ul>', '  </div>', '  <div class="eco-cards">']
    for n, v in NODES.items():
        name, kind, status, release, url = v[0], v[1], v[2], v[3], v[4]
        out += [f'    <article class="eco-card" id="project-{n}" data-node="{n}" aria-labelledby="project-{n}-title">',
                f'      <p class="eco-panel-kind">{esc(kind)}</p>',
                f'      <h3 id="project-{n}-title" tabindex="-1">{esc(name)}</h3>',
                f'      <p class="eco-panel-meta"><span class="pl-status pl-status--{status}">{STATUS[status]}</span> {esc(release)}</p>',
                f'      <p>{esc(v[7])}</p>']
        groups = related(n)
        for label, k, items in groups:
            out += [f'      <div class="eco-card-group" data-kind="{k}">',
                    f'        <h4 class="eco-panel-head"><span class="eco-swatch eco-swatch--{k}" aria-hidden="true"></span>{label}</h4>',
                    '        <ul class="eco-card-list">']
            for o, (a, _b, _k, what, src, surl, _bend) in items:
                out.append(f'          <li><a class="eco-go" href="#project-{o}" data-go="{o}">{esc(NODES[o][0])}</a>'
                           f'<span>{html.escape(sentence(a, what), quote=False)}.</span> '
                           f'<a class="eco-source" href="{esc(surl)}" target="_blank" rel="noopener">{esc(src)}</a></li>')
            out += ['        </ul>', '      </div>']
        if groups:
            out.append('      <p class="eco-card-none" hidden>No relation of the kinds shown.</p>')
        else:
            out.append('      <p class="eco-card-none">No relation drawn.</p>')
        if url.startswith("../"):
            link = f'<a href="{esc(url)}">Discover {esc(name)}</a>'
        else:
            link = f'<a href="{esc(url)}" target="_blank" rel="noopener">Repository</a>'
        out += [f'      <p class="eco-card-links">{link} <a class="eco-back" href="#eco-index" data-go="">All projects</a></p>',
                '    </article>']
    out += ['  </div>', '</div>']
    return "\n".join(pad + line for line in out)


def build() -> None:
    check_crossings()
    counts = {k: sum(1 for e in EDGES if e[2] == k) for k in KINDS}
    values = {"map": svg(), "cards": cards(), "relations": relations(), "data": data(), "checked": CHECKED,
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
    write_connect()


if __name__ == "__main__":
    build()
