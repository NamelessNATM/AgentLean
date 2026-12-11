[← AgentLean](../README.md) · [Benchmark methodology](../benchmarks/methodology.md) · [Configuration library](../configurations/README.md)

# Measurement toolkit

**Measure the whole system, not just the implementation owner.** These tools adapt the local scripts used during AgentLean's G1–G5 investigations into a portable, read-only Codex log analyzer. They do not call a model, contact a provider, execute historical commands, alter Codex settings, or install packages. They read persisted, uncompressed JSONL transcripts and write new local reports.

| Tool | Use |
| --- | --- |
| [`codex_audit.py`](codex_audit.py) | Inventory sessions, count tokens, classify operations, track polling and report anomalies |
| [`session_benchmark.py`](session_benchmark.py) | Measure an explicitly chosen owner session and identifiable descendants |
| [`baseline_candidates.py`](baseline_candidates.py) | Look for historical pre-stack candidates without equating absence of markers with vanilla execution |
| [`hibernation_check.py`](hibernation_check.py) | Correlate long-running verification launches with prior recorded quota decisions |

## Requirements and privacy

Python 3.10+; standard library only. Tested with Python 3.13.5 on Linux in a synthetic fixture suite. Real historical logs informed the original scripts; the portable adaptations have not yet been rerun against the full maintainer dataset. Other Python versions and operating systems are not independently certified. Codex transcript formats are not a stable API. This adapter is Codex-specific; Claude Code, Cline and other harness adapters are not included.

Use a local directory **outside** your Git checkout. The detailed CSVs contain session identifiers, model aliases, timestamps, line numbers, tool names, process identifiers, and deterministic fingerprints. These are not anonymous. Raw prompts, source, command arguments and result bodies are not intentionally exported, but arbitrary metadata strings could still contain sensitive information. Hashes can allow correlation or guessing of low-entropy inputs. Do not upload raw transcripts, configs, detailed CSVs or audit directories publicly. Review and publish only the aggregate metrics required for a reproducible report. Use private filesystem permissions. The tools do not read authentication files or use network APIs.

## 1. Audit a real development project

From the AgentLean checkout (example paths; substitute your project):

```bash
umask 077
AUDIT="$HOME/agentlean-audits/run-$(date +%Y%m%d-%H%M%S)"
python3 tools/codex_audit.py \
  --root "$HOME/.codex" \
  --project "$HOME/projects/my-project" \
  --out "$AUDIT"
```

`--out` must be a new directory. `--root` can point at an alternate Codex home, including archived installations, when you have legitimate local access. If your active client uses `CODEX_HOME`, pass that explicitly. The auditor reads `sessions/` and `archived_sessions/`; it does not discover arbitrary backups or decompress `.zst` files. It reads all found sessions to establish the all-scope reference, even when `--project` is supplied. The project subset is based on recorded working-directory ancestry plus explicit descendant links. Omitting `--project` makes the project subset equal to all sessions, not a separate dataset. Do not add all and project totals together. Prefer closed sessions or a stable snapshot of logs; an active transcript may change during a scan.

Review `report.txt` and `manifest.json` before using any result. Verify the number of sessions, missing or invalid usage, duplicate files, and mismatched counters. Locate your specific owner UUID in `sessions.csv` (do not just choose the newest session).

### Report files

| Output | Content |
| --- | --- |
| `report.txt` | All/project aggregates, model usage, route candidates, literal repeats, polling and quality flags |
| `manifest.json` | Schema version, counts, scope and counting policy |
| `sessions.csv` | Session summaries, observed aliases, explicit parents, edit/compaction counts |
| `usage.csv` | Per-observation reported input/cache/output/reasoning counters, cumulative delta status |
| `operations.csv` | Outer tool calls, static tags/routes, result sizes, repetitions, hashes |
| `polling.csv` | Process groups, attributed launch lines and observed elapsed-to-last-poll |
| `turns.csv` | Turn-local before-first-detected-edit summaries |
| `commands.csv` | Static command categories, byte sizes and fingerprints, no command bodies |
| `categories.csv` | Aggregated tags, byte volumes, repeated observations |
| `transitions.csv` | Consecutive tool-tag pair counts |
| `models.csv` | Usage grouped by observed model and scope |

## 2. Measure an owner and its workers

```bash
# Replace with the owner session UUID from your local sessions.csv.
OWNER='YOUR-OWNER-SESSION-UUID'
python3 tools/session_benchmark.py "$AUDIT" --thread "$OWNER"
```

The report includes whole-session consumption for the selected owner and every identifiable descendant, grouped by actual recorded model alias. It reports first observed input sizes, coordination call sites, source-edit tags and polling. It does not prove that a worker has a clean context or that instruction restrictions are enforced. It is not a time-window filter: use a separate, fresh owner session for each trial; compare the same task and acceptance criteria. Missing parent metadata can omit workers; forks with shared historical records may include inherited usage and need separate examination. Do not treat combined totals as exact billing or add separately measured descendant totals again.

