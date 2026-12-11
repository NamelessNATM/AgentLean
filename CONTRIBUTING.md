# Contributing to AgentLean

AgentLean aims to maximize verified productive work per unit of inference. Useful contributions include reproducible negative results, parser fixes, compatibility evidence, documentation and narrowly scoped integrations. The first evaluated harness is Codex; other harnesses are welcome when their accounting semantics and verification boundaries are documented separately.

## Start here

1. Read the [getting-started guide](docs/getting-started.md), [methodology](benchmarks/methodology.md) and [credits](CREDITS.md).
2. Open an issue describing the problem, the expected improvement and evidence that could falsify it. Discuss significant runtime changes before implementing them.
3. Fork or branch from the current main revision. Keep changes scoped; avoid unrelated reformatting or configuration rewrites.
4. Run the offline checks from the repository root (Linux, Python 3.11+):

```bash
python3 -B scripts/release_check.py
python3 -B -m unittest discover -s tests -v
python3 -B integrations/quota-controller/codex-quota-check --self-test
python3 -B -m unittest discover -s integrations/quota-controller/tests -v
python3 -B -m unittest discover -s integrations/quota-aware-long-jobs/tests -v
```

These tests use local fixtures; they do not require an authenticated model account. If modifying the upstream patch, also follow the [pinned checkout procedure](integrations/quota-aware-long-jobs/README.md). Do not substitute a newer revision silently. Update published hashes and provenance transparently if a tracked artifact changes; do not change recorded historical hashes to conceal a discrepancy.

## Evidence standard

For an optimization result, record the harness, model, reasoning setting, starting revision or task fixture, tools and versions, config changes, task scope, acceptance tests and completion status. Record all owner and worker input (including cache), uncached input, output, inference observations, polling, elapsed time and quota reset identity when available. State the accounting semantics and limitations. Repeated or overlapping samples are not independent; keep projections separate from observations. Retain necessary correctness checks and permission boundaries.

For a controlled claim, compare equivalent tasks and verification criteria. Historical observations are welcome when labelled as such. Do not generalize a token reduction into a subscription or cost reduction without suitable evidence. See the [benchmark methodology](benchmarks/methodology.md).

## Privacy, licensing and safety

Share synthetic fixtures or reviewed aggregate counts, not raw transcripts, credentials, private source, usernames, personal paths, job state or proprietary data. Review artifacts and diffs before submission. Redaction is not a guarantee of anonymity. Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md).

Credit upstream contributors and cite exact sources/versions for technical claims. Original contributions are covered by AgentLean's [MIT license](LICENSE); third-party terms remain applicable. Do not redistribute code or assets without permission under their applicable licenses.

Maintain authorization, sandboxing, quota checks, rollback and user control. Do not introduce quota bypasses, silently enable hooks or launch live agents in automated tests. Use deterministic fixtures whenever practical. Explain any changes to security-sensitive execution and recovery boundaries.

## Pull requests

Describe the change, its scope, evidence, tests actually run and remaining limitations. Link the related issue and update relevant docs and changelog. A passing CI run is necessary evidence for supported offline checks, not certification of live compatibility or optimization effectiveness.
