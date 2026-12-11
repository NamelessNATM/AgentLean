[← Toolbox](README.md) · [Compatibility](compatibility.md)

# Getting started

> [!IMPORTANT]
> These are staged adoption instructions, not a validated one-command reproduction of the historical AgentLean environment. Start in a disposable project and preserve the current working setup. Installing upstream components does not reproduce local modifications.

## 1. Establish your own baseline

Choose a genuine task with a starting revision, written requirements, bounded scope and acceptance tests. Record the client executable and version, model, reasoning settings, configuration, existing hooks, tool versions and quota windows. Measure all parent and worker input, cache, output and elapsed time. Retain the test results and actual completed work. G0 remains unmeasured for AgentLean; the recovered historical mixed workloads are not a valid control.

## 2. Back up and isolate

- Record `git status --short` and `git rev-parse HEAD` in the target project. Use separate worktrees for comparisons when practical.
- Identify `CODEX_HOME`, XDG directories, `command -v codex` and `codex --version` in the actual runtime, including the IDE. A separate host CLI can use a different version or data store.
- Copy only configuration files you intend to change into a private timestamped backup; protect permissions. Avoid copying authentication state into a repository or uploading configuration containing credentials.
- Read upstream instructions and licenses; choose a release and record the exact version or commit. Inspect scripts and hooks before enabling them. Do not run two plugin/standalone paths for the same integration.

## 3. Adopt one change at a time

The [optional modular installer](../installer/README.md) can preview and manage AgentLean-owned files and policy blocks with private backups and component rollback. It does not install external packages or change providers or hooks. Follow the manual guides below for upstream prerequisites and live verification.

| Step | Action | Verify before continuing |
| --- | --- | --- |
| A | [Measure](components/codeburn.md) | Usage counters reconcile with logs |
| B | [Graphify](components/graphify.md), then [Ponytail](components/ponytail.md) | Correct source navigation; no omitted requirements |
| C | [Headroom](components/headroom.md) | Correct provider routing; full evidence recovery |
| D | [RTK](components/rtk.md), then [Context Mode](components/context-mode.md) | Output integrity, exit codes, approved tool access |
| E | [Compact Handoff](components/compact-handoff.md) | Exact-session checkpoint recovery |
| F | [QuotaGuard](components/quota-guard.md), then [Long Jobs](components/long-jobs.md) | [AgentLean quota-aware integration](../integrations/README.md); verify fail-closed admission if used; event-only completion first |
| G | [Native model routing](components/model-routing.md) | Actual model, scope, ancestry, waiting, total cost |

Order here is recommended for debugging and may differ from historical installation chronology. If a component has no measurable benefit or causes regressions, remove it. Don't install a feature solely to reach a higher level.

## 4. Measure and decide

Record before/after metrics at a stable checkpoint. Count raw cumulative input (including cached), uncached input, output, inference records, outer calls, polls, errors, verification results and completion latency. Include workers and setup/indexing overhead. Do not sum overlapping compression statistics; do not use average context as a proxy for subscription quota or completed work.

Use the same task, starting revision, model, effort, permissions and acceptance checks for controlled trials. For ordinary production observations, label workload differences. Refer to [benchmark methodology](../benchmarks/methodology.md).

## 5. Roll back safely

Checkpoint authorized work. Stop or finish only the jobs you own; preserve logs and durable state. Disable the last component through its release-specific removal instructions. Restore only the config entries you changed, preserving subsequent unrelated changes. Restart the affected runtime, inspect hooks/provider settings, and verify the original workflow. Avoid broad permissions, duplicate processes or unreviewed automated resumption.

## Version record template

```text
Harness / executable / version:
OS / IDE / execution boundary:
Model / reasoning / provider:
Starting commit / task / acceptance tests:
Component / version / source commit / license:
Config changes / backup path (private):
Inference observations / input / cached / output:
All worker usage / polling / elapsed / quota reset identity:
Verification result / regressions / rollback:
```

Report aggregate results only. Do not publish raw session logs, API keys, private paths or source without authorization.
