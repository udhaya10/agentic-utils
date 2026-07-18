# tldr daemon

> **Before writing the Usage block**: check `verified-invocations.md` in this group's
> `tool-cards/ops/` directory and copy the canonical syntax verbatim.
> Do NOT reconstruct syntax from prose — that is how hallucinated flags get introduced.

**Pitch**: Low-level control plane for the per-project analysis daemon (start/stop/status/list/query/notify). For **project bring-up**, prefer **`tldr init`** (installs service + ensures daemon + queues warm).

**Why reach for it**
- `status -p` exposes Salsa counters, `semantic_index` state, liveness/busy (e.g. `warm-build`), memory
- `list` / `stop --all` for multi-daemon registry
- Under **ADR-10**, analysis commands need a running daemon or `--oneshot`

**When to use**
- Health: `tldr daemon status -p "$(pwd)"` (always absolute/`$(pwd)` when multiple daemons exist)
- Power-user start/stop without re-running full init
- `tldr daemon list`

**When NOT to use**
- First-time project setup — **`tldr init`**
- Teardown of LaunchAgent + binding — **`tldr init --remove`**
- One-off analysis — `--oneshot` on the command
- On-disk cache size — `tldr cache stats`

**Usage (copy from `verified-invocations.md` — do not reconstruct)**:
```
tldr daemon [OPTIONS] <COMMAND>
```
```
# Prefer for new projects:
tldr init -p "$(pwd)"
# Health:
tldr daemon status -p "$(pwd)"
tldr daemon list
# Power-user:
tldr daemon start -p "$(pwd)"
tldr daemon stop -p "$(pwd)"
```

**Output in plain words**: Each subcommand returns its own JSON shape — `start` emits `pid + socket + message`, `status` emits running-state plus uptime, Salsa counters, and (when available) liveness/idle-deadline, semantic-index state, and process memory (RSS), `list` emits an array of registered daemons, `notify` reports dirty-file accumulation against a 20-file reindex threshold.

**Killer detail**: Every subcommand has a different top-level schema — agents schema-validating output must branch on the subcommand name, not assume a single envelope.

**Other footguns**
- `stop` is idempotent (exit 0 even when no daemon was running), so scripts can call it without state checks; `start` on an already-running daemon errors with the PID echoed for manual kill.
- `notify <FILE>` enforces a "file must be inside project root" security check (exit 1 otherwise) — prevents the daemon API from being used to probe arbitrary paths.

**Source**: `research/tldr/ops/daemon.md`
