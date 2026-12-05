#!/usr/bin/env python3
"""Builds projects/runner/index.html from page.html, the flows and out/ (made by run.py).

Markers in page.html:
  {{version}}             the Runner version that made out/
  {{file:PATH}}           a file of this folder, as text
  {{player:NAME}}         the trace player of out/NAME.json, with the lanes of its flow
  {{cmd:NAME:N}}          the Nth command of out/NAME.json (quick start)
  {{stdout:NAME:N}}       what it printed
Text is HTML-escaped. An unknown marker, a missing file, or out/ made with another
Runner version than composer.json pins stops the build.
"""
import html
import json
import re
import sys
from pathlib import Path

import yaml

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
import highlight  # noqa: E402  (_examples/highlight.py)
site = here.parent.parent
esc = lambda s: html.escape(s, quote=True)

version = (here / "out" / "version.txt").read_text().strip()
pinned = json.loads((here / "composer.json").read_text())["require"]["divengine/runner"]
if version != pinned:
    raise SystemExit(f"out/ was made with Runner {version}, composer.json pins {pinned}: run run.py again")

FLOWS = {"order": "order/flows/order.yml", "simulation": "simulation/flows/invoice.yml"}


def plain(v):
    """A value as the page shows it: what the trace hid says so."""
    if isinstance(v, dict) and v.get("$type") == "redacted":
        return "(hidden by the trace)"
    if isinstance(v, dict):
        return {k: plain(x) for k, x in v.items()}
    if isinstance(v, list):
        return [plain(x) for x in v]
    return v


def value(v) -> str:
    return json.dumps(plain(v), ensure_ascii=False)


def does(step: dict) -> str:
    parts = []
    for key in ("condition", "context", "call", "activity", "jump", "pause"):
        if key in step:
            parts.append(key if key in ("context", "pause") else f"{key} {step[key]}")
    return ", ".join(parts)


