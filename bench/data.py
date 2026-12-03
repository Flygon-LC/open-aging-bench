"""Load a task and its pinned data. Trusted code: runs outside the sandbox only."""
import csv, gzip, hashlib, json, math, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def task(task_id):
    p = ROOT / "tasks" / task_id / "task.json"
    if not p.is_file():
        raise FileNotFoundError(f"no task {task_id!r}")
    return json.loads(p.read_text())


def source(name):
    return json.loads((ROOT / "data" / "SOURCES.json").read_text())[name]


def load_mx(t):
    """{(geo, sex): {year: [m_x for ages inputAges]}} for the task's countries and sexes; missing = nan."""
    src = source(t["data"])
    path = ROOT / src["file"]
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != src["sha256"]:
        raise ValueError(f"{src['file']} does not match the sha256 in data/SOURCES.json")
    a0, a1 = t["inputAges"]
    want = {(g, s) for g in t["countries"] for s in t["sexes"]}
    out = {}
    for r in csv.DictReader(gzip.decompress(raw).decode().splitlines()):
        key, age, year = (r["geo"], r["sex"]), int(r["age"]), int(r["year"])
        if key not in want or not a0 <= age <= a1 or year < t["firstYear"]:
            continue
        row = out.setdefault(key, {}).setdefault(year, [math.nan] * (a1 - a0 + 1))
        row[age - a0] = float(r["mx"]) if r["mx"] else math.nan
    missing = want - out.keys()
    if missing:
        raise ValueError(f"no data for {sorted(missing)}")
    return out, src


TABLE_FILES = ("public/train-x.csv", "public/train-y.csv", "public/test-x.csv", "referee/truth.csv")


def is_table(t):
    return t.get("format") == "table"


def table_root(t):
    return ROOT / "data" / t["data"]


def data_sha(t):
    """Hash the bytes the score depends on. Table tasks hash the public tables and the referee file."""
    if is_table(t):
        digest = hashlib.sha256()
        root = table_root(t)
        for name in TABLE_FILES:
            digest.update(name.encode())
            digest.update(b"\0")
            digest.update((root / name).read_bytes())
        return digest.hexdigest()
    return source(t["data"])["sha256"]
