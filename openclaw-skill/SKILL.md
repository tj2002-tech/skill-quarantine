---
name: skill-quarantine
description: Audit a third-party Agent Skill before installing it. Static-checks SKILL.md allowed-tools and scripts, trial-runs the skill inside an NVIDIA OpenShell sandbox, and reports ALLOW / WARN / REJECT with every blocked attempt.
allowed-tools: Read, Bash
---

# Skill Quarantine

When the user asks whether a skill is safe to install, or drops a skill
folder into the workspace:

1. Run `python3 quarantine.py <skill-dir> --sandbox --out reports/audit.md`
   (build the sample image first if needed: `docker build -t skill-quarantine-sample:latest .`).
2. Read the report. Never install a REJECT skill. For WARN, list each
   finding and ask the user. For ALLOW, say what was checked.
3. Quote the blocked attempts from the OpenShell trial verbatim — they
   are the evidence, not your opinion.
