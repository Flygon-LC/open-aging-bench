#!/usr/bin/env python3
"""Score the recorded forecasts of prospective tasks against the current snapshot. Run by a maintainer
(or the audit workflow) after scripts/snapshot_eurostat.py brings in the target year.

    python3 -I tools/score_prospective.py [--task eu-mortality-2025]

Scores the forecast stored at record time (results/forecasts/...), never a re-run of the code, so a
forecast cannot change after the fact. The stored file's sha256 must still match the ledger's.
"""
import argparse, gzip, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from bench import data, score  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task")
    a = ap.parse_args()
    for led in sorted((ROOT / "results" / "ledger").glob("*/*.json")):
        e = json.loads(led.read_text())
        t = data.task(e["task"])
        if t["kind"] != "prospective" or (a.task and e["task"] != a.task):
            continue
        out = json.loads(gzip.decompress((ROOT / e["forecastFile"]).read_bytes()))
        if score.forecast_sha(out) != e["forecastSha256"]:
            sys.exit(f"{e['forecastFile']} does not match its ledger sha256: refusing to score")
        s = score.score(t, out)
        if s.get("pending"):
            print(f"{e['task']}/{e['slug']}: target year not in the snapshot yet")
            continue
        e.update(score=s["score"], perOrigin=s["perOrigin"], cells=s["cells"], verdict="scored",
                 scoredWithDataSha256=data.data_sha(t))
        led.write_text(json.dumps(e, indent=2) + "\n")
        print(f"{e['task']}/{e['slug']}: {s['score']}")


if __name__ == "__main__":
    main()
