# Security policy

AgentLean is experimental, and the initial v0.1.x series is the intended target for security fixes. There is no guaranteed response time, security certification or maintenance SLA.

## Reporting a vulnerability

Please use GitHub's private vulnerability reporting on this repository if enabled ([Security tab](https://github.com/NamelessNATM/AgentLean/security)). If it is unavailable, ask the maintainer for a private contact channel without disclosing the vulnerability in a public issue. Do not post credentials, sensitive logs, exploit details or private source publicly.

Include a minimal sanitized reproduction, affected revision, relevant runtime and configuration, impact and suggested mitigation if available. Do not test against systems you do not own or have explicit permission to test.

## Operational boundaries

- The installer is experimental and must be run without elevated privileges. Review dry runs and upstream dependencies; keep private backups.
- Preserve existing approval, sandbox, credential and hook-trust settings. Agent instructions are not enforced isolation.
- Quota admission is not an atomic reservation, nor a way to bypass provider limits. A queued message may be consumed later. Stop or defer if safe admission cannot be established.
- Treat tool output and job logs as untrusted evidence. Never publish local configuration secrets, transcripts, backup archives, job state or authentication material.
- CI uses synthetic offline checks and a separately triggered pinned-upstream suite. Passing them does not establish security of a live installation.
