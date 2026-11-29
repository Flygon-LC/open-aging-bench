#!/usr/bin/env python3
"""Check questions/questions.json and build QUESTIONS.md and the questions block in README.md from it.
The counts anyone reads come from here: nothing about them is written by hand.

    python3 -I tools/build_questions.py           check, then write
    python3 -I tools/build_questions.py --check   exit 1 if the file is invalid or the outputs are out of date (CI)
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "questions" / "questions.json"
START, END = "<!-- questions:start (tools/build_questions.py) -->", "<!-- questions:end -->"
STATUS = {"open": "Open", "partial": "Partly answered", "answered": "Answered"}
EVIDENCE = {"idea": "Idea only", "cells": "Cells", "animals": "Animals", "humans": "People"}
WORK = {"bench": "Scored task on this bench", "data": "Public data and computation", "lab": "Lab work", "clinic": "Clinical trial"}
BLOCKS = {"cell-loss", "nuclear-mutations", "mito-mutations", "senescent-cells", "intracellular-aggregates",
          "extracellular-aggregates", "crosslinks", "measure-mortality", "measure-damage", "replicate-lifespan"}
ID = re.compile(r"[a-z][a-z0-9-]{1,48}")
DATE = re.compile(r"\d{4}-\d\d-\d\d")
URL = re.compile(r"https://[^\s\"<>]{4,400}")


def sources_ok(src, where, errors):
    if not isinstance(src, list) or not src:
        errors.append(f"{where}: needs at least one source")
        return
    for s in src:
        if not (isinstance(s, list) and len(s) == 2 and isinstance(s[0], str) and s[0].strip() and isinstance(s[1], str) and URL.fullmatch(s[1])):
            errors.append(f"{where}: a source must be [label, https URL], got {s!r}")


def validate(d):
    """Every problem in the file, as a list of messages. Empty means valid."""
    e = []
    if not (isinstance(d.get("asOf"), str) and DATE.fullmatch(d["asOf"])):
        e.append("asOf must be YYYY-MM-DD")
    rungs = d.get("rungs") or []
    rung_ids = [r.get("id") for r in rungs]
    if [r.get("n") for r in rungs] != list(range(1, len(rungs) + 1)):
        e.append("rungs must be numbered 1, 2, 3, ... in order")
    areas = d.get("areas") or []
    area_ids = [a.get("id") for a in areas]
    for kind, ids in (("rung", rung_ids), ("area", area_ids)):
        if len(set(ids)) != len(ids) or not all(isinstance(i, str) and ID.fullmatch(i) for i in ids):
            e.append(f"{kind} ids must be unique kebab-case")
    for r in rungs:
        if "sources" in r:
            sources_ok(r["sources"], f"rung {r.get('id')}", e)
    sources_ok((d.get("goal") or {}).get("sources"), "goal", e)
    qs = d.get("questions") or []
    ids = [q.get("id") for q in qs]
    seen = set()
    for q in qs:
        w = f"question {q.get('id')!r}"
        if not (isinstance(q.get("id"), str) and ID.fullmatch(q["id"])):
            e.append(f"{w}: id must be kebab-case")
        if q.get("id") in seen:
            e.append(f"{w}: duplicate id")
        seen.add(q.get("id"))
        for k in ("question", "why", "settledBy", "statusNote"):
            if not (isinstance(q.get(k), str) and 10 <= len(q[k]) <= 600):
                e.append(f"{w}: {k} must be 10 to 600 characters")
        if not q.get("question", "").endswith("?"):
            e.append(f"{w}: the question must end with a question mark")
        if q.get("area") not in area_ids:
            e.append(f"{w}: unknown area {q.get('area')!r}")
        if q.get("rung") not in rung_ids:
            e.append(f"{w}: unknown rung {q.get('rung')!r}")
        for k, allowed in (("status", STATUS), ("evidence", EVIDENCE), ("work", WORK)):
            if q.get(k) not in allowed:
                e.append(f"{w}: {k} must be one of {', '.join(allowed)}")
        if not (isinstance(q.get("statusAsOf"), str) and DATE.fullmatch(q["statusAsOf"])):
            e.append(f"{w}: statusAsOf must be YYYY-MM-DD")
        if "bench" in q and q["bench"] not in BLOCKS:
            e.append(f"{w}: unknown bench block {q['bench']!r}")
        if q.get("work") == "bench" and "bench" not in q:
            e.append(f"{w}: work 'bench' needs a bench block")
        needs = q.get("needs")
        if not isinstance(needs, list) or any(n not in ids or n == q.get("id") for n in needs):
            e.append(f"{w}: needs must list other question ids")
        sources_ok(q.get("sources"), w, e)
    # needs must not loop
    graph = {q.get("id"): [n for n in (q.get("needs") or []) if n in ids] for q in qs}
    state = {}

    def visit(n, path):
        if state.get(n) == 1:
            e.append("needs loop: " + " -> ".join(path + [n]))
            return
        if state.get(n) == 2:
            return
        state[n] = 1
        for m in graph.get(n, []):
            visit(m, path + [n])
        state[n] = 2
    for n in graph:
        visit(n, [])
    return e


def counts(d):
    qs = d["questions"]
    by = lambda key, val: [q for q in qs if q[key] == val]
    tally = lambda xs: {"total": len(xs), "open": sum(q["status"] == "open" for q in xs),
                        "partial": sum(q["status"] == "partial" for q in xs), "answered": sum(q["status"] == "answered" for q in xs),
                        "outstanding": sum(q["status"] != "answered" for q in xs)}
    return {"all": tally(qs), "rungs": {r["id"]: tally(by("rung", r["id"])) for r in d["rungs"]},
            "areas": {a["id"]: tally(by("area", a["id"])) for a in d["areas"]},
            "work": {k: sum(q["work"] == k and q["status"] != "answered" for q in qs) for k in WORK}}


def markdown(d):
    c = counts(d)
    a = c["all"]
    areas = {x["id"]: x for x in d["areas"]}
    rungs = {x["id"]: x for x in d["rungs"]}
    ids = {q["id"] for q in d["questions"]}
    link = lambda s: f"[{s[0]}]({s[1]})"
    out = ["# Open questions in aging", "",
           f"Generated from [`questions/questions.json`](questions/questions.json) by `tools/build_questions.py`, as of {d['asOf']}.", "",
           d["note"], "",
           f"**{a['outstanding']} of {a['total']} questions are outstanding**: {a['open']} open, {a['partial']} partly answered, {a['answered']} answered.", "",
           f"## The goal: {d['goal']['title'].lower()}", "", d["goal"]["summary"] + " Sources: " + "; ".join(link(s) for s in d["goal"]["sources"]) + ".", "",
           "## The ladder", "", "Each question feeds one step. A step is reached when its test is met. None has been reached yet.", "",
           "| Step | Test | Outstanding | Partly answered | Answered |", "|---|---|---|---|---|"]
    for r in d["rungs"]:
        t = c["rungs"][r["id"]]
        out.append(f"| {r['n']}. {r['title']} | {r['test']} | {t['outstanding']} | {t['partial']} | {t['answered']} |")
    out += ["", "## By area", "",
            "The seven SENS damage classes ([de Grey et al. 2002](https://doi.org/10.1111/j.1749-6632.2002.tb02115.x)), then four areas they do not cover. "
            "Hallmarks are from [López-Otín et al. 2023](https://doi.org/10.1016/j.cell.2022.11.001).", "",
            "| Area | SENS | Hallmarks | Outstanding | Answered |", "|---|---|---|---|---|"]
    for x in d["areas"]:
        t = c["areas"][x["id"]]
        out.append(f"| [{x['title']}](#{x['id']}) | {x['sens'] or '–'} | {', '.join(x['hallmarks']) or '–'} | {t['outstanding']} | {t['answered']} |")
    out += ["", "Outstanding questions by the work they need: " + ", ".join(f"{WORK[k].lower()} {n}" for k, n in c["work"].items()) + ".", ""]
    for x in d["areas"]:
        out += [f'<a id="{x["id"]}"></a>', "", f"## {x['title']}" + (f" ({x['sens']})" if x["sens"] else ""), "", x["summary"], ""]
        for q in [q for q in d["questions"] if q["area"] == x["id"]]:
            needs = ", ".join(f"`{n}`" for n in q["needs"] if n in ids)
            out += [f"### `{q['id']}`: {q['question']}", "",
                    f"**{STATUS[q['status']]}** as of {q['statusAsOf']} · evidence: {EVIDENCE[q['evidence']].lower()} · step {rungs[q['rung']]['n']} ({rungs[q['rung']]['title'].lower()}) · {WORK[q['work']].lower()}"
                    + (f" · bench block `{q['bench']}`" if q.get("bench") else ""), "",
                    f"- **Why it matters:** {q['why']}", f"- **Where it stands:** {q['statusNote']}", f"- **What would settle it:** {q['settledBy']}"]
            if needs:
                out.append(f"- **Needs first:** {needs}")
            out += ["- **Sources:** " + "; ".join(link(s) for s in q["sources"]), ""]
    out += ["## Changing this list", "",
            "Open a pull request that edits `questions/questions.json` and runs `python3 -I tools/build_questions.py`. "
            "A status change needs a new `statusAsOf` and a source that supports it, and the pull request should say why. "
            "A new question needs a source, a test for what would settle it, and a step on the ladder. Research, not medical advice.", ""]
    return "\n".join(out)


def readme_block(d):
    c = counts(d)
    a = c["all"]
    lines = [START, f"- **{a['outstanding']} of {a['total']} questions outstanding** ({a['open']} open, {a['partial']} partly answered, {a['answered']} answered), as of {d['asOf']}."]
    for r in d["rungs"]:
        t = c["rungs"][r["id"]]
        lines.append(f"  - Step {r['n']}, {r['title'].lower()}: {t['outstanding']} outstanding of {t['total']}")
    lines += [f"- {c['work']['data'] + c['work']['bench']} outstanding questions can be worked on with public data and computation.", "- Full list: [QUESTIONS.md](QUESTIONS.md)", END]
    return "\n".join(lines)


def main(check):
    d = json.loads(SRC.read_text())
    errors = validate(d)
    if errors:
        print("questions/questions.json is invalid:\n  " + "\n  ".join(errors), file=sys.stderr)
        return 1
    md = markdown(d)
    readme = (ROOT / "README.md").read_text()
    if START not in readme or END not in readme:
        print(f"README.md has no {START} … {END} block", file=sys.stderr)
        return 1
    new_readme = readme[:readme.index(START)] + readme_block(d) + readme[readme.index(END) + len(END):]
    out = {ROOT / "QUESTIONS.md": md + "\n", ROOT / "README.md": new_readme}
    stale = [p.name for p, text in out.items() if not p.exists() or p.read_text() != text]
    if check:
        if stale:
            print("out of date, run python3 -I tools/build_questions.py: " + ", ".join(stale), file=sys.stderr)
            return 1
        print(f"ok: {len(d['questions'])} questions")
        return 0
    for p, text in out.items():
        p.write_text(text)
    print(f"wrote {', '.join(p.name for p in out)}: {counts(d)['all']}")
    return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv[1:]))