## 3. Search for historical baseline candidates

```bash
# Discover first recorded component evidence and candidate sessions.
python3 tools/baseline_candidates.py "$AUDIT" --root "$HOME/.codex"
# Or use an independently documented cutoff (illustrative date, not an installation claim):
python3 tools/baseline_candidates.py "$AUDIT" --root "$HOME/.codex" \
  --scope all --before '2026-01-01T00:00:00+00:00'
```

The finder checks known optimization mentions, provider markers and tool names. CodeBurn is classified as measurement-only. It excludes owner sessions spanning the cutoff, sessions with optimization markers and recorded non-OpenAI providers. Unrecorded providers remain unknown, not verified vanilla. It reports owner-only weighted means and checks identifiable descendants separately. Matching only historical dates is insufficient: compare model, workload, project, verification, configuration and sufficient sample sizes. The public AgentLean G0 baseline remains **unmeasured**.

## 4. Investigate hibernation regressions

```bash
python3 tools/hibernation_check.py "$AUDIT" \
  --thread "$OWNER" --root "$HOME/.codex" --min-seconds 20
```

This focuses on detected build/test groups whose observed launch-to-last-poll interval exceeds or equals the selected threshold. It uses launch line numbers and checks the original call fingerprint before printing recognized operations and the preceding recorded quota observation. A stale or shifted transcript can invalidate matching: exit status 2 signals incomplete matching, so re-audit stable logs rather than trust the correlation. Other command classes can be inspected in `polling.csv`.

A prior `PROCEED`/`ADMIT` is not fresh per-launch admission. A process group is not a unique job across reused IDs. The elapsed value is not command runtime or idle inference time. A static `wait_agent` call count does not prove zero inference during waits. The 20-second default reflects AgentLean's experimental G5.1 policy, not a universal optimum.

## Metric definitions and interpretation

| Metric | Definition / limitation |
| --- | --- |
| Inference observations | Accepted token-count events after adjacent cumulative deduplication; not guaranteed one-to-one with provider API calls |
| Cumulative input | Sum of recorded per-observation input, including cached input; not unique text |
| Uncached input | Input minus cached input; do not add cache reads again |
| Mean input | Cumulative input divided by accepted observations; use weighted means across sessions |
| Output / reasoning | Separate reported fields; reasoning may already be part of output, so never add it blindly |
| Cache hit rate | Cached input / cumulative input; not the fraction of calls served from cache |
| Polling share | Outer calls tagged `poll` / outer calls; static nested invocation counts are a separate denominator |
| Route candidates | Heuristic mutually exclusive routing labels; not authorization or guaranteed eliminable calls |
| Result bytes | Serialized UTF-8 byte size, not a tokenizer estimate; mixed-tag byte totals overlap |
| Literal overlap | Recognized `sed` line ranges within conservative epochs, not semantic duplication |
| Before first edit | Prefix preceding a detected edit; includes whole no-edit sessions and can misclassify orientation |

The parser uses reported `last_token_usage` with adjacent duplicate cumulative observations removed, and reports delta mismatches or counter decreases. It retains these anomalous observations for review, not automatic reconciliation. Missing or invalid required input/cache/output counters are skipped; missing reasoning defaults to zero, which is not proof of zero reasoning. Deduplication selects the largest file for the same session ID, not a merge of divergent transcript branches. Static shell/JavaScript classification misses dynamic dispatch, may overcount literals, and cannot infer exact nested tool runtime. Model attribution uses recorded session/turn metadata and can be uncertain when updates are missing. These tools do not estimate subscription quota weights, provider prices, causal savings or engineering correctness.

### Changes from the historical local scripts

The four published scripts are portable adaptations, not byte-identical versions of the private scripts that generated the historical dataset. Changes: removed hard-coded personal paths, benchmark IDs and model-specific automatic owner selection; require explicit owner UUID; restrict missing/invalid token-counter handling; add a manifest; verify polling launch fingerprints against the transcript; use a sibling auditor module instead of a private installation path. Route labels and counting approach are retained. Historical benchmark CSVs and graphs have not been recomputed. Re-run both comparison arms with the same published version and inspect anomalies before making a new claim.

## 5. Validate locally

```bash
python3 -m unittest discover -s tests -v
```

The eight synthetic tests exercise duplicate session copies, adjacent usage deduplication, malformed counters, owner/worker scope, command classification, literal ranges, historical cutoff exclusions, and matched/mutated polling launches. The integration fixture checks that a sentinel private body is not emitted and that an existing output directory is not overwritten. This is regression coverage for the parser, not an independent validation of real-world efficiency or a guarantee of privacy for all transcript formats.

## Reporting an experiment

Record harness/tool versions, exact initial repository revision, task requirements, model/reasoning settings, all participating threads, start/end quota snapshots (with reset identities), wall-clock completion, acceptance checks, retries/failures and combined token usage. Compare equivalent verified work; publish counterexamples as well as successes. See [benchmark methodology](../benchmarks/methodology.md). No model calls are needed to run the measurement tools themselves.
