# Graphify maintenance — preliminary production observation

Recorded December 13–14, 2026 (December 13 UTC, December 14 PKT). Maintainer-reported production observation, not independently replicated or controlled. Graphify was already part of G1. This is a maintenance observation, not a new accepted generation or standalone Graphify efficacy benchmark.

## Maintenance evidence

The supplied local log shows post-commit hook invocations and successful updates to graph.json, graph.html and GRAPH_REPORT.md. One rebuild recorded 3,772 nodes, 10,517 edges and 170 communities. A subsequent scan reported no topology changes. The log also warned that 18,350 of 22,913 scanned files were unclassified (about 80%) and that 44 nodes from 13 files were retained under fail-closed handling. The unclassified files have not been inventoried and must not be assumed harmless. Graph completeness, revision alignment and actual agent use were not independently established.

The maintainer reported that earlier graphs were not refreshed consistently. Historical graph freshness is not established per session. A successful rebuild does not prove freshness at each inference, coverage of required source files or navigation benefit.

## Session consumption

The supplied offline benchmark selected the latest eligible unlabeled owner (selection not independently verified) and one explicitly linked Luna descendant. The observed inference window was about 8m 14s; the G5 comparison lasted about 82m 17s. Whole selected sessions, not a timestamp-clipped interval, contribute usage. No linked Sol observations were detected.

| Metric | G5 | Maintenance observation |
| --- | ---: | ---: |
| Owner inference observations | 382 | 76 |
| Owner cumulative input | 36,913,691 | 4,377,888 |
| Owner cached input | 36,217,728 | 4,299,392 |
| Owner uncached input | 695,963 | 78,496 |
| Mean owner input | 96,633 | 57,604 |
| Mean owner uncached input | 1,821.89 | 1,032.84 |
| Owner cache efficiency | 98.115% | 98.207% |
| Combined inference observations | 485 | 106 |
| Combined input | 43,052,139 | 5,862,840 |
| Combined cached input | 42,080,896 | 5,694,336 |
| Combined uncached input | 971,243 | 168,504 |
| Combined output | 145,864 | 27,933 |
| Combined reasoning (included in output) | 74,771 | 10,107 |
| Owner poll-tagged calls | 95/375 | 0/74 |
| Owner supervisor-tagged calls | 0 | 5 |

Using exact totals, mean owner input was 40.39% lower and uncached input per owner observation 43.31% lower than G5. Mean owner input was 65.02% below G1's published rounded mean (2.86x context ratio), the lowest observed owner mean among the published comparisons; this is not a throughput or equivalent-work measure.

Combined uncached input per observation was 1,589.66 versus 2,002.56 for G5 (20.62% lower), but 1,562.34 for G5.1 (1.75% higher than G5.1). Luna accounted for 90,008 of 168,504 uncached tokens (53.4%), with 3,000.27 uncached tokens per observation and 93.94% cache efficiency. Delegation costs and workload matter; this does not establish inefficient delegation.

The [anonymous model data](graphify-maintenance-models.csv) contains exact aggregate counts without transcript content, session identifiers, commands or local paths. See [methodology](methodology.md) and [G5.1](g5.1.md) for comparator definitions.

## Limits and next steps

The session was shorter, tasks and delegation mix differ, and equivalent engineering work and acceptance results were not supplied. The active full stack and exact configuration were not independently pinned. The benchmark did not include session-specific source-read or Graphify-query counts; cumulative project history cannot substitute for these. Missing parent links may omit workers. Zero poll-tagged calls does not prove no polling or idle inference. No billing, quota, productivity, causal Graphify savings or controlled performance improvement is established.

Retain all historical generations and caveats. Verify graph coverage and freshness against known symbols and the actual checkout, measure indexing/query overhead, collect further owner/worker sessions with source-read and graph-query counts, and run matched tasks with identical acceptance criteria before attributing savings to graph maintenance. See the [Graphify component guide](../docs/components/graphify.md).
