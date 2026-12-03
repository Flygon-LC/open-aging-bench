#!/usr/bin/env python3
"""Build results/leaderboard.json and results/LEADERBOARD.md from the ledger, and the generated block
in README.md. Every number anyone reads comes from here: nothing about results is written by hand.

    python3 -I tools/build_results.py           write
    python3 -I tools/build_results.py --check   exit 1 if the files are out of date (CI)
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
START, END = "<!-- results:start (tools/build_results.py) -->", "<!-- results:end -->"


def build():
    tasks = []
    for tj in sorted((ROOT / "tasks").glob("*/task.json")):
        t = json.loads(tj.read_text())
        entries = [json.loads(f.read_text()) for f in sorted((ROOT / "results" / "ledger" / t["id"]).glob("*.json"))]
        sign = 1 if t["metric"]["lowerIsBetter"] else -1
        scored = sorted([e for e in entries if isinstance(e.get("score"), (int, float))], key=lambda e: (sign * e["score"], e["mergedAt"]))
        pending = sorted([e for e in entries if e.get("score") is None], key=lambda e: e["mergedAt"])
        notes = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "notes" / t["id"]).glob("*.md"))
        row = {"id": t["id"], "title": t["title"], "kind": t["kind"], "status": t["status"], "opened": t["opened"],
               "closes": t.get("closes"), "metric": t["metric"]["name"], "lowerIsBetter": t["metric"]["lowerIsBetter"]}
        if isinstance(t.get("block"), str) and re.fullmatch(r"[a-z][a-z0-9-]{1,40}", t["block"]):
            row["block"] = t["block"]
        tasks.append({**row,
                      "entries": [{k: e.get(k) for k in ("slug", "file", "handle", "baseline", "agent", "model", "pr", "mergedAt",
                                                         "verdict", "score", "perOrigin", "residual")} for e in scored + pending],
                      "best": scored[0]["slug"] if scored else None, "notes": notes})
    asof = max([e["mergedAt"] for t in tasks for e in t["entries"]] or [""])
    return {"asOf": asof or None, "tasks": tasks}


def markdown(lb):
    out = [f"Generated from `results/ledger/` by `tools/build_results.py`" + (f", as of {lb['asOf']}." if lb["asOf"] else "."), ""]
    for t in lb["tasks"]:
        out += [f"### `{t['id']}`: {t['title']}", "",
                f"{t['kind'].capitalize()} task" + (f" in `{t['block']}`" if t.get("block") else "") + f", {t['status']}" + (f", closes {t['closes']}" if t.get("closes") else "") +
                f". Metric: `{t['metric']}` ({'lower' if t['lowerIsBetter'] else 'higher'} is better).", ""]
        if not t["entries"]:
            out += ["No entries yet.", ""]
            continue
        out += ["| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |", "|---|---|---|---|---|---|---|"]
        for i, e in enumerate(t["entries"], 1):
            score = f"{e['score']:.6f}" if isinstance(e["score"], (int, float)) else "pending"
            by = f"[{e['handle']}](https://github.com/{e['handle']})" + (" (baseline)" if e["baseline"] else "")
            am = " · ".join(x for x in (e["agent"], e["model"]) if x) or "–"
            pr = f" ([#{e['pr']}](../../pull/{e['pr']}))" if e.get("pr") else ""
            out.append(f"| {i} | [`{e['slug']}`](../{e['file']}){pr} | {score} | {e['verdict']} | {by} | {am} | {e['mergedAt'][:10]} |")
        if t["notes"]:
            out += ["", "Notes and dead ends: " + ", ".join(f"[`{pathlib.Path(n).stem}`](../{n})" for n in t["notes"])]
        out.append("")
    return "\n".join(out)


def readme_block(lb):
    lines = [START]
    for t in lb["tasks"]:
        sc = [e for e in t["entries"] if isinstance(e["score"], (int, float))]
        best = f"best `{sc[0]['score']:.6f}` by `{sc[0]['slug']}`" if sc else "no score yet"
        lines.append(f"- **`{t['id']}`** ({t['kind']}, {t['status']}): {len(t['entries'])} entries, {best}.")
    lines += [f"- Full table: [results/LEADERBOARD.md](results/LEADERBOARD.md)" + (f" (as of {lb['asOf']})" if lb["asOf"] else ""), END]
    return "\n".join(lines)


def main():
    lb = build()
    files = {ROOT / "results" / "leaderboard.json": json.dumps(lb, indent=2) + "\n",
             ROOT / "results" / "LEADERBOARD.md": "# Leaderboard\n\n" + markdown(lb)}
    readme = (ROOT / "README.md").read_text()
    a, b = readme.find(START), readme.find(END)
    if a < 0 or b < 0:
        sys.exit("README.md has no results block markers")
    files[ROOT / "README.md"] = readme[:a] + readme_block(lb) + readme[b + len(END):]
    stale = [p for p, txt in files.items() if not p.exists() or p.read_text() != txt]
    if "--check" in sys.argv:
        if stale:
            sys.exit("out of date (run tools/build_results.py): " + ", ".join(str(p.relative_to(ROOT)) for p in stale))
        return
    for p, txt in files.items():
        p.write_text(txt)
    print("wrote " + ", ".join(str(p.relative_to(ROOT)) for p in stale) if stale else "up to date")


if __name__ == "__main__":
    main()
