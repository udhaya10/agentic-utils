# tldr semantic

> **Before writing the Usage block**: check `verified-invocations.md` in this group's
> `tool-cards/search/` directory and copy the canonical syntax verbatim.
> Do NOT reconstruct syntax from prose — that is how hallucinated flags get introduced.

**Pitch**: Natural-language code search backed by local Arctic embeddings — describe the concept, get the functions that implement it.

**Why reach for it**
- Bridges the vocabulary gap that breaks BM25 search (`"payment retry logic"` finds `TransactionProcessor.with_backoff`)
- Runs fully local (Arctic embeddings, no API calls), served by the warm daemon
- "One warm path": once the daemon's vector index is warm, queries are sub-second; with no daemon it fails fast instead of building inline
- Returns function spans with line ranges and a 5-line snippet — enough to triage without opening files

**When to use**
- The agent knows what the code *does* but not what it's *called*
- Onboarding to an unfamiliar codebase by concept ("rate limiting," "auth middleware")
- Locating an entry point before handing off to `extract`, `context`, or `impact`

**When NOT to use**
- Searching by exact symbol, token, or regex — `tldr search` is faster and deterministic
- Comparing two known fragments — use `tldr dice` (syntactic) or `tldr similar` (semantic, file-anchored)
- When no daemon is running — `semantic` no longer builds an index inline; it errors `Error: daemon not started — run tldr daemon start`. Start a daemon and let its vector index warm first.

**Usage (copy from `verified-invocations.md` — do not reconstruct)**:
```
tldr semantic [OPTIONS] <QUERY> [PATH]
tldr semantic "database connection" backend/providers
tldr semantic "database" backend/providers -n 3
```

**Output in plain words**: A ranked list of function-level result cards (file, class, function, score, line span, 5-line snippet) plus index metadata: `total_chunks`, `matches_above_threshold`, `cache_hit`, `latency_ms`.

**Killer detail**: `semantic` is now DAEMON-SERVED ("one warm path"). With no daemon it does NOT build an index inline — it fails fast with `Error: daemon not started — run tldr daemon start`. So an empty or failed result usually means "no warm daemon," not "no matches": ensure a daemon is running and its vector index has warmed before trusting results. (The old inline-build flags `--langs`/`--no-cache` are parked in this model.)

**Source**: `research/tldr/search/semantic.md`
