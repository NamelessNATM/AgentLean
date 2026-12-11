[← Toolbox](../README.md) · [Credits](../../CREDITS.md) · [Compatibility](../compatibility.md)

# Graphify

**Purpose:** Graph-guided repository discovery  
**Upstream:** [Graphify-Labs](https://github.com/Graphify-Labs/graphify)  
**License:** Apache-2.0 / MIT files present; check applicability  
**Historical AgentLean environment:** 0.9.115 reported

> [!NOTE]
> The instructions below are upstream-documented entry points or a proposed AgentLean procedure. They are not a newly executed clean-install test. Inspect the release matching your client before changing configuration. Historical versions are maintainer-reported, not a locked dependency manifest.

## Why use it?

A code graph can identify likely definitions and relationships before broad repository reads. A graph result is a navigation aid, not authoritative proof of behavior. Verify implementation-critical findings against the exact revision and source ranges.

## Install and inspect

The inspected upstream instructions use the **graphifyy** package and a platform-specific skill registration. For a project-scoped Codex installation:

```bash
uv tool install graphifyy
graphify --version
# Run from the target repository, after reviewing generated changes.
graphify install --project --platform codex
```

For a separately configured MCP server, review the upstream `mcp` extra and the release-specific server configuration. Do not invent a server command or copy a different project's graph. Follow the installed skill's graph-building workflow (Codex uses `$graphify`). Index only authorized files; review exclusions before indexing. Graph creation or semantic extraction may itself consume model usage.

## AgentLean observations

Graphify was already present in G1; no standalone G0-to-Graphify savings were measured. A historical audit found 2,751 owner worker/exact-read candidates, but not every source read should be delegated or removed. Literal tracked range overlap was only 1.81%. Better selection of relevant material is the hypothesis, not simply eliminating duplicates.

## Validation and rollback

Choose a known symbol and dependency; compare graph answers with source at HEAD. Refresh stale graphs after edits and branch changes. Measure indexing and query overhead as well as reduced reads. If graph output is wrong, stale or too large, fall back to focused source inspection. Remove only the installed project/user skill, MCP registration and generated files owned by Graphify, using the release-specific uninstall instructions; preserve unrelated config. Do not delete a shared graph without permission.

## References

- [Upstream installation and platform support](https://github.com/Graphify-Labs/graphify)
- [Upstream benchmark file and license files (repository root)](https://github.com/Graphify-Labs/graphify)
- [Historical routing methodology](../../benchmarks/methodology.md)
