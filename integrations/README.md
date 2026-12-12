# AgentLean integrations

[← AgentLean](../README.md) · [Configuration library](../configurations/README.md)

These are the **recovered local implementations**, not proposed substitutes for the tools used in the G3–G5 experiments. They are Linux/Codex-specific and optional. The original controller, launcher and changes to the upstream source are preserved; setup requires a reviewed home-relative layout. Do not install these over an existing working integration.

| Integration | Purpose | Source |
| --- | --- | --- |
| [Quota controller](quota-controller/README.md) | Live quota sensing, conservative admission and forecasting | Local `codex-quota-check` |
| [Quota-aware Long Jobs](quota-aware-long-jobs/README.md) | Opt-in external-process supervision with admission checks at launch, queue delivery and wake recovery | Local launcher and patch against Long Jobs v0.5.0 |

Both upstream revisions and recovered hashes are recorded in [provenance.json](provenance.json). No quota histories, private jobs, credentials or machine-specific absolute paths are distributed. See [upstream attribution and notices](quota-aware-long-jobs/UPSTREAM.md).

## Admission flow

```mermaid
flowchart TD
    A[Authorized agent stage] --> B[Live quota and stage forecast]
    B -->|Admitted| C[Quota-aware launcher]
    B -->|Denied or unknown| X[Checkpoint and defer]
    C --> D{Owner thread and fresh admission}
    D -->|Pass| E[Detached supervisor]
    D -->|Fail| X
    E --> F[Durable exit status and logs]
    F --> G{Fresh queue admission}
    G -->|Pass| H[Queue completion to original thread]
    G -->|Fail| Y[Persist deferred delivery]
    H --> I{Explicit recovery wake, if needed}
    I -->|Admitted| J[Original agent verifies results]
    I -->|Denied| Y
```

The diagram describes the intended flow, not an atomic reservation or enforced account-wide policy. Native queue consumption can occur after admission; a later agent turn must recheck quota and permissions. No automatic reset scheduler is included. The model must still follow the scheduling policy and select eligible jobs. See the [G5.1 production observation](../benchmarks/g5.1.md); repeatability, queue consumption and clean installation remain unverified.

## Offline validation

From the AgentLean repository root, on Linux with Python 3.11+, Git and Bash:

```bash
python3 integrations/quota-controller/codex-quota-check --self-test
python3 -B -m unittest discover -s integrations/quota-controller/tests -v
python3 -B -m unittest discover -s integrations/quota-aware-long-jobs/tests -v
```

These tests require no provider calls, agent launches or installed upstream projects. After a reviewed patch application, also run the recovered upstream integration tests and upstream suite as described in the [Long Jobs guide](quota-aware-long-jobs/README.md). A fresh integrated installation and real-session verification are still required. Do not enable dependent policies until that validation is complete.

## Optional G6 startup experiments

The [G6 experimental directory](quota-aware-long-jobs/experiments/README.md) preserves exact-base startup transformations, tests and rollback. The [production report](../benchmarks/g6-startup.md) records G6(a) failure and G6(a.1) provisional receipt acceptance. These are not selected by the default installer; the original patch and launcher remain unchanged.