def player(name: str) -> str:
    flow = yaml.safe_load((here / FLOWS[name]).read_text())
    steps = {b: list(v["steps"]) for b, v in flow["blocks"].items()}
    data = json.loads((here / "out" / f"{name}.json").read_text())
    simulated = name == "simulation"

    def node(block, index=None, step=None):
        step = step or (steps[block][index - 1] if index else steps[block][0])
        return f"{block}.{step}"

    rows = []  # (kind, node or "", text, context)
    for n, (seg, run) in enumerate(zip(data["segments"], data["runs"]), 1):
        context = dict(seg["events"][0]["context"])
        doubled = False
        for e in seg["events"]:
            t = e["type"]
            here_node = node(e["block"], step=e["step"]) if "step" in e else ""
            text = None
            if t == "run.start":
                text = (f"Run {n} starts, in a new PHP process, from the saved context." if e["resume"]
                        else f"Run {n} starts with the context you give it.")
            elif t == "block.enter":
                text = {"start": f"Enters block {e['block']}, the first block.",
                        "call": f"Enters block {e['block']}, called.",
                        "return": f"Back in block {e['block']}.",
                        "resume": f"Resumes in block {e['block']}, where it paused.",
                        "jump": f"Enters block {e['block']} again, by the jump."}.get(e["reason"])
                here_node = e["block"]
            elif t == "step.start":
                text = (f"Continues step {here_node}, after its call." if e["continuation"]
                        else f"Step {here_node} starts.")
            elif t == "step.skip" and e["reason"] == "before_checkpoint":
                text = f"Skips {here_node}: it ran before the pause."
            elif t == "double":
                doubled = True
            elif t == "condition":
                text = (f"Condition {e['function']} is true, so the step goes on." if e["result"]
                        else f"Condition {e['function']} is false, so the rest of the step is skipped.")
            elif t == "activity.end":
                for c in e.get("changes", []):
                    context[c["key"]] = c.get("after")
                kept = any(c["key"] == e["step"] for c in e.get("changes", []))
                text = f"Activity {e['function']} returns {value(e['result'])}" + (f", kept as {e['step']}." if kept else ".")
                if doubled:
                    text += " A test double gave this answer."
            elif t == "context.update":
                for c in e["changes"]:
                    context[c["key"]] = c.get("after")
                text = "The step sets " + ", ".join(f"{c['key']} = {value(c.get('after'))}" for c in e["changes"]) + "."
            elif t == "call":
                text = f"call {node(**e['target'])}: runs that block, then comes back here."
            elif t == "jump":
                text = f"jump {node(**e['target'])}: goes there and does not come back."
            elif t == "call.return":
                to = e["to"]
                text = f"Block {e['from']} ends. Back to {node(to['block'], to['index'])}."
                here_node = node(to["block"], to["index"])
            elif t == "pause":
                cp = e["checkpoint"]
                back = "; ".join(node(f["block"], f["step_index"]) for f in cp["flow_stack"])
                text = f"pause: the run stops here. Saved: where it is, and where to come back to ({back})."
            elif t == "run.end":
                context = dict(e["context"])
                text = f"Run {n} ends: {e['state']} (exit code {run['exit']})."
            if t not in ("double", "activity.start"):
                doubled = doubled and t == "double"
            if text:
                shown = plain(context)
                lines = [f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in shown.items()]
                rows.append((t, here_node, text, "{\n" + ",\n".join(lines) + "\n}"))

    lanes = []
    for b, block in flow["blocks"].items():
        cards = "".join(
            f'<li data-node="{esc(b)}.{esc(s)}"><b>{esc(s)}</b><small>{esc(does(v))}</small></li>'
            for s, v in block["steps"].items())
        entry = ' <span class="pl-lane-entry">entry</span>' if b == next(iter(flow["blocks"])) else ""
        lanes.append(f'<div class="pl-lane" data-block="{esc(b)}"><p>{esc(b)}{entry}</p><ol>{cards}</ol></div>')
    events = "".join(
        f'<li data-kind="{esc(k.split(".")[0])}" data-type="{esc(k)}" data-node="{esc(nd)}" data-context="{esc(ctx)}">'
        f'<span>{esc(k)}</span> {esc(tx)}</li>' for k, nd, tx, ctx in rows)
    return (f'<div class="pl-player" data-player>'
            f'<div class="pl-lanes" aria-hidden="true">{"".join(lanes)}</div>'
            f'<div class="pl-player-side">'
            f'<div class="pl-player-nav"><button class="slide-button" type="button" data-player-prev>Previous</button>'
            f'<p aria-live="polite" data-player-count></p>'
            f'<button class="slide-button" type="button" data-player-next>Next</button></div>'
            f'<ol class="pl-events">{events}</ol>'
            f'<figure class="pl-code pl-player-ctx"><figcaption>Context <span>after this event</span></figcaption><pre data-player-context></pre></figure>'
            f'</div></div>')


def marker(m: re.Match) -> str:
    kind, _, rest = m.group(1).partition(":")
    if kind == "version":
        return version
    if kind == "file":
        return esc((here / rest).read_text(encoding="utf-8").rstrip("\n"))
    if kind == "player":
        return player(rest)
    if kind in ("cmd", "stdout"):
        name, n = rest.split(":")
        item = json.loads((here / "out" / f"{name}.json").read_text())[int(n)]
        return esc(item["command"] if kind == "cmd" else item["stdout"].rstrip("\n"))
    raise SystemExit(f"unknown marker {m.group(0)}")


page = re.sub(r"\{\{([a-z]+(?::[\w./:-]+)?)\}\}", marker, (here / "page.html").read_text(encoding="utf-8"))
page = highlight.apply(page)
target = site / "projects" / "runner" / "index.html"
target.parent.mkdir(exist_ok=True)
target.write_text(page, encoding="utf-8")
print(target.relative_to(site), "Runner", version)
