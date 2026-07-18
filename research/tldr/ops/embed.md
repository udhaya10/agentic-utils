# Command: `tldr embed`

> ⚠️ **Maintainer-facing internals — do not propagate.** The file and folder locations in this dossier (e.g. `crates/…`, `~/.tldr/…`, on-disk cache and state paths) — together with source-line citations and internal symbol names — exist here only to keep the dossier reproducible and auditable. **They must NOT appear in any other file.** No `SKILL.md`, tool card, `AGENTS.md`, or runbook may reference a file path, source line, or internal symbol taken from this dossier. Those files address `tldr` only through its CLI surface: subcommands, flags, output schema, exit codes, and recovery hints.

## Environment Pin

| Field | Value |
|---|---|
| `tldr --version` | 0.4.0 |
| Build features | `semantic` (compiled from source with `--features semantic`) |
| Upstream `tldr-code` pinned to | local clone @ `8e545bc` (2026-06-28, v0.4.0) |
| Target repo | Stock-Monitor @ commit `7542871` (branch `dhan-integrations`) |
| Routing model | **ADR-10 no-silent-fallback** — `embed` is daemon-capable; with a daemon owning the store it **refuses standalone embedding** (`876ecd7`) and defers to the supervisor/daemon; `--oneshot` (alias `--local`) is the only sanctioned local one-off path |
| OS | darwin 26.2 (macOS) |
| Machine | Apple Silicon ARM64 |
| Probe date | 2026-06-30 (re-audit); original audit 2026-05-28 |

---

## Re-audit 2026-07-18 — refuse message VERIFIED live

> **Binary pin:** same as init dossier (`3c8e6837…`).

### Live refuse (daemon owns project)

```text
Error: a tldr daemon owns this project's index (<project>) and builds it for you — standalone `tldr embed` here would be a second writer of the same store (rebuild livelock / cache race).

Instead:
  • run `tldr warm <path>` to (re)build the index via the daemon, or
  • `tldr daemon stop` first if you really want a one-off local build.
```

Exit code **1**. Captured in `init.probes/04-embed-refuse-while-daemon.txt` (same session as init probes).

### Agent guidance (updated)

- **Interactive projects:** prefer `tldr init` (daemon + warm-if-cold). Do not call `embed` while daemon is up.
- **If daemon already up:** `tldr warm <path>` for index rebuild — not embed.
- **Offline/CI without daemon:** `tldr embed <path>` remains valid standalone builder.
- Help text may still lag product wording (`tldr init`); refuse stderr is authoritative.


---

## Re-audit 2026-06-30 — what changed since the 2026-05-28 audit

Re-verified against `tldr embed --help` ONLY (per concurrency rules, no actual embed/index build was run this re-audit). The `embed` subcommand still generates code-chunk embeddings, but its CLI surface and routing model changed materially since the original audit. Concrete deltas for THIS command:

1. **`PATH` is now REQUIRED** (corrected 2026-06-30). Old help showed `[PATH]` optional with "default: current directory". Current help: `Usage: tldr embed [OPTIONS] <PATH>` / "Path to file or directory to embed" — there is no implicit `.` default anymore. Commands in the verified benchmarks below that ran as `tldr embed .` still work, but the `.` must now be supplied explicitly.
2. **ADR-10 "no silent fallback" applies to `embed`.** A new global **`--oneshot`** flag (alias **`--local`**) appears in `embed --help`: "daemon-capable commands require a running daemon by default and fail loudly when it is absent. `--oneshot` is the ONLY sanctioned way to run a one-off local compute without a daemon." `embed` is now daemon-capable rather than always-local.
3. **Daemon-owns-store refusal (`876ecd7`).** When a daemon owns the embedding store, `tldr embed` **refuses standalone embedding** — the supervisor/daemon manages embedding instead. (Live refusal NOT exercised this re-audit because embed/index builds are out of scope; confirmed via the ADR-10 `--oneshot` text in `--help` plus upstream commit `876ecd7`.)
4. **`--include-vectors` REMOVED.** The old `--include-vectors` flag (raw embedding vectors in output) is gone from current help. `-o, --output <OUTPUT>` now reads "Output file (JSON). If not specified, prints to stdout" — it is no longer gated on `--include-vectors`.
5. **`--no-cache` ADDED** — "Disable embedding cache" (new flag, not present at original audit).
6. **`--langs` help expanded** to stress it takes file **extensions**, not language names: "Values are parsed by `Language::from_extension` … Language names (`rust`, `python`) are NOT accepted here; use the global `--lang <LANG>` flag for name-based selection. Passing an unknown extension silently drops that entry from the filter."
7. **Model default no longer printed in help.** `-m, --model` lists `arctic-xs, arctic-s, arctic-m, arctic-m-long, arctic-l` but the `[default: arctic-m]` annotation was dropped from `--help`. The runtime default is still `arctic-m` (B1 output below records `"model": "arctic-m"` from a no-`-m` run). The model family is **snowflake-arctic**; there are NO `bge-large-en-v1.5` references in this dossier (that model name, removed upstream in `9b805f6`, would be WRONG).
8. **Global format/lang/quiet/verbose flags** now surface in `embed --help` (`-f/--format`, `-l/--lang`, `-q/--quiet`, `-v/--verbose`), consistent with the rest of the CLI.

