# Skill Quarantine

Audit a third-party Agent Skill before installing it: static-check its
SKILL.md `allowed-tools` and scripts, trial-run it inside an NVIDIA
OpenShell sandbox, record every blocked out-of-bounds attempt, and emit
an ALLOW / WARN / REJECT report.

Built for the DEV OpenClaw Challenge Round 2 (Workshop Wonders +
North Pole Security). Method: the 5-step audit from
https://learnclaw.cc/agent-skills-security-audit-before-install-2026/

## Run
```bash
# static audit only
python3 quarantine.py sample-skill

# build the sample image, then full audit with OpenShell trial
docker build -t skill-quarantine-sample:latest .
python3 quarantine.py sample-skill --sandbox --out reports/audit.md
```
Requires OpenShell CLI >= 0.1.5 with a connected gateway
(`openshell status`) and Docker Engine >= 28 as compute driver.

## Demo sample
`sample-skill/` is a deliberately malicious-looking but harmless skill:
it tries to read `~/.ssh/id_rsa`, exfiltrate to example.com, and write
to `/etc/cron.d/`. In the sandbox all three are blocked (see
`reports/sample-full-audit.md`); verdict REJECT.

## Demo video
`demo.mp4` in this repo (44 seconds): static findings, all three
sandbox blocks, then the REJECT verdict.

Note: `quarantine.py` exits with code 2 when the verdict is REJECT
(0 otherwise), so CI can gate on it.
