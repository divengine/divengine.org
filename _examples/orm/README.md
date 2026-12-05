# ORM examples of divengine.org

The examples and outputs on https://divengine.org/projects/orm/ come from this folder.
It is a compact page: `_examples/compact.py` runs the examples and builds the page.

- `composer.json` pins the ORM version; `composer.lock` records what was installed.
- `examples/*.php` are complete scripts, one per example on the page.
- `out/` holds what each script printed, and the version that ran.
- `page.html` is the page, with markers that `compact.py` fills.

## Make the examples again

Needs PHP 8.0 or newer, Composer, Python 3 and Pygments.
Needs PostgreSQL too: ORM 1.0.0 reads inserted rows back with `RETURNING`. Create the
database once with `createdb divengine_orm_examples`; `connect.php` makes the table again
on every run.

```bash
cd _examples/orm
composer install
cd ..
python3 compact.py run orm
python3 compact.py build orm
git diff --stat orm/out ../projects/orm
```

With the same version, `out/` comes out the same. To try another version, change it
in `composer.json`, run `composer update divengine/orm`, then both commands, and read
the diff of `out/` before publishing.

## Notes

- `connect.php` hides deprecation notices: ORM 1.0.0 marks optional parameters as
  nullable the implicit way, which PHP 8.4 deprecates.
- `insert()` sends every property that is not `AUTOMATIC`, null ones included, so a column
  default applies only to a property marked `AUTOMATIC` (as `created` here).
- Defects found in ORM 1.0.0, recorded and not fixed here:
  - `save()` writes only the first changed public property: `updateDataFromObject()` stops
    reading properties once one has changed (getters are still read). The example changes
    one field.
  - `processMetaQuery()` echoes the query and its time with `<br/>`, debugging left in.
  - `strBool()` is declared `bool` but returns the strings `'true'` and `'false'`.
  - The README needs PostgreSQL without saying so, and its `new PDO()` has no arguments.
