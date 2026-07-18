# Command: `tldr init`

> ⚠️ **Maintainer-facing internals — do not propagate.** The file and folder locations in this dossier (e.g. `crates/…`, `~/.tldr/…`, on-disk cache and state paths) — together with source-line citations and internal symbol names — exist here only to keep the dossier reproducible and auditable. **They must NOT appear in any other file.** No `SKILL.md`, tool card, `AGENTS.md`, or runbook may reference a file path, source line, or internal symbol taken from this dossier. Those files address `tldr` only through its CLI surface: subcommands, flags, output schema, exit codes, and recovery hints.

## Environment Pin

| Field | Value |
|---|---|
| `tldr --version` | 0.4.0 |
| Binary SHA-256 | `3c8e6837ce7037fc19eb7eecfdbb4ec09587a25092b4de770a98e4e83d08ddab` (`~/.local/bin/tldr`) |
| Upstream tree | local `tldr-code` @ `084227e` **plus uncommitted** `tldr init` / lifecycle (feature TLDR-pcm); pin the **binary hash**, not only git SHA, until init is committed |
| Build features | `semantic` (release) |
| Target for probes | ephemeral dirs under `/tmp/tldr-dossier-probe-*` |
| Daemon state at probe time | toggled by init/remove |
| OS | darwin 25.5.0 arm64 |
| Probe date | 2026-07-18 |

**Hard verification:** probes re-run live this date; artifacts in [`init.probes/`](./init.probes/).

See also: [tool card](../../tool-cards/ops/init.md), [verified-invocations ops](../../tool-cards/ops/verified-invocations.md).

---

## Ground Truth (`tldr init --help`)

```text
Initialize project lifecycle (daemon + LaunchAgent) or tear it down with --remove

Usage: tldr init [OPTIONS]

Options:
  -p, --project <PROJECT>
          Project root (default: current directory)
          [default: .]

      --remove
          Tear down LaunchAgent + stop daemon for this project.
          Keeps `.tldr/config.json`, caches, and log files

  -f, --format <FORMAT>   [default: json]
  -l, --lang <LANG>
  -q, --quiet
  -v, --verbose
      --oneshot           (global; not meaningful for init lifecycle)
  -h, --help
```

---

## Intent & product contract (verified)

| Intent | Command |
|--------|---------|
| New folder → ready for analysis | `tldr init` or `tldr init -p <path>` |
| Tear down service | `tldr init --remove` |
| User must **not** need | separate `tldr warm` for first readiness (daemon warm-if-cold + init queues warm) |
| Expert force rebuild | still `tldr warm <path>` |
| Offline embed | only when **no** daemon owns project; else refuse |

**macOS:** installs LaunchAgent with absolute `--project` + stdout/stderr log paths.  
**Non-macOS:** daemon-only path (no LaunchAgent).

---

## Output Shape

| Aspect | Value |
|---|---|
| Default format | `json` |
| Formats that work | `json`, `text`, `compact` (text exercised) |
| Typical size | small (<2KB) |

### `init` (action=init) top-level keys

- `status` (string) — `"ok"`
- `action` (string) — `"init"`
- `project` (string) — canonical absolute path
- `label` (string) — LaunchAgent label
- `plist_path` (string\|null) — absolute plist path on macOS
- `daemon` (string) — e.g. `"running"` / `"not_running"`
- `warm` (string) — e.g. `"queued_or_ok"`, or `error: …`
- `logs` (object) — `{ stdout, stderr, daemon }` absolute paths
- `message` (string) — human note

**Captured happy shape:** [`01-happy.json`](./init.probes/01-happy.json)

### `init --remove` top-level keys

- `status`, `action`=`"remove"`, `project`, `label`, `plist_path`, `daemon`=`"stopped"`, optional `logs`, `message`

**Captured:** [`06-remove.json`](./init.probes/06-remove.json)

### Side-effect files (CLI-visible contract)

After successful init (when project dir is writable):

- Project config seed (if missing)
- Ignore stub (if missing)
- Machine binding file under project `.tldr/` (removed on `--remove`)
- LaunchAgent plist (macOS; removed on `--remove`)
- Log parent dirs created; log **files** retained on remove

**service binding shape (verified):** [`service-json-shape.json`](./init.probes/service-json-shape.json)

---

## Probe Matrix

| # | Probe | Type | Exit | Evidence |
|---|-------|------|------|----------|
| P01 | `tldr init -p <tmp> --format json` | happy | 0 | [`01-happy.json`](./init.probes/01-happy.json) |
| P02 | `tldr daemon status -p <tmp>` after init | happy | 0 | status `running`, `busy` may include `warm-build`, `semantic_index.state` may be `building` |
| P03 | `tldr structure <tmp>` after init | happy | 0 | analysis works without manual warm |
| P04 | `tldr embed <tmp>` while daemon up | failure-policy | 1 | refuse message → warm or daemon stop ([`04-embed-refuse-while-daemon.txt`](./init.probes/04-embed-refuse-while-daemon.txt)) |
| P05 | second `tldr init -p <tmp>` | idempotent | 0 | `message` refresh; same label |
| P06 | `tldr init --remove -p <tmp>` | happy-teardown | 0 | [`06-remove.json`](./init.probes/06-remove.json) |
| P07 | `tldr daemon status -p <tmp>` after remove | happy | 0 | `not_running` |
| P08 | `tldr init -p /no/such/path` | failure-badpath | 1 | stderr: `project path does not exist: … — create the directory first` |

### Observations

- **P01:** Creates lifecycle in one shot; `daemon: running`, `warm: queued_or_ok` — agent should not chain a separate warm for first use.
- **P02:** Warm is async; `semantic_index.state: building` + `liveness.busy[{label:warm-build}]` is normal immediately after init.
- **P03:** Graph/structure usable while warm still building (compute-on-miss / partial cache).
- **P04:** Embed is **not** the blessed path beside a live daemon.
- **P05:** Safe to re-run init (supervisor refresh).
- **P06/P07:** Remove stops daemon and drops binding; config retained.
- **P08:** Recovery: create directory, then re-run init.

---

## Agent Synthesis (for SKILL.md authors)

1. **Primary project bring-up:** `tldr init` (or `tldr init -p "$(pwd)"` / absolute path).
2. **Primary teardown:** `tldr init --remove`.
3. **Do not teach** `daemon start` + `warm` as the default two-step for new projects.
4. **Session check:** `tldr daemon status -p "$(pwd)"` — if not running and project already inited, `tldr init` (idempotent) or `tldr daemon start -p "$(pwd)"`.
5. **CI / no daemon:** `--oneshot` on analysis commands.
6. **Force index rebuild:** `tldr warm <path>` (expert).
7. **Logs:** init JSON `logs.stdout` / `logs.stderr` / `logs.daemon` — point operators there on failure.
8. **Never invent** `tldr-ctl` as required — removed from recommended path; init owns LaunchAgent on macOS.

---

## Source Code Reality (maintainers only)

- CLI: `crates/tldr-cli/src/commands/init.rs`
- Lifecycle: `crates/tldr-cli/src/lifecycle/`
- Template: `crates/tldr-cli/templates/launchd/daemon.plist.template`
- Warm-if-cold on daemon ready: `crates/tldr-cli/src/commands/daemon/daemon.rs` after `daemon_ready`
- Beads: TLDR-pcm (closed)

---

## Re-audit banner

**2026-07-18 — initial dossier.** Command did not exist in prior 64-command corpus. All claims above are live-probed against binary SHA `3c8e6837…`.
