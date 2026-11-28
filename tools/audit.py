#!/usr/bin/env python3
"""Re-check every ledger entry with the current checker, pins and snapshot, and report differences.
Read-only: prints a Markdown report and exits 1 if any entry no longer passes or its score moved.

    python3 -I tools/audit.py [--sandbox docker|local]
"""
import argparse, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from bench import check  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sandbox", default="docker", choices=["docker", "local"])
    a = ap.parse_args()
    bad, rows = 0, []
    for led in sorted((ROOT / "results" / "ledger").glob("*/*.json")):
        e = json.loads(led.read_text())
        v = check.check(e["file"], a.sandbox)
        same_fc = v.get("forecastSha256") == e.get("forecastSha256")
        moved = isinstance(e.get("score"), (int, float)) and v.get("score") is not None and abs(v["score"] - e["score"]) > 1e-9
        ok = v["verdict"] in check.OK and not moved
        bad += not ok
        rows.append(f"| `{e['task']}/{e['slug']}` | {e.get('score')} | {v.get('score')} | {v['verdict']} | {'same' if same_fc else 'changed'} | {'ok' if ok else 'CHECK'} |")
    print("## Audit of the ledger\n\n| Entry | Recorded | Now | Verdict now | Forecast | |\n|---|---|---|---|---|---|")
    print("\n".join(rows) or "| (no entries) | | | | | |")
    print(f"\n{len(rows)} entries, {bad} to look at.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
