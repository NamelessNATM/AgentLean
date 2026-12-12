# Changelog

Changes to AgentLean are recorded here. Historical generations describe experiments, not previous software releases.

## v0.1.1 — G5.1 observational evidence

- Add [G5.1 production benchmark](benchmarks/g5.1.md), anonymous job-relative timing data, model-level consumption and updated context/polling charts.
- Observed owner polling share fell from 25.33% to 0.41% (98.40% relative reduction). 32 jobs reached terminal states; 89.90% of summed job duration followed the last recorded owner usage observation.
- Mean owner input rose 9.39%; combined uncached input per observation fell 21.98%. Workloads differ and these are not causal or quota-saving estimates.
- Update experimental status and documentation; no runtime policy, installer, controller or upstream patch changes. Repeatability, clean installation, native waiting and equivalent-work trials remain open.

See [v0.1.1 release notes](releases/v0.1.1.md).

## v0.1.0 — Initial experimental release

### Added

- Model-agnostic optimization principles and Codex-first adoption guides, with attribution and license inventory for independent upstream tools.
- Observational G1–G5 benchmark dataset, methodology, charts and rejected G4 batching experiment. G0 is unmeasured.
- Sanitized historical configuration archive, provenance and six opt-in policy templates; role-based owner, worker and escalation definitions.
- Standard-library offline Codex measurement toolkit: forensic audit, session benchmark, historical baseline discovery and polling diagnostics.
- Recovered quota controller, guarded launcher and Long Jobs patch pinned to upstream v0.5.0; separate QuotaGuard revision and source fingerprints.
- Experimental Linux installer with preview, component selection, private backups, managed ownership and rollback. Upstream tools, providers and hooks remain manually installed and verified.
- Offline CI, manually triggered pinned-upstream validation, structural release checks and contributor reporting templates.

### Evidence and limits

- Historical G5 average owner input was 96,633 tokens per inference, versus 164,690 for G1 (41.3% lower). Different workloads prevent attributing the change to the stack alone. This is not a measured cost or quota saving.
- G5.1 external-process routing is experimental; native worker waiting and complete integrated installation are not certified.
- Python 3.13.5 local offline tests: 31 unit/integration-fixture tests passed; the controller's 15 built-in assertions passed separately. CI and fresh pinned-upstream suite results must be checked on the release commit.
- No claim of a verified vanilla baseline, equivalent-work improvement, cross-harness compatibility or atomic quota reservation.

See [release notes](releases/v0.1.0.md), [methodology](benchmarks/methodology.md) and [validation checklist](docs/release-checklist.md).
