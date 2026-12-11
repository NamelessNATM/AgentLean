# Installer validation record

Initial experimental release, 2026-12-11. Python 3.13.5, Linux. Tested using an assembled local checkout of the previously published AgentLean file packages and temporary home directories. All tests avoid model calls and network access. Dependency checks for the quota integration are mocked in executable-install tests, while actual shipped executable bytes are checked. The pinned upstream worktrees and real authenticated Codex runtime are not present in the test environment.

Covered by synthetic tests:

- dry run writes nothing; actual install and rollback preserve original bytes and permissions;
- component-specific policy removal preserves later user edits and other blocks;
- newly created policy file removed when empty, conflicting blocks/files refused;
- explicit worker aliases, read-only advisor template and unchanged runtime settings;
- exact existing agent definitions/controller remain unmanaged and are not deleted;
- missing manual validation, prerequisites and pinned upstream refused;
- symlink/hardlink targets refused; private snapshots and manifest permissions checked;
- injected mid-install failure leaves a recoverable pending journal;
- controller fingerprints, installation ownership and dependent rollback order tested.

Not covered: actual upstream installation or full suite in a fresh external checkout; real quota sensing, agent activation, automatic hooks, native delegation, live completion/resumption, IDE/Flatpak interaction, malicious concurrent filesystem writers, crash durability after power loss, or Windows/macOS. The installer deliberately does not automate these areas. Policy adaptation is not a matched-workload benchmark. G0 remains unmeasured and G5.1 remains experimental.

## Observed results

- Installer synthetic suite: 15 passed, 0 failed.
- Combined installer and existing measurement suite: 23 passed, 0 failed.
- Existing quota-controller suite: 4 passed; built-in 15 assertions passed.
- Existing launcher suite: 4 passed.
- Isolated non-root CLI smoke: dry-run created no targets; core and context installation and status passed; rollback without `--quiescent` refused; separate acknowledged rollbacks removed both managed blocks. No model calls or live quota sensing were performed; integration tests use local fixtures.
