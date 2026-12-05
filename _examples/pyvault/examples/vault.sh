# Turn the project in shop/ into an Obsidian vault in vault/
rm -rf vault
pyvault shop vault > /dev/null

echo "The notes:"
(cd vault && find . -name '*.md' | LC_ALL=C sort | sed 's|^\./|  |')
