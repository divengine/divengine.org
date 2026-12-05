# pyvault examples of divengine.org

The examples and outputs on https://divengine.org/projects/pyvault/ come from this folder.
It is a compact page: `_examples/compact.py` runs the examples and builds the page.

- `requirements.txt` pins the pyvault version, installed in `.venv/` (ignored by git).
- `shop/` is a small Python project for pyvault to read.
- `examples/*.sh` run pyvault on it and print parts of the vault (in `vault/`, ignored).
- `out/` holds what each script printed, and the version that ran.
- `page.html` is the page, with markers that `compact.py` fills.

## Make the examples again

Needs Python 3.9 or newer, bash, and Pygments for the build.

```bash
cd _examples/pyvault
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cd ..
python3 compact.py run pyvault
python3 compact.py build pyvault
git diff --stat pyvault/out ../projects/pyvault
```

## Notes

- The scripts hide pyvault's own report: it prints the date and time of the run.
- Defects found in pyvault 1.0.3, recorded and not fixed here:
  - A function's note never gets its "Uses" section: the note is written before
    `find_calls()` records the calls, so the relationships are counted in the report but
    never reach the notes. The page does not mention calls between functions.
  - Functions are indexed by bare name (`function_index[name]`), so two methods with
    the same name (`Invoice.total` and `CreditNote.total` here) point to one note.
  - Module-level functions are tagged `#method`.
  - Properties are read only from class-level assignments, not from `self.x = ...`.
  - Files are scanned in `os.walk()` order, which depends on the file system.
