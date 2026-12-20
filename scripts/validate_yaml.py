#!/usr/bin/env python3
"""Parse every YAML/JSON file in the repo (Helm templates excluded - they
contain Go templating and are validated by `helm lint` instead)."""
import json
import pathlib
import sys

import yaml

root = pathlib.Path(__file__).resolve().parent.parent
skip_dirs = {"helm", ".git"}
bad = []
checked = 0
for path in sorted(root.rglob("*")):
    if any(part in skip_dirs for part in path.parts):
        continue
    if path.suffix in (".yml", ".yaml"):
        checked += 1
        try:
            list(yaml.safe_load_all(path.read_text()))
        except Exception as e:  # noqa: BLE001
            bad.append(f"{path.relative_to(root)}: {e}")
    elif path.suffix == ".json":
        checked += 1
        try:
            json.loads(path.read_text())
        except Exception as e:  # noqa: BLE001
            bad.append(f"{path.relative_to(root)}: {e}")
print(f"checked {checked} files")
if bad:
    print("INVALID:")
    print("\n".join(bad))
    sys.exit(1)
print("all YAML/JSON valid")
