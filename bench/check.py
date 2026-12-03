"""The checker, identical locally and in CI: lint, prepare past-only inputs, run the submission in the
sandbox, score it, and write a verdict.

    python3 -I tools/check.py submissions/<task>/<slug>.py [--out verdict.json] [--sandbox docker|local]
                             [--forecast-out forecast.json]

Verdicts: "new-best" (beats the best recorded score by the task's margin), "scored" (valid, not a record),
"locked" (prospective task: forecast recorded, scored once the target year is published), "rejected"
(with a reason the contributor can act on) and "fault" (the checker itself failed; re-run it).

--sandbox docker (CI's default) runs the submission in the oab-runner image with --network none, a
read-only root, no capabilities, a memory and pid cap, as nobody, with only the inputs mounted.
--sandbox local runs it as a plain subprocess with CPU and memory limits but NO network isolation:
fine for your own code on your own machine, never for someone else's.
"""
import argparse, json, os, pathlib, re, shutil, subprocess, sys, tempfile

from bench import data, lint, prepare, score

ROOT = data.ROOT
PATH_RE = re.compile(r"^submissions/([a-z0-9-]+)/([a-z0-9][a-z0-9-]{2,59})\.py$")
IMAGE = "oab-runner:1"
OK = {"new-best", "scored", "locked"}


def best(task_id, exclude=None, lower_is_better=True):
    """The best recorded score for a task (lowest, or highest when higher is better), from the ledger, or None."""
    d = ROOT / "results" / "ledger" / task_id
    scores = []
    for f in sorted(d.glob("*.json")) if d.is_dir() else []:
        e = json.loads(f.read_text())
        if e.get("slug") != exclude and isinstance(e.get("score"), (int, float)):
            scores.append((e["score"], e["slug"]))
    if not scores:
        return None
    return min(scores) if lower_is_better else max(scores, key=lambda x: x[0])


def needed(t, b):
    """The score a new best must reach, given the current best b (a number)."""
    rec, low = t["record"], t["metric"]["lowerIsBetter"]
    if "absoluteImprovement" in rec:
        return round(b - rec["absoluteImprovement"] if low else b + rec["absoluteImprovement"], 6)
    m = rec.get("relativeImprovement", 0)
    return round(b * (1 - m) if low else b * (1 + m), 6)


def run_local(sub, in_dir, out_file, t):
    import resource

    def limits():
        mem = t["limits"]["memoryMB"] * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (mem * 2, mem * 2))  # address space: numpy maps more than it uses
        resource.setrlimit(resource.RLIMIT_CPU, (t["limits"]["seconds"], t["limits"]["seconds"] + 5))
        resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))
    env = {"PATH": "/usr/bin:/bin", "OMP_NUM_THREADS": "2", "OPENBLAS_NUM_THREADS": "2", "PYTHONHASHSEED": "0"}
    return subprocess.run([sys.executable, "-I", str(ROOT / "bench" / "sandbox.py"), str(sub), str(in_dir), str(out_file)],
                          env=env, cwd=tempfile.gettempdir(), preexec_fn=limits, capture_output=True, text=True,
                          timeout=t["limits"]["seconds"] + 30)


def run_docker(sub, in_dir, out_dir, t):
    mem = f"{t['limits']['memoryMB']}m"
    cmd = ["docker", "run", "--rm", "--network", "none", "--read-only", "--cap-drop", "ALL",
           "--security-opt", "no-new-privileges", "--pids-limit", "128", "--memory", mem, "--memory-swap", mem,
           "--cpus", "2", "--user", "65534:65534", "--tmpfs", "/tmp:rw,size=64m",
           "-e", "OMP_NUM_THREADS=2", "-e", "OPENBLAS_NUM_THREADS=2", "-e", "PYTHONHASHSEED=0",
           "-v", f"{sub}:/work/submission.py:ro", "-v", f"{ROOT / 'bench' / 'sandbox.py'}:/work/sandbox.py:ro",
           "-v", f"{in_dir}:/work/in:ro", "-v", f"{out_dir}:/work/out:rw",
           IMAGE, "python", "-I", "/work/sandbox.py", "/work/submission.py", "/work/in", "/work/out/forecast.json"]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=t["limits"]["seconds"] + 60)


