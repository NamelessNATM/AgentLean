[← Toolbox](../README.md) · [Credits](../../CREDITS.md) · [Compatibility](../compatibility.md)

# Ponytail

**Purpose:** Reduce unnecessary implementation complexity  
**Upstream:** [DietrichGebert](https://github.com/DietrichGebert/ponytail)  
**License:** MIT  
**Historical AgentLean environment:** Full mode reported; exact version unrecorded

> [!NOTE]
> The instructions below are upstream-documented entry points or a proposed AgentLean procedure. They are not a newly executed clean-install test. Inspect the release matching your client before changing configuration. Historical versions are maintainer-reported, not a locked dependency manifest.

## Why use it?

Ponytail supplies implementation-discipline instructions. AgentLean adopts the principle of avoiding unnecessary abstractions and duplicated logic while keeping the user's actual requirements intact. It is not a replacement for engineering judgment or a license to omit tests.

## Install and inspect

For clients supporting the upstream Codex plugin marketplace:

```bash
codex plugin marketplace add DietrichGebert/ponytail
codex plugin add ponytail@ponytail
```

Inspect the plugin and review/trust the relevant lifecycle hooks via the client's normal hook interface. Start a new thread. For other agents follow the upstream platform adapter rather than assuming Codex hook events work everywhere. Verify the active mode; AgentLean historically used Full, not a promise that current mode labels are unchanged.

## AgentLean observations

Ponytail was already present in G1. No isolated token or correctness improvement was measured. Upstream examples and benchmarks should not be extrapolated into a fixed percent reduction across complete sessions.

## Validation and rollback

Compare behavior against a task with explicit non-negotiable requirements. Check that error handling, safety invariants, regression tests and acceptance evidence remain intact. If the instruction discourages necessary design or verification, the task requirements take precedence. The documented Codex uninstall command is `codex plugin remove ponytail`; review upstream cleanup instructions for any remaining mode/config files. Remove only Ponytail-specific rules and hooks.

## References

- [Upstream repository, installation, and license](https://github.com/DietrichGebert/ponytail)
- [Upstream benchmark directory](https://github.com/DietrichGebert/ponytail/tree/main/benchmarks)
