[← Toolbox](../README.md) · [Credits](../../CREDITS.md) · [Compatibility](../compatibility.md)

# QuotaGuard

**Purpose:** Read quota and checkpoint before exhaustion  
**Upstream:** [LUMOSSES and contributors](https://github.com/LUMOSSES/QuotaGuard)  
**License:** MIT  
**Historical AgentLean environment:** Recovered upstream revision `086c74e8a61b702c5f8a9666a7b6c11b2b3dc6dd`; local policy differs

> [!NOTE]
> The instructions below are upstream-documented entry points or a proposed AgentLean procedure. They are not a newly executed clean-install test. Inspect the release matching your client before changing configuration. Historical versions are maintainer-reported, not a locked dependency manifest.

## Why use it?

Quota is a scheduling constraint, not something to bypass. Upstream QuotaGuard reads Codex rate-limit state, estimates stage admission and records checkpoints. It has a bounded transcript fallback; historical observations are not live atomic reservations.

## Install and inspect

The upstream development install uses Python 3.11+ and a signed-in Codex client. From a reviewed local clone on Linux:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
quotaguard --help
python -m unittest discover -s tests -v
```

Run `quotaguard status` in a target workspace before enabling policy or initialization. Review project-local state and ignore rules. Upstream documents `init`, `plan`, `checkpoint`, `resume` and `history`; use its exact release instructions for those commands.

## Upstream versus AgentLean

| Behavior | Upstream documented MVP | Historical AgentLean policy |
| --- | --- | --- |
| Missing quota data | Explicit fail-open/unknown state | Fail closed for costly work and automatic resumption |
| Thresholds | NORMAL / CAUTION / SAFE_LANDING | PROCEED / CAUTION / RESTRICTED / WRAP / STOP |
| Long-job delivery | Not the upstream policy contract | Custom gate before queue and wake recovery |

The [local controller and its policy](../../integrations/quota-controller/README.md) are published; validate them before use. Installing upstream alone does not reproduce AgentLean's fail-closed behavior. The historical five-hour used-percentage thresholds were 60/75/85/90, with separate weekly checks and a forecast that included workers and verification. These are chosen operating limits, not provider limits or guaranteed optimal values.

## Validation and rollback

Confirm current source, quota windows, reset identity and result on unavailable data; test deferral using synthetic fixtures, not deliberate quota exhaustion. Check before new units, worker launch, costly verification and resumption. Account-wide usage can change after a read. Do not claim atomic admission or increased subscription capacity. If quota sensing fails, stop new costly work under AgentLean's policy. Remove only the integration's config/skill after preserving checkpoints and returning to a reviewed scheduling policy.

## References

- [Upstream README and policy](https://github.com/LUMOSSES/QuotaGuard)
- [Upstream v0.1.0 release](https://github.com/LUMOSSES/QuotaGuard/releases/tag/v0.1.0)
- [Related Codex issue](https://github.com/openai/codex/issues/42182)
