#!/usr/bin/env python3
"""Runs every Runner example of projects/runner/ with the Runner that composer.json pins.

    cd _examples/runner && composer install && python3 run.py && python3 build.py

Each example runs in a fresh copy under work/ (not kept), through Runner's own command
line, one PHP process per run, as a reader would run it. What the page needs goes to out/:
the commands, their output and exit codes, and the events of each trace. Paths, times and
the PHP version are left out, so out/ is the same on every machine and every run.
"""
import json
import shutil
import subprocess
from pathlib import Path

here = Path(__file__).resolve().parent
vendor = here / "vendor"
work = here / "work"
out = here / "out"
cli = ["php", str(vendor / "divengine/runner/bin/run.php")]

installed = json.loads((vendor / "composer/installed.json").read_text())
version = next(p["version"] for p in installed["packages"] if p["name"] == "divengine/runner").lstrip("v")
pinned = json.loads((here / "composer.json").read_text())["require"]["divengine/runner"]
if version != pinned:
    raise SystemExit(f"vendor/ has Runner {version}, composer.json pins {pinned}: run composer install")

shutil.rmtree(work, ignore_errors=True)
out.mkdir(exist_ok=True)


def copy(name: str) -> Path:
    dest = work / name
    shutil.copytree(here / name, dest)
    (dest / "vendor").symlink_to(vendor)
    return dest


def run(cwd: Path, args: list[str]) -> dict:
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    if p.returncode not in (0, 3):
        raise SystemExit(f"{' '.join(args)} failed ({p.returncode}):\n{p.stderr}")
    return {"stdout": p.stdout, "exit": p.returncode}


def segment(trace_file: Path) -> dict:
    t = json.loads(trace_file.read_text())
    return {"mode": t["mode"], "result": t["result"], "events": t["events"]}


# 1. The order example: two runs, two processes; the context is saved in between.
d = copy("order")
(d / "input.json").write_text(json.dumps({"items": [{"price": 10, "qty": 2}, {"price": 5, "qty": 1}]}) + "\n")
runs = [
    run(d, cli + ["flows/order.yml", "--context", "input.json", "--root", "functions",
                  "--save-context", "state.json", "--trace", "trace-1.json"]),
    run(d, cli + ["flows/order.yml", "--context", "state.json", "--save-context", "state.json",
                  "--trace", "trace-2.json"]),
]
order = {"runs": runs, "segments": [segment(d / "trace-1.json"), segment(d / "trace-2.json")],
         "receipt": json.loads((d / "state.json").read_text())["receipt"]}
(out / "order.json").write_text(json.dumps(order, indent=1) + "\n")

# 2. The simulation example: doubles instead of functions, two processes, a session file.
d = copy("simulation")
runs = [
    run(d, cli + ["flows/invoice.yml", "--simulate", "doubles.json", "--context", "context.json",
                  "--session", "session.json", "--trace", "trace-1.json"]),
    run(d, cli + ["flows/invoice.yml", "--simulate", "doubles.json", "--session", "session.json",
                  "--trace", "trace-2.json"]),
]
segments = [segment(d / "trace-1.json"), segment(d / "trace-2.json")]
for n, seg in enumerate(segments, 1):
    expected = json.loads((d / "expected" / f"segment-{n}.json").read_text())
    if seg["events"] != expected["events"] or seg["result"] != expected["result"]:
        raise SystemExit(f"simulation segment {n} differs from Runner's own expected/segment-{n}.json")
written = sorted(p.name for p in d.iterdir() if p.suffix == ".log")
sim = {"runs": runs, "segments": segments, "logs_written": written}
(out / "simulation.json").write_text(json.dumps(sim, indent=1) + "\n")

# 3. The quick start: the commands of quickstart/commands.txt, one after the other.
d = copy("quickstart")
steps = []
for line in (here / "quickstart/commands.txt").read_text().splitlines():
    r = subprocess.run(line, shell=True, cwd=d, capture_output=True, text=True)
    steps.append({"command": line, "stdout": r.stdout, "exit": r.returncode})
(out / "quickstart.json").write_text(json.dumps(steps, indent=1) + "\n")

(out / "version.txt").write_text(version + "\n")
shutil.rmtree(work)
print("Runner", version)
