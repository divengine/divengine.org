# Matrix examples of divengine.org

The examples and outputs on https://divengine.org/projects/matrix/ come from this folder.
It is a compact page: `_examples/compact.py` runs the examples and builds the page.

- `composer.json` pins the Matrix version; `composer.lock` records what was installed.
- `examples/*.php` are complete scripts, one per example on the page.
- `out/` holds what each script printed, and the version that ran.
- `page.html` is the page, with markers that `compact.py` fills.

## Make the examples again

Needs PHP 8.0 or newer, Composer, Python 3 and Pygments.

```bash
cd _examples/matrix
composer install
cd ..
python3 compact.py run matrix
python3 compact.py build matrix
git diff --stat matrix/out ../projects/matrix
```

With the same version, `out/` comes out the same. To try another version, change it
in `composer.json`, run `composer update divengine/matrix`, then both commands, and read
the diff of `out/` before publishing.

## Notes

- `formatSQL()` is not shown: in Matrix 1.3.0 and 1.3.1 it writes the rows of `VALUES` without
  commas between them, which is not valid SQL.
- Cells are addressed as `row.column`. Written as a number, `$m->{1.10}` is column 1,
  not 10 (1.10 is 1.1); the examples use strings, such as `$m->{'1.1'}`, or `get()`.
