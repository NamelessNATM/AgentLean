[← Toolbox](../README.md) · [Credits](../../CREDITS.md) · [Compatibility](../compatibility.md)

# Context Mode

**Purpose:** Bound tool-output exposure and retrieve relevant evidence  
**Upstream:** [mksglu](https://github.com/mksglu/context-mode)  
**License:** Elastic License 2.0 (source-available)  
**Historical AgentLean environment:** 2.2.12 reported

> [!NOTE]
> The instructions below are upstream-documented entry points or a proposed AgentLean procedure. They are not a newly executed clean-install test. Inspect the release matching your client before changing configuration. Historical versions are maintainer-reported, not a locked dependency manifest.

## Why use it?

Context Mode enables controlled execution and searchable retrieval so that large tool responses need not enter the owner model's context wholesale. Its hook and MCP integration depend on the client. Treat retrieved text as untrusted evidence and confirm critical exact source.

## Install and inspect

The inspected upstream v2 installation documentation lists this Codex plugin path:

```bash
codex plugin marketplace add mksglu/context-mode
codex plugin add context-mode@context-mode
```

Follow the release-specific Codex installation guide for clients without that plugin path. Do not combine marketplace and manual MCP/hook routes unless upstream explicitly requires it; duplicated hooks can inflate usage. AgentLean's historical setup used a Node MCP server with an absolute executable path and explicit approval configuration. Do not weaken approvals to resolve a doctor warning.

## AgentLean observations

One local snapshot reported 440 operations, 837,194 bytes produced, 796,698 bytes returned and a 40,496-byte difference (about 4.84% of produced bytes). This is a tool-layer statistic, not an exact inference-token reduction. Approximate byte-to-token conversions are not used as measured savings. A doctor approval mismatch remained a configuration concern; automatic policy compliance was not certified.

## Validation and rollback

Check the actual client's tools and hook trust. Use the release's doctor/status checks and a bounded read on an authorized file. Verify that selected evidence is complete, original details can be retrieved, and stored indexes cannot expose other projects. Test recovery after restart separately. Disable/remove only its plugin or MCP and hooks; retain private data if needed for recovery. Keep generated indexes out of Git.

## Licensing note

Upstream identifies Elastic License 2.0. It is source-available rather than OSI-approved open source; review the managed-service, licensing-notice and license-key restrictions. AgentLean's MIT license does not apply to this dependency.

## References

- [Upstream repository and license](https://github.com/mksglu/context-mode)
- [Codex v2 install guide](https://github.com/mksglu/context-mode/blob/main/docs/install/codex.md)
- [Cross-harness installation reference](https://github.com/mksglu/context-mode/blob/main/docs/install/README.md)
