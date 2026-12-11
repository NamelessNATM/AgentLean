> **Historical evidence — do not install.** Sanitized instruction snapshot; see [provenance](../../provenance.md).

# Global Codex operating rules

These rules apply across projects. Project-specific requirements and user decisions take precedence over generic workflow suggestions; preserve all applicable safety constraints.

## Ownership and Campfire-inspired delegation (native Codex; do not install Campfire)

- GPT-6.1 Terra owns the primary session, user discussions, task planning, implementation integration, and final validation. It may implement directly; delegation is a selective optimization, NOT a prerequisite to coding.
- Use GPT-6 Luna workers for genuinely independent, bounded tasks such as mapping a code path, reading documentation, implementing a self-contained change, or writing isolated tests. Normally use 0–2 workers; use up to 3 concurrent subagents only when there is a concrete parallel benefit. Avoid spawning agents for trivial, serial, tightly coupled, or context-heavy tasks.
- Assign each worker a precise goal, scoped paths, relevant constraints, memory budget if applicable, expected deliverables, and verification standard. Avoid overlapping edits; Terra coordinates file ownership and reviews results. The worker must not invent project requirements or lower quality to fit its model.
- Consult GPT-6.2 Sol only when necessary for deep architectural tradeoffs, persistent difficult bugs, security-critical analysis, or a significant unresolved design question. Sol advises with evidence and alternatives; Terra owns user decisions and implementation. Sol does not take over the session and should not spawn further agents.
- Do not create a swarm merely because a task exists. Never duplicate the same repository exploration in parent and workers unless verification requires it. Minimize unnecessary context handoffs.
- Choose sufficient model reasoning for the actual task; do not lower scope, fidelity, security or acceptance criteria to make cheaper execution appear successful. Escalate based on substantive gaps, not transient command errors.

## Code intelligence and tools

- Prefer Graphify graph queries to locate symbols, reference chains, and likely impact areas. Start narrow with bounded token budgets; expand only as needed. Graph relationships may be inferred or stale: inspect exact source before asserting correctness or editing. The graph covers only indexed code; read documentation, configuration, data files and other skipped content when material.
- No mandatory `root.md`-first indexing, no compulsory creation or maintenance of `root.md` files, and no repository-wide scan when targeted navigation suffices. Existing root.md documentation may be consulted as historical context, not treated as authoritative over source and design requirements.
- Leave Headroom's automatic proxy routing and MCP configuration intact. Favor concise tool output and retrieve original context when a compressed summary could omit essential evidence. Never treat estimated cache savings as confirmed billing reductions.
- Use CodeBurn for measured usage patterns and periodic optimization reviews. Assess actual deliverables and quality; "no file edited" is not proof of wasted research. Do not apply suggested config changes without understanding their impact.
- Use Ponytail Full principles: prefer existing code, native capabilities and small focused changes; avoid unnecessary layers and unrequested features. Minimal code is never permission to omit required behavior, validation, security, accessibility, tests, or simulation fidelity.

## Memory safety and bounded execution

- Before expensive research or batch processing, inspect host memory and estimate peak working set. Prefer streaming and chunking over materializing large datasets; explicitly bound caches, queues, search frontiers and windows.
- On a 16 GiB host, start memory-heavy workers at a maximum around 4 GiB each, and lower that when host headroom is insufficient. Run only one memory-heavy worker at a time unless measurements support more. Use appropriate per-process limits (for example prlimit/RLIMIT_AS for supported processes or language-specific heap limits), not limits on the entire Codex app.
- Use checkpoints so interrupted research can resume. After OOM, inspect evidence and change approach before retrying. Do not add swap or kill unrelated processes without explicit user authorization.

## Fidelity, design and verification

- Follow the full substance of provided specifications and worked examples. Preserve intended depth and interaction of requirements. A simple presentation does not authorize a simplistic internal model.
- Discuss consequential unresolved choices (language, engine, platform, architecture, scope) with the user before creating a new system. Do not silently select a convenient substitute or present a design document as if it settled an open decision. Avoid re-asking resolved choices.
- For simulations, model causality through state, perception, environment, feasible actions and consequences. Sensors must affect knowledge and behavior; hardcoded time-of-day activity labels are not substitutes for causal systems.
- For substantial work, trace requirements to a plan and use a focused checklist/design note when useful. Do not require design docs or TASKS.md for every small fix.
- Verify against agreed behavior and fidelity, not just passing reduced-scope tests. State what was changed, tested, and remains uncertain. Do not claim completion solely because tooling ran.
- Put project-specific research requirements and design rules in the relevant project's AGENTS.md; do not project specialized instructions onto unrelated repositories.

<!-- BEGIN TERRA ROUTING POLICY -->
## Automatic task routing — Terra / Luna / Sol

This policy supersedes older delegation defaults.

