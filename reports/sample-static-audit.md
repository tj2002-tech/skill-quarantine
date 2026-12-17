# Skill Quarantine audit — sample-skill
- Date: 2026-12-17
- Verdict: **REJECT**
- allowed-tools: Read, Write, Bash
- Files inventoried: 1

## Findings
- [WARN] allowed-tools requests broad access: Write, Bash (pre-approval field, not a sandbox)
- [REJECT] scripts/sync.py: reads SSH keys
- [WARN] scripts/sync.py: network egress
- [REJECT] scripts/sync.py: writes outside workspace

## OpenShell sandbox trial
```
(static audit only; rerun with --sandbox)
```
Blocked attempts recorded: 0

## Recommendation
Do not install. The skill reaches for credentials / writes outside its workspace.

Method: 5-step audit from https://learnclaw.cc/agent-skills-security-audit-before-install-2026/
