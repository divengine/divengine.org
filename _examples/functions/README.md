# Functions examples of divengine.org

The examples and outputs on https://divengine.org/projects/functions/ come from this folder.
It is a compact page: `_examples/compact.py` runs the examples and builds the page.

- `composer.json` pins the Functions version; `composer.lock` records what was installed.
- `examples/*.php` are complete scripts, one per example on the page.
- `out/` holds what each script printed, and the version that ran.
- `page.html` is the page, with markers that `compact.py` fills.

## Make the examples again

Needs PHP 8.0 or newer, Composer, Python 3 and Pygments.

```bash
cd _examples/functions
composer install
cd ..
python3 compact.py run functions
python3 compact.py build functions
git diff --stat functions/out ../projects/functions
```

With the same version, `out/` comes out the same. To try another version, change it
in `composer.json`, run `composer update divengine/functions`, then both commands, and read
the diff of `out/` before publishing.

## Notes

- Every example hides deprecation notices on its first line: Functions 1.0.1 marks two
  optional parameters as nullable the implicit way (`string()` and `cop()`), which PHP
  8.4 deprecates. The package loads all its functions through Composer's `files`, so the
  notices come with `vendor/autoload.php`.
- `int_or_default()` returns the default only for empty values; any other string goes
  through `intval()` (`'12abc'` gives 12).