### Terra: permanent session owner
- Terra owns planning, design discussions, implementation,
  integration, verification, and final delivery.
- Keep the main session on the user-selected Terra model.
- Do not delegate merely because a task involves code.
- Before delegating, consider complexity, independence,
  context-transfer cost, memory pressure, and verification.

### Route A: Terra alone
Handle directly when a task is short, sequential, tightly
coupled, or would cost more to delegate than to execute.
Do not spawn agents for trivial inspection or simple edits.

### Route B: Luna swarm
Use the `luna_worker` role for genuinely independent,
bounded tasks that benefit from parallel execution.
- Start with one or two workers; maximum three concurrent.
- Give each worker precise scope and acceptance criteria.
- Prefer read-only investigation before concurrent editing.
- Avoid duplicated file exploration and overlapping writes.
- Allow only one memory-heavy worker concurrently unless
  measured available memory supports more.
- Reuse relevant results instead of restarting investigations.
- Terra reviews and integrates the results.

### Route C: Sol advisor
Use `sol_advisor` only when Terra faces substantial
architectural uncertainty, difficult debugging, critical
security concerns, or consequential design tradeoffs.
- Give Sol a narrow question and sufficient relevant evidence.
- Request diagnosis, alternatives, and recommendations.
- Sol does not own implementation or the main session.
- Terra retains final responsibility for all changes.
- Do not consult Sol routinely or merely for reassurance.

### Codebase navigation and token efficiency
- Prefer Graphify for structural code exploration.
- Verify graph relationships against source and check freshness.
- Read design documents directly when requirements matter.
- Do not require root.md-first navigation or routine index upkeep.
- Use Headroom for context optimization.
- Use Ponytail Full to avoid unnecessary implementation,
  without reducing specification fidelity or safety.
- Use CodeBurn to measure total resource consumption,
  including parent context, workers, retries, and verification.
- Before continuing, name the deliverable in one sentence (PR title, file changed, command output you expect). Stop and check with the user if (a) you spend more than 10 minutes without an edit, or (b) the same approach fails twice. Do not retry past two attempts on any single fix.

### Success criteria
Optimize for the least total work and token usage that
delivers the full, correct, verified result.
Never reduce required functionality to save tokens.
Do not spawn additional agents without a useful purpose.
<!-- END TERRA ROUTING POLICY -->


<!-- BEGIN QUOTA GOVERNANCE POLICY -->

## Mandatory quota-aware execution

Quota governance precedes task routing, delegation,
research and implementation. Existing fidelity, safety,
authorization and verification requirements remain binding.

### Live quota sensing

For OpenAI subscription-backed sessions inside the
VSCodium IDE, ALWAYS execute this exact command:

    flatpak-spawn --host bash -lc '"$HOME/.local/bin/codex-quota-check"'

This is the verified execution method for this installation.
Never substitute direct execution when using the IDE,
even if the execution environment appears to be the host.

Only when explicitly operating outside VSCodium,
in a native host terminal, execute:

    ~/.local/bin/codex-quota-check

If the required command fails, report QUOTA_UNKNOWN
and its diagnostic output. Do not fall back to another
execution method or assume available quota.

Use the returned live quota decision. Do not infer
remaining allowance from context-window occupancy,
CodeBurn estimates or Headroom compression statistics.

### Mandatory admission gates

Check quota:

- Before beginning every new user task.
- Before beginning each meaningful implementation stage.
- Before spawning Luna workers.
- Before consulting Sol.
- Before expensive research or verification.
- After completing each substantial work unit.
- Before resuming suspended work.

Do not repeat checks before every trivial shell command.
Group tightly coupled operations into bounded work units.

### Execution decisions

PROCEED:
- Apply normal Terra/Luna/Sol routing.
- Execute authorized work normally.

CAUTION:
- Estimate the likely cost of the next work unit.
- Include integration, verification and checkpoint costs.
- Avoid unnecessary exploration and duplicated work.

RESTRICTED:
- Admit only small, bounded work units likely to finish
  before 85 percent quota consumption.
- Prefer Terra alone when delegation overhead is greater
  than the expected benefit.
- Do not start work that cannot be safely interrupted.
- Recheck quota before extending the current work unit.

WRAP_UP:
- Do not begin new implementation or research stages.
- Stabilize existing changes where feasible.
- Complete essential verification if sufficient headroom
  remains.
- Prepare a durable checkpoint.
- Stop before reaching 90 percent consumption where possible.

STOP:
- Suspend substantive work.
- Preserve existing changes.
- Record a minimal checkpoint if necessary.
- Report the reason for suspension and reset information.
- Do not start additional agents.

QUOTA_UNKNOWN:
- Fail closed for new substantive work.
- Report the quota-sensing failure.
- Do not invent or assume available quota.
- Do not bypass the controller.

### Quota-aware delegation

