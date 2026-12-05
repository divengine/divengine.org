# The Runner examples of divengine.org/projects/runner/

Every flow, command, output and trace event on the Runner page comes from this
folder. The page is built from `page.html`. Nothing in it is typed by hand: the
outputs and the events come from real runs of Runner, at the exact version that
`composer.json` pins (0.3.0).

Jekyll does not publish folders whose names start with an underscore, so this
folder is in the repository but not on the website.

## What is here

- `order/`: Runner's own example from its v0.3.0 tag (`examples/order`): a flow that
  pauses for review and resumes.
- `simulation/`: Runner's own simulation example from the same tag
  (`examples/simulation`), with its test doubles and the traces Runner expects.
- `quickstart/`: the "first paused flow in three steps" example, exactly as the page
  shows it. `commands.txt` holds the commands, in order.
- `run.py`: runs each example in a fresh copy under `work/` (deleted afterwards),
  through Runner's command line, one PHP process per run. It writes to `out/` the
  output and exit code of each command and the events of each trace. Paths, times
  and the PHP version are left out, so `out/` is the same on every run and machine.
  It stops if the simulation's events differ from Runner's own
  `simulation/expected/segment-*.json`.
- `build.py`: writes `projects/runner/index.html` from `page.html`: the files, the
  quick start's commands and output, and the two trace players (the flow's lanes
  are read from its YAML; the events and the context after each one, from `out/`).
- `out/`: the results, kept in the repository so that changes show in the diff.

## Run the examples again

You need PHP 8.1 or newer, Composer, and Python 3 with PyYAML and Pygments (for the highlighting of the code). On Linux or macOS
(run.py links each copy's `vendor` to this folder's, with a symbolic link):

```sh
cd _examples/runner
composer install          # Runner 0.3.0, as composer.json pins it
python3 run.py            # out/*.json and out/version.txt
python3 build.py          # projects/runner/index.html
git diff ../../projects/runner/index.html out/
```

`run.py` stops if `vendor/` holds another Runner version than `composer.json`
pins; `build.py` stops if `out/` was made with another one.

## Move to another Runner version

1. Change the version in `composer.json`, then `composer update divengine/runner`.
2. Copy `examples/order` and `examples/simulation` again from that version's tag.
3. Run `run.py` and `build.py`, and read the diff of `out/` and of the page.
