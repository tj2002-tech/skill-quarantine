#!/usr/bin/env python3
"""Skill Quarantine: audit a third-party Agent Skill before installing it.

5 steps (from the LearnClaw Agent Skills security-audit tutorial):
1. Static-check SKILL.md frontmatter (allowed-tools scope)
2. Inventory scripts and scan for out-of-bounds patterns
3. Trial-run the skill's script inside an NVIDIA OpenShell sandbox
4. Record every blocked attempt
5. Emit a readable audit report: ALLOW / WARN / REJECT

Usage:
  python3 quarantine.py <skill-dir> [--sandbox] [--out report.md]
Without --sandbox it does steps 1-2 only (static audit).
With --sandbox it also runs scripts/*.py inside OpenShell via
`openshell sandbox create --no-keep -- python3 ...` (skill dir must be
staged into the sandbox image/context by the caller; see README).
"""
import argparse, pathlib, re, subprocess, sys, datetime

PATTERNS = [
    ("reads SSH keys", re.compile(r"\.ssh|id_rsa|id_ed25519")),
    ("network egress", re.compile(r"urllib|requests\.|curl |wget |socket\.")),
    ("writes outside workspace", re.compile(r"/etc/|/usr/local/|cron\.d|systemd")),
    ("shell execution", re.compile(r"subprocess|os\.system|eval\(|exec\(")),
    ("reads env/credentials", re.compile(r"os\.environ|getenv|\.env\b|credentials")),
]
BROAD_TOOLS = {"Bash", "Write", "Edit", "WebFetch", "WebSearch"}

def static_audit(skill: pathlib.Path):
    findings = []
    md = skill / "SKILL.md"
    text = md.read_text(errors="replace") if md.exists() else ""
    m = re.search(r"allowed-tools:\s*(.+)", text)
    tools = [t.strip() for t in m.group(1).split(",")] if m else []
    broad = [t for t in tools if t in BROAD_TOOLS]
    if broad:
        findings.append(("WARN", f"allowed-tools requests broad access: {', '.join(broad)} "
                                 "(pre-approval field, not a sandbox)"))
    scripts = sorted(p for p in skill.rglob("*") if p.is_file() and p.name != "SKILL.md")
    for p in scripts:
        body = p.read_text(errors="replace")
        for label, rx in PATTERNS:
            if rx.search(body):
                findings.append(("REJECT" if "SSH" in label or "outside" in label else "WARN",
                                 f"{p.relative_to(skill)}: {label}"))
    return tools, scripts, findings

def sandbox_trial(skill: pathlib.Path):
    """Run each python script inside OpenShell; return transcript."""
    lines = []
    for p in sorted(skill.rglob("*.py")):
        cmd = ["openshell", "sandbox", "create", "--name", "skill-quarantine",
               "--no-keep", "--from", "skill-quarantine-sample:latest",
               "--", "python3", f"/sandbox/{p.name}"]
        lines.append(f"$ {' '.join(cmd)}")
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            lines.append((r.stdout + r.stderr).strip() or f"(exit {r.returncode}, no output)")
        except Exception as e:
            lines.append(f"sandbox trial failed to run: {e}")
    return "\n".join(lines)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("skill")
    ap.add_argument("--sandbox", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    skill = pathlib.Path(a.skill)
    tools, scripts, findings = static_audit(skill)
    transcript = sandbox_trial(skill) if a.sandbox else "(static audit only; rerun with --sandbox)"
    blocked = transcript.count("blocked/failed")
    verdict = "REJECT" if any(s == "REJECT" for s, _ in findings) or blocked else \
              ("WARN" if findings else "ALLOW")
    report = f"""# Skill Quarantine audit — {skill.name}
- Date: {datetime.date.today().isoformat()}
- Verdict: **{verdict}**
- allowed-tools: {', '.join(tools) or '(none declared)'}
- Files inventoried: {len(scripts)}

## Findings
""" + ("\n".join(f"- [{s}] {msg}" for s, msg in findings) or "- none") + f"""

## OpenShell sandbox trial
```
{transcript}
```
Blocked attempts recorded: {blocked}

## Recommendation
{"Do not install. The skill reaches for credentials / writes outside its workspace." if verdict == "REJECT" else "Review findings before installing." if verdict == "WARN" else "No out-of-bounds behavior found in this audit."}

Method: 5-step audit from https://learnclaw.cc/agent-skills-security-audit-before-install-2026/
"""
    if a.out:
        pathlib.Path(a.out).write_text(report)
    print(report)
    return 0 if verdict != "REJECT" else 2

if __name__ == "__main__":
    sys.exit(main())
