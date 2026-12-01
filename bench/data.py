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


def data_sha(t):
    return source(t["data"])["sha256"]


SENOLYTIC_SKIP = {"Name", "senolytic", "Library", "Source", "SMILES"}


def senolytic_holdout(name):
    """True when this compound's label is scored and must stay out of the sandbox."""
    return hashlib.sha256(name.encode()).digest()[0] % 5 == 0


def load_senolytics(t):
    """Pinned compound rows sorted by name. Each row is {id, y, x}. y is 0 or 1."""
    src = source(t["data"])
    path = ROOT / src["file"]
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != src["sha256"]:
        raise ValueError(f"{src['file']} does not match the sha256 in data/SOURCES.json")
    reader = csv.DictReader(gzip.decompress(raw).decode().splitlines())
    features = [c for c in reader.fieldnames if c not in SENOLYTIC_SKIP]
    rows = []
    for r in reader:
        if r["senolytic"] not in ("0", "1"):
            raise ValueError(f"bad senolytic label for {r['Name']!r}")
        rows.append({"id": r["Name"], "y": int(r["senolytic"]), "x": [float(r[c]) for c in features]})
    rows.sort(key=lambda r: r["id"])
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("compound names are not unique")
    return rows, features, src
