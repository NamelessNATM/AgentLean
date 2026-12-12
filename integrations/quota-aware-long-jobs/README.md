# Quota-aware Long Jobs

[← Integrations](../README.md) · [Quota controller](../quota-controller/README.md) · [Upstream attribution](UPSTREAM.md)

**Status:** recovered G3/G5.1 integration; partial offline validation, not certified for all runtimes.  
**Base:** [zycdev/codex-long-jobs v0.5.0](https://github.com/zycdev/codex-long-jobs/tree/4a31fa2982f6724fdf4b00b651c610e08278cd2b), commit `4a31fa2982f6724fdf4b00b651c610e08278cd2b`, MIT.

The [combined patch](patches/quota-aware-v0.5.0.patch) reproduces four recovered source files: two modified upstream modules and two previously untracked files (`scripts/quota_gate.py` and `tests/test_quota_queue.py`). It is not a replacement for upstream's entire repository. The original [launcher](launcher/codex-long-jobs-quota) is separate. The private export also contained local QuotaGuard history paths; no history is included here.

## What changes

- New explicit `quota-queue` delivery mode; requires an original thread ID and compatible queue support, and does not silently fall back to other delivery modes.
- The wrapper checks fresh quota before registration. The patched delivery and recovery paths check again before queue submission and before wake RPC operations. Admission requires valid controller version 2.0, live App Server source, both window decisions and aggregate decision in PROCEED/CAUTION, and forecast ADMIT for the gate's fixed estimate of 1 five-hour percentage point.
- A denied completion is persisted as deferred, not executed through an alternate route. Recover after a fresh local decision; do not resend uncertain or already-accepted completion messages. Upstream retains responsibility for delivery locks, terminal state and duplicate prevention.
- The job launcher forwards the real owner and exact arguments and preserves working directory. It explicitly selects the historical host binary `$HOME/.local/bin/codex`, CODEX_HOME `$HOME/.codex`, and separate state `$HOME/.codex/long-jobs-quota`.

**Limits:** This gate checks admission, not reservation. One point is a heuristic launch/resumption allowance, not a forecast of the entire implementation stage or all workers. Use the controller's stage forecast separately. A queue item may be consumed later without a fresh gate; recheck quota in the resumed agent. A gate timeout (20 seconds) can be shorter than the controller's sensor timeout (30 seconds), resulting in conservative deferral. Direct upstream commands or other delivery modes can bypass the opt-in launcher; never present this as universal enforcement. No automatic reset scheduler, no guarantee of true native subagent hibernation, no change to permissions, and no guarantee that an agent will choose detached execution. G5.1's 20-second selection rule has [single-session observational evidence](../../benchmarks/g5.1.md), not controlled validation or guaranteed compliance.

## Prepare a pinned, isolated checkout

Prerequisites: verified [quota controller](../quota-controller/README.md), Linux host, Python 3.11+ (controller dependency), Git, Bash, compatible authenticated Codex CLI with queue support, and an exact owner thread from the actual session. Do not invent a thread ID. Use only authorized scoped host execution. Flatpak/IDE host boundaries must be checked separately.

From the AgentLean repository root, for a **new** installation only:

```bash
(
  set -eu
  PATCH="$PWD/integrations/quota-aware-long-jobs/patches/quota-aware-v0.5.0.patch"
  LAUNCHER="$PWD/integrations/quota-aware-long-jobs/launcher/codex-long-jobs-quota"
  ROOT="$HOME/tools/codex-long-jobs-quota"
  BASE=4a31fa2982f6724fdf4b00b651c610e08278cd2b
  test -f "$PATCH"
  test -f "$LAUNCHER"
  test -x "$HOME/.local/bin/codex"
  test -x "$HOME/.local/bin/codex-quota-check"
  test ! -e "$ROOT"
  test ! -L "$ROOT"
  test ! -e "$HOME/.local/bin/codex-long-jobs-quota"
  test ! -L "$HOME/.local/bin/codex-long-jobs-quota"
  mkdir -p "$HOME/tools"
  git clone https://github.com/zycdev/codex-long-jobs.git "$ROOT"
  git -C "$ROOT" checkout --detach "$BASE"
  test "$(git -C "$ROOT" rev-parse HEAD)" = "$BASE"
  test -z "$(git -C "$ROOT" status --porcelain)"
  git -C "$ROOT" apply --check "$PATCH"
  git -C "$ROOT" apply "$PATCH"
  cd "$ROOT"
  python3 -B -m unittest discover -s tests -p test_quota_queue.py -v
  # Review and run the pinned upstream offline smoke suite before activation:
  bash scripts/smoke_test.sh
  install -m 0755 "$LAUNCHER" "$HOME/.local/bin/codex-long-jobs-quota"
  "$HOME/.local/bin/codex-long-jobs-quota" doctor
)
```

The preserved original new-file diff has a trailing blank line; Git may emit a harmless whitespace warning. Do not silently fix or rebase the patch onto a different upstream version. The two recovered local scripts are unchanged and assume the original home-relative layout. If your existing installation is already present, compare hashes and diff against [provenance](../provenance.json); do not run the installation over it. Do not install the patched code into an automatically updated upstream skill checkout. Upstream installation and lifecycle documentation remain separate.

## Verify before activation

Offline from AgentLean root:

```bash
python3 -B -m unittest discover -s integrations/quota-aware-long-jobs/tests -v
```

Inspect `doctor` output and actual CODEX_HOME, host CLI version, authenticated quota reader, daemon/socket accessibility and owner identification. The upstream `event-only` mode can be tested separately in a disposable workspace without automatic continuation; it is not the guarded delivery mode and is intentionally not exposed as a fallback through this launcher. If a real guarded smoke test is needed, get explicit authorization, forecast quota for the full stage, use a disposable owner session, and inspect the exit status, actual completion delivery, original thread and resumed verification. It may consume normal inference quota. Never start a job merely to test without the actual session's owner ID and permissions.

## Operational interface

The following is the invocation shape for an already authorized command from the owning agent environment. It is not an instruction to run a real job during installation:

```text
codex-long-jobs-quota start NAME -- COMMAND ARGUMENTS...
codex-long-jobs-quota status --name NAME --json
codex-long-jobs-quota tail --name NAME
codex-long-jobs-quota cancel --name NAME
codex-long-jobs-quota retry-delivery --name NAME
codex-long-jobs-quota retry-wake --name NAME
```

Use a unique job name. Preserve exact owner, cwd and permissions; do not poll or duplicate it. After launching, the owning turn may end when no independent authorized work remains. On completion, verify persisted exit status and outputs. On deferred or uncertain delivery, inspect existing state first. For an accepted notification, recover only wake; for definitely unaccepted delivery, use the supported retry-delivery path with the original state. Unknown acceptance is not permission to resend. The wrapper intentionally does not expose upstream duplicate-risk overrides. An accepted queue entry is not proof of a resumed turn or task success.

## Rollback

Disable new launches first. Identify owned jobs in the dedicated state directory and finish or cancel only authorized jobs; verify durable status. Keep the existing patched checkout and state intact until all pending delivery/recovery is resolved. Remove only the wrapper and corresponding instruction fragment after backing them up, then remove the dedicated checkout only when no process or unresolved job uses it. Preserve logs and private state; do not reset upstream or an unrelated active checkout. No installer or destructive cleanup runs automatically.

## Optional verified-start experiments

See [G6 experiments](experiments/README.md) for separately staged exact-base transformations and [observed results](../../benchmarks/g6-startup.md). Do not deploy the rejected G6(a) intermediate by itself. G6(a.1) preserves the original quota and delivery policy; broader validation is pending.
