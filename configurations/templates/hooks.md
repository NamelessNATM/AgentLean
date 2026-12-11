# Hook merge plan (not an executable hooks.json)

The recovered export retained event names, order, component markers, timeout and whether a matcher existed. It intentionally omitted matcher values, commands and arguments. Do not invent these or install a placeholder hooks.json. Generate release-specific definitions following each [component guide](../../docs/README.md) and review the actual command, matcher, environment and permissions. Merge into the existing event arrays; never overwrite unrelated entries or enable plugin and standalone hooks for the same integration.

| Event | Recorded component order |
| --- | --- |
| SessionStart | Headroom → Ponytail → Context Mode → Compact Handoff |
| PreToolUse | Headroom → RTK → Context Mode |
| SubagentStart | Ponytail |
| UserPromptSubmit | Ponytail → Context Mode → Compact Handoff |
| PostToolUse | Context Mode |
| PreCompact | Compact Handoff |
| PostCompact | Compact Handoff |

See [historical layout](../history/hook-layouts/current.json) for timeouts and matcher-presence flags. No Stop hook or quota hook was present in this recovered layout. Keep Stop continuations disabled when quota governed. Do not assume hook ordering proves coverage, or that host and Flatpak runtimes have identical executable paths. Explicitly trust only reviewed hook definitions. Restart affected clients and verify behavior before relying on them. Back up hooks.json privately and remove only the new entries on rollback.
