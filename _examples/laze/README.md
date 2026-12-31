# Laze examples of divengine.org

The examples and outputs on https://divengine.org/projects/laze/ come from this folder.
It is a compact page: `_examples/compact.py` runs the examples and builds the page.

- `composer.json` pins the Laze version; `composer.lock` records what was installed.
- `examples/*.php` are complete scripts, one per example on the page.
- `out/` holds what each script printed, and the version that ran.
- `page.html` is the page, with markers that `compact.py` fills.

## Make the examples again

Needs PHP 8.0 or newer, Composer, Python 3 and Pygments.

```bash
cd _examples/laze
composer install
cd ..
python3 compact.py run laze
python3 compact.py build laze
git diff --stat laze/out ../projects/laze
```

With the same version, `out/` comes out the same. To try another version, change it
in `composer.json`, run `composer update divengine/laze`, then both commands, and read
the diff of `out/` before publishing.

## Notes

- The README packaged with Laze 1.1.1 had two examples that did not run as written:
  `fn() => return rand(1, 100)` (a syntax error) and `laze::constraint(name: ..., fn ...)`
  (a positional argument after a named one). The README of 1.1.2 no longer has them.
- Values are kept for the whole PHP process, and a failed constraint leaves the value
  undefined until it is defined again.
