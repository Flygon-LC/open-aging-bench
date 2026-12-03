#!/usr/bin/env python3
"""List open tasks with their best score (from results/leaderboard.json). Used by tools/oab.sh tasks."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
for t in json.loads((ROOT / "results" / "leaderboard.json").read_text())["tasks"]:
    if t["status"] != "open" or t.get("block") == "measure-mortality":
        continue
    sc = [e for e in t["entries"] if isinstance(e["score"], (int, float))]
    if sc:
        best = f"best {sc[0]['score']:.6f} ({sc[0]['slug']}, {'lower' if t['lowerIsBetter'] else 'higher'} is better)"
    elif t["kind"] == "prospective":
        best = f"{len(t['entries'])} forecasts locked, none scored yet"
    else:
        best = "no score yet"
    print(f"{t['id']:24} {t['kind']:12} {best}" + (f", closes {t['closes']}" if t.get("closes") else ""))
    print(f"{'':24} brief: tasks/{t['id']}/README.md")