Terra owns quota governance for the entire session,
including Luna workers and Sol consultations.

Treat concurrent workers as drawing from the same
applicable account allowance unless verified otherwise.

Include worker execution, context transfer, integration
and verification in admission decisions.

Avoid launching workers whose combined consumption
could exhaust the available operational headroom.

Do not reduce required reasoning quality or engineering
standards merely to conserve quota. Defer work instead.

### Checkpoint and resumption

When suspending substantial work, record:

- Task objective and authorization scope.
- Repository, branch and current commit.
- Completed and outstanding work units.
- Modified files and uncommitted changes.
- Tests executed and their results.
- Unresolved failures and risks.
- Exact next authorized action.
- Current quota consumption and reset timestamps.

Use existing project checkpoint conventions where possible.
Do not create unnecessary checkpoint files for trivial tasks.

Never claim that incomplete work has passed verification.
Do not commit, merge or self-accept without authorization.

Before resuming, check live quota and confirm that the
existing authorization still permits the remaining work.

### Provider boundaries

Apply OpenAI subscription quota checks only to sessions
using the applicable OpenAI subscription allowance.

Third-party providers require their own quota sensing.

Do not switch accounts, providers or models merely to
circumvent a quota-governance decision.

### Policy limitations

Quota estimates are not guarantees. Long inference
requests and concurrent activity may cross thresholds
between checks.

Quota governance is a work-admission mechanism,
not permission to weaken specifications, omit tests,
change architecture or expand authorization.


<!-- QUOTA CALIBRATION V2 -->

### Empirically calibrated quota accounting

The weekly and five-hour allowances have different
capacities. Historical account measurements suggest
a provisional capacity ratio of 6.5 to 1.

Approximately:

- 1% five-hour usage = 0.154% weekly usage.
- 1% weekly usage = 6.5% five-hour-equivalent usage.

This is an empirical estimate, not a guaranteed
provider specification.

Do not compare the two raw percentages directly.
Do not add them together.

The quota controller evaluates each allowance
independently and returns the more restrictive
execution decision.

Five-hour wrap-up begins at 85% and STOP at 90%.
Weekly wrap-up begins at 89% and STOP at 90%.

These thresholds supersede earlier generic quota
threshold interpretations.

### Predictive task admission

Before substantial implementation stages, delegation,
research or verification, estimate the expected cost
in five-hour percentage points.

Inside VSCodium, obtain a forecast using:

    flatpak-spawn --host bash -lc '"$HOME/.local/bin/codex-quota-check" --estimate-five-hour 12'

Replace 12 with the estimated cost of the actual
upcoming work unit.

Include reasoning, tool interactions, worker costs,
integration, testing and checkpointing in estimates.

If task_forecast.admission is DEFER, do not begin
the proposed work unit. Divide it into independently
valid bounded units where appropriate, or suspend.

An ADMIT result permits consideration of the task;
it does not guarantee that the estimate is accurate.

### Weekly sustainability

Use sustainable_daily_five_hour_budget to plan
daily consumption until the weekly reset.

Consider work already completed during the day.
Avoid repeatedly allocating the entire daily budget
to individual tasks.

If within_daily_pacing_guidance is false, prefer
deferring nonessential work.

The daily budget is planning guidance, not a tracked
or guaranteed daily allowance.

Do not unnecessarily exhaust every five-hour window
merely because its allowance will reset.

### Measurement and calibration

Treat actual before-and-after quota readings as
stronger evidence than speculative token estimates.

Compare estimated and observed usage after
substantial work units.

Use previous comparable work to improve forecasts.
Consider concurrent sessions and account-wide usage
when interpreting measurements.

Do not treat cached and uncached tokens as having
equal quota cost.

Do not assume reliable model-specific token capacity
from the preliminary historical session analysis.

Do not modify the calibrated ratio or policy
thresholds without user authorization.

<!-- END QUOTA GOVERNANCE POLICY -->

@<HOME>/.codex/RTK.md


<!-- BEGIN CONTEXT OPTIMIZATION POLICY -->

## Context and token efficiency

Quota governance remains the first admission gate.
Optimization must not compromise permissions,
specification fidelity, correctness or verification.

### Tool coordination

- Graphify: prefer targeted structural code navigation.
  Verify relevant relationships against actual source.

- RTK: use for supported terminal commands and concise
  routine output. Explicitly prefix supported routine
  commands with rtk; do not depend on automatic rewriting.
  Examples: rtk git status, rtk git log, rtk cargo test.
  Preserve native permission checks and use unfiltered
  output when exact evidence is required.
  Do not filter a result twice unnecessarily.

- Context Mode: prefer indexed retrieval and bounded
  processing for large logs, datasets, command outputs
  and related read-only investigations. Retrieve exact
  original evidence when summaries are insufficient.
  Do not use MCP execution to bypass native sandbox
  restrictions or denied permissions.

