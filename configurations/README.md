# Configuration library

[← AgentLean](../README.md) · [Getting started](../docs/getting-started.md) · [Provenance](provenance.md)

This library separates **recovered history** from **portable, opt-in examples**. It does not install anything. Codex is the first documented harness; the principles can be adapted elsewhere, but compatibility has not been established.

## Choose the smallest useful policy

| Layer | Template | Prerequisite |
| --- | --- | --- |
| Core | [00-core](templates/policies/00-core.md) | Existing user and project rules |
| Context | [10-context](templates/policies/10-context.md) | Selected tools installed and verified |
| Handoff | [20-handoff](templates/policies/20-handoff.md) | Compact Handoff, supported lifecycle hooks |
| Quota | [30-quota](templates/policies/30-quota.md) | [Published controller](../integrations/quota-controller/README.md), locally verified |
| Routing | [40-routing](templates/policies/40-routing.md) | Supported agent roles/models and native waits |
| External jobs | [50-hibernation](templates/policies/50-hibernation-experimental.md) | [Published quota-aware integration](../integrations/quota-aware-long-jobs/README.md), locally verified; experimental |

## Apply manually

1. Read the [getting-started guide](../docs/getting-started.md). Identify actual client version and config root. Back up only intended files privately; do not copy auth or credentials. Save the starting task/revision and acceptance tests.
2. Review [AGENTS.md.example](templates/AGENTS.md.example). Append only selected policy text to your existing instructions, resolve conflicts, and preserve user/project requirements. Do not paste the archive or duplicate the core policy. Instructions are not security enforcement.
3. Inspect [config.toml.example](templates/config.toml.example). All proposed runtime keys are commented; merge only supported settings into their existing tables. Do not duplicate TOML tables, guess model aliases, change provider routing or reduce permissions. A parsed file does not prove the runtime honors its keys.
4. For routing, review [Luna](templates/agents/luna_worker.toml.example) and [Sol](templates/agents/sol_advisor.toml.example) role examples, choose supported models, and copy only after adapting names/configuration to the selected harness. Verify actual role, permissions and scope. Luna's no-edit rule is instruction-level; preserve sandbox restrictions.
5. Use the [hook merge plan](templates/hooks.md), with upstream-generated definitions; there is deliberately no runnable hooks.json template. Validate exact session context, exit status, result retrieval and compaction recovery.
6. Leave quota and external-job fragments disabled until the [integration prerequisites](templates/quota-and-execution.md) are met. The [recovered integrations](../integrations/README.md) are published with pinned revisions and manual validation instructions. Never replace them with an unguarded fallback.
7. Restart/reload only the affected client as needed. Measure parent and worker consumption and verification on equivalent tasks. Roll back individual changes if reliability degrades. Restore only the keys and policy fragments you changed, retaining subsequent unrelated edits and durable job state.

## Historical evidence

See [provenance and generation mapping](provenance.md), [24-snapshot manifest](history/manifest.json), [instruction snapshots](history/instructions/), [runtime setting summaries](history/settings/), [hook layouts](history/hook-layouts/), [agent definitions](history/agent-definitions/) and [generation diffs](history/diffs/). **Historical material is not installation guidance.** G4 is rejected; G5.1 is experimental; G0 remains unmeasured. Earlier model routing allowed worker edits; current routing does not.
