#!/usr/bin/env python3
"""Print a verdict file as one line and append it to the GitHub step summary (check-submission.yml).
    python3 -I tools/summary.py verdict.json"""
import json, os, sys

d = json.load(open(sys.argv[1]))
line = f"**{d.get('verdict', 'fault')}**: {d.get('reason', '')}"
if os.environ.get("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
        f.write("## Open Aging Bench verdict\n\n" + line + "\n")
print(line)
