# Configuration provenance

Source: maintainer's read-only evidence export, 11 December 2026. All 24 requested snapshots were present and parsed without reported errors. The [manifest](history/manifest.json) records original fingerprints as reported by the local exporter plus hashes of the published derivatives. Original bytes are not included, so the original hashes are provenance metadata rather than independently verified original-file checksums. Timestamps are local filesystem modification times, not proof that a file was loaded by a particular session.

| Label | Instruction snapshot | Evidence / caveat |
| --- | --- | --- |
| Early | [November 22](history/instructions/early-stack-evidence.md) | Pre-benchmark tool and orchestration references, not vanilla G0 |
| G1 | [Candidate](history/instructions/G1-candidate.md) | Prior to quota/context expansion; older worker edits permitted |
| G2 | [Candidate](history/instructions/G2-candidate.md) | Quota and context policy, no detached policy |
| G3 | [Candidate](history/instructions/G3-candidate.md) | Adds quota-aware external execution |
| G4 | [Rejected](history/instructions/G4-rejected.md) | Adds forced batching; observed regression; never recommended |
| Rollback | [Recovered](history/instructions/G4-rollback.md) | Removes forced batching; minor whitespace difference |
| G5 before wait | [Recovered](history/instructions/G5-before-wait.md) | Replaces prior ownership/routing policy with operational-only workers |
| G5 | [Candidate](history/instructions/G5-candidate.md) | Adds V1/V2 clean-context guidance and blocking wait preference |
| G5.1 | [Current snapshot](history/instructions/G5.1-current.md) | Adds 20-second pipeline rule; validation pending |

The [diffs](history/diffs/) capture actual changes between sanitized exports, regenerated rather than copying private diff filenames. Settings and hook layouts are separately recovered, not certified complete per-generation runnable configurations. Native agent routing already existed before G5; the novelty is the role and context-isolation policy, not the existence of agents. The November 22 instruction evidence predates the earliest November 24 transcript marker, so neither date proves an installation date. G0 remains unmeasured.

## Sanitization and adaptation

- Exporter intentionally omitted auth files, arbitrary provider details, raw commands, MCP arguments and most settings; instructions were automatically redacted locally. This publication includes only the reviewed export, not original files or raw transcripts.
- Replace project-specific Graphify server label with `graphify_project`, generalize first-person user references, prepend archive warnings, regenerate diffs and published hashes. The `<HOME>` placeholder in the original export is retained as evidence, not executable syntax. Historical instructions retain local host commands, model labels and experimental thresholds as non-installable evidence.
- Current settings export recorded `prompt` approval for Context Mode; an older snapshot recorded `approve`. The latter is retained for provenance only and is not recommended. No policy grants permission or supersedes sandbox/approval requirements.
- Portable fragments are condensed and generalized adaptations, not the full 22 KB policy and not yet benchmarked. Role TOML examples reconstruct omitted role names from known filenames and leave model selection commented; choose supported aliases and verify configuration support. The hook layout cannot reconstruct exact matchers or commands.
- Exact component versions, full MCP/provider registration, the quota controller and modified Long Jobs integration remain incomplete. No fresh integrated install or G5.1 production validation was performed for this package.
