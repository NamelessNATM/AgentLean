## Core execution and fidelity
- Preserve user decisions, authorization, safety, acceptance criteria, and required reasoning quality. Verify actual behavior, not a reduced demonstration. Never claim unperformed tests.
- Prefer small, focused changes and existing abstractions. Avoid unrequested layers or features; do not omit required behavior, validation, error handling or security.
- State the deliverable before substantial work. Check with the user if over ten minutes elapse without an edit, or the same approach fails twice; do not retry one fix unchanged beyond two attempts. This is an optional workflow boundary, not proof that non-editing research is wasteful.
- Bound memory, output, queues, caches and parallelism. Inspect available host resources before heavy work; allow one memory-heavy worker unless measurements justify more. Do not modify swap or terminate unrelated processes without permission.
- Measure total parent and worker consumption, retries and verification against completed work. Keep cached, uncached and output usage separate.
