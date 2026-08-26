#!/usr/bin/env python3
"""
check_edits.py — prove that clean-check only ticked checkboxes.

Usage:
    python check_edits.py snapshot <file.md> [<file.md> ...]
    python check_edits.py verify [--json]

`snapshot` copies each document to a temp store before any editing.
`verify` compares every snapshotted document against its current state and
passes only if each differing line is an unchecked-to-checked flip of a
markdown checkbox, with the rest of the line byte-identical.

Exit codes: 0 = clean, 1 = violations found, 2 = usage/state error.
"""

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

STORE = Path("/tmp/clean-check-snapshot")
MANIFEST = STORE / "manifest.json"

# A markdown task list item: indent, bullet, "[ ]" / "[x]", then the rest.
CHECKBOX = re.compile(r"^(\s*(?:[-*+]|\d+[.)])\s+\[)([ xX])(\].*)$", re.DOTALL)


def snapshot(paths):
    STORE.mkdir(parents=True, exist_ok=True)
    manifest = {}
    if MANIFEST.exists():
        manifest = json.loads(MANIFEST.read_text())

    for raw in paths:
        src = Path(raw).resolve()
        if not src.is_file():
            print(f"error: not a file: {src}", file=sys.stderr)
            return 2
        key = hashlib.sha1(str(src).encode()).hexdigest()[:12]
        dest = STORE / f"{key}-{src.name}"
        shutil.copy2(src, dest)
        manifest[str(src)] = str(dest)
        print(f"snapshotted {src}")

    MANIFEST.write_text(json.dumps(manifest, indent=2))
    return 0


def classify(before, after):
    """Return None if the lines are an allowed tick, else a reason string."""
    if before == after:
        return None
    mb, ma = CHECKBOX.match(before), CHECKBOX.match(after)
    if not mb or not ma:
        return "line changed and is not a checkbox flip"
    if mb.group(1) != ma.group(1) or mb.group(3) != ma.group(3):
        return "checkbox line changed outside the brackets"
    b, a = mb.group(2), ma.group(2)
    if b == " " and a in "xX":
        return None
    if b in "xX" and a == " ":
        return "box was UNCHECKED — clean-check may never uncheck"
    return f"unexpected checkbox state '{b}' -> '{a}'"


def verify(as_json):
    if not MANIFEST.exists():
        print("error: no snapshot found; run `snapshot` before editing", file=sys.stderr)
        return 2

    manifest = json.loads(MANIFEST.read_text())
    report = {"files": [], "ticked": 0, "violations": 0}

    for current_s, backup_s in sorted(manifest.items()):
        current, backup = Path(current_s), Path(backup_s)
        entry = {"file": current_s, "ticked": [], "violations": []}
        if not current.exists():
            entry["violations"].append({"line": 0, "reason": "file no longer exists"})
            report["files"].append(entry)
            report["violations"] += 1
            continue

        before = backup.read_text().splitlines()
        after = current.read_text().splitlines()

        if len(before) != len(after):
            entry["violations"].append({
                "line": 0,
                "reason": f"line count changed: {len(before)} -> {len(after)}",
            })
        else:
            for i, (b, a) in enumerate(zip(before, after), start=1):
                reason = classify(b, a)
                if reason is None:
                    if b != a:
                        entry["ticked"].append({"line": i, "text": a.strip()})
                else:
                    entry["violations"].append({"line": i, "reason": reason, "before": b, "after": a})

        report["ticked"] += len(entry["ticked"])
        report["violations"] += len(entry["violations"])
        report["files"].append(entry)

    if as_json:
        print(json.dumps(report, indent=2))
    else:
        for entry in report["files"]:
            print(f"\n{entry['file']}")
            for t in entry["ticked"]:
                print(f"  ticked  line {t['line']}: {t['text']}")
            for v in entry["violations"]:
                print(f"  VIOLATION line {v['line']}: {v['reason']}")
            if not entry["ticked"] and not entry["violations"]:
                print("  unchanged")
        verdict = "CLEAN" if report["violations"] == 0 else "VIOLATIONS FOUND"
        print(f"\n{verdict} — {report['ticked']} box(es) ticked, "
              f"{report['violations']} violation(s)")

    return 1 if report["violations"] else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    snap = sub.add_parser("snapshot", help="copy documents aside before editing")
    snap.add_argument("files", nargs="+")
    ver = sub.add_parser("verify", help="check that only checkboxes were ticked")
    ver.add_argument("--json", action="store_true", help="machine-readable output")

    args = parser.parse_args()
    if args.command == "snapshot":
        return snapshot(args.files)
    return verify(args.json)


if __name__ == "__main__":
    sys.exit(main())
