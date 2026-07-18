# `tldr embed`

> **Before writing the Usage block**: check `verified-invocations.md` in this group's
> `tool-cards/ops/` directory and copy the canonical syntax verbatim.
> Do NOT reconstruct syntax from prose — that is how hallucinated flags get introduced.

**Pitch**: Offline/standalone vector-store builder. **Not** the interactive path when a daemon owns the project.

**Why reach for it**
- CI/offline builds with **no** live daemon
- Model/granularity experiments (`-m`, `-g`) without a service

**When to use**
- No daemon covering the path; explicit offline embed
- After `tldr daemon stop` if you truly want a local store rebuild

**When NOT to use**
- Normal projects — use **`tldr init`** (daemon warm-if-cold builds semantic store)
- Daemon already up — **embed REFUSES** (verified 2026-07-18); use `tldr warm <path>` instead
- Keyword search — `tldr search`

**Usage (copy from `verified-invocations.md` — do not reconstruct)**:
```bash
tldr embed <path>                        # function granularity, arctic-m model (defaults)
tldr embed <path> -g file -m arctic-xs   # file chunks, smaller model
tldr embed <path> -o embeddings.json     # write the embedding report to a file
```

**Output in plain words**: A JSON report with chunk count, model used, granularity, and cache status.

**Killer detail**: With a live daemon, embed exits 1 and tells you to run `tldr warm` or `tldr daemon stop` (live-probed). Also: `--langs` takes file **extensions** (`py,rs,ts`), not language names.

**Verified benchmark** (Stock-Monitor @ `7542871`, Apple Silicon ARM64, 2026-05-28):

| Scope | Files | LOC | Chunks | Model | First-run time |
|---|---|---|---|---|---|
| `.` (full repo, incl. dist) | ~16,606 | — | 17,188 | arctic-m | **36.46 min** |
| `backend/` | 56 | 45,406 | 1,397 | arctic-m | ~3 min (est.) |
| `webui/src/` | 305 | 130,953 | ~2,000 | arctic-m | ~4 min (est.) |

> Note: full-repo chunk count is inflated by `webui/dist/` minified JS bundles. Use `--langs py,ts,tsx` or scope to source dirs to avoid embedding build artifacts.

**Second-run time**: ~2.5 seconds for 1,397 chunks when all are cached. Subsequent `tldr semantic` queries against a warm index complete in **~260 ms**.

**Source**: `research/tldr/ops/embed.md` (full dossier with benchmarks and behavioral observations)
