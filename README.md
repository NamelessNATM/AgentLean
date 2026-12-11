<div align="center">

<img src="assets/banner.svg" alt="AgentLean — More useful work. Less inference." width="100%">

[![Status](https://img.shields.io/badge/status-experimental-F5BC71?style=flat-square)](benchmarks/methodology.md)
[![First harness](https://img.shields.io/badge/first%20harness-Codex-60A5FA?style=flat-square)](https://github.com/openai/codex)
[![License](https://img.shields.io/badge/license-MIT-4DE1B6?style=flat-square)](LICENSE)

**An open, evidence-driven approach to AI agent efficiency.**

[Results](#results) · [Architecture](#architecture) · [Toolbox](#toolbox--credits) · [Methodology](benchmarks/methodology.md) · [Roadmap](#roadmap)

</div>

---

## Why AgentLean?

AI agents spend inference not only on solving problems but also on discovering context, processing command output, coordinating workers and waiting for processes. AgentLean explores how to reduce that overhead while preserving the quality of the work.

**The objective is to maximize correct, verified productive work per unit of inference — not simply minimize tokens.**

AgentLean is a living research and integration project. It combines existing open-source tools, evaluates their interactions and records both successes and failures. Codex is our first evaluated harness; the principles are intended to apply to other agents, too.

## Results

| 2.26B | 196 | 15,602 | 13,889 |
| :---: | :---: | :---: | :---: |
| Cumulative input tokens audited | Sessions | Inference observations | Outer tool calls |

*Historical audit snapshot, December 11, 2026. Includes multiple workloads and models.*

<img src="assets/context.svg" alt="Average owner input across generations G1–G5: 164690, 126142, 119048, 126952, 96633 tokens" width="100%">

| Generation | Main change | Mean owner input | Context ratio vs G1 |
| :--- | :--- | ---: | ---: |
| G1 | Initial optimization stack | 164,690 | 1.000× |
| G2 | Context optimization | 126,142 | 1.306× |
| G3 | Event-driven external execution | 119,048 | 1.383× |
| G4 | Forced batching — rolled back | 126,952 | 1.297× |
| G5 | Role-based native delegation | 96,633 | 1.704× |

**G5 recorded 41.3% lower mean owner input than G1.** Its Luna workers averaged 65,196 input tokens per inference versus 125,773 historically (48.2% lower). No source edits were detected in the two Luna workers.

> [!IMPORTANT]
> These are observational context measurements, not controlled demonstrations of faster task completion, lower bills, increased subscription quota or equivalent-work savings. G1 was already optimized; a vanilla G0 baseline has not been measured. Worker costs are included separately in the [methodology](benchmarks/methodology.md). Workloads differ.

### Not every optimization works

<img src="assets/polling.svg" alt="Polling frequency across G2–G5: 28.23%, 4.93%, 30.15%, 25.33%" width="100%">

G3 demonstrated eight verified idle intervals totaling 664 seconds without parent inference or polling during those intervals. G4's added batching policy coincided with a regression and was rolled back. G5 still recorded 95 owner polls, of which 72 concerned 15 longer verification pipelines. No Long Jobs invocation was detected in G5.

G5.1 explicitly routes eligible long pipelines through the supervisor. **Validation is pending.** Native blocking waits are configured, but zero-inference waiting and quota-safe automatic native waking have not been established.

### Why delegate discovery?

<img src="assets/routing.svg" alt="Historical owner routing candidates: 2751 retrieval, 1838 deterministic, 1240 mutation review, 2109 unresolved or mixed" width="100%">

A pre-G5 project audit identified 4,589 of 7,938 owner calls as potential retrieval/worker or deterministic candidates. Only 1.81% of tracked literal source ranges overlapped. This suggests that isolating discovery and returning relevant evidence may be more useful than another exact deduplication layer. It does not rule out semantic duplication or irrelevant unique output.

## Architecture

```mermaid
flowchart TD
    U[User requirements] --> T[Terra: implementation owner]
    T --> Q{Quota and authorization}
    Q -->|Deferred| C[Checkpoint and stop]
    Q -->|Admitted| R{Execution path}
    R -->|Known commands| D[Deterministic executor]
    R -->|Substantial discovery| L[Luna: isolated worker]
    R -->|Unresolved technical problem| S[Sol: escalation only]
    R -->|Implementation| I[Terra edits and verifies]
    D -->|Eligible long process| H[Quota-aware Long Jobs]
    D -->|Short operation| E[Exact evidence]
    H --> E
    L --> E
    S --> E
    E --> V[Owner checks evidence and quota]
    V --> I
    classDef owner fill:#d1fae5,stroke:#059669,color:#064e3b
    classDef worker fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    classDef guard fill:#fef3c7,stroke:#d97706,color:#78350f
    class T,I,V owner
    class L,S,E worker
    class Q,C,H,D,R guard
```

| Layer | Principle |
| :--- | :--- |
| Context | Compress noisy outputs, retrieve exact evidence as necessary, retain cache-friendly prefixes. |
| Execution | Prefer deterministic operations; detach eligible long jobs instead of repeatedly polling. |
| Routing | One implementation owner, isolated bounded discovery workers, expert escalation only when stuck. |
| Governance | Check actual quota, include worker and verification costs, checkpoint on deferral. |
| Quality | Preserve authorization, reasoning depth, test coverage and user requirements. |

The diagram describes the intended architecture, not a claim that every branch works together reliably. Terra, Luna and Sol are roles, not required model brands.

## Toolbox & credits

AgentLean builds on independent projects. Their authors deserve credit for the underlying tools; AgentLean investigates how to combine and evaluate them.

| Component | Purpose |
| :--- | :--- |
| Graphify | Structural code discovery, verified against source |
| Headroom | Request-level context compression |
| Ponytail Full | Focused implementation without unnecessary complexity |
| [RTK](https://github.com/rtk-ai/rtk) | Command-aware output compression |
| Context Mode | Bounded retrieval and evidence access |
| [Compact Handoff](https://github.com/hlb7/codex-compact-handoff) | Context continuity across compaction |
| [QuotaGuard](https://github.com/LUMOSSES/QuotaGuard) | Quota sensing and safe stopping |
| [Codex Long Jobs](https://github.com/zycdev/codex-long-jobs) | Detached job supervision and completion delivery |
| CodeBurn | Usage measurement, not a compression tool |
| [OpenAI Codex](https://github.com/openai/codex) | First evaluated agent harness |

The remaining upstream links and exact version pins will be added after verification against the installed packages. Each upstream project retains its own license. The local experiments include a modified quota-aware Long Jobs integration that is not bundled in this initial release.

## Getting started

This initial public version is a research record and integration roadmap, not yet a tested universal installer. Portable configurations, sanitized audit scripts and installation recipes are planned.

Start by measuring your own workload, then introduce one optimization at a time. Back up existing configuration, use upstream installation instructions, preserve permissions, and compare completed work with unchanged acceptance tests. Do not disable sandboxing or bypass quota limits to make an optimization work.

## Roadmap

- [x] Historical audit and G1–G5 observational measurements
- [x] Report unsuccessful experiments as well as positive results
- [ ] Validate G5.1 hibernation alongside role-based routing
- [ ] Publish sanitized audit tooling and configuration examples
- [ ] Establish vanilla and controlled equivalent-work benchmarks
- [ ] Measure combined cached, uncached, output and quota consumption
- [ ] Evaluate additional harnesses and safe native worker completion
- [ ] Evaluate output relevance beyond exact deduplication

## Contributing

Regressions are as valuable as successful results. Include harness and tool versions, baseline configuration, task scope, all model usage, verification outcomes and limitations. Never share credentials, private transcripts or proprietary source.

[Open an issue](https://github.com/NamelessNATM/AgentLean/issues/new) to discuss a reproducible observation or proposed experiment.

## License

Original AgentLean material is covered by the repository's [MIT license](LICENSE). Upstream projects retain their own licenses.

<div align="center"><strong>Measure the whole system. Preserve the work. Publish what actually happened.</strong></div>
