#!/usr/bin/env python3
"""Runs the Ways example app the three ways the page shows, and saves what it printed.

Needs PHP and `composer install` in this folder (see README.md). Writes:
  out/cli.json     each command line run: the command and what it printed
  out/http.json    each HTTP request to PHP's built-in server: method, path, body
  out/direct.txt   what direct.php printed
  out/quickstart.json  the install section's index.php, from the command line and over HTTP
  out/version.txt  the Ways version that ran
Stops if the installed Ways is not the version composer.json pins, or if PHP
wrote anything to stderr.
"""
import json
import socket
import subprocess
import time
import urllib.request
from pathlib import Path

here = Path(__file__).resolve().parent
app = here / "app"
out = here / "out"

installed = json.loads((here / "vendor" / "composer" / "installed.json").read_text())
installed = {p["name"]: p["version"] for p in installed["packages"]}
version = installed["divengine/ways"].lstrip("v")
pinned = json.loads((here / "composer.json").read_text())["require"]["divengine/ways"]
if version != pinned:
    raise SystemExit(f"vendor/ has Ways {version}, composer.json pins {pinned}: run composer install")


def php(*args: str, cwd: Path = app) -> str:
    r = subprocess.run(["php", *args], cwd=cwd, capture_output=True, text=True, timeout=30)
    if r.returncode or r.stderr:
        raise SystemExit(f"php {' '.join(args)} failed: {r.stderr}")
    return r.stdout


CLI = ["hello Ada", "orders 42", "orders abc", "report", "admin login", "shop login",
       "invoice", "greeter", "greeter bye", "welcome"]
cli = [{"cmd": f"php cli.php {a}", "out": php("cli.php", *a.split())} for a in CLI]

def serve(folder: Path, script: str, requests: list) -> list:
    """Starts PHP's built-in server with script as the router and sends the requests."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    server = subprocess.Popen(["php", "-S", f"127.0.0.1:{port}", script], cwd=folder,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
                break
            except OSError:
                time.sleep(0.1)
        answers = []
        for method, path in requests:
            req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method=method,
                                         data=b"" if method == "POST" else None)
            with urllib.request.urlopen(req, timeout=10) as r:
                answers.append({"method": method, "path": path, "status": r.status, "body": r.read().decode()})
        return answers
    finally:
        server.terminate()
        server.wait(timeout=10)


http = serve(app, "index.php", [("GET", "/hello/Ada"), ("GET", "/report"), ("GET", "/contact"), ("POST", "/contact")])

quick = here / "quickstart"
quickstart = {
    "cli": [{"cmd": "php index.php hello Ada", "out": php("index.php", "hello", "Ada", cwd=quick)}],
    "http": serve(quick, "index.php", [("GET", "/hello/Ada")]),
}
if quickstart["http"][0]["body"] != quickstart["cli"][0]["out"]:
    raise SystemExit("the quick start answers differently over HTTP and on the command line")

out.mkdir(exist_ok=True)
(out / "cli.json").write_text(json.dumps(cli, indent=2) + "\n")
(out / "http.json").write_text(json.dumps(http, indent=2) + "\n")
(out / "direct.txt").write_text(php("direct.php"))
(out / "quickstart.json").write_text(json.dumps(quickstart, indent=2) + "\n")
(out / "version.txt").write_text(version + "\n")
print("Ways", version, "-", len(cli), "command lines,", len(http), "requests, 1 direct call, quick start")
