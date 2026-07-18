# Tool card: `tldr init`

> Agent-facing. CLI surface only. No crate paths.

## When to use

| Goal | Command |
|------|---------|
| Make this folder a tldr project and bring daemon up | `tldr init` |
| Same for an absolute path | `tldr init -p /abs/path` |
| Tear down LaunchAgent + stop daemon | `tldr init --remove` |
| Tear down for a path | `tldr init --remove -p /abs/path` |

**Not for:** one-off analysis without a project service → use analysis cmds with `--oneshot`.  
**Not for:** force-rebuilding indexes only → `tldr warm <path>`.

## Usage (canonical)

```
tldr init [OPTIONS]
tldr init --remove [OPTIONS]
```

Flags: `-p/--project <PATH>` (default `.`), `--remove`, global `-f/-q/-v`.

## What it does (verified)

1. Seeds project config + ignore stub if missing  
2. macOS: installs/refreshes LaunchAgent with **absolute** `--project`  
3. Ensures daemon is **running** for that project  
4. Queues **warm** (async; includes graph cache + semantic store when daemon WarmJob runs)  
5. Prints log paths (`logs.stdout`, `logs.stderr`, `logs.daemon`)  
6. `--remove`: stops daemon, removes LaunchAgent binding; **keeps** config/cache/logs  

## Killer details

- **Idempotent:** second `tldr init` refreshes; safe.  
- **Warm is not a separate user step** after init for first readiness.  
- **Immediately after init**, `daemon status` may show `semantic_index.state: "building"` and `busy: [{label: "warm-build"}]` — normal.  
- **Multi-project:** always pass `-p` with a real project root (not a parent of many repos).  
- **Embed while daemon up:** fails with refuse message; use warm / stop daemon (see embed card).

## Common mistakes

| Mistake | Fix |
|---------|-----|
| `daemon start` + `warm` as default onboarding | Use `tldr init` |
| Assuming warm finished when init returns | Poll `tldr daemon status -p …` until not busy / semantic warm if needed |
| `tldr init` on non-existent path | Create dir first |
| Expecting `--remove` to delete all `.tldr` data | Only service binding removed |

## Composition

- After init → any analysis skill (`structure`, `calls`, `semantic` when index warm)  
- If daemon down mid-session → `tldr init` (refresh) or `tldr daemon start -p "$(pwd)"`  
- CI without service → `--oneshot` on commands  

## Evidence

Dossier: `research/tldr/ops/init.md` (probes 2026-07-18).
