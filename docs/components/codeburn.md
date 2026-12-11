[← Toolbox](../README.md) · [Credits](../../CREDITS.md) · [Compatibility](../compatibility.md)

# CodeBurn

**Purpose:** Measure usage; does not itself compress inference  
**Upstream:** [getagentseal](https://github.com/getagentseal/codeburn)  
**License:** MIT  
**Historical AgentLean environment:** 0.9.28 reported CLI; editor package may differ

> [!NOTE]
> The instructions below are upstream-documented entry points or a proposed AgentLean procedure. They are not a newly executed clean-install test. Inspect the release matching your client before changing configuration. Historical versions are maintainer-reported, not a locked dependency manifest.

## Why use it?

Measure before optimizing. CodeBurn parses supported agent usage data and presents per-tool, model and project accounting. It is an observation layer, not a compression layer. API-equivalent cost estimates are not actual subscription charges.

## Install and inspect

Use a supported Node.js version (the inspected upstream README specifies Node 22.13+); install from the official package:

```bash
npm install -g codeburn
codeburn --version
codeburn
```

A one-off `npx codeburn` is another documented entry point. Prefer a reviewed, pinned release for repeatable experiments. Back up existing caches before refreshing or updating: aggregated historical records may outlive their source transcripts. Use the actual editor environment when checking paths.

## AgentLean observations

- CodeBurn supplemented our transcript auditor; the latter is the source for the G1–G5 context comparisons.
- A historical daily cache recovered 35,264 Codex calls before the first observed stack boundary. This population mixes models, projects and tasks, so it is not our G0 control.
- Cache-read and uncached-input fields must be normalized per provider before comparing total input. Do not add cached tokens twice, or add reasoning twice when already included in output.

## Validation and rollback

Compare a short known transcript interval with the displayed usage. Record the source, model, time range, deduplication and whether workers are included. Keep raw caches private. Uninstall only the package if no longer needed (`npm uninstall -g codeburn`); retain usage backups. A fresh installation does not recreate deleted transcripts.

## References

- [Upstream README and installation](https://github.com/getagentseal/codeburn)
- [Release history](https://github.com/getagentseal/codeburn/releases)
- [AgentLean benchmark definitions](../../benchmarks/methodology.md)
