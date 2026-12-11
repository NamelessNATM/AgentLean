# Quota controller

[← Integrations](../README.md)

**Status:** recovered implementation, synthetic validation; live environment must be verified.  
**Source:** original AgentLean local `codex-quota-check` (version 2.0), byte-for-byte.  
**Dependency:** [QuotaGuard](https://github.com/LUMOSSES/QuotaGuard/tree/086c74e8a61b702c5f8a9666a7b6c11b2b3dc6dd), MIT, exact revision `086c74e8a61b702c5f8a9666a7b6c11b2b3dc6dd`.

## Policy

The controller queries QuotaGuard's normalized `status --json`, requires `source=app_server`, rejects unavailable quota and expired reset timestamps, and forecasts against both windows. It refuses to use session-log fallback as live admission evidence. The wrapper does not modify provider limits.

| Five-hour used | Decision |
| ---: | --- |
| Below 60% | PROCEED |
| 60% to below 75% | CAUTION |
| 75% to below 85% | RESTRICTED |
| 85% to below 90% | WRAP_UP |
| 90% or more | STOP |

Weekly WRAP_UP starts at 89%, STOP at 90%. Below 89%, the equivalent five-hour headroom to 89% is calculated as `(89 - weekly_used) * 6.5`; headroom at or below 10 points gives RESTRICTED, at or below 25 gives CAUTION, otherwise PROCEED. The more severe window decision wins. Forecast admission requires neither STOP nor WRAP_UP, and an estimate no greater than the effective headroom to wrap-up in either window. RESTRICTED can therefore still admit a sufficiently small forecast; the detached-job gate is stricter and rejects RESTRICTED entirely.

The ratio 6.5 is a historical empirical calibration, not an official limit or universal constant. These are chosen scheduling thresholds, not guarantees. A forecast estimate is a percentage-point estimate of five-hour consumption for the whole authorized stage, including verification and workers; the controller does not infer its true cost. Daily pacing is advisory. Concurrent use, resets and provider behavior can invalidate a forecast. A successful controller exit only means a usable result was produced; inspect both `decision` and `task_forecast.admission`. Unknown quota exits nonzero. Do not use a bare exit-zero test as permission to proceed.

## Manual installation (optional)

Requirements: Linux, Bash, Python 3.11+, Git, an authenticated compatible host Codex CLI, and QuotaGuard's documented build requirements. Inspect upstream source and licenses first. Use a dedicated, reviewed installation; no blanket sandbox permission is granted.

The recovered source uses `$HOME/tools/QuotaGuard/.venv/bin/quotaguard` and prepends `$HOME/.local/bin` to PATH. It does not support arbitrary installation roots as written. The steps below deliberately use that layout. If those locations already exist, stop and inspect the installed version; do not overwrite it.

Run from the AgentLean checkout:

```bash
(
  set -eu
  SOURCE="$PWD/integrations/quota-controller/codex-quota-check"
  test -f "$SOURCE"
  test ! -e "$HOME/tools/QuotaGuard"
  test ! -L "$HOME/tools/QuotaGuard"
  test ! -e "$HOME/.local/bin/codex-quota-check"
  test ! -L "$HOME/.local/bin/codex-quota-check"
  mkdir -p "$HOME/tools" "$HOME/.local/bin"
  git clone https://github.com/LUMOSSES/QuotaGuard.git "$HOME/tools/QuotaGuard"
  git -C "$HOME/tools/QuotaGuard" checkout --detach 086c74e8a61b702c5f8a9666a7b6c11b2b3dc6dd
  python3 -m venv "$HOME/tools/QuotaGuard/.venv"
  "$HOME/tools/QuotaGuard/.venv/bin/python" -m pip install -e "$HOME/tools/QuotaGuard"
  install -m 0755 "$SOURCE" "$HOME/.local/bin/codex-quota-check"
  "$HOME/.local/bin/codex-quota-check" --self-test
)
```

The pinned QuotaGuard accepts the `QUOTAGUARD_CODEX_COMMAND` environment variable for an explicitly selected executable. Confirm which authenticated executable and CODEX_HOME actually own the work. Set that variable to the trusted host executable if needed; do not assume a sandboxed IDE uses the same binary, data store or permissions. For Long Jobs, the historical launcher explicitly selects `$HOME/.local/bin/codex` and `$HOME/.codex`; use it only if those are correct for your actual session.

## Verify before use

```bash
python3 -B -m unittest discover -s integrations/quota-controller/tests -v
# Live read only, in the intended host runtime, with the correct account:
"$HOME/.local/bin/codex-quota-check"
"$HOME/.local/bin/codex-quota-check" --estimate-five-hour 1
```

The live status command may append local QuotaGuard history. Keep it private. Verify live source, window types, reset identity and the entire forecast. Test failures through offline fixtures rather than consuming quota to force thresholds. Check that the actual agent obeys admission before new work and after worker completion. The controller has no model calls of its own, but live sensing invokes the local Codex App Server, not a mock.

## Rollback

First stop or safely finish any work dependent on this controller; preserve durable jobs and checkpoint evidence. Remove or disable only the corresponding AgentLean policy and launcher usage. Back up the exact installed script before removing it; remove the dedicated dependency checkout only if unused by other workflows. Never remove account credentials or unrelated tools. Do not replace failed live admission with an unguarded fallback.
