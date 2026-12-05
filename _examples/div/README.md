# The Div examples of divengine.org/projects/div/

Every template and result on the Div page comes from this folder. The page is
built from `page.html`. Nothing in it is typed by hand: the results come from
the real Div engine, at the exact version that `composer.json` pins (6.1.4).

Jekyll does not publish folders whose names start with an underscore, so this
folder is in the repository but not on the website.

## What is here

- `model.json`, `templates/`: the model and the templates of the examples.
- `quickstart/`: the "first output in three steps" example, exactly as the page shows it.
- `render.php`: renders every example into `out/`, runs the quick start as a reader
  would (`php render.php` in its folder), and writes Div's version to `out/version.txt`.
- `trace.php`: records the states the main engine went through for
  `templates/meta.tpl`, with Div's log mode, into `out/meta-trace.json`.
- `build.py`: writes `projects/div/index.html` from `page.html`, putting in the
  templates, the results and the trace.
- `out/`: the results, kept in the repository so that changes to them show in the diff.

## Make the examples again

You need PHP 8.0 or newer, Composer and Python 3 with Pygments (for the highlighting of the code). On Linux or macOS (render.php
links `quickstart/vendor` to this folder's `vendor`, with a symbolic link):

```sh
cd _examples/div
composer install          # Div 6.1.4, as composer.json pins it
php render.php            # out/*.txt and out/version.txt
php trace.php             # out/meta-trace.json
python3 build.py          # projects/div/index.html
git diff ../../projects/div/index.html out/
```

`build.py` stops if `out/` was made with another Div version than
`composer.json` pins, or if the trace does not have the three expected states
(the template, the state in between, the result).

## Move to another Div version

1. Change the version in `composer.json`, then `composer update divengine/div`.
2. Run `render.php`, `trace.php` and `build.py` as above.
3. Read the diff of `out/` and of the page: any change in a result is a change in Div.
4. The page shows the version in several places (the install command, the notes);
   all of them come from `out/version.txt`.
