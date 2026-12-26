# Turbops examples of divengine.org

The example and its output on https://divengine.org/projects/turbops/ come from this folder.
It is a compact page: `_examples/compact.py` runs the example and builds the page.

- `requirements.txt` pins the Turbops version: the wheel of its release, by URL and SHA-256,
  installed in `.venv/` (ignored by git). Turbops is not on PyPI, and the name `turbops` there
  belongs to another project, so the line never names a PyPI version.
- `hosts.toml` is an inventory Turbops reads: two profiles, two groups and three servers, one
  with a tunnel to its PostgreSQL and one with a certificate for the health panel to look at,
  and a saved command for the web group, with invented names and no secret. The page shows it as it is.
- `examples/check.sh` runs `turbops --version` and `turbops --check`. Nothing connects,
  no window opens and no folder is touched.
- `out/` holds what the script printed, and the version that ran.
- `page.html` is the page, with markers that `compact.py` fills. The screenshots in
  `images/turbops/` come from Turbops' wiki (`images/` of divengine/turbops.wiki), made
  with Turbops 0.0.2 against demo SSH servers, reduced to a palette of 128 colours with
  ffmpeg (`palettegen`, `paletteuse=dither=none`).

## Make the example again

Needs Python 3.11 or newer, bash, and Pygments for the build. pip downloads the wheel of
the release and checks its SHA-256.

```bash
cd _examples/turbops
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cd ..
python3 compact.py run turbops
python3 compact.py build turbops
git diff --stat turbops/out ../projects/turbops
```

The output names the versions of Python and AsyncSSH that were installed; they can
differ from one run to another.
