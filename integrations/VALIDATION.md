# Validation record — 2026-12-11

- All 13 file hashes and sizes in the private export manifest matched the supplied evidence.
- Reverse-applied the recovered tracked diff to both modified source files. Their resulting full Git blob hashes matched the corresponding GitHub blobs at the pinned revision (see provenance.json). The combined patch then applied cleanly and reproduced all four recovered source files byte-for-byte. Git reported the preserved trailing blank line in an added file.
- Original controller: 15 built-in assertions passed. New controller tests: 4/4 passed, including synthetic live-format JSON, expired reset, invalid forecasts, unavailable/fallback source and executable failure cases.
- New launcher tests: 4/4 passed against a temporary home with fake controller and supervisor, including denial, owner identity, argument/cwd preservation and recovery routing.
- Five recovered gate/queue/wake tests passed on the recovered patched modules using mocked quota/daemon responses and a locally transcribed upstream environment helper (the helper copy was not blob-identical). This is a focused mocked test, not a certified full upstream checkout test.
- The prior maintainer-reported local upstream suite (157 tests) is historical evidence, not a new run here. Network access in the packaging environment prevented cloning the full pinned repository. Run the full pinned smoke suite locally after patching; no live account or agent launch was tested here.
- No new model calls or actual quota consumption measurements were made. Original source and thresholds were not changed; the home-relative paths are intentionally retained. Installation guides are reviewed procedures, not an automated installer or clean-install certification.

Known limitations include non-atomic queue admission, account-specific ratio/estimates, controller versus gate timeout mismatch, potentially later native queue consumption, and instruction-level routing reliability. See the integration guides. G5.1 remains experimental.
