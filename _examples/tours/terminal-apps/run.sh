#!/usr/bin/env bash
# What projects/ecosystem/terminal-apps/ quotes, taken from each project at a release tag or a fixed commit:
# TurboFrame's Hello example, and how divide, turbodoo and Turbops declare TurboFrame (or do not).
# Writes out/. Needs curl and python3.
#
#     bash _examples/tours/terminal-apps/run.sh
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
out="$here/out"
mkdir -p "$out"
raw() { curl -sSfL "https://raw.githubusercontent.com/divengine/$1/$2/$3"; }

# TurboFrame v0.5.3's README: the code block under "Hello, desktop".
raw turboframe v0.5.3 README.md | python3 -c '
import sys, re
text = sys.stdin.read()
block = re.search(r"## Hello, desktop\n.*?```python\n(.*?)```", text, re.S)
sys.stdout.write(block.group(1))' > "$out/hello.py"

# The runtime dependencies each pyproject.toml declares, one per line.
deps() {
  raw "$1" "$2" pyproject.toml | python3 -c '
import sys, tomllib
p = tomllib.loads(sys.stdin.read())["project"]
for d in p.get("dependencies", []): print(d)
for extra, ds in p.get("optional-dependencies", {}).items():
    if extra == "tui":
        for d in ds: print(f"[{extra}] {d}")'
}
deps divide v0.12.0 > "$out/divide-v0.12.0.txt"
deps turbodoo v0.4.0 > "$out/turbodoo-v0.4.0.txt"
deps turbops v0.0.3 > "$out/turbops-v0.0.3.txt"
wc -l "$out"/*.txt "$out/hello.py" | tail -1
