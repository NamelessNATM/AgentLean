# Modular installer (experimental)

[← AgentLean](../README.md) · [Toolbox](../docs/README.md) · [Configuration library](../configurations/README.md) · [Integrations](../integrations/README.md)

The installer manages **AgentLean-owned files and explicitly selected policy blocks**. It is offline, has no third-party Python dependencies, does not launch an AI agent or call model APIs, and defaults to dry-run. It is not a universal third-party installer or an automatic recreation of the historical G5 stack.

## Before starting

- Use Linux and Python 3.11+ from a regular non-root **host** terminal, with a trusted AgentLean checkout containing the configuration and integration files. Stop affected Codex sessions at a safe checkpoint before applying changes. Do not run inside Flatpak; the actual IDE/host runtime must be checked separately.
- The initial release only supports the default `$HOME/.codex` layout. Integration scripts retain their historical `$HOME/tools` and `$HOME/.local/bin` paths. Nondefault CODEX_HOME, symlinked target/ancestor paths and shared writable target paths are refused. Do not loosen permissions just to satisfy a check.
- Read the [component guides](../docs/README.md). Install and validate upstream packages yourself using their documented release-specific steps. The installer does **not** download code, run pip/npm, configure provider credentials, modify `config.toml` or `hooks.json`, approve hooks, change sandbox permissions, install upstream skills, start jobs or call the quota reader. `--validated` is your explicit attestation of prerequisites, not a runtime certificate.
- Existing historical AgentLean installations often already contain equivalent instructions or agents. This installer is intended for new adoption, not automatic migration of the maintainer's working configuration. It checks exact files and managed markers, not semantic overlap with arbitrary existing instructions. Review the templates against your existing AGENTS.md before applying.

## Quick start

From the repository root:

```bash
python3 installer/agentlean.py list
python3 installer/agentlean.py status
python3 installer/agentlean.py plan --components core context
python3 installer/agentlean.py install --components core context --apply
```

Start with `core` if you want only the shared fidelity rules. `context` is conditional on installed/validated tools. Select independently; these are not guaranteed efficiency tiers. An interactive menu is also available:

```bash
python3 installer/agentlean.py interactive          # choose components, dry-run only
python3 installer/agentlean.py interactive --apply  # choose components, confirm displayed plan
```

No model selection, component selection or experimental policy is enabled by default. CLI `install` without `--apply` is also a dry run. A dry-run does not create directories, manifests or backups.

## Component catalogue

| Component | Managed files | Prerequisites / separate action |
| --- | --- | --- |
| `core` | One marked block in AGENTS.md | Review fidelity rules |
| `context` | One marked block in AGENTS.md | Install only desired upstream context tools and verify them |
| `handoff` | One marked block in AGENTS.md | [Compact Handoff](../docs/components/compact-handoff.md); confirm actual lifecycle hooks and thresholds; `--validated handoff` |
| `quota-controller` | `~/.local/bin/codex-quota-check` | Pinned, clean QuotaGuard checkout and venv as below |
| `quota-policy` | One marked block in AGENTS.md | Managed controller selection, existing exact executable, manually validated live quota sensing; `--validated quota-policy` |
| `routing` | Luna/Sol definitions and one marked block | Native agent support configured manually; explicit model aliases; `--validated routing` |
| `long-jobs-launcher` | `~/.local/bin/codex-long-jobs-quota` | Managed controller selection, exact controller executable, pinned patched checkout, host CLI and Bash |
| `hibernation` | One marked G5.1 block | Managed quota-policy and launcher, existing exact binaries, verified completion path; `--validated hibernation` |

### Upstream tools are separate

Use [CodeBurn](../docs/components/codeburn.md), [Graphify](../docs/components/graphify.md), [Headroom](../docs/components/headroom.md), [Ponytail](../docs/components/ponytail.md), [RTK](../docs/components/rtk.md), [Context Mode](../docs/components/context-mode.md) and [Compact Handoff](../docs/components/compact-handoff.md) installation guides. The installer does not infer tool readiness from a command name or treat their licenses as interchangeable. The context policy is conditional; the handoff policy requires explicit confirmation. See [hook merge guidance](../configurations/templates/hooks.md).

### Quota-aware execution (staged, opt-in)

Use the [quota controller guide](../integrations/quota-controller/README.md) to prepare the exact QuotaGuard checkout and virtual environment, stopping before the `install` command if you want the installer to own the executable. A pre-existing byte-identical executable will be left unmanaged. The installer checks the pinned commit and tracked/untracked changes; it does not verify every installed dependency or the actual authenticated account.

```bash
python3 installer/agentlean.py install --components quota-controller --apply
"$HOME/.local/bin/codex-quota-check" --self-test
```

Manually verify live sensing as described in the controller guide (this may record local quota history). Check the source, window resets, decision and forecast. Verify the empirical capacity ratio suits your account. Only then enable the policy:

```bash
python3 installer/agentlean.py install --components quota-policy \
  --validated quota-policy --apply
```

