<!-- BEGIN TLDR-AGENT-SKILLS hash:303bbc5f -->
## tldr-code — Code Exploration Rules

This project has **tldr-code** installed. Agents MUST use `tldr` commands and `tldr-*` skills for all codebase exploration — not shell tools.

### Rule: daemon-capable commands need a running daemon (ADR-10)

Most analysis commands route through a background daemon under **ADR-10 "no silent fallback"**: with no daemon they FAIL LOUDLY (e.g. `Error: daemon not running — start it with: tldr daemon start`) instead of silently computing locally. Once per session, check whether one is available (read-only, always safe):

```bash
tldr daemon status -p "$(pwd)"
```

Then:

- **A daemon is running** — or a supervisor (e.g. `tldr-ctl`) keeps one alive for this project — → do nothing; just run your commands, they route through it automatically.
- **No daemon is running** → either start one for the session:
  ```bash
  tldr daemon start -p "$(pwd)"
  ```
  or add the global `--oneshot` (alias `--local`) flag for a single one-off local run, e.g. `tldr --oneshot structure .`.

Prefer a persistent daemon for multi-command sessions (it caches across calls); use `--oneshot` for isolated one-offs. Don't warm or embed by hand — the structural cache builds on demand and the vector index is managed for you (by the daemon, or a supervisor if present).

### Rule: do NOT use shell tools for code exploration

**Do not use** `rg`, `grep`, `find`, `cat`, `sed`, `awk`, or `ls -R` to explore the repository when a `tldr` command or `tldr-*` skill can answer the question.

| Goal | Use |
|---|---|
| "Explore the repo structure" | `tldr-orient-codebase` skill |
| "Find where X is handled" | `tldr-locate-code` skill |
| "Understand this function/file" | `tldr-understand-function` skill |
| "Search for code by concept" | `tldr search "concept"` |
| "Map dependencies or coupling" | `tldr-architecture` skill |
| "Find callers or usages" | `tldr-trace-relationships` skill |
| `grep -r "pattern" src/` | `tldr search "pattern"` |
| `find . -name "*.rs" \| xargs grep "X"` | `tldr find X` |
| `rg --files` | `tldr structure .` |

**Why**: tldr is AST-based (not regex), token-efficient (replaces 3–10 file reads with one query), and ~35× faster when the daemon is warm.

### Required routing — intent to skill

When the user's request matches any of these intents, load the corresponding skill first:

| User intent | Load this skill |
|---|---|
| "Explore the repo" / "orient me" / "give me a tour" | `tldr-orient-codebase` |
| "Find where X is" / "locate this feature/symbol/concept" | `tldr-locate-code` |
| "Explain this function/file" / "understand X" | `tldr-understand-function` |
| "Map the architecture" / "show dependencies/coupling" | `tldr-architecture` |
| "Who calls X?" / "show callers/usages/relationships" | `tldr-trace-relationships` |

### Rule: understand the three performance worlds before choosing a command

tldr-code has three independent performance worlds. Their caches are held by the daemon (and kept warm by a supervisor such as `tldr-ctl` if one is running):

| World | Commands | Cache | Notes |
|-------|----------|-------|------------|
| **Graph traversal (Salsa)** | `calls`, `dead`, `hubs`, `impact`, `whatbreaks`, `slice`, `tree`, `structure` | Salsa cache | Daemon builds it on demand; `tldr warm` can pre-populate it. A supervisor may keep it warm. |
| **BM25 text search** | `search` | None — rescans all files at query time | Scales with file count; computes locally. |
| **Vector semantic search** | `semantic`, `similar` | Vector index (built via `tldr embed`) | Daemon-served ("one warm path"): with no daemon, `semantic` errors instead of building inline. |

**Warm health check**: once a daemon is up, `tldr dead .` returning fast (25ms on a small project, ~1s on a large one) means the Salsa cache is live. Do NOT use `tldr search` as a warm health check — it bypasses Salsa entirely.

**If `search` is slow** (e.g. ~5s on a 171-file repo), scope to a subdirectory — warming won't help. **If `semantic` errors or returns nothing**, ensure a daemon is running (`tldr daemon start -p "$(pwd)"`) and its vector index has warmed — a supervisor (`tldr-ctl status`) may still be building it.

### Allowed exceptions

Shell tools are permitted **only** when:

1. Reading `AGENTS.md` itself or other non-code files (markdown docs, configs) explicitly named by the user.
2. Running validation commands — tests, lint, typecheck, build.
3. `tldr` is unavailable or a `tldr` command fails — say so explicitly before falling back.
4. Applying or verifying an edit in a single already-identified file.

If using an exception, keep it narrow. Do not use shell tools for broad exploration.

### Available skills — pick by intent

- `tldr-locate-code` — find any symbol, function, or concept by name or description
- `tldr-understand-function` — deep-dive a specific function or method
- `tldr-orient-codebase` — structural overview of the repo
- `tldr-trace-relationships` — follow call chains and cross-file dependencies
- `tldr-trace-data-flow` — trace how data moves through the system
- `tldr-change-impact` — blast radius of a proposed change
- `tldr-architecture` — high-level architecture and module boundaries
- `tldr-runtime` — diagnose daemon state, inspect caches, view live stats
- `tldr-fix-and-detect` — find bugs, anti-patterns, and duplicates
- `tldr-audit-security` — security vulnerability review
- `tldr-audit-complexity` — complexity hotspots
- `tldr-audit-smells` — code smell detection
- `tldr-audit-coverage` — coverage gaps
- `tldr-audit-api` — API surface analysis
- `tldr-setup-check` — diagnose tldr installation and verify setup
<!-- END TLDR-AGENT-SKILLS -->
