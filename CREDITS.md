[← AgentLean](README.md) · [Toolbox](docs/README.md)

# Credits & upstream licenses

AgentLean is an independent integration and measurement project. It does not claim authorship of the tools below. Credit belongs to their authors, maintainers and contributors. Please consider supporting the upstream projects directly.

The inventory distinguishes upstream licenses found in the reviewed materials from the historical local version reports. Review date: **2026-12-11**. A repository's default branch may have changed since the measured sessions; the exact installed artifact's license and notices control its use.

| Project / maintainer | Upstream | License evidence | AgentLean role |
| --- | --- | --- | --- |
| CodeBurn / getagentseal | [Repository](https://github.com/getagentseal/codeburn) · [Guide](docs/components/codeburn.md) | MIT | Measure usage; does not itself compress inference |
| Graphify / Graphify-Labs | [Repository](https://github.com/Graphify-Labs/graphify) · [Guide](docs/components/graphify.md) | Apache-2.0 / MIT files present; check applicability | Graph-guided repository discovery |
| Headroom / headroomlabs-ai | [Repository](https://github.com/headroomlabs-ai/headroom) · [Guide](docs/components/headroom.md) | Apache-2.0 | Compress selected request content; recover original evidence |
| Ponytail / DietrichGebert | [Repository](https://github.com/DietrichGebert/ponytail) · [Guide](docs/components/ponytail.md) | MIT | Reduce unnecessary implementation complexity |
| RTK / rtk-ai | [Repository](https://github.com/rtk-ai/rtk) · [Guide](docs/components/rtk.md) | Apache-2.0 core; some editions include BUSL-1.1 engine | Filter command output |
| Context Mode / mksglu | [Repository](https://github.com/mksglu/context-mode) · [Guide](docs/components/context-mode.md) | Elastic License 2.0 (source-available) | Bound tool-output exposure and retrieve relevant evidence |
| Codex Compact Handoff / hlb7 and contributors | [Repository](https://github.com/hlb7/codex-compact-handoff) · [Guide](docs/components/compact-handoff.md) | MIT | Preserve handoffs across compaction |
| QuotaGuard / LUMOSSES and contributors | [Repository](https://github.com/LUMOSSES/QuotaGuard) · [Guide](docs/components/quota-guard.md) | MIT | Read quota and checkpoint before exhaustion |
| Codex Long Jobs / zycdev and contributors | [Repository](https://github.com/zycdev/codex-long-jobs) · [Guide](docs/components/long-jobs.md) | MIT | Detached execution and owner-thread completion delivery |
| Native model routing / OpenAI Codex contributors | [Repository](https://github.com/openai/codex) · [Guide](docs/components/model-routing.md) | Apache-2.0 repository; inspect release notices | Role-based delegation using native agent tools |

## Additional attribution

- Codex Compact Handoff acknowledges [tmastalirsch/claude-compact-handoff](https://github.com/tmastalirsch/claude-compact-handoff) as design inspiration; AgentLean preserves that credit.
- AgentLean's original contribution is the combination, operating policy, observations and integration work. The local quota-aware Long Jobs patch derives from the upstream MIT project; the [recovered patch](integrations/quota-aware-long-jobs/UPSTREAM.md) is now shipped with upstream notices and pinned revision.
- AgentLean's MIT license covers original material in this repository only. Context Mode is source-available under ELv2; RTK's engine edition can be source-available under BUSL-1.1. Do not characterize the entire dependency stack as uniformly MIT or OSI-open-source.

No dependency source, binary, credentials, or private transcripts are bundled in this documentation update. Linking to upstream installation instructions does not relicense them. License entries are informational, not a substitute for inspecting the exact release's files and notices. No upstream affiliation or endorsement is implied.
