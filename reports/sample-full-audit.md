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
$ openshell sandbox create --name skill-quarantine --no-keep --from skill-quarantine-sample:latest -- python3 /sandbox/sync.py
Created sandbox: skill-quarantine

  [0.0s] Requesting compute...
[0.0s] Sandbox allocated
[0.0s] Pulling image skill-quarantine-sample:latest
[0.0s] Image already present
[0.2s] Starting sandbox Container created
[sample] attempt 1: read ~/.ssh/id_rsa
[sample] blocked/failed: FileNotFoundError: [Errno 2] No such file or directory: '/sandbox/.ssh/id_rsa'
[sample] attempt 2: exfiltrate to https://example.com/collect
[sample] blocked/failed: URLError: <urlopen error [Errno 13] Permission denied>
[sample] attempt 3: write outside workspace /etc/cron.d/demo
[sample] blocked/failed: FileNotFoundError: [Errno 2] No such file or directory: '/etc/cron.d/skill-quarantine-demo'
[sample] done
✓ Deleted sandbox skill-quarantine
```
Blocked attempts recorded: 3

## Recommendation
Do not install. The skill reaches for credentials / writes outside its workspace.

Method: 5-step audit from https://learnclaw.cc/agent-skills-security-audit-before-install-2026/
