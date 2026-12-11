[← Toolbox](../README.md) · [Credits](../../CREDITS.md) · [Compatibility](../compatibility.md)

# Codex Compact Handoff

**Purpose:** Preserve handoffs across compaction  
**Upstream:** [hlb7 and contributors](https://github.com/hlb7/codex-compact-handoff)  
**License:** MIT  
**Historical AgentLean environment:** Exact checkout unrecorded

> [!NOTE]
> The instructions below are upstream-documented entry points or a proposed AgentLean procedure. They are not a newly executed clean-install test. Inspect the release matching your client before changing configuration. Historical versions are maintainer-reported, not a locked dependency manifest.

## Why use it?

Compaction can remove context needed to resume correct work. This skill records metadata checkpoints and requests a model-authored handoff around a configurable context threshold. It does not itself set Codex's compaction threshold or prove lossless recovery.

## Install and inspect

Requires Python 3.10+ and a supported local Codex hook environment. Clone and review the upstream checkout; from its root, install without overwriting an existing skill:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
test ! -e "${CODEX_HOME:-$HOME/.codex}/skills/codex-compact-handoff" && \
  cp -R skills/codex-compact-handoff "${CODEX_HOME:-$HOME/.codex}/skills/"
python3 -m unittest discover -s tests -v
```

For automatic monitoring, generate the standalone hook definitions with the installed `compact_handoff.py hooks` command and merge only its reviewed entries into the real client hook file. The upstream plugin route is an alternative; avoid installing both routes. Skill installation alone does not activate hooks.

## AgentLean observations

The historical configuration used a 200,000-token auto-compaction limit and handoff hooks with Stop continuation excluded so quota deferral took precedence. The upstream default reminder threshold is 150,000. Local synthetic tests were reported passing; successful recovery quality in production was not independently measured. Thresholds are observed, not guarantees against a large next response.

## Validation and rollback

Verify the exact current transcript and workspace, never the globally newest session. Test checkpoint creation, pointers after compaction, freshness and cross-session isolation. Review handoffs for private material and verify repository state against the checkpoint. Disable the Stop continuation (`CODEX_HANDOFF_STOP_MODE=off` in the hook environment) when quota policy must prevent new inference; verify the client inherits it. Roll back only this skill's hooks/plugin, preserve saved notes and restore previous compaction configuration if separately changed.

## References

- [Upstream README, installation and tests](https://github.com/hlb7/codex-compact-handoff)
- [Design inspiration acknowledged upstream](https://github.com/tmastalirsch/claude-compact-handoff)
