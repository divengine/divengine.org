# Nodes examples of divengine.org

The examples and outputs on https://divengine.org/projects/nodes/ come from this folder.
It is a compact page: `_examples/compact.py` runs the examples and builds the page.

- `composer.json` pins the Nodes version; `composer.lock` records what was installed.
- `examples/*.php` are complete scripts, one per example on the page.
- `out/` holds what each script printed, and the version that ran.
- `page.html` is the page, with markers that `compact.py` fills.

## Make the examples again

Needs PHP 8.0 or newer, Composer, Python 3 and Pygments.

```bash
cd _examples/nodes
composer install
cd ..
python3 compact.py run nodes
python3 compact.py build nodes
git diff --stat nodes/out ../projects/nodes
```

With the same version, `out/` comes out the same. To try another version, change it
in `composer.json`, run `composer update divengine/nodes`, then both commands, and read
the diff of `out/` before publishing.

## Notes

- The examples write to `data/` (ignored by git) through the `DIV_NODES_ROOT` constant,
  and each one deletes its schema first, so every run starts empty.
- Since Nodes 3.0.1 the defects found here in 2.0.0 are fixed (search, a `where` without
  `limit`, the cascade on object nodes, the README's `use`), so the page has a search
  example. Nodes 3 replaced `getNodesID()` with `getIds()`, which does not sort: the
  examples sort the ids themselves.
- A node read by an object stays locked, with its `<id>.lock` file next to it, until the
  object ends; the listing in `nodes.php` shows them.
