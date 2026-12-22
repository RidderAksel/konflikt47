"""Checks the NewRecruit data files: valid XML, unique IDs, links that resolve."""
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
errors = []
trees = {}
for path in sorted([*root.glob("*.gst"), *root.glob("*.cat")]):
    try:
        trees[path] = ET.parse(path).getroot()
    except ET.ParseError as error:
        errors.append(f"{path.name}: invalid XML: {error}")

systems = [p for p in trees if p.suffix == ".gst"]
if len(systems) != 1:
    sys.exit("\n".join(errors + [f"Expected 1 readable .gst file, found {len(systems)}"]))

def getIds(tree):
    return [e.get("id") for e in tree.iter() if e.get("id")]

system = trees[systems[0]]
systemIds = set(getIds(system))
# Condition scopes and special targets that are keywords, not IDs
keywords = {"any", "model", "unit", "upgrade", "mount", "crew"}
allIds = {i for tree in trees.values() for i in getIds(tree)}

for path, tree in trees.items():
    ids = getIds(tree)
    errors += [f"{path.name}: duplicate ID {i}" for i, n in Counter(ids).items() if n > 1]
    # The game system counts the special platoons, which live in the nation files
    known = keywords | (allIds if path.suffix == ".gst" else set(ids) | systemIds)
    for element in tree.iter():
        for attribute in ("targetId", "childId"):
            target = element.get(attribute)
            if target and target not in known:
                errors.append(f"{path.name}: {attribute} {target} does not exist")
    if path.suffix == ".cat":
        if tree.get("gameSystemId") != system.get("id"):
            errors.append(f"{path.name}: gameSystemId does not match {systems[0].name}")
        overlap = set(ids) & systemIds
        errors += [f"{path.name}: ID {i} is also used in {systems[0].name}" for i in overlap]

print("\n".join(errors) or f"{len(trees)} files OK")
sys.exit(bool(errors))
