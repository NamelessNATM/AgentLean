[← Toolbox](../README.md) · [Credits](../../CREDITS.md) · [Compatibility](../compatibility.md)

# Codex Long Jobs

**Purpose:** Detached execution and owner-thread completion delivery  
**Upstream:** [zycdev and contributors](https://github.com/zycdev/codex-long-jobs)  
**License:** MIT  
**Historical AgentLean environment:** v0.5.0; local quota-aware modification

> [!NOTE]
> The instructions below are upstream-documented entry points or a proposed AgentLean procedure. They are not a newly executed clean-install test. Inspect the release matching your client before changing configuration. Historical versions are maintainer-reported, not a locked dependency manifest.

## Why use it?

Local supervision replaces model-driven status checks for eligible noninteractive processes. A completed command is not the same as a delivered notification or verified follow-up. The launching and completion turns still use inference.

## Install and inspect

Linux is the primary tested platform upstream; Python 3.10+ and a compatible local Codex client are required. Review the release and its installer, then from a clone use the documented pinned route:

```bash
python3 scripts/install_skill.py install --ref v0.5.0
# After reviewing the preview:
python3 scripts/install_skill.py install --ref v0.5.0 --yes
python3 scripts/install_skill.py verify
"${CODEX_HOME:-$HOME/.codex}/skills/codex-long-jobs/scripts/codex-long-jobs" doctor
```

Use the upstream status and cancellation procedures. Event-only delivery records completion without launching a model turn; prefer that for initial safety checks. Automatic delivery requires a valid owner thread, daemon, authorized scoped host execution and compatible queue/wake capabilities. Do not bypass sandbox policy or grant broad host access.

## AgentLean observations

G3's successful window contained eight verified idle intervals totaling 664 seconds with no intermediate parent inference or polling. This is direct evidence for those intervals, not all tasks. G4 and G5 regressed: G5 logged 95 owner polls and no new supervisor invocations; 72 polls came from 15 long verification pipelines. The preceding quota readings were favourable, not fresh per-launch admission proof.

AgentLean evaluated a separate local quota-aware patch against v0.5.0 (recovered upstream commit `4a31fa2982f6724fdf4b00b651c610e08278cd2b`); 157 local tests reportedly passed. The [recovered patch and reproduction instructions](../../integrations/quota-aware-long-jobs/README.md) are published; a fresh full-suite validation is still required. Upstream queue delivery is not quota-gated by our policy. Use event-only/manual resumption if a safe gate is unavailable. A queued message may be consumed later under different quota conditions; the local gate is not an atomic reservation.

G5.1 proposes explicit routing for eligible verification pipelines expected to run at least 20 seconds. That threshold is a hypothesis, not a measured optimum. One [G5.1 production observation](../../benchmarks/g5.1.md) shows supervisor adoption and reduced polling; repeatability and full integration remain unverified.

## Validation and rollback

Use a harmless authorized command and inspect persisted exit status, log location, owner and delivery state; separate launch, process completion, queue acceptance and actual resumed verification. Do not retry an accepted notification as a fresh delivery, duplicate a running process, or interpret cancellation as permission to start again. Verify current quota before launch and resumption. Keep logs private; never put secrets in argv. Stop or safely finish owned jobs before changing installation, preserve state, and use the release-specific uninstall instructions. A local process is not crash-proof.

## References

- [Upstream README and operations](https://github.com/zycdev/codex-long-jobs)
- [Pinned release](https://github.com/zycdev/codex-long-jobs/releases/tag/v0.5.0)
- [AgentLean G3/G5 evidence](../../benchmarks/methodology.md)

## G6 follow-up

The [G6 startup report](../../benchmarks/g6-startup.md) documents a failed first deterministic verification experiment and a corrected exec-tolerant predicate, provisionally successful for three observed startup receipts. See the [optional staged experiments](../../integrations/quota-aware-long-jobs/experiments/README.md). This does not establish sustained hibernation, queue consumption or equivalent-work savings.
