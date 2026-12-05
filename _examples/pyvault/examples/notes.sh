# A module, a class that inherits, and a function with its docstring.
# [[links]] point to other notes, the way Obsidian links them.
rm -rf vault
pyvault shop vault > /dev/null

for note in billing/invoice billing/invoice/CreditNote billing/invoice/discount; do
    echo "==> vault/$note.md"
    cat "vault/$note.md"
    echo
done
