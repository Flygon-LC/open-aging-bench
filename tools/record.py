#!/usr/bin/env python3
"""Record a merged submission in the ledger. Run by the trusted record workflow on main (and by a
maintainer for back-fills), never on a pull request.

    python3 -I tools/record.py submissions/<task>/<slug>.py --handle LOGIN --pr N --merged-at ISO
            --commit SHA [--agent NAME] [--model ID] [--baseline] [--sandbox docker|local]

Re-runs the checker with main's code (the pull request's own verdict is never trusted), then writes
results/ledger/<task>/<slug>.json, and for a prospective task the forecast itself, gzipped, under
results/forecasts/<task>/<slug>.json.gz (the git history dates it). Rebuild the leaderboard afterwards
with tools/build_results.py.
"""
import argparse, datetime, gzip, json, pathlib, re, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from bench import check, data  # noqa: E402

SAFE = re.compile(r"^[A-Za-z0-9 ._/+:()-]{1,60}$")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--handle", required=True)
    ap.add_argument("--pr", type=int)
    ap.add_argument("--merged-at", required=True)
    ap.add_argument("--commit", required=True)
    ap.add_argument("--agent", default="")
    ap.add_argument("--model", default="")
    ap.add_argument("--baseline", action="store_true")
    ap.add_argument("--sandbox", default="docker", choices=["docker", "local"])
    a = ap.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", a.handle):
        sys.exit("bad GitHub handle")
    if not re.fullmatch(r"[0-9a-f]{7,40}", a.commit):
        sys.exit("bad commit sha")
    merged = datetime.datetime.fromisoformat(a.merged_at.replace("Z", "+00:00")).astimezone(datetime.timezone.utc)
    rel = str(pathlib.Path(a.file))
    m = check.PATH_RE.match(rel)
    if not m:
        sys.exit("not a submission path")
    t = data.task(m.group(1))
    if t.get("closes") and merged.date().isoformat() > t["closes"]:
        sys.exit(f"merged {merged.date()} after the task closed ({t['closes']}): not recorded")
    with tempfile.TemporaryDirectory() as d:
        fc = pathlib.Path(d) / "forecast.json"
        v = check.check(rel, a.sandbox, fc)
        if v["verdict"] not in check.OK:
            sys.exit(f"not recorded: {v['verdict']}: {v['reason']}")
        entry = {
            "task": v["task"], "slug": v["slug"], "file": rel, "handle": a.handle, "baseline": a.baseline,
            "agent": a.agent if SAFE.match(a.agent or "") else "", "model": a.model if SAFE.match(a.model or "") else "",
            "pr": a.pr, "mergedAt": merged.strftime("%Y-%m-%dT%H:%M:%SZ"), "commit": a.commit,
            "verdict": v["verdict"], "score": v.get("score"), "perOrigin": v.get("perOrigin"), "cells": v.get("cells"),
            **({"residual": v["residual"], "residualPerFold": v.get("residualPerFold")} if "residual" in v else {}),
            **({"pearson": v["pearson"], "pearsonPerFold": v.get("pearsonPerFold")} if "pearson" in v else {}),
            "seconds": v.get("seconds"), "bestBefore": v.get("bestBefore"), "dataSha256": v["dataSha256"],
            "forecastSha256": v["forecastSha256"],
        }
        if t["kind"] == "prospective":
            out = ROOT / "results" / "forecasts" / v["task"] / f"{v['slug']}.json.gz"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(gzip.compress(fc.read_bytes(), mtime=0))
            entry["forecastFile"] = str(out.relative_to(ROOT))
    led = ROOT / "results" / "ledger" / v["task"] / f"{v['slug']}.json"
    led.parent.mkdir(parents=True, exist_ok=True)
    led.write_text(json.dumps(entry, indent=2) + "\n")
    print(f"recorded {rel}: {v['verdict']} {v.get('score')}")


if __name__ == "__main__":
    main()
