#!/usr/bin/env python3
"""Find identity numbers in service records before anyone reads them.

  python3 -I scripts/scan-identity.py                      # scans setup/inputs/service/
  python3 -I scripts/scan-identity.py path/to/folder file.txt

Looks for a Social Security number (123-45-6789, or nine digits beside "SSN" or "Social Security") and a
DoD ID or EDIPI (ten digits, alone or beside "DoD ID", "DODID", or "EDIPI"). Prints the file, the line
number, and the kind of number. It never prints the number or the line it is on, so the output is safe to
show and to paste. Run it before the records are read, and again after the candidate redacts.

Only text can be scanned. PDFs, images, and office documents are listed as "not scanned": those have to be
checked by eye, a page at a time, and nothing is copied from a page that shows a number.

Exit 1 if a number was found, 0 otherwise. Standard library only.
"""
import os
import re
import sys

SSN = re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)")
SSN_LABELLED = re.compile(r"(?i)(?:\bSSN\b|social security)[^\d\n]{0,25}\d{3}[ -]?\d{2}[ -]?\d{4}(?!\d)")
DOD_LABELLED = re.compile(r"(?i)(?:\bDOD\s*ID|\bDODID|\bEDIPI)[^\d\n]{0,25}\d{10}(?!\d)")
TEN_DIGITS = re.compile(r"(?<![\d.$-])\d{10}(?![\d.-])")
KINDS = ((SSN, "Social Security number"), (SSN_LABELLED, "Social Security number"),
         (DOD_LABELLED, "DoD ID number"), (TEN_DIGITS, "ten-digit number (a DoD ID is ten digits)"))


def scan_text(text):
    """[(line number, kind)] with one entry per line and kind; the number itself is never returned."""
    found = []
    for n, line in enumerate(text.splitlines(), 1):
        kinds = []
        for pattern, kind in KINDS:
            short = kind.split(" (")[0]
            if pattern.search(line) and not any(k.startswith(short[:10]) for k in kinds):
                if kind.startswith("ten-digit") and any(k.startswith("DoD") for k in kinds):
                    continue
                kinds.append(kind)
        found.extend((n, k) for k in kinds)
    return found


def read_text(path):
    """The file as text, or None if it is not text."""
    with open(path, "rb") as f:
        raw = f.read()
    if b"\0" in raw[:4096] or raw[:5] == b"%PDF-":
        return None
    for enc in ("utf-8-sig", "utf-16", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeError:
            continue
    return None


def files_in(paths):
    for p in paths:
        if os.path.isdir(p):
            for root, dirs, names in os.walk(p):
                dirs[:] = sorted(d for d in dirs if not d.startswith("."))
                for name in sorted(names):
                    if not name.startswith(".") and name != "README.md":
                        yield os.path.join(root, name)
        elif os.path.exists(p):
            yield p


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    paths = args or [os.path.join("setup", "inputs", "service")]
    hits, unread, clean = 0, [], []
    for path in files_in(paths):
        text = read_text(path)
        if text is None:
            unread.append(path)
            continue
        found = scan_text(text)
        for line, kind in found:
            print(f"{path}: line {line}: {kind}")
        hits += len(found)
        if not found:
            clean.append(path)
    for path in clean:
        print(f"{path}: clean")
    for path in unread:
        print(f"{path}: not scanned (not text). Check each page by eye before using it.")
    if not (hits or unread or clean):
        print("No files to scan in " + ", ".join(paths) + ".")
    elif hits:
        print(f"\n{hits} line{'' if hits == 1 else 's'} to redact. Replace the digits with X in an editor, save, "
              "and run this again. Files marked clean can be used meanwhile.")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
