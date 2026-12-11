[← Toolbox](../README.md) · [Credits](../../CREDITS.md) · [Compatibility](../compatibility.md)

# Native model routing

**Purpose:** Role-based delegation using native agent tools  
**Upstream:** [OpenAI Codex contributors](https://github.com/openai/codex)  
**License:** Apache-2.0 repository; inspect release notices  
**Historical AgentLean environment:** 0.175.0 host bridge / 0.171.0 shell reported

> [!NOTE]
> The instructions below are upstream-documented entry points or a proposed AgentLean procedure. They are not a newly executed clean-install test. Inspect the release matching your client before changing configuration. Historical versions are maintainer-reported, not a locked dependency manifest.

## Why use it?

Delegate substantial read-only discovery to a capable operational worker with a small task-specific context. Keep one accountable implementation owner. Escalate genuinely unresolved technical problems only; do not route routine verification through the most expensive advisor.

| Role | Responsibility | Boundary |
| --- | --- | --- |
| Terra (owner) | Requirements, code, integration and final verification | Accountable for decisions and edits |
| Luna (worker) | Bounded discovery, evidence retrieval, authorized operational commands/tests | No implementation or recursive delegation by instruction |
| Sol (advisor) | Exceptional unresolved technical reasoning | Not routine review; no edits by instruction |
| Deterministic executor | Known bounded operations | No model needed for already specified steps |

These role names are portable. Model IDs and prices are not assumed to be generally available. A worker may execute tests with inherited permissions; instructions are not a hard security boundary.

## Configure and inspect

Use the actual Codex version's native custom-agent documentation. Custom agent TOML files may be registered under the user or project agent directory. Verify the resolved executable, `codex features list`, actual spawned model, available tools and inherited permissions. Check schema support for multi-agent V2 and clean-context spawning before relying on those settings. Do not paste experimental flag values from another version. Upstream documentation warns that some settings placed in custom agents do not override the parent's policy. Use actual client sandbox and approval enforcement for security requirements.

The local G5 profile used one owner, a worker and an escalation role, at most three concurrent threads per session, with high reasoning. It preferred native blocking waits and did not enable experimental automatic wake. AgentLean will publish sanitized version-specific examples separately. No new orchestration runtime is required for this approach when native tools suffice.

## AgentLean observations

| Metric | Owner | Luna (two workers) | Advisor |
| --- | ---: | ---: | ---: |
| Inference records | 382 | 75 | 28 |
| Cumulative input | 36,913,691 | 4,889,687 | 1,248,761 |
| Mean input | 96,633 | 65,196 | 44,599 |
| Detected source edits | 31 | 0 | 0 |

Two Luna workers started around 26K input tokens and 63 of 70 worker calls were classified as retrieval candidates. The observed historical Luna mean was 125,773. First inputs do not prove isolated spawning, absence of detected edits does not prove enforcement, and the advisor invocation has not been confirmed necessary. Combined consumption was 43,052,139 input tokens. Equivalent-work or subscription savings remain unmeasured; owner uncached input per inference increased versus G3.

## Validation and rollback

Specify objective, repository revision, allowed operations, resource bounds and required evidence in one assignment. Confirm actual spawn arguments and ancestry; trace wait intervals rather than merely counting wait calls. Recheck quota after waits; avoid repeated status requests and duplicate exploration. Verify worker claims against source and keep all worker usage in totals. If workers inflate cost or break fidelity, disable delegation and restore the prior owner configuration for new sessions. Never relax permissions to make delegation convenient.

## References

- [Codex repository and version-specific source](https://github.com/openai/codex)
- [Configuration schema](https://github.com/openai/codex/blob/main/codex-rs/core/config.schema.json)
- [Native tool definitions](https://github.com/openai/codex/blob/main/codex-rs/core/src/tools/handlers/multi_agents_spec.rs)
- [Custom agents documentation](https://developers.openai.com/codex/subagents)
- [G5 methodology](../../benchmarks/methodology.md)
