[← AgentLean](../README.md) · [Credits](../CREDITS.md) · [Compatibility](compatibility.md)

# The AgentLean toolbox

![Proposed modular adoption sequence](../assets/toolbox.svg)

Start with measurement and introduce components individually. The adoption levels below are a proposed workflow, not a claim that each level yields a fixed savings multiplier. Codex is the first evaluated harness; other harnesses are not yet independently evaluated by AgentLean.

| Level | Components | Decision gate |
| --- | --- | --- |
| 0 · Observe | [CodeBurn](components/codeburn.md) | Usage counts and scopes reconcile |
| 1 · Navigate & simplify | [Graphify](components/graphify.md), [Headroom](components/headroom.md), [Ponytail](components/ponytail.md) | Exact evidence and task requirements remain available |
| 2 · Manage context | [RTK](components/rtk.md), [Context Mode](components/context-mode.md), [Compact Handoff](components/compact-handoff.md) | Diagnostics remain complete; recovery is verified |
| 3 · Schedule work | [QuotaGuard](components/quota-guard.md), [Long Jobs](components/long-jobs.md) | Safe admission and durable process completion |
| 4 · Route intelligence | [Native model routing](components/model-routing.md) | Parent + workers measured; no loss of correctness |

## Start here

Read [Getting started](getting-started.md) before installing, and check [Compatibility](compatibility.md) before combining hooks or processes. For the source of historical numbers, see [Benchmark methodology](../benchmarks/methodology.md).

Each guide separates the upstream capability, a documented entry point, local observations and rollback. No global installer, production quota patch or full pinned configuration is shipped in this update. A reader can use individual components without adopting all five levels.
