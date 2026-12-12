# G6 startup-verification experiments

[Production evidence](../../../benchmarks/g6-startup.md) · [Baseline integration](../README.md)

These are optional, exact-base Linux experiments, not part of the default installer or original pinned patch. G6(a) is a rejected intermediate; G6(a.1) is provisionally retained on one observed owner session. Neither is certified for all environments. Source transformations and tests are preserved from the staged packages; the historical READMEs have status notices added. All original upstream MIT notices remain [here](../licenses/Codex-Long-Jobs-MIT.txt).

## Source identity

| Controller | SHA-256 |
| --- | --- |
| G5.1 | `4e5cf07fd030b872d907e2894bbf810ca3d8a8229102ef9f3e1b40e13a2cb5d2` |
| G6(a) | `c24e79132ea1af0746e1b55949b47b95cbaab20b33f42084acbaecc4854b564e` |
| G6(a.1) | `2baf45e0c8865b487990607d4a445fcbb7c3b9c8a8239102069c91315c2c46ca` |

Start with the exact [quota-aware G5.1 runtime](../README.md), not an unpatched upstream checkout. Follow the [G6(a) historical staging guide](g6a/README.md) and [G6(a.1) correction guide](g6a1/README.md). In a disposable copy only, apply both transformations in order, not just the correction; review the expected hashes at each step. Do not activate the intermediate configuration. From this directory:

```bash
# Set RUNTIME to your existing exact G5.1 runtime directory first.
STAGE=$(mktemp -d)
cp -a "$RUNTIME/." "$STAGE/"
python3 -B g6a/install_g6a.py plan --runtime "$STAGE" &&
python3 -B g6a/install_g6a.py apply --runtime "$STAGE" --quiescent &&
python3 -B g6a1/install_g6a1.py plan --runtime "$STAGE" &&
python3 -B g6a1/install_g6a1.py apply --runtime "$STAGE" --quiescent &&
python3 -B g6a1/test_verified_start.py --runtime "$STAGE" -v &&
python3 -B g6a1/test_child_identity.py --runtime "$STAGE" -v &&
python3 -B g6a1/smoke_prlimit.py --runtime "$STAGE" &&
python3 -B -m unittest discover -s "$STAGE/tests" -p 'test_*.py' -v
```

Review all outputs. The smoke uses a fake Codex and a rejecting delivery quota gate. Never run the live acceptance scripts without authorization. `--quiescent` is an operator assertion, not a check. For production activation only after reviewed staging, close affected sessions and ensure no job or delivery helper is using the runtime; repeat the exact transformations against the quiescent runtime (only the missing transformation if already at G6(a)). Review and append the marked [policy](g6a/G6a-policy.md) once, with backup; start a fresh owner session. Do not change unrelated policies. Do not reinstall on a runtime already at G6(a.1).

Rollback to G5.1 using `g6a1/install_g6a1.py rollback-g51 --runtime "$RUNTIME" --quiescent` (requires both intact backups), then remove only the marked G6(a) policy. Do not cancel healthy jobs merely to install or roll back. Never relaunch an uncertain registration automatically. No change to resource limits, quota admission, queue delivery or cancellation semantics is intended.

## Validation status

Maintainer-reported G6(a): 12 new tests and 157 existing runtime tests passed; real isolated startup smoke passed; production receipt timeouts followed. G6(a.1): 22 focused tests passed in preparation; maintainer reported 157 existing tests passed (preceding focused tests and smoke inferred from the chained command, not separately logged). Three production jobs reached `running` receipts, terminal success and queued delivery. Independent replication, clean install, exact consumption of queued notifications and equivalent-work benchmarks remain open. Default CI covers repository checks, not live experiments.
