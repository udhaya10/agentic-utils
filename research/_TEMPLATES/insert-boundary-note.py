#!/usr/bin/env python3
"""Idempotently insert the implementation-detail boundary note after the
`# Command:` title line of each dossier (and the template).

Usage:
  insert-boundary-note.py <file.md> [<file.md> ...]

The note is read from `.boundary-note.txt` next to this script. A file that
already contains the marker phrase is left untouched.
"""
import sys, pathlib

HERE = pathlib.Path(__file__).resolve().parent
NOTE = (HERE / ".boundary-note.txt").read_text().rstrip("\n")
MARKER = "Maintainer-facing internals — do not propagate."


def process(path: pathlib.Path) -> str:
    text = path.read_text()
    if MARKER in text:
        return "skip (already present)"
    lines = text.split("\n")
    if not lines or not lines[0].startswith("# Command: "):
        return "ERROR (no '# Command:' title on line 1)"
    # Insert: title, blank, NOTE, blank, rest-of-file.
    rest = lines[1:]
    # Drop a single leading blank so we don't end up with two blank lines.
    if rest and rest[0].strip() == "":
        rest = rest[1:]
    new = [lines[0], "", NOTE, ""] + rest
    path.write_text("\n".join(new))
    return "inserted"


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    rc = 0
    for arg in argv:
        p = pathlib.Path(arg)
        result = process(p)
        print(f"  {result:32} {p}")
        if result.startswith("ERROR"):
            rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
