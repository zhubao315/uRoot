#!/usr/bin/env python3
"""Python/TypeScript shared GEDCOM contract check (0.0.2).

Emits expected counts from the Python validator for the shared synthetic
fixture so the TypeScript Family Atlas parser can be compared against it.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from uRoot.gedcom import validate_gedcom  # noqa: E402


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    fixture = root / "scripts" / "tests" / "contract-fixture.ged"
    text = fixture.read_text(encoding="utf-8")
    report = validate_gedcom(text, "7.0.18")
    counts = {
        "people": len(re.findall(r"^0 @P\d+@ INDI$", text, flags=re.M)),
        "families": len(re.findall(r"^0 @FAM\d+@ FAM$", text, flags=re.M)),
        "sources": len(re.findall(r"^0 @SRC\d+@ SOUR$", text, flags=re.M)),
        "gedcom_valid": report.ok,
        "gedcom_errors": list(report.errors),
    }
    print(json.dumps(counts, ensure_ascii=False, indent=2))
    return 0 if report.ok and counts["people"] == 3 and counts["families"] == 1 and counts["sources"] == 1 else 1


if __name__ == "__main__":
    raise SystemExit(main())
