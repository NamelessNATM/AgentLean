[← Toolbox](../README.md) · [Credits](../../CREDITS.md) · [Compatibility](../compatibility.md)

# RTK

**Purpose:** Filter command output  
**Upstream:** [rtk-ai](https://github.com/rtk-ai/rtk)  
**License:** Apache-2.0 core; some editions include BUSL-1.1 engine  
**Historical AgentLean environment:** 1.3.0 reported

> [!NOTE]
> The instructions below are upstream-documented entry points or a proposed AgentLean procedure. They are not a newly executed clean-install test. Inspect the release matching your client before changing configuration. Historical versions are maintainer-reported, not a locked dependency manifest.

## Why use it?

RTK presents condensed output for supported developer commands. The important metric is useful information retained, not merely a smaller terminal response. Failed commands, exit codes and required diagnostics must remain visible.

## Install and inspect

Choose the official release and appropriate edition from upstream. Review its license and platform instructions before installing the binary. Avoid blindly running a remote installer. Once installed, the upstream Codex hook entry point is:

```bash
rtk --version
rtk gain
rtk init -g --codex
```

Back up existing hooks and instructions first; review changes and trust the hook using the client interface. Explicit `rtk` commands for supported operations can be evaluated separately from automatic rewriting. Ensure the editor and terminal resolve the intended binary.

## AgentLean observations

Historical cumulative `rtk gain` snapshots reported about 15.8K tokens saved across 361 commands, then 27.2K across 599, then 39.8K across 907. These are overlapping tool-reported estimates, not additive generation savings. Automatic rewriting in the production client was not conclusively established. Host and Flatpak XDG storage may produce different statistics.

## Validation and rollback

Compare representative successful and failing commands with and without the filter, including exit codes and full diagnostic recovery. Do not rewrite unfamiliar commands automatically or suppress required output. If hooks fail, use explicitly supported commands or original execution. Use the installed release's uninstall procedure; remove only RTK's hook/rule changes and retain other hooks.

## Licensing note

The older core README identifies Apache-2.0. The inspected newer edition documentation distinguishes an Apache-2.0-only build from distributions including a BUSL-1.1 engine. Treat the exact downloaded edition and its license files as authoritative. AgentLean does not redistribute RTK binaries.

## References

- [Upstream repository and releases](https://github.com/rtk-ai/rtk)
- [Codex hook instructions](https://github.com/rtk-ai/rtk/blob/develop/hooks/codex/README.md)
- [Edition and licensing reference](https://github.com/rtk-ai/rtk/blob/develop/docs/guide/resources/editions.md)