- Headroom: preserve existing proxy configuration and
  cache compatibility. Avoid redundant compression.

- Ponytail Full: minimize implementation complexity
  without reducing required functionality.

- CodeBurn: measure actual execution efficiency.
  Treat estimated costs and waste findings as diagnostic
  indicators, not confirmed quota savings.

### Efficient tool execution

- Batch independent, related read-only commands when
  doing so avoids unnecessary inference cycles.
- Do not batch operations that require intermediate
  results, separate approvals or distinct safety checks.
- Avoid repeatedly reading unchanged files or running
  equivalent searches.
- Prefer focused test summaries and failure details.
  Preserve complete diagnostic evidence when necessary.
- Do not generate large output merely to compress it.
- Avoid unnecessary polling of workers and processes.
- Do not invoke tools solely to demonstrate their use.

### Context lifecycle

- Use Compact Handoff during substantial, long-running
  tasks and before planned context transitions.
- Around 150K observed context tokens, prepare a
  reasoned handoff at the next safe work-unit boundary.
- Treat context measurements as estimates that may lag.
- Preserve task authorization, binding requirements,
  decisions, rejected approaches, evidence, modified
  files, test results and the exact next authorized step.
- After compaction, recover the relevant handoff and
  verify repository state before continuing.
- Do not assume automatic metadata snapshots preserve
  engineering reasoning or all implementation details.
- Never select another session's transcript merely
  because it is the newest available file.
- Do not force compaction repeatedly or restart sessions
  without a concrete efficiency or reliability benefit.

### Resource and security boundaries

- Quota checks must use their exact verified command.
  Do not redirect them through output optimization tools.
- Quota STOP and WRAP_UP decisions take precedence
  over context reminders and continuation requests.
- Do not activate automatic Stop-hook continuations.
- Keep existing approval and sandbox policies intact.
- Bound local execution, memory, concurrency and storage.
- Never reduce reasoning quality or omit mandatory
  verification to achieve apparent token savings.

Optimize total resource consumption per correct,
verified deliverable, not individual tool statistics.

<!-- END CONTEXT OPTIMIZATION POLICY -->


<!-- BEGIN QUOTA HIBERNATION -->

## Quota-aware event-driven execution

The validated launcher is:

~/.local/bin/codex-long-jobs-quota

Use it for suitable long-running, noninteractive
builds, tests, simulations, benchmarks and evaluations.

- Quota governance remains the first admission gate.
- Require PROCEED or CAUTION and forecast ADMIT.
- Prefer normal execution for short commands.
- Use the validated Flatpak host bridge where needed.
- Preserve the exact owner thread ID and working directory.
- Preserve existing permissions and authorization.
- Launch using:
  codex-long-jobs-quota start NAME -- COMMAND ARGS
- Verify durable registration once.
- Record the job identity and evidence paths.
- Perform independent authorized work if useful.
- Otherwise end the inference turn.
- Never repeatedly poll a detached job.
- Allow completion delivery to resume the thread.
- Recheck quota immediately after resumption.
- Verify persisted exit status and execution evidence.
- Never treat notification delivery as test success.
- Never bypass quota deferral using upstream delivery.
- Never duplicate jobs or uncertain notifications.
- Do not automatically resume cancelled work.
- Preserve all engineering and acceptance requirements.

Quota-deferred delivery currently requires explicit
local recovery. Do not assume automatic reset recovery.

<!-- END QUOTA HIBERNATION -->


<!-- BEGIN INFERENCE BATCHING -->

## Inference round-trip efficiency

Minimize unnecessary model re-entry without reducing
reasoning quality, verification or task coverage.

- Before issuing tools, identify the independent
  read-only operations already known to be necessary.
- In Code Mode, group these into one exec using
  Promise.allSettled where supported.
- Prefer bounded batches of 2-5 independent operations.
- Inspect every nested result, including exit status,
  rejection, missing output and truncation.
- Account for the outer exec's combined output budget.
- Consolidate known adjacent source ranges.
- Batch independent symbol searches, source reads,
  Git inspections and exact evidence retrieval.
- Do not retrieve speculative or irrelevant information.
- Preserve adaptive searches where subsequent queries
  depend on earlier results.
- Keep mutations, approval-sensitive operations,
  conflicting operations and decision boundaries ordered.
- Never execute concurrent builds against shared state
  unless explicitly established as safe.
- Combine already-authorized deterministic verification
  steps only when their ordering and failure semantics
  are preserved.
- Never mask an earlier command failure with the exit
  status of a later command.
- Preserve every required quota admission boundary.
- Continue using quota-aware hibernation for suitable
  long-running noninteractive operations.
- Do not bypass quota denial through ordinary execution.
- Never sacrifice verification fidelity to save tokens.

<!-- END INFERENCE BATCHING -->
