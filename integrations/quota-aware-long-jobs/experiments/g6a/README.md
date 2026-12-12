# G6(a): verified startup experiment

**Historical failed experiment. Do not use G6(a) as a production baseline.** Retained as the exact intermediate transformation required by G6(a.1). Do not activate G6(a) alone. Original staging instructions below are preserved for provenance. See the [production report](../../../../benchmarks/g6-startup.md) and [combined staging guide](../README.md).

Private staging package, not a production acceptance or AgentLean release.
Adaptation of the bounded state-wait pattern in Codex Long Jobs v0.5.0
([upstream runtime tests](https://github.com/zycdev/codex-long-jobs/blob/4a31fa2982f6724fdf4b00b651c610e08278cd2b/tests/test_runtime.py#L86-L95)).
Upstream is MIT licensed. This package does not redistribute its controller.

## Scope

One exact-base transformation to the recovered quota-patched controller.
Only `--delivery quota-queue` starts receive the new receipt. The existing
launcher, admission gate, state writer, supervisor, queue delivery and wake
recovery are unchanged. Verification reuses upstream `read_job` and
`identity_alive`. It compares the registration identity, command, cwd,
owner, supervisor PID, delivery token and quota guard without printing the
token. It observes state for up to five seconds (50 ms local sleep between
reads; slow filesystem or process inspection may extend elapsed time).

- `startup_verification=running`: observed matching running state and live
  child and supervisor identities. This is a snapshot, not a guarantee of
  continued liveness or command success.
- `startup_verification=terminal`: observed matching terminal state, including
  failed or cancelled; exit zero of the launch interface is not job success.
- `startup_verification=unconfirmed`: exit 3; registration may exist; inspect
  the same job, never automatically relaunch. Other launch errors also can
  have uncertain outcomes. No automatic recovery, cancellation, retry,
  notification sending or state change is added by verification.

The policy snippet must be added only after staging passes and the patched
runtime is activated, so the agent knows that a verified receipt satisfies
its existing startup-check requirement. Do not remove any quota or engineering
verification requirements. A terminal receipt still requires outcome review.

## Stage locally first

```
RUNTIME="$HOME/tools/codex-long-jobs-quota"
STAGE="$(mktemp -d "$HOME/.cache/agentlean-g6a.XXXXXXXX")"
cp -a "$RUNTIME/." "$STAGE/"
python3 -B install_g6a.py plan --runtime "$STAGE"
python3 -B install_g6a.py apply --runtime "$STAGE" --quiescent
python3 -B test_verified_start.py --runtime "$STAGE" -v
python3 -B -m unittest discover -s "$STAGE/tests" -p 'test_*.py' -v
```

Run these only from a normal terminal, not a live agent. Inspect failures;
stop before activation if any test fails or baseline differs. Do not run the
separate live acceptance programs (`accept_*.py`). Do not run git operations
inside the copied worktree. Retain the stage for comparison. No model or
network requests are made by the transform or new mocked tests.

## Production activation (after stage review)

Stop affected sessions and ensure no jobs or delivery/wake helpers are using
the runtime. The `--quiescent` flag is an operator assertion, not a detector.
Run `plan`, then `apply --quiescent` with `--runtime "$RUNTIME"` rather than
`$STAGE`. A private exclusive backup is retained alongside the controller.
Review and back up AGENTS.md separately before appending G6a-policy.md;
never overwrite the existing instructions. Do not activate policy alone.
No existing job is retrofitted.

## Rollback

With affected sessions and jobs quiescent, remove only the G6(a) marked policy
block, then run:
```
python3 -B install_g6a.py rollback --runtime "$RUNTIME" --quiescent
```
Rollback requires an exact matching transformed controller and original
backup. It refuses changed files. The original backup remains; archive it
privately before a later re-application. No job state is modified.

## Evidence and limitations

12 mocked startup-state tests passed against the recovered transformed source
using a stub for the unused `codex_environment` import. Exact-base plan,
apply and byte-identical rollback passed in an isolated copy. The full
upstream suite, real process startup, quota admission, delivery/wake races,
client behavior and production savings have not been retested in this
session. No production configuration is modified by preparing this package.
