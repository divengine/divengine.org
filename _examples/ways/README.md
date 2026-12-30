# Ways examples of divengine.org

The code and the outputs on https://divengine.org/projects/ways/ come from this folder.
Nothing on that page is written by hand: `build.py` copies the files and the real
outputs into the page.

- `composer.json` pins the Ways version (2.6.0). `composer.lock` records what was installed.
- `app/` is a small application. `ways.php` loads the control points in `points/`, the
  controller class `Greeter.php`, the control point `welcome.php` and the plugin
  `plugin.php`. Three entry scripts load it: `cli.php` (command line), `index.php`
  (HTTP) and `direct.php` (calls from PHP code).
- `quickstart/index.php` is the example of the page's install section.
- `run.py` runs the entries and saves what they printed in `out/`: ten command lines,
  four HTTP requests to PHP's built-in server, `direct.php`, and the quick start from
  the command line and over HTTP.
- `build.py` writes `projects/ways/index.html` from `page.html` and `out/`.

## Make the examples again

Needs PHP 8.0 or newer, Composer and Python 3 with Pygments (for the highlighting of the code).

```bash
cd _examples/ways
composer install
ln -sfn ../vendor quickstart/vendor
python3 run.py
python3 build.py
git diff --stat out ../../projects/ways
```

With the same Ways version, `out/` comes out the same, so `git diff` shows nothing.
`run.py` stops if `vendor/` holds another Ways version than `composer.json` pins, or if
PHP writes anything to stderr. `build.py` stops if `out/` was made with another version.

## Another Ways version

Change the version in `composer.json`, run `composer update divengine/ways`, then
`run.py` and `build.py`, and read the diff of `out/` before publishing: the page's
text may need to change with it.

## Notes

- The quick start is named `index.php` on purpose. Under PHP's built-in server, Ways
  reads the way from the URL relative to the script's folder, and a request for a file
  that does not exist goes to `index.php`. With another name the server reports the
  URL itself as the script, and Ways drops part of the way.
- After-run hooks (`ways::AFTER_RUN`) are not shown: in Ways 2.5.0 and 2.6.0 they read the list
  of before-output hooks, so they do not run and PHP warns about a missing key.
