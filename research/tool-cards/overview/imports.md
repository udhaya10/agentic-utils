# tldr imports

> **Before writing the Usage block**: check `verified-invocations.md` in this group's
> `tool-cards/overview/` directory and copy the canonical syntax verbatim.
> Do NOT reconstruct syntax from prose — that is how hallucinated flags get introduced.

**Pitch**: Single-file import lister — returns the typed import statements of one source file.

**Daemon (ADR-10)**: `tldr imports` requires a running daemon — with none it fails loudly (`Error: daemon not running — start it with: tldr daemon start …`). Start one (`tldr daemon start -p "$(pwd)"`) or pass the global `--oneshot` (alias `--local`) flag for a one-off local run.

**Why reach for it**
- Parses multi-line and aliased imports correctly across languages, not just regex-matchable patterns
- Returns a typed JSON envelope (`{file, language, imports}`) ready to pipe into another tool
- Daemon route honors `--lang` correctly (unlike `tldr importers`, where the daemon drops the flag)
- `--legacy-array` toggle for `jq '.[]'` consumers — compatible on both cold and warm paths

**When to use**
- Following the dependencies of one specific file outward
- Building a per-file module summary alongside `tldr extract`
- Traversing the import graph in tandem with `tldr importers` (the reverse direction)

**When NOT to use**
- Need to know *who* imports a module — that's `tldr importers`
- Need line numbers for the import statements — `tldr imports` does NOT emit them; use `tldr importers <MODULE>` per module to recover locations
- Need the full file inventory (functions, classes) — use `tldr extract`

**Usage (copy from `verified-invocations.md` — do not reconstruct)**:
```bash
tldr imports [OPTIONS] <FILE>
tldr imports backend/providers/base.py                  # list imports of one file
tldr imports backend/providers/base.py --legacy-array   # array output for jq consumers
```

**Output in plain words**: A wrapper object with the file path, detected language, and an array of imports where each entry carries the module name, optional imported names for `from X import Y` style, an `is_from` flag, and an optional alias.

**Killer detail**: A wrong `-l <lang>` is a silent empty-array failure — `imports file.py -l typescript` returns `{language: "typescript", imports: []}` with exit 0. Both cold and warm-daemon paths share this trap. Validate `imports.length > 0` or omit `--lang` entirely.

**Source**: `research/tldr/overview/imports.md`
