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

# TurboFrame v0.3.0's README: the code block under "Hello, desktop".
raw turboframe v0.3.0 README.md | python3 -c '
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
deps turbodoo v0.1.0 > "$out/turbodoo-v0.1.0.txt"
deps turbodoo 6944bb5dbe52f01f3d510e3c219e7299f165260b > "$out/turbodoo-main.txt"
deps turbops 0e6e883aa0051a7fa9e671f55d2a99c0b7fca896 > "$out/turbops-main.txt"
wc -l "$out"/*.txt "$out/hello.py" | tail -1
