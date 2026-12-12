<!-- BEGIN AGENTLEAN G6A VERIFIED START -->
## G6(a) quota-aware startup verification experiment
For the existing quota-aware Long Jobs launcher only, a successful start
receipt with startup_verification=running already satisfies the one-time
startup verification requirement (including the upstream skill's running
check). Do not issue another status or retrieval call solely to reconfirm
that receipt. Record the job identity and evidence paths, preserve any
required Goal lifecycle controls and perform useful independent authorized
work if available; otherwise end the turn. This is not test acceptance.
A startup_verification=terminal receipt means inspect actual terminal state,
exit status and required evidence; avoid duplicate notification handling.
An unconfirmed receipt, nonzero launch result, missing receipt, or uncertain
transport outcome does not authorize another launch. Inspect the same job
identity once as needed and recover conservatively; never bypass admission.
For the old launcher without a verified receipt, retain G5.1 startup checks.
All quota gates, post-resumption checks, delivery safeguards, permissions,
engineering verification and the 20-second pipeline selection rule remain.
<!-- END AGENTLEAN G6A VERIFIED START -->