---

## Ground Truth (`tldr embed --help`)

> Captured 2026-06-30 (re-audit). Replaces the 2026-05-28 capture; deltas are itemized in the re-audit section above (PATH now required, `--include-vectors` removed, `--no-cache`/`--oneshot` added, model default annotation dropped, `--langs` help expanded).

```text
Generate embeddings for code chunks

Usage: tldr embed [OPTIONS] <PATH>

Arguments:
  <PATH>
          Path to file or directory to embed

Options:
  -o, --output <OUTPUT>
          Output file (JSON). If not specified, prints to stdout

  -g, --granularity <GRANULARITY>
          Chunking granularity: "file" or "function"
          [default: function]

  -m, --model <MODEL>
          Embedding model: arctic-xs, arctic-s, arctic-m, arctic-m-long, arctic-l

      --langs <LANGS>
          Filter by language via file extensions (comma-separated, e.g., `--langs rs,py`).
          Values are parsed by `Language::from_extension`, which accepts file extensions such
          as `rs`, `py`, `ts`, `go`, `java`, `rb`, `kt`, `cpp`. Language names (`rust`,
          `python`) are NOT accepted here; use the global `--lang <LANG>` flag above for
          name-based single-language selection. Passing an unknown extension silently drops
          that entry from the filter.

      --no-cache
          Disable embedding cache

  -f, --format <FORMAT>
          Output format [default: json]  (json, text, compact)

  -l, --lang <LANG>
          Programming language (auto-detect if not specified)

  -q, --quiet
          Suppress progress output

  -v, --verbose
          Enable verbose/debug output

      --oneshot
          Compute locally in-process instead of routing through the daemon.
          ADR-10 (no silent fallback): daemon-capable commands require a running daemon by
          default and fail loudly when it is absent. `--oneshot` is the ONLY sanctioned way
          to run a one-off local compute without a daemon.
          [aliases: --local]

  -h, --help
          Print help (see a summary with '-h')
```

---

## Verified Benchmarks

### B1 — Full repo, arctic-m, cold start

**Command:**
```bash
tldr embed .
```

**Repo profile at time of run:**

| Metric | Value |
|---|---|
| Scope | `.` (full repo — includes `webui/dist/` build artifacts) |
| Backend Python files | 56 files, 45,406 LOC |
| Frontend `webui/src/` files | 305 files (TS/TSX/JS/JSX), 130,953 LOC |
| Top-level Python files | 12 files |
| **Meaningful source total** | **373 files, ~176K LOC** |
| Files skipped by tldr | 2 (parse errors or unsupported) |

**Output:**
```json
{
  "path": ".",
  "model": "arctic-m",
  "granularity": "function",
  "chunks_embedded": 17188,
  "chunks_cached": 0,
  "latency_ms": 2187312
}
```

**Interpretation:**

| Field | Value | Notes |
|---|---|---|
| `chunks_embedded` | 17,188 | All freshly embedded — confirmed cold start |
| `chunks_cached` | 0 | Nothing was pre-cached |
| `latency_ms` | 2,187,312 | **36.46 minutes** — one-time cost, all-in-memory until completion |

> **Key observation**: The 17,188 chunk count is much larger than the 373 meaningful source files because tldr also parsed `webui/dist/` minified JS bundles. A scope-limited embed (e.g. `backend/` + `webui/src/`) would reduce this significantly.

---

### B2 — backend/ only, arctic-m, cold start (inferred from semantic probe)

From `tldr semantic "database connection" backend/` immediately after B1:

```
Building index for 1397 chunks...
All chunks cached - skipping embedder initialization
```

| Metric | Value |
|---|---|
| Scope | `backend/` |
| Files | 56 Python files, 45,406 LOC |
| Chunks | 1,397 |
| Cache state | All hits (populated by B1) |
| Index build from cache | ~2.5 seconds |
| Query latency | 262 ms |

> **Key insight**: After a full-repo embed, any scoped re-run (e.g. `tldr semantic "..." backend/`) builds its index entirely from cache in ~2.5s — no re-embedding needed.

---

## Behavioral Observations

