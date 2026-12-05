# turbodoo examples of divengine.org

The examples and outputs on https://divengine.org/projects/turbodoo/ come from this folder.
It is a compact page: `_examples/compact.py` runs the examples and builds the page.

- `requirements.txt` pins the turbodoo version, installed in `.venv/` (ignored by git).
- `addons/` holds two small Odoo addons for turbodoo to read: `library` defines
  `library.book`, `library_loans` defines `library.loan` and extends `library.book`.
- `examples/*.sh` run `turbodoo addons` and `turbodoo models` on them. Both read the
  source and the manifests; nothing is run, and no Odoo is needed.
- `out/` holds what each script printed, and the version that ran.
- `page.html` is the page, with markers that `compact.py` fills. The screenshots in
  `images/turbodoo/` come from `docs/images/` of turbodoo at the tag v0.1.0
  (`desktop.png` is the one the home page already used).

## Make the examples again

Needs Python 3.11 or newer, bash, and Pygments for the build. turbodoo 0.1.0 is not on
PyPI: install the wheel of the release.

```bash
cd _examples/turbodoo
python3 -m venv .venv
gh release download v0.1.0 -R divengine/turbodoo -p 'turbodoo-0.1.0-py3-none-any.whl' -D .venv
.venv/bin/pip install .venv/turbodoo-0.1.0-py3-none-any.whl
cd ..
python3 compact.py run turbodoo
python3 compact.py build turbodoo
git diff --stat turbodoo/out ../projects/turbodoo
```

## Notes

- `turbodoo addons` prints the folder's full path on its last line; `addons.sh` shortens
  it with sed so that no local path reaches the page.
- Two screenshots of the release were left out because their status line shows a local
  path: `desktop.png` of docs/images (the home page has a cropped copy) and
  `lsp-definition.png`.
- The page describes 0.1.0 only, from its release notes; later work on main is not on it.