def check(rel, sandbox="docker", forecast_out=None):
    m = PATH_RE.match(rel)
    if not m:
        return {"verdict": "rejected", "reason": "the file must be submissions/<task>/<slug>.py (slug: 3-60 of a-z, 0-9, -)"}
    task_id, slug = m.groups()
    try:
        t = data.task(task_id)
    except FileNotFoundError:
        return {"verdict": "rejected", "reason": f"there is no task {task_id}; see tasks/"}
    base = {"task": task_id, "slug": slug, "file": rel, "dataSha256": data.data_sha(t)}
    if t["status"] != "open":
        return {**base, "verdict": "rejected", "reason": f"task {task_id} is {t['status']}"}
    sub = ROOT / rel
    if not sub.is_file() or sub.is_symlink():
        return {**base, "verdict": "rejected", "reason": "the submission must be a regular file"}
    lr = lint.lint(sub, data.entry_of(t))
    if not lr["ok"]:
        return {**base, "verdict": "rejected", "reason": "lint: " + "; ".join(lr["errors"]), "lint": lr["errors"]}
    work = pathlib.Path(tempfile.mkdtemp(prefix="oab-"))
    try:
        in_dir, out_dir = work / "in", work / "out"
        prepare.write(t, in_dir)
        out_dir.mkdir()
        os.chmod(out_dir, 0o777)  # the container runs as nobody
        try:
            p = run_docker(sub.resolve(), in_dir, out_dir, t) if sandbox == "docker" else run_local(sub.resolve(), in_dir, out_dir / "forecast.json", t)
        except subprocess.TimeoutExpired:
            return {**base, "verdict": "rejected", "reason": f"took longer than the {t['limits']['seconds']} s limit"}
        if p.returncode != 0:
            msg = [l for l in p.stderr.splitlines() if l.startswith("SUBMISSION_ERROR:")]
            if msg:
                return {**base, "verdict": "rejected", "reason": msg[-1][len("SUBMISSION_ERROR: "):]}
            if p.returncode in (-9, 137, -24, 152):
                return {**base, "verdict": "rejected", "reason": "killed: over the memory or CPU limit"}
            return {**base, "verdict": "fault", "reason": f"sandbox exited {p.returncode}: " + p.stderr.strip()[-400:]}
        out = json.loads((out_dir / "forecast.json").read_text())
        if forecast_out:
            shutil.copy(out_dir / "forecast.json", forecast_out)
        try:
            s = score.score(t, out)
        except ValueError as e:
            return {**base, "verdict": "rejected", "reason": str(e)}
        seconds = float(out["seconds"]) if t.get("format") == "table" else sum(o["seconds"] for o in out["origins"].values())
        res = {**base, "forecastSha256": score.forecast_sha(out), "seconds": round(seconds, 2), **s}
        if s.get("pending"):
            return {**res, "verdict": "locked", "reason": f"forecast for {t.get('targetYear')} recorded; scored when Eurostat publishes it"}
        low = t["metric"]["lowerIsBetter"]
        b = best(task_id, exclude=slug, lower_is_better=low)
        if b is None or (s["score"] < needed(t, b[0]) if low else s["score"] > needed(t, b[0])):
            return {**res, "verdict": "new-best", "bestBefore": b and {"score": b[0], "slug": b[1]},
                    "reason": f"score {s['score']} beats the best recorded" + (f" ({b[0]}, {b[1]})" if b else " (none yet)")}
        return {**res, "verdict": "scored", "bestBefore": {"score": b[0], "slug": b[1]},
                "reason": f"score {s['score']}; the best is {b[0]} ({b[1]}) and a record needs {'below' if low else 'above'} {needed(t, b[0])}"}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("file")
    ap.add_argument("--out")
    ap.add_argument("--sandbox", choices=["docker", "local"], default=os.environ.get("OAB_SANDBOX", "docker"))
    ap.add_argument("--forecast-out")
    a = ap.parse_args()
    rel = os.path.relpath(os.path.abspath(a.file), ROOT)
    try:
        v = check(rel, a.sandbox, a.forecast_out)
    except Exception as e:  # a checker bug must still produce a verdict
        v = {"verdict": "fault", "reason": f"checker error: {type(e).__name__}: {e}"[:500]}
    txt = json.dumps(v, indent=2)
    if a.out:
        pathlib.Path(a.out).write_text(txt + "\n")
    print(txt)
    sys.exit(0 if v["verdict"] in OK else 1)


if __name__ == "__main__":
    main()
