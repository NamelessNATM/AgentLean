# Benchmark methodology

Snapshot: December 11, 2026. Maintainer-reported observations from persisted local Codex transcripts; not independently replicated controlled experiments.

## Scope and definitions

196 persisted sessions (including archives), 15,602 inference usage observations, 13,889 outer calls, 2,260,902,668 cumulative input tokens, 2,224,269,312 cached input, 36,633,356 uncached input, and 4,795,703 output. Project subset: 121 sessions, 9,930 observations, 9,528 calls and 1,242,272,906 input tokens.

Input includes repeated cached prefixes. It is not unique tokens, context capacity, billed dollars or subscription usage. Mean owner input = cumulative owner input / owner inference records; ratio = G1 mean / generation mean. Static invocation counts do not prove runtime executions. Reasoning tokens are included in output when reported that way. Project membership uses working directory, known benchmark sessions and explicit descendant links. Missing ancestry may omit workers. Adjacent duplicate cumulative observations were deduplicated and usage deltas reconciled.

## Generations

See [generations.csv](generations.csv) and the later [G5.1 production observation](g5.1.md). G1 was already using Graphify, Headroom and Ponytail. G2 added context and shell-output management; G3 added quota-aware supervised jobs; G4 added forced batching (removed); G5 introduced role separation and native waiting configuration. G3 is a successful partial production window; other rows are session totals. Workloads, context histories and durations differ.

Polling: G2 153/542 (28.23%); G3 10/203 (4.93%); G4 164 static polling sites / 544 outer calls (30.15%, 163 classified poll calls); G5 95/375 (25.33%). Counting conventions differ slightly. A poll does not necessarily equal one inference.

## G5 combined consumption

Owner and three identified descendants; 09:18:25–10:40:42 PKT, December 11, 2026.

| Role / observed model | Records | Input | Cached input | Output | Reasoning |
| --- | ---: | ---: | ---: | ---: | ---: |
| Terra / GPT-6.1 | 382 | 36,913,691 | 36,217,728 | 88,056 | 40,706 |
| Luna / GPT-6 | 75 | 4,889,687 | 4,675,456 | 49,268 | 31,075 |
| Sol / GPT-6.2 | 28 | 1,248,761 | 1,187,712 | 8,540 | 2,990 |
| Combined | 485 | 43,052,139 | 42,080,896 | 145,864 | 74,771 |

Locally observed aliases, not a claim about official model pricing or availability. Luna workers started at 26,367 and 26,408 input tokens and averaged 45,997 and 72,177. First input is not proof of clean-context spawning. Zero source edits detected is not proof of sandbox enforcement. Terra executed 375 outer calls, including 131 retrieval candidates and 95 polls, with no detected supervisor invocation. 72 polls related to 15 verification groups with elapsed launch-to-last-poll >=20s. All preceding recorded decisions were PROCEED/ADMIT, not fresh individual launch approvals. Native wait intervals and quota-safe native waking remain unverified.

## G5.1 follow-up snapshot

The December 12 audit contained 198 sessions, 16,169 inference observations, 14,416 outer calls, 2,319,354,725 cumulative input tokens, 2,281,835,520 cached input, 37,519,205 uncached input and 4,947,456 output. The project subset had 123 sessions, 10,497 observations and 10,055 calls. These are cumulative audit totals, not G5.1-only consumption. The earlier snapshot above is retained for provenance.

The selected G5.1 owner session and its one explicitly linked worker are compared against the original G5 owner and three descendants using the same auditor. See the [G5.1 report](g5.1.md), [model data](g5.1-models.csv) and [anonymous timing data](g5.1-jobs.csv). No absolute job or session identifiers are included. The later audit reported 17 duplicate session files, 63 repeated adjacent totals, two missing usage records, 23 calls without matched results, 201 unmatched results and 81 unmatched polling process groups. The job tail metric is a sum of intervals without recorded owner usage observations, not a measurement of wall-clock hibernation or request-level inactivity.

## Historical routing opportunities

Pre-G5 project scope: 117 sessions. Of 7,938 owner calls, 2,751 retrieval/worker candidates, 1,838 deterministic candidates, 1,240 owner/mutation review, 1,710 manual review and 399 mixed. First two categories total 57.81% of calls and approximately 82.6% of classified matched result bytes, not predicted savings. Tracked literal source requests: 158,344 lines, 2,872 overlapping (1.81%); limited to recognized ranges in conservative tracking epochs.

## Limitations

Full snapshot recorded 23 calls without matched results, 200 unmatched results, 17 duplicate session files, 58 repeated adjacent observations, two missing token-usage records and 80 unmatched poll process groups. Static parsing misses dynamic dispatch; result bytes cannot reliably be assigned to nested operations. Process elapsed is not measured idle time. Original transcripts are not distributed. The first public dataset is aggregate only. No causal, equivalent-work, billing or quota savings can be inferred. No vanilla G0 baseline exists yet.

## Graphify maintenance follow-up

The maintainer reported inconsistent graph refreshing in earlier work and supplied successful post-commit rebuild logs in December 2026. Historical per-session graph freshness is unverified and may confound comparisons. The [maintenance observation](graphify-maintenance.md) uses the latest eligible unlabeled owner and one explicitly linked worker; selection and task equivalence were not independently verified. The original G-series rows remain unchanged. The short session had lower mean owner context and uncached input per observation than G5, but combined uncached input per observation was 1.75% higher than G5.1. No Graphify-specific causal effect is established. Future trials must record checkout identity, graph freshness and coverage, session-specific graph queries and source reads, indexing overhead and all worker consumption.

## Future controlled protocol

Use identical task specifications, starting revisions, permissions, model/reasoning settings, environment and acceptance tests. Record all parent and worker usage, cached/uncached input, output, retries, compaction, errors, completion and verification results. Capture quota before/after including reset identity. Repeat across tasks; compare verified work rather than context alone. Publish negative results and distinguish production observations from controlled experiments.

## G6 follow-up production observations

Two subsequent owner sessions are described in the [G6 startup report](g6-startup.md). G6(a) included three explicitly linked workers and G6(a.1) none. The same v0.1.0 auditor and whole-session selection were used. Anonymous model, job and receipt tables are included. The historical global audit snapshot above was not recomputed for this release. Startup receipt command matching is static and may miss dynamic dispatch; relative inference timestamps do not prove request-level inactivity or exact verification latency. Historical line numbers shifted; timestamp plus argument-fingerprint matching recovered all 71 targeted G5.1 records. No raw transcript or job state is published. The G6(a.1) acceptance applies only to the observed startup receipts, not the full optimization stack.
