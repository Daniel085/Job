#!/usr/bin/env python3
"""Print the candidate's own wording edits from every package's claims.json, newest first.

Usage: python3 -I scripts/style-examples.py [N]     (default 25)

These edits are the best guide to the voice the candidate wants: read them before drafting a
resume, cover letter, or form answer (docs/Writing-Style.md). Edits whose note says they were
made by Claude or carried over from another package are skipped, as are edits with no change.
Rejections with a reason are printed too.
"""
import glob
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SKIP_NOTES = ("claude", "carried")


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 25
    rows = []
    for path in glob.glob(os.path.join(ROOT, "applications", "*", "claims.json")):
        pkg = os.path.basename(os.path.dirname(path))
        try:
            data = json.load(open(path, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for c in data.get("claims", []):
            for h in c.get("history", []):
                note = (h.get("note") or "").strip()
                if any(s in note.lower() for s in SKIP_NOTES):
                    continue
                if h.get("action") == "edit" and h.get("from") != h.get("to"):
                    rows.append((h.get("at", ""), pkg, c.get("id", ""), note, h.get("from", ""), h.get("to", "")))
                elif h.get("action") == "reject" and h.get("reason"):
                    rows.append((h.get("at", ""), pkg, c.get("id", ""), "rejected: " + h["reason"], "", ""))
    rows.sort(key=lambda r: r[0], reverse=True)
    if not rows:
        print("No edits by the candidate yet. Read docs/Writing-Style.md.")
        return
    for at, pkg, cid, note, old, new in rows[:n]:
        print(f"## {at[:10]} {pkg} {cid}" + (f"  ({note})" if note else ""))
        if old or new:
            print(f"  was: {old}")
            print(f"  now: {new}")
        print()


if __name__ == "__main__":
    main()
