#!/usr/bin/env python3
import csv
import sys
from pathlib import Path

REQUIRED = {
    "scene_id", "title", "visual", "subject_motion",
    "camera_motion", "duration_seconds", "aspect_ratio", "status"
}

def main():
    if len(sys.argv) != 2:
        print("Usage: python scripts/validate_shotlist.py path/to/shotlist.csv")
        return 2

    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"File not found: {path}")
        return 2

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            print("Missing columns:", ", ".join(sorted(missing)))
            return 1
        rows = list(reader)

    errors = []
    seen = set()
    for line, row in enumerate(rows, start=2):
        scene_id = (row.get("scene_id") or "").strip()
        if not scene_id:
            errors.append(f"Line {line}: empty scene_id")
        elif scene_id in seen:
            errors.append(f"Line {line}: duplicate scene_id {scene_id}")
        seen.add(scene_id)

        try:
            duration = float(row["duration_seconds"])
            if not 1 <= duration <= 20:
                errors.append(f"Line {line}: duration should be 1–20 seconds")
        except (TypeError, ValueError):
            errors.append(f"Line {line}: invalid duration_seconds")

        if row.get("aspect_ratio") not in {"16:9", "9:16", "1:1"}:
            errors.append(f"Line {line}: aspect_ratio must be 16:9, 9:16 or 1:1")

    if errors:
        print("\n".join(errors))
        return 1

    print(f"OK: {len(rows)} scenes validated in {path}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
