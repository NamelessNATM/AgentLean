# Quota and execution prerequisites

**Recovered integration now available.** Follow the [integration guide](../../integrations/README.md) and validate it in the actual host runtime before enabling dependent policies. Upstream QuotaGuard and Long Jobs alone do not reproduce the local admission policy.

## Recorded policy

- Native command: `~/.local/bin/codex-quota-check`.
- VSCodium Flatpak host command: `flatpak-spawn --host bash -lc '"$HOME/.local/bin/codex-quota-check"'` (the historic installation used that exact host bridge).
- Forecast option: `--estimate-five-hour N` with actual expected cost in percentage points. Historical output used live decision, forecast ADMIT/DEFER and reset timestamps.
- Five-hour wrap-up: 85%; stop: 90%. Weekly wrap-up: 89%; stop: 90%. The recorded policy restricts smaller units before wrap-up. See the [controller implementation and policy](../../integrations/quota-controller/README.md) for exact thresholds.
- Empirical weekly to five-hour capacity ratio: 6.5:1, provisional and account-specific. Do not add raw percentages or treat this as provider policy.
- Launcher: `codex-long-jobs-quota start NAME -- COMMAND ARGS` with fresh admission and owner thread/cwd intact. This is a custom launcher, not a standard Codex or upstream Long Jobs command.
- Detached completion delivery must also be quota-aware. Deferred delivery requires explicit local recovery. No atomic admission/consumption guarantee; no automatic reset scheduler established.

## Required acceptance before use

Verify source, permissions, live quota fields and reset identity in the actual runtime; deny missing/unknown or stale admission; test deferred and failed completion, duplicate notification prevention, cancellation and durable result checking. Use a controlled disposable task if user-authorized; such a test may consume normal inference quota. Never bypass sandbox or approval, never replay uncertain launches, and never assume a queued completion means the task passed.