Follow the [quota-aware Long Jobs guide](../integrations/quota-aware-long-jobs/README.md) to prepare the exact patched checkout and run the full upstream offline smoke suite, stopping before the `install` command if you want the installer to own the launcher. The installer checks the revision, changed/untracked path set, and four recovered source fingerprints. The expected host CLI is `$HOME/.local/bin/codex`. It will not patch an arbitrary checkout or create a new worktree. Existing different binaries or modified upstream source are refused.

```bash
python3 installer/agentlean.py install --components long-jobs-launcher --apply
"$HOME/.local/bin/codex-long-jobs-quota" doctor
```

Complete the guide's actual-runtime verification and review all limits before enabling the experimental policy. Native queue admission and consumption are not atomic; the launcher is opt-in, not universal enforcement. A [G5.1 production observation](../benchmarks/g5.1.md) exists; this does not validate your installation or remove the verification prerequisite. If you cannot establish correct completion and quota checks, leave this component disabled.

```bash
python3 installer/agentlean.py install --components hibernation \
  --validated hibernation --apply
```

Run each stage separately. Policy prerequisites must already exist on disk before planning; selecting them in the same invocation does not substitute for validation.

### Native model routing

Follow the [model-routing guide](../docs/components/model-routing.md) and review the [config example](../configurations/templates/config.toml.example). Configure only supported native features in your actual client manually. Then choose model aliases you have access to (replace the shell placeholders below with actual aliases):

```bash
python3 installer/agentlean.py plan --components routing \
  --luna-model YOUR_WORKER_MODEL --sol-model YOUR_ADVISOR_MODEL --validated routing
python3 installer/agentlean.py install --components routing \
  --luna-model YOUR_WORKER_MODEL --sol-model YOUR_ADVISOR_MODEL --validated routing --apply
```

The installer creates worker definitions only if absent and appends a bounded routing policy. Luna inherits the sandbox; its no-edit restriction is instruction-level. Sol retains read-only sandbox mode from the template. Native features, model availability, isolation and wait behavior are not automatically verified or enabled. Restart the affected client and validate on authorized work.

## What is changed, and what is backed up?

- The only managed destinations are `.codex/AGENTS.md`, `.codex/agents/luna_worker.toml`, `.codex/agents/sol_advisor.toml`, `.local/bin/codex-quota-check` and `.local/bin/codex-long-jobs-quota`, under your home directory.
- Existing AGENTS.md bytes and mode are preserved when appending separate BEGIN/END policy blocks. No unrelated TOML or JSON keys are changed. Existing conflicting files cause refusal; exact matching existing executables/agent definitions are left unmanaged. Managed components cannot be reinstalled without explicit rollback. Detecting semantic duplicate instructions or compatibility with arbitrary user policies is not automatic.
- Private per-component manifests and complete before/after snapshots are stored at `$HOME/.local/state/agentlean/installer-v1/txn-*`. Directories use 0700, snapshot and manifest files 0600. These can contain your full pre-existing AGENTS.md, including sensitive data. Do not upload or commit them. Keep them for rollback; remove old rolled-back backups manually only after confirming they are no longer needed.
- Applying a plan preflights all selections before editing any target. A local lock prevents two cooperating installer processes from running at once. Writes are atomic individually; a multi-file transaction is **not** filesystem-wide atomic. A pending journal allows recovery if execution is interrupted. Previously completed components stay installed if a later component fails. Do not run concurrently with an editor or agent modifying these files. This is not a hardened defense against malicious processes with your user identity or filesystem races.
- No runtime job state, credentials, existing provider configuration, hooks, upstream worktrees or account data are removed or changed. Directories created for an installation may remain after rollback.

## Status and rollback

```bash
python3 installer/agentlean.py status
python3 installer/agentlean.py rollback context          # preview
python3 installer/agentlean.py rollback context --apply --quiescent
```

Before applying any rollback, stop or safely finish affected sessions and jobs, preserve checkpoint and delivery evidence, and review the plan. `--quiescent` confirms you have done this; it does not detect or stop live processes. Roll back dependent components first: `hibernation`, then `long-jobs-launcher` and `quota-policy`, then `quota-controller`. Manually configured hooks and runtime settings remain your responsibility.

Rollback restores an exact unchanged file or removes only an intact managed policy block, preserving unrelated later edits. A modified managed executable, changed/ambiguous block or backup fingerprint mismatch causes refusal. It does not force-overwrite conflicts. Unmanaged pre-existing files are never deleted by rollback. After rollback, recheck dependent settings manually and restart affected clients. If an installation/rollback is interrupted, inspect status, then use rollback for the pending component; do not delete the journal or force a second install. Backups remain private and intact.

## Validation

```bash
python3 -B -m unittest discover -s tests -p test_installer.py -v
```

See [validation record](VALIDATION.md). These are synthetic tests, not a full live installation or an endorsement of the empirical quota thresholds. No additional model usage is required to run them. Always measure combined parent and worker consumption and completed verification when evaluating actual performance.
