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


def kind_of(t):
    """'forecast' (death-rate tasks: forecast(history, horizon)) or 'response' (expression-response tasks:
    predict(train, target)). Tasks without a "type" are forecast tasks."""
    return t.get("type", "forecast")


def entry_of(t):
    return "predict" if kind_of(t) == "response" else "forecast"


def load_response(t):
    """The pinned expression snapshot of a response task:
    {"genes": [ensembl], "symbols": [symbol], "log2cpm": {gsm: [log2(CPM + 1) per gene]},
     "samples": [{gsm, model, role, batch, cell_line, cell_type, tissue, inducer}]}.
    CPM uses each sample's library size over all genes in the original files."""
    src = source(t["data"])
    raw = (ROOT / src["file"]).read_bytes()
    meta = (ROOT / src["samples"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != src["sha256"]:
        raise ValueError(f"{src['file']} does not match the sha256 in data/SOURCES.json")
    if hashlib.sha256(meta).hexdigest() != src["samplesSha256"]:
        raise ValueError(f"{src['samples']} does not match the sha256 in data/SOURCES.json")
    samples = list(csv.DictReader(meta.decode().splitlines()))
    lib = {s["gsm"]: int(s["library_size"]) for s in samples}
    rows = list(csv.reader(gzip.decompress(raw).decode().splitlines()))
    gsms = rows[0][2:]
    genes, symbols, cols = [], [], {g: [] for g in gsms}
    for r in rows[1:]:
        genes.append(r[0])
        symbols.append(r[1])
        for g, c in zip(gsms, r[2:]):
            cols[g].append(round(math.log2(int(c) / lib[g] * 1e6 + 1), 4))
    keys = ("gsm", "model", "role", "batch", "cell_line", "cell_type", "tissue", "inducer")
    return {"genes": genes, "symbols": symbols, "log2cpm": cols, "samples": [{k: s[k] for k in keys} for s in samples]}


def controls_of(snap, model):
    return {s["gsm"] for s in snap["samples"] if s["model"] == model and s["role"] == "control"}


def training_models(snap, held_out):
    """Every model except the held-out one and any model that shares a control sample with it (shared
    controls would put the held-out model's control noise into a training fold change)."""
    models = sorted({s["model"] for s in snap["samples"]})
    c = controls_of(snap, held_out)
    return [m for m in models if m != held_out and not (controls_of(snap, m) & c)]


def fold_change(snap, model):
    """Mean log2(CPM + 1) of the model's senescent samples minus that of its matched controls, per batch,
    averaged over batches. This is the truth a response task scores against."""
    out = None
    batches = sorted({s["batch"] for s in snap["samples"] if s["model"] == model})
    for b in batches:
        rows = [s for s in snap["samples"] if s["model"] == model and s["batch"] == b]
        mean = lambda role: [sum(v) / len(v) for v in zip(*(snap["log2cpm"][s["gsm"]] for s in rows if s["role"] == role))]
        d = [x - y for x, y in zip(mean("senescent"), mean("control"))]
        out = d if out is None else [a + x for a, x in zip(out, d)]
    return [x / len(batches) for x in out]
