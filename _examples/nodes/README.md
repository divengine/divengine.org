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
- Defects found in Nodes 2.0.0, recorded and not fixed here:
  - `getNodes($params, $schema)` ignores `$schema` and reads the instance's own schema
    (it calls `forEachNode()` with `null`). `getRecursiveNodes()` and `search()` depend
    on it, so full text search finds nothing and raises warnings. No search example.
  - `getNodes()` with `where` and no `limit` decrements a null limit: a warning on PHP
    8.3 and newer. The example passes a limit.
  - The delete cascade reads `$node->$rel['property']` for object nodes, which PHP 7 and
    newer read as `($node->$rel)['property']`. The example uses array nodes.
  - The README's `use divengine/nodes;` should be `use divengine\nodes;`.
  - The order of `forEachNode()`, and so of `getNodes()` without `order`, is the order
    of `readdir()`. The examples sort, or use `getNodesID()`, which sorts.
