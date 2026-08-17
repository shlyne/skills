#!/usr/bin/env python3
"""Compare two analysis.json files without claiming semantic equivalence."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


IDENTITY_FIELDS = ("value", "manufacturer", "mpn", "footprint")


def component_map(payload: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {item["reference"]: item for item in payload.get("components", [])}


def pin_map(payload: dict[str, Any]) -> dict[tuple[str, str], str]:
    result: dict[tuple[str, str], str] = {}
    for component in payload.get("components", []):
        for pin in component.get("pins", []):
            result[(component["reference"], str(pin.get("pin", "")))] = str(pin.get("net", ""))
    return result


def compare(old: dict[str, Any], new: dict[str, Any]) -> dict[str, Any]:
    old_components, new_components = component_map(old), component_map(new)
    shared = sorted(old_components.keys() & new_components.keys())
    identity_changes = []
    for ref in shared:
        changes = {field: {"old": old_components[ref].get(field, ""), "new": new_components[ref].get(field, "")}
                   for field in IDENTITY_FIELDS
                   if old_components[ref].get(field, "") != new_components[ref].get(field, "")}
        if changes:
            identity_changes.append({"reference": ref, "changes": changes})
    old_pins, new_pins = pin_map(old), pin_map(new)
    pin_changes = [{"reference": key[0], "pin": key[1], "old_net": old_pins.get(key), "new_net": new_pins.get(key)}
                   for key in sorted(old_pins.keys() | new_pins.keys()) if old_pins.get(key) != new_pins.get(key)]
    old_nets = {str(item.get("name", "")) for item in old.get("nets", [])}
    new_nets = {str(item.get("name", "")) for item in new.get("nets", [])}
    return {
        "schema_version": "1.0", "old_files": old.get("files", {}), "new_files": new.get("files", {}),
        "components_added": sorted(new_components.keys() - old_components.keys()),
        "components_removed": sorted(old_components.keys() - new_components.keys()),
        "component_identity_changes": identity_changes,
        "nets_added": sorted(new_nets - old_nets), "nets_removed": sorted(old_nets - new_nets),
        "pin_connectivity_changes": pin_changes,
        "review_required": bool(identity_changes or pin_changes or old_components.keys() != new_components.keys()),
        "note": "A detected difference is a review target, not automatically a design error.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare two schematic analysis JSON artifacts.")
    parser.add_argument("--old", required=True, type=Path)
    parser.add_argument("--new", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        old = json.loads(args.old.read_text(encoding="utf-8-sig"))
        new = json.loads(args.new.read_text(encoding="utf-8-sig"))
        result = compare(old, new)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(f"components_added={len(result['components_added'])} components_removed={len(result['components_removed'])} "
          f"pin_changes={len(result['pin_connectivity_changes'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