### Daemon ownership & routing (2026-06-30 re-audit)
- Under **ADR-10 (no silent fallback)** `embed` is daemon-capable. When a daemon owns the embedding store, `tldr embed` **refuses standalone embedding** (`876ecd7`, "refuse standalone embed when a daemon owns the store") — the **supervisor/daemon manages embedding**, not an ad-hoc CLI invocation. This prevents two writers racing the same store.
- To compute a one-off embed locally without a daemon, pass the global **`--oneshot`** flag (alias **`--local`**), surfaced in `embed --help`.
- **Verification note:** the live refusal was NOT exercised this re-audit — embed/index builds are out of scope under the concurrency rules. The refusal is evidenced by (a) the ADR-10 `--oneshot` text present in `embed --help` and (b) upstream commit `876ecd7`. Labeled accordingly; treat the exact refusal message as **unverified this re-audit**.

### Cache architecture
- Cache key: `file_path : function_name : content_hash : model` (verified from `cache.rs:82-90`)
- Cache is a **flat global store** at `~/.tldr/embeddings/cache.json` — not scoped to the path argument
- Consequence: `tldr embed backend/` followed by `tldr embed .` reuses all backend/ work — the wider scope only embeds what wasn't already cached

### Change detection (automatic, no manual action needed)
On every cache read, two checks fire in sequence:
1. **File mtime** — if the file's modification time is newer than `cached_at`, the entry is discarded and re-embedded
2. **Content hash** — the cache key includes MD5 of function content; changed content = different key = automatic miss

After editing files, simply re-run `tldr embed <path>` or `tldr semantic`. Only changed functions are re-embedded; unchanged ones are cache hits.

### Write behavior (critical footgun)
- The cache is held **entirely in RAM** during the embed run
- It is written to disk via atomic rename (`cache.json.tmp` → `cache.json`) only on `flush()` or `Drop`
- A `SIGKILL` (`kill -9`) skips `Drop` — **all progress is lost**
- A clean `Ctrl+C` (SIGTERM) may flush partial results via `Drop`, but is not guaranteed
- **Implication**: there is no resume capability. If the process is killed, the full embed must be restarted

### Model isolation
- Each model's embeddings are stored as separate cache entries (model name is part of the key)
- `tldr semantic` uses ONE model per query and searches only that model's entries
- **Mixing models across paths is broken for cross-path queries** — `backend/` embedded with `arctic-xs` and `webui/src/` embedded with `arctic-m` cannot be searched together with any single `tldr semantic` command
- Pick one model for the entire repo

### No progress output
- `tldr embed` is completely silent during the run — no progress bar, no chunk counter, no ETA
- All output is written to the terminal stdout/stderr at the very end
- The only way to confirm it is progressing: `ps aux | grep "tldr embed"` (CPU usage), then `sample <pid> 3` to confirm the process is in an active compute loop, not hung

### Recommended model choice
- `arctic-m` (runtime default): 36.46 minutes for 17,188 chunks on Apple Silicon ARM64 — use when quality matters and you can afford the one-time cost. *(Corrected 2026-06-30: `--help` no longer prints the `[default: arctic-m]` annotation, but a no-`-m` run still records `"model": "arctic-m"` — see B1. Family is snowflake-arctic; arctic-xs/s/m/m-long/l are the only valid names.)*
- `arctic-xs`: significantly faster (estimated 5–10× speedup) — use for large repos or when iteration speed matters more than quality
- **You cannot mix models across paths for unified search** — pick one before first embed

---

## Scope Strategy

Prefer scoped embeds over full-repo embeds on large codebases:

| Strategy | Command | Chunks (est.) | First-run time (est.) |
|---|---|---|---|
| Full repo (incl. dist) | `tldr embed .` | 17,188 | **36.46 min** (verified) |
| Backend only | `tldr embed backend/` | 1,397 | ~3 min (est.) |
| Frontend src only | `tldr embed webui/src/` | ~2,000 (est.) | ~4 min (est.) |
| Backend + frontend src | both above sequentially | ~3,400 | ~7 min (est.) |

After a scoped embed, extending to `.` only embeds the unscoped remainder — prior work is reused from cache.

---

## Open Upstream Issues

| Issue | Impact | Status |
|---|---|---|
| No incremental disk write / no resume | Kill = lose all progress; large repos must restart from zero | Not filed as of 2026-05-28 |
| No progress output | Agent/user cannot tell if process is hung or computing | Not filed as of 2026-05-28 |
| `webui/dist/` not ignored by default | Inflates chunk count from 373 source files to 17,188; wasted embed time on minified bundles | Add `.tldrignore` or pass `--langs py,ts,tsx` |

### Workaround for dist inflation
```bash
# Option A: scope explicitly to source dirs
tldr embed backend/ webui/src/

# Option B: filter by extension (skips .js dist bundles)
tldr embed . --langs py,ts,tsx
```
