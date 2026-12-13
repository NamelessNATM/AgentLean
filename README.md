<div align="center">

<img src="assets/banner.svg" alt="AgentLean — More useful work. Less inference." width="100%">

[![Status](https://img.shields.io/badge/status-experimental-F5BC71?style=flat-square)](benchmarks/methodology.md)
[![Offline CI](https://github.com/NamelessNATM/AgentLean/actions/workflows/ci.yml/badge.svg)](https://github.com/NamelessNATM/AgentLean/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-0.1.2%20experimental-64748b?style=flat-square)](CHANGELOG.md)
[![First harness](https://img.shields.io/badge/first%20harness-Codex-60A5FA?style=flat-square)](https://github.com/openai/codex)
[![License](https://img.shields.io/badge/license-MIT-4DE1B6?style=flat-square)](LICENSE)

**An open, evidence-driven approach to AI agent efficiency.**

[Why AgentLean?](#why-agentlean) · [Getting Started](#getting-started) · [Toolbox & Credits](#toolbox--credits) · [Results](#results) · [Architecture](#architecture) · [Methodology](benchmarks/methodology.md) · [Roadmap](#roadmap)

</div>

---

## Why AgentLean?

AI agents spend inference not only on solving problems but also on discovering context, processing command output, coordinating workers and waiting for processes. AgentLean explores how to reduce that overhead while preserving the quality of the work.

**The objective is to maximize correct, verified productive work per unit of inference — not simply minimize tokens.**

AgentLean is a living research and integration project. It combines existing independently maintained tools, evaluates their interactions and records both successes and failures. Codex is our first evaluated harness; the principles are intended to apply to other agents, too.

## Getting Started

Read the [modular toolbox](docs/README.md) and [getting-started guide](docs/getting-started.md). Introduce one component at a time, preserve backups, and keep the same acceptance criteria. Upstream-documented installation entry points and rollback guidance are provided. A clean integrated install is not yet certified.

**Optional modular installer:** [Select components, preview changes and manage rollback](installer/README.md). Start with `python3 installer/agentlean.py list`. The experimental installer manages AgentLean-owned files and policy blocks; upstream tools, provider configuration and hooks remain separately reviewed.

**Configure your stack:** explore the [configuration library](configurations/README.md) for opt-in policies, model-routing examples, hook merge guidance and historical configuration diffs. Enable only the policies for components you have installed and verified.

**Measure your own workflow:** use the [offline measurement toolkit](tools/README.md) to audit Codex transcripts, include worker consumption, find historical baseline candidates and diagnose polling regressions. No extra model calls or dependencies are required; review local output before sharing.

**Schedule work safely:** review the [quota-aware execution integration](integrations/README.md), including the original controller, pinned Long Jobs patch, offline tests and manual setup. See the [G5.1 production observation](benchmarks/g5.1.md) and [optional G6 experiments](integrations/quota-aware-long-jobs/experiments/README.md); clean-install and broad live compatibility remain pending.

## Toolbox & credits

AgentLean builds on independent projects. Their authors deserve credit for the underlying tools; AgentLean investigates how to combine and evaluate them.

[![Toolbox adoption sequence](assets/toolbox.svg)](docs/README.md)

| Component | Purpose | Guide |
| :--- | :--- | :--- |
| [CodeBurn](https://github.com/getagentseal/codeburn) | Measure usage; does not itself compress inference | [Read guide](docs/components/codeburn.md) |
| [Graphify](https://github.com/Graphify-Labs/graphify) | Graph-guided repository discovery | [Read guide](docs/components/graphify.md) |
| [Headroom](https://github.com/headroomlabs-ai/headroom) | Compress selected request content; recover original evidence | [Read guide](docs/components/headroom.md) |
| [Ponytail](https://github.com/DietrichGebert/ponytail) | Reduce unnecessary implementation complexity | [Read guide](docs/components/ponytail.md) |
| [RTK](https://github.com/rtk-ai/rtk) | Filter command output | [Read guide](docs/components/rtk.md) |
| [Context Mode](https://github.com/mksglu/context-mode) | Bound tool-output exposure and retrieve relevant evidence | [Read guide](docs/components/context-mode.md) |
| [Codex Compact Handoff](https://github.com/hlb7/codex-compact-handoff) | Preserve handoffs across compaction | [Read guide](docs/components/compact-handoff.md) |
| [QuotaGuard](https://github.com/LUMOSSES/QuotaGuard) | Read quota and checkpoint before exhaustion | [Read guide](docs/components/quota-guard.md) |
| [Codex Long Jobs](https://github.com/zycdev/codex-long-jobs) | Detached execution and owner-thread completion delivery | [Read guide](docs/components/long-jobs.md) |
| [Native model routing](https://github.com/openai/codex) | Role-based delegation using native agent tools | [Read guide](docs/components/model-routing.md) |

[Full credits and license inventory](CREDITS.md) · [Compatibility matrix](docs/compatibility.md)

Upstream license terms differ; AgentLean's MIT license covers its original material only. The quota-aware integration is now published with exact recovered upstream revisions; other historical dependency pins remain incomplete.

## Results

### Latest production observation · December 14, 2026

| **57,604** | **65.02% lower** | **43.31% lower** |
| :---: | :---: | :---: |
| Mean owner input per inference | Mean owner input vs G1 | Owner uncached input per inference vs G5 |

**Lowest observed mean owner input to date — 2.86× context ratio relative to G1.** After automatic Graphify rebuilding was confirmed, a short production session recorded 76 owner and 30 linked worker observations, with zero detected owner polling calls (0/74). Combined uncached input per observation was 20.62% lower than G5, but 1.75% higher than G5.1.

*Preliminary observation, not a new accepted generation. Workloads and durations differ; actual graph navigation, equivalent-work performance, quota savings and Graphify-specific causation remain unverified.*

[Read the production report](benchmarks/graphify-maintenance.md) · [Anonymized model data](benchmarks/graphify-maintenance-models.csv)

### Historical audit scale

| 2.319B | 198 | 16,169 | 14,416 |
| :---: | :---: | :---: | :---: |
| Cumulative input tokens audited | Sessions | Inference observations | Outer tool calls |

*Historical audit snapshot, December 12, 2026. Includes multiple workloads and models.*

<img src="assets/context.svg" alt="Mean owner input: G1 164690, G2 126142, G3 119048, G4 126952, G5 96633, G5.1 105704, G6(a) 86926, G6(a.1) 116673; preliminary Graphify maintenance observation 57604 tokens" width="100%">

| Generation / observation | Main change | Mean owner input | Context ratio vs G1 |
| :--- | :--- | ---: | ---: |
| G1 | Initial optimization stack | 164,690 | 1.000× |
| G2 | Context optimization | 126,142 | 1.306× |
| G3 | Event-driven external execution | 119,048 | 1.383× |
| G4 | Forced batching — rolled back | 126,952 | 1.297× |
| G5 | Role-based native delegation | 96,633 | 1.704× |
| G5.1 | Explicit long-job routing | 105,704 | 1.558× |
| G6(a) | Verified start — rejected | 86,926 | 1.895× |
| G6(a.1) | Exec-tolerant startup — provisional | 116,673 | 1.412× |
| **Maintenance observation** | Graphify rebuild confirmed — preliminary, not a generation | **57,604** | **2.859×** |

**G5 recorded 41.3% lower mean owner input than G1.** Its Luna workers averaged 65,196 input tokens per inference versus 125,773 historically (48.2% lower). No source edits were detected in the two Luna workers.

> [!IMPORTANT]
> These are observational context measurements, not controlled demonstrations of faster task completion, lower bills, increased subscription quota or equivalent-work savings. G1 was already optimized; a vanilla G0 baseline has not been measured. Worker costs are included separately in the [methodology](benchmarks/methodology.md). Workloads differ.

### Not every optimization works

<img src="assets/polling.svg" alt="Polling frequency across G2–G6(a.1): 28.23%, 4.93%, 30.15%, 25.33%, 0.41%, 5.77%, 2.03%" width="100%">

G3 demonstrated eight verified idle intervals totaling 664 seconds without parent inference or polling during those intervals. G4's added batching policy coincided with a regression and was rolled back. G5 still recorded 95 owner polls, of which 72 concerned 15 longer verification pipelines. No Long Jobs invocation was detected in G5.

G5.1 explicitly routes eligible long pipelines through the supervisor. In one production session, owner polling fell from 95/375 to 2/493 calls (**98.4% relative reduction in polling share**). 32 jobs reached terminal states and all completion notifications were marked queued. Owner mean context rose 9.39% versus G5; the workloads differ.

<img src="assets/hibernation.svg" alt="G5.1: 2946.064 of 3277 summed job seconds followed the last recorded owner inference observation" width="100%">

89.90% of summed job duration was after the final recorded owner inference observation. This is not deduplicated wall-clock time or proof of zero in-flight requests. See the [G5.1 report and anonymized data](benchmarks/g5.1.md). Native blocking waits and quota-safe automatic native waking remain unverified.

### Verified startup: failed first attempt, corrected follow-up

G6(a) attempted to replace model-driven startup status checks with a deterministic local receipt. All three registered launches timed out at verification despite running successfully. G6(a.1) corrects child identity handling across executable replacement (e.g. `prlimit`). In the follow-up session, **3/3 verified running receipts and zero directly detected status commands** were observed. Median first in-job observation offset fell from 5.500 to 0.484 seconds. Mean owner input nevertheless rose to 116,673, with no linked workers; long-idle hibernation remains unverified. The samples are small and workloads differ.

<img src="assets/startup.svg" alt="Median first in-job inference observation offset: G6(a) 5.500 seconds, G6(a.1) 0.484 seconds" width="100%">

[Production report and anonymous datasets](benchmarks/g6-startup.md) · [Optional exact-base experiments and rollback](integrations/quota-aware-long-jobs/experiments/README.md). The default installer and original pinned patch are unchanged. G6(a.1) is provisionally retained for startup only, not a whole-stack efficiency acceptance.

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

## Roadmap

- [x] Historical audit and G1–G6(a.1) observational measurements
- [x] Report unsuccessful experiments as well as positive results
- [x] Publish component catalog, upstream attribution and staged adoption guidance
- [x] Publish an experimental modular installer with private backups and rollback
- [ ] Validate clean installations and pin a reproducible integrated configuration
- [x] Observe G5.1 external execution alongside role-based routing in one production session
- [x] Investigate startup transition overhead; publish failed G6(a) and corrected G6(a.1) experiments
- [ ] Repeat G6(a.1) on longer idle waits and controlled workloads
- [ ] G6(b): investigate context regression; G6(c): delegation; G6(d): compaction
- [x] Publish configuration examples and offline audit tooling
- [x] Publish recovered quota controller and quota-aware Long Jobs patch
- [x] Add offline CI, contribution templates and release preparation
- [ ] Validate a fresh patched checkout, full upstream suite and local installation
- [ ] Re-run portable audit tools against historical production logs and expand parser coverage
- [ ] Establish vanilla and controlled equivalent-work benchmarks
- [ ] Measure combined cached, uncached, output and quota consumption
- [ ] Evaluate additional harnesses and safe native worker completion
- [ ] Evaluate output relevance beyond exact deduplication

## Contributing

Read the [contribution guide](CONTRIBUTING.md), [security policy](SECURITY.md) and [changelog](CHANGELOG.md). The [release checklist](docs/release-checklist.md) separates offline checks from outstanding live validation.

Regressions are as valuable as successful results. Include harness and tool versions, baseline configuration, task scope, all model usage, verification outcomes and limitations. Never share credentials, private transcripts or proprietary source.

[Open an issue](https://github.com/NamelessNATM/AgentLean/issues/new) to discuss a reproducible observation or proposed experiment.

## License

Original AgentLean material is covered by the repository's [MIT license](LICENSE). Upstream projects retain their own licenses.

<div align="center"><strong>Measure the whole system. Preserve the work. Publish what actually happened.</strong></div>
