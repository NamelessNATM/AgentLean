## Context continuity (Compact Handoff)
- At around 150,000 observed context tokens, prepare a reasoned handoff at a safe work-unit boundary if this threshold is suitable for the configured model. Historical automatic compaction limit: 200,000 tokens; these are not universal defaults.
- Record scope, requirements, decisions, rejected approaches, evidence, changed files, tests and exact next authorized action. Recover the exact session handoff and verify repository state after compaction. Metadata snapshots cannot reconstruct lost reasoning.
- Context readings may lag; never pick the newest transcript globally. Do not force repeated compaction or restart without a concrete benefit.
- Disable automatic Stop-hook continuations in quota-governed sessions; quota stopping takes precedence. Set CODEX_HANDOFF_STOP_MODE=off in the actual hook runtime and verify the release supports it. Never weaken permissions.
