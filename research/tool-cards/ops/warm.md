# tldr warm

> **Before writing the Usage block**: check `verified-invocations.md` in this group's
> `tool-cards/ops/` directory and copy the canonical syntax verbatim.
> Do NOT reconstruct syntax from prose — that is how hallucinated flags get introduced.

**Pitch**: Expert/force path to (re)build daemon indexes. For normal project bring-up prefer **`tldr init`** (queues warm automatically).

**Why reach for it**
- Force rebuild after large refactors when indexes look stale
- With a daemon running, returns an immediate ack; WarmJob runs async (graph + structure + tree + **semantic store** — verified 2026-07-18 via `semantic_index.state: building` after init/start)
- BM25 `search` is still **not** sped up by warm
- `--background` for fire-and-forget CLI warm without waiting

**When to use**
- Expert rebuild: `tldr warm <path>` while daemon already owns the project
- CI that already started a daemon and wants an explicit warm kick

**When NOT to use**
- First-time project setup — use **`tldr init`** instead of `daemon start && warm`
- Single one-shot query — use the analysis command (or `--oneshot`)
- Want disk cache size — `tldr cache stats`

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

**Killer detail (2026-07-18)**: Help text still says "call graph cache", but **daemon-routed warm** also drives **`semantic_index`** (status shows `building` during WarmJob). BM25 `search` remains independent. Prefer **`tldr init`** so users never learn a two-step start+warm dance.

**Other footguns**
- A bad PATH produces the bizarre error "Read-only file system (os error 30)" because the canonicalize fallback chains into a write attempt at `/` — verify the path exists externally before invoking, the error message is genuinely misleading.
- There's no `--force` flag. Prefer `tldr init` for bring-up; use `tldr daemon status -p …` to see `semantic_index` / `busy` rather than clearing caches by hand.

**Source**: `research/tldr/ops/warm.md`
