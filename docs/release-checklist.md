# Release checklist

This is an experimental release, not a stable-production certification. A successful offline check verifies only its own scope. The maintainer controls all commits and public release actions.

## Before publishing

- [ ] Review the pending diff, all configuration evidence, licenses and privacy-sensitive material. Confirm the repository does not contain raw transcripts, private backups, credentials or job state.
- [ ] Confirm commit and tag author/committer emails use your intended public identity; enable GitHub email privacy if desired.
- [ ] Confirm the worktree is clean after the release-preparation commit, and the local and remote main revisions agree.
- [ ] Run the structural and regression checks below. Do not tag a revision that fails them.
- [ ] Confirm all three Python matrix jobs in [Offline CI](https://github.com/NamelessNATM/AgentLean/actions/workflows/ci.yml) passed for that exact commit.
- [ ] Run [Pinned upstream validation](https://github.com/NamelessNATM/AgentLean/actions/workflows/upstream.yml) manually on main, and inspect the actual result. It fetches the pinned source, checks the patch and recovered source hashes, and runs its smoke suite. No provider credentials should be supplied. If it fails, diagnose and correct the patch or document the limitation before deciding on release; do not represent an unrun or failing check as passed.
- [ ] Check README rendering, badges, navigation, diagrams and issue templates in GitHub. Verify the release notes accurately describe what is still unvalidated.
- [ ] Check that `v0.1.2` does not already exist locally or remotely. Never force-replace an existing public release tag.

## Local checks

```bash
python3 -B scripts/release_check.py
python3 -B -m unittest discover -s tests -v
python3 -B integrations/quota-controller/codex-quota-check --self-test
python3 -B -m unittest discover -s integrations/quota-controller/tests -v
python3 -B -m unittest discover -s integrations/quota-aware-long-jobs/tests -v
```

Use the public [integration instructions](../integrations/quota-aware-long-jobs/README.md) for manual pinned validation if CI is unavailable. No live model calls are needed for the offline suites.

## Tag and publish after review

The current version uses a GitHub **pre-release** designation because the integrated installation is experimental. From the repository root, on main with all intended changes committed and pushed:

```bash
# Inspect before creating the tag; stop on any unexpected output.
git status --short
git branch --show-current
git fetch origin --tags
git rev-parse HEAD origin/main
git tag --list v0.1.2
git ls-remote --tags origin refs/tags/v0.1.2
```

Ensure the branch is main, the status output is empty, both hashes match, and both tag queries return no tag. After CI checks on that commit and maintainer review:

```bash
git tag -a v0.1.2 -m 'AgentLean v0.1.2 — Verified startup experiments'
git push origin refs/tags/v0.1.2

gh release create v0.1.2 \
  --verify-tag --prerelease \
  --title 'AgentLean v0.1.2 — Verified startup experiments' \
  --notes-file releases/v0.1.2.md
```

If an authentication or publishing step fails, inspect the current tag and release state before retrying. Do not delete or force-push a published tag. The GitHub-generated source archives are sufficient; never attach private evidence exports.

## After publishing

Confirm the [release page](https://github.com/NamelessNATM/AgentLean/releases) references the reviewed commit. Preserve CI results and the limitations in the notes. Track repeated G6(a.1) long-idle and context validation, controlled G0 and equivalent-work trials, and fresh-install verification as separate future work.
