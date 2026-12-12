[← Toolbox](README.md) · [Getting started](getting-started.md)

# Compatibility & safety boundaries

## Harness coverage

| Component | Codex | Claude Code | Other harnesses |
| --- | --- | --- | --- |
| CodeBurn | Observed locally | Upstream supported | Upstream provider-specific support |
| Graphify | Observed locally | Upstream documented | Platform adapters |
| Headroom | Observed locally | Upstream documented | Proxy/adapter support varies |
| Ponytail | Observed locally | Upstream documented | Platform-specific rules/plugins |
| RTK | Local explicit command stats; auto-rewrite unverified | Upstream documented | Agent-specific hooks |
| Context Mode | Local MCP/hooks observed; approvals need checking | Upstream documented | Adapter-specific capabilities |
| Compact Handoff | Local synthetic checks; recovery quality unverified | Separate upstream inspiration, not this implementation | Not established |
| QuotaGuard | Local modified policy | Not established | Provider-specific adaptation needed |
| Long Jobs | G3 idle intervals verified; later regressions | Not established | Owner delivery requires adaptation |
| Native routing | G5 roles observed; wait isolation unverified | Not evaluated here | Native capabilities vary |

“Upstream documented” is not AgentLean validation. “Observed locally” does not mean every combination, version or hook path works. No cross-harness equivalent-work comparisons are established.

## Combination risks

| Combination | Risk | Required check |
| --- | --- | --- |
| Graphify + bounded retrieval | Duplicate large graph/source responses | Query narrowly; confirm exact source at current revision |
| RTK + Context Mode + Headroom | Multiple layers transform same output | Preserve full evidence and exit status; never add overlapping savings |
| Compaction + handoff | Stale or missing checkpoint | Match exact session and revision; verify after compaction |
| Handoff Stop hook + quota policy | An extra continuation can run when work should stop | Disable or omit automatic Stop continuation as required |
| Long Jobs + quota gate | Completion may arrive after quota changes | Fresh checks; fail closed if configured; no claim of atomicity |
| Native waits + external jobs | Different owners, timeout/wake semantics | Distinguish worker completion from external process completion |
| Delegation + Graphify extraction | Nested agents, untracked context and quota | Keep bounded scope; account for all spawned agents |
| Multiple installers | Duplicate hooks, overwritten configuration | One installation route per component; review diffs |

## Linux IDE / Flatpak notes

The observed environment used a Linux VSCodium Flatpak, with a separately selected host Codex bridge. XDG state directories, PATH, sockets and Python/Node versions can differ across those boundaries. Verify both runtime and host capabilities, use explicit trusted executable paths when needed, and preserve sandbox and approval restrictions. A host bridge is not automatic authorization to execute commands outside the sandbox. Do not publish hard-coded user-specific paths.

## Evidence and version status

The historical version reports are in the individual guides. They are not a dependency lockfile. The original G1–G5 measurements are observational; exact checkout hashes are missing for several components. The source-reviewed entry points in these guides may be newer than historical installations. Sanitized configurations and the recovered quota-aware delivery code are published. A clean integrated install and full reproducible lockfile remain pending. One G5.1 production observation is documented in the [benchmark report](../benchmarks/g5.1.md); repeatability and full integration remain unverified.

## Failure handling

If evidence is unavailable, fall back to authorized exact retrieval. If quota data is unavailable, defer expensive work under the AgentLean fail-closed policy. If a job is already running, inspect its durable state rather than duplicating it. If delegation is not supported, keep the owner responsible. Do not change a task's acceptance criteria or security policy to improve a benchmark number.
