# Dialector examples of divengine.org

The examples and outputs on https://divengine.org/projects/dialector/ come from this folder.
It is a compact page: `_examples/compact.py` runs the examples and builds the page.

- Dialector is a web app with no release. `dialects/` holds two dialects in the formats
  its buttons give: `erb.dialect` as Save gives it (single quotes, as Dialector writes
  it), and `blade.php` as Generate PHP Code gives it. The formats were taken from
  `app.js` at commit 54041a1 (12 Jan 2026) of github.com/divengine/dialector.
- `composer.json` pins Div, the engine that reads the dialects; `composer.lock` records
  what was installed. `compact.py` reads the version from Div, the one divengine package.
- `templates/` holds the templates the examples render.
- `examples/*.php` are complete scripts, one per example on the page.
- `out/` holds what each script printed, and the version that ran.
- `page.html` is the page, with markers that `compact.py` fills.

## Make the examples again

Needs PHP 8.0 or newer, Composer, Python 3 and Pygments.

```bash
cd _examples/dialector
composer install
cd ..
python3 compact.py run dialector
python3 compact.py build dialector
git diff --stat dialector/out ../projects/dialector
```

With the same version, `out/` comes out the same. To try another version, change it
in `composer.json`, run `composer update divengine/div`, then both commands, and read
the diff of `out/` before publishing.

## Notes

- Div checks a dialect before using it: a required tag left empty stops it with
  "Current dialect is invalid" (tried with `DIV_TAG_MODIFIER_SIMPLE` empty).
- Defect found in Dialector (app.js at 54041a1), recorded and not fixed here: the message
  for a repeated tag is built with PHP's `.` (`' must be unique and not equal to '.$names[$p]`),
  which in JavaScript reads a property of a string, so Validate throws instead of naming
  the repeated tag.
