# tldr warm

> **Before writing the Usage block**: check `verified-invocations.md` in this group's
> `tool-cards/ops/` directory and copy the canonical syntax verbatim.
> Do NOT reconstruct syntax from prose — that is how hallucinated flags get introduced.

**Pitch**: Pre-builds the call graph cache so subsequent analysis commands hit warm caches instead of paying cold-build cost on the first query.

**Why reach for it**
- One-shot prep that warms the structural (Salsa) cache so a batch of `tree` / `structure` / `calls` / `dead` / `hubs` / `impact` queries skip cold-build cost — it does NOT speed up `search` or `semantic` (those are separate caches)
- `--background` returns instantly while the cache builds in a subprocess — drop it into CI alongside other prep steps
- With a daemon running, warm returns an immediate ack and builds the structural cache asynchronously (it no longer blocks ~30s)
- The canonical pairing for "I'm about to run many analyses": `tldr daemon start && tldr warm`

**When to use**
- Starting a multi-query analysis session and want predictable performance
- CI prep: `tldr warm --background` runs while linters and tests start in parallel
- After a large refactor when you want the call graph rebuilt fresh before exploring

**When NOT to use**
- Running a single one-shot query — the underlying command will build only what it needs
- Wanting to see cache size after warming — use `tldr cache stats`
- Pointing at a single file — warm needs a directory (it produces a raw OS error for files)

**Usage (copy from `verified-invocations.md` — do not reconstruct)**:
```
tldr warm [OPTIONS] [PATH]
```
```
# P01 — warm project root
tldr warm
# P02 — warm a specific subdirectory
tldr warm backend
# P09 — return immediately, cache builds in background
tldr warm --background
```

**Output in plain words**: Different JSON shapes depending on mode. Cold (no daemon): files, edges, languages, and the relative cache path. `--background`: a status and "warming in background" message, with the work spawned to a child. Daemon-running: an immediate-ack status message — the structural (Salsa) cache builds asynchronously, no longer blocking the caller.

**Killer detail**: `warm` populates the structural World-1 caches only (call graph / structure / file tree) — it does NOT warm the BM25 `search` index or the `semantic` vector index. "Warm makes search/semantic faster" is a myth; the `semantic` vector index is warmed separately by the daemon.

**Other footguns**
- A bad PATH produces the bizarre error "Read-only file system (os error 30)" because the canonicalize fallback chains into a write attempt at `/` — verify the path exists externally before invoking, the error message is genuinely misleading.
- There's no `--force` and no way to skip rebuild when the cache is already warm. The supervisor re-warms automatically when needed — check `tldr-ctl status` rather than clearing caches by hand.

**Source**: `research/tldr/ops/warm.md`
