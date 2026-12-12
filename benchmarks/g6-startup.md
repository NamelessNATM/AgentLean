# G6(a) / G6(a.1): deterministic startup verification

Maintainer-reported production observations, December 12, 2026. [Anonymous model totals](g6-models.csv) · [Job-relative timings](g6-jobs.csv) · [Receipt results](g6-receipts.csv) · [Experiment sources and staging](../integrations/quota-aware-long-jobs/experiments/README.md).

## Motivation and forensic evidence

G5.1 recorded 30 additional supervisor-tagged calls inside 31 positive-duration jobs, typically followed by another inference observation before yielding. The follow-up forensic pass recovered all 71 supervisor-tagged records by matching timestamps and argument fingerprints across the persisted transcript; 55 had shifted line numbers. It found 33 directly recognized start commands, 32 directly recognized status commands, two possible status keywords and four unclassified records. A recognized start is not necessarily a registered job. Approximately 30 post-launch checks were candidates for deterministic handling; the historical estimate of about 3.5M cumulative input tokens was not measured savings. A new audit should retain transcript provenance and verify fingerprints rather than trusting line numbers.

Upstream [Long Jobs v0.5.0 skill](https://github.com/zycdev/codex-long-jobs/blob/4a31fa2982f6724fdf4b00b651c610e08278cd2b/SKILL.md) requires one running-state check. Its [runtime tests](https://github.com/zycdev/codex-long-jobs/blob/4a31fa2982f6724fdf4b00b651c610e08278cd2b/tests/test_runtime.py#L86-L95) already implement a monotonic bounded state wait. Related patterns include [Supervisor startProcess](https://github.com/Supervisor/supervisor/blob/main/supervisor/rpcinterface.py), [s6 readiness waiting](https://github.com/skarnet/s6), and [systemd readiness notification](https://github.com/systemd/systemd). These are precedents, not evaluated integrations. We adapted the existing Long Jobs pattern rather than replacing the supervisor.

## G6(a): failed experiment

For quota-queue launches only, the controller checks persisted registration, owner, command, working directory, delivery token and guard, plus supervisor and child identities. A bounded local wait returns running, terminal, or unconfirmed. Unconfirmed is not authorization to relaunch. The controller and policy preserve the existing admission gate and completion delivery. The original 12 focused tests, 157 existing tests and isolated real-process smoke passed, but did not cover a child changing its executable. In the first observed production session, five direct start calls produced three unconfirmed/running/startup-deadline receipts and two missing receipts. Three registered jobs succeeded and their notifications were queued. Four status commands were directly recognized. Twelve polling groups concerned Git mutations or mixed Git operations, each with one poll at 3.835–6.850 seconds after launch; no >=20-second build/test polling group was detected by the original heuristic.

## G6(a.1): corrected predicate

All three historical commands used `prlimit`. [util-linux prlimit](https://github.com/util-linux/util-linux/blob/master/sys-utils/prlimit.c) applies limits then uses `execvp`, retaining PID and start time while replacing the executable. A local reproduction reported the strict upstream identity predicate rejecting a still-running child after exec, and the G6(a) verifier returning `unconfirmed/running/startup-deadline`. This establishes a defect and plausible cause, not definitive reconstruction of each historical failed predicate.

The correction changes only the Linux child startup predicate: it compares PID, start ticks, group and session identity and excludes zombie/dead states. It preserves the upstream strict supervisor and cancellation/recovery checks, resource limits, quota gates and notifications. See [proc_pid_stat(5)](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html) and the exact [experimental source](../integrations/quota-aware-long-jobs/experiments/g6a1/child_identity.pyfrag). Verification is a state observation, not a security boundary or proof of continued liveness. The focused tests cover exec through prlimit, PID/start/group/session mismatches and dead/zombie states. The maintainer reported the 157-test suite passed after staging; earlier commands in the same chained test sequence were inferred successful, not separately pasted. The installed controller checksum matched the expected transformation.

## Measured production results

| Metric | G5.1 | G6(a) | G6(a.1) |
| --- | ---: | ---: | ---: |
| Owner records | 531 | 218 | 449 |
| Owner mean input | 105,704 | 86,926 | 116,673 |
| Worker mean input | 64,532 | 44,163 | N/A |
| Combined mean input | 103,090 | 76,309 | 116,673 |
| Owner uncached input/record | 1,445 | 1,114 | 1,082 |
| Combined uncached input/record | 1,562 | 1,894 | 1,082 |
| Owner outer calls | 493 | 208 | 444 |
| Owner poll-tagged calls | 2 | 12 | 9 |
| Owner polling share | 0.41% | 5.77% | 2.03% |
| Linked workers | 1 | 3 | 0 |
| Owner compactions | 3 | 1 | 2 |
| Owner source-edit-tagged calls | 82 | 19 | 72 |
| Owner result bytes | 1,693,158 | 824,509 | 1,214,933 |
| Inference window (minutes) | 134.9 | 47.4 | 78.6 |
| Registered jobs | 32 | 3 | 3 |
| Successful jobs | 26 | 3 | 3 |
| Queued delivery states | 32 | 3 | 3 |
| Directly recognized status commands | 32 | 4 | 0 |
| Running receipts | N/A | 0 | 3 |
| Unconfirmed receipts | N/A | 3 | 0 |
| Median first in-job observation offset (s) | not compared | 5.500 | 0.484 |
| Median last in-job observation offset (s) | 9.073 | 18.407 | 0.665 |
| Summed job seconds | 3277 | 1051 | 115 |
| Summed post-observation tails (s) | 2946.064 | 967.757 | 14.241 |
| Tail share | 89.90% | 92.08% | 12.38% |

![Startup observation comparison](../assets/startup.svg)

G6(a.1) returned 3/3 running receipts, no missing/unconfirmed receipts and zero directly recognized status calls. The median first in-job observation offset fell 91.2% from G6(a) (5.500 to 0.484 s); these timestamps do not measure inference-request latency or supervisor verification duration. The median last observation is also lower, but two jobs lasted only 12 and 2 seconds. The 101-second job contained 15 recorded owner observations, with reads, retrieval and other operations during execution. That job dominated summed runtime; useful independent work is allowed and its necessity was not established. The reduced tail share is not evidence of an architectural hibernation failure, nor do the two short jobs establish sustained long-idle hibernation. All tails are summed job-relative intervals, not deduplicated wall-clock time or proof of no in-flight inference. Queue acceptance is not proof of consumption or resumed verification.

Nine polling groups were tagged script_or_redirect, each with one poll and observed launch-to-last-poll elapsed of 4.708–12.569 seconds; none was classified as a long build/test poll. These classifications are not a complete census of eligible pipelines. Overall polling share still exceeded G5.1. Owner mean context was 10.38% higher than G5.1 and 34.22% higher than G6(a), despite owner uncached input/record dropping to 1,082. No linked workers were observed; 190 worker-or-exact-read candidates and 11 deterministic candidates were tagged (201/444 = 45.27%). These are candidates, not proven safe delegations or savings. G6(a) had three linked Luna workers and different workloads. No causal attribution, productivity, billed cost, quota saving or equivalent-work claim is supported.

## Acceptance and next research

G6(a) rejected; G6(a.1) provisionally retained for the targeted receipt mechanism only. Three observed launches are a small sample. Broader context/polling parity and sustained long-idle hibernation are not accepted. Retain G5.1 rollback. Repeat the receipt check on longer eligible verification jobs without useful independent work. G6(b) will investigate context growth, tool-result contribution and workload/session differences using the same read-only auditor; G6(c) will investigate delegation and G6(d) compaction. No additional configuration change is authorized by this report. Keep mandatory verification and Sol escalation-only policy unchanged.
