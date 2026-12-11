[← Toolbox](../README.md) · [Credits](../../CREDITS.md) · [Compatibility](../compatibility.md)

# Headroom

**Purpose:** Compress selected request content; recover original evidence  
**Upstream:** [headroomlabs-ai](https://github.com/headroomlabs-ai/headroom)  
**License:** Apache-2.0  
**Historical AgentLean environment:** 0.45.0 reported

> [!NOTE]
> The instructions below are upstream-documented entry points or a proposed AgentLean procedure. They are not a newly executed clean-install test. Inspect the release matching your client before changing configuration. Historical versions are maintainer-reported, not a locked dependency manifest.

## Why use it?

Headroom can transform selected request payloads before inference and provides a retrieval path for retained original content. A compression ratio for one JSON response is not an end-to-end agent savings ratio. Repeated cached prefixes, retrieval overhead and the selected provider matter.

## Install and inspect

For the upstream Python proxy route, install into an isolated environment with the documented proxy extra. Use a supported Python version for your chosen release:

```bash
python3 -m venv "$HOME/.venvs/agentlean-headroom"
. "$HOME/.venvs/agentlean-headroom/bin/activate"
python -m pip install 'headroom-ai[proxy]'
headroom --help
```

The upstream wrapper supports `headroom wrap codex` and a rollback command `headroom unwrap codex`. Review the current wrap instructions, credentials flow, existing provider configuration and listening address before invoking it. Start with a loopback-only proxy; do not route secrets through untrusted endpoints or assume subscription authentication works with every client. The historical environment used local proxies and a custom provider, not necessarily this exact wrapper route.

## AgentLean observations

| Observed interval | Requests | Input before | Removed | Fraction of cumulative input |
| --- | ---: | ---: | ---: | ---: |
| Initial G1 proxy snapshot | 582 | 75,140,158 | 203,664 | 0.27% |
| G3 proxy sample (one port) | 94 | 15,862,923 | 35,548 | 0.22% |

These are maintainer-reported proxy counters with different scopes; do not add them to transcript or RTK savings. The much larger targeted-content reductions reported by the proxy are a different denominator. Standalone task-equivalent savings remain unmeasured.

## Validation and rollback

Use the upstream health check (`headroom doctor`, if supported by the installed version), compare actual request routing, inspect proxy statistics and demonstrate exact recovery of required content. Confirm that compressed build failures and source evidence remain actionable. Keep original settings and preserve authentication; unwrap or restore only the provider settings you changed, then stop your own proxy when no clients depend on it. Do not stop a shared process.

## References

- [Upstream README and agent wrappers](https://github.com/headroomlabs-ai/headroom/blob/main/README.md)
- [Installation details](https://github.com/headroomlabs-ai/headroom/blob/main/docs/content/docs/installation.mdx)
- [Upstream repository and license](https://github.com/headroomlabs-ai/headroom)
