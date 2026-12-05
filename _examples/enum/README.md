# Enum examples of divengine.org

The examples and outputs on https://divengine.org/projects/enum/ come from this folder.
It is a compact page: `_examples/compact.py` runs the examples and builds the page.

- `composer.json` pins the Enum version; `composer.lock` records what was installed.
- `examples/*.php` are complete scripts, one per example on the page.
- `out/` holds what each script printed, and the version that ran.
- `page.html` is the page, with markers that `compact.py` fills.

## Make the examples again

Needs PHP 8.0 or newer, Composer, Python 3 and Pygments.

```bash
cd _examples/enum
composer install
cd ..
python3 compact.py run enum
python3 compact.py build enum
git diff --stat enum/out ../projects/enum
```

With the same version, `out/` comes out the same. To try another version, change it
in `composer.json`, run `composer update divengine/enum`, then both commands, and read
the diff of `out/` before publishing.

## Notes

- The examples need PHP 7 or newer (return types, `TypeError`); the library itself runs
  on PHP 5.
- Defects found in the README of Enum 1.0.2, recorded and not fixed here:
  - `composer require divengine\enum;` should be `composer require divengine/enum`.
  - `case COOL or AllTemperatures::COOL:` is `case true:`, so inside `switch ($temperature)`
    it matches any value; `use MyEnums;` does not import the classes, and `'Enums\\COLD'`
    names another namespace than `MyEnums`.
