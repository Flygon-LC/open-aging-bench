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
    if not isinstance(t["data"], str):  # several pinned sources: hash their pins together
        return hashlib.sha256("|".join(f"{n}:{source(n)['sha256']}:{source(n).get('samplesSha256', '')}"
                                       for n in t["data"]).encode()).hexdigest()
    return source(t["data"])["sha256"]


def kind_of(t):
    """'forecast' (death-rate tasks: forecast(history, horizon)) or 'response' (expression-response tasks:
    predict(train, target)). Tasks without a "type" are forecast tasks."""
    return t.get("type", "forecast")


def entry_of(t):
    return "predict" if kind_of(t) == "response" else "forecast"


def sources_of(t):
    return [t["data"]] if isinstance(t["data"], str) else list(t["data"])


def _read_source(name):
    src = source(name)
    raw = (ROOT / src["file"]).read_bytes()
    meta = (ROOT / src["samples"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != src["sha256"]:
        raise ValueError(f"{src['file']} does not match the sha256 in data/SOURCES.json")
    if hashlib.sha256(meta).hexdigest() != src["samplesSha256"]:
        raise ValueError(f"{src['samples']} does not match the sha256 in data/SOURCES.json")
    samples = list(csv.DictReader(meta.decode().splitlines()))
    lib = {s["gsm"]: float(s["library_size"]) for s in samples}
    rows = list(csv.reader(gzip.decompress(raw).decode().splitlines()))
    gsms = rows[0][2:]
    genes = {r[0]: (r[1], [round(math.log2(float(c) / lib[g] * 1e6 + 1), 4) for g, c in zip(gsms, r[2:])]) for r in rows[1:]}
    return [r[0] for r in rows[1:]], gsms, genes, samples


def load_response(t):
    """The pinned expression snapshot(s) of a response task:
    {"genes": [ensembl], "symbols": [symbol], "log2cpm": {gsm: [log2(CPM + 1) per gene]},
     "samples": [{gsm, study, model, role, batch, cell_line, cell_type, tissue, inducer}]}.
    CPM uses each sample's library size over all genes in its original file. With several sources the
    genes are those present in every source, in the first source's order."""
    names = sources_of(t)
    read = [_read_source(n) for n in names]
    common = set(read[0][0])
    for order, _, _, _ in read[1:]:
        common &= set(order)
    genes = [g for g in read[0][0] if g in common]
    cols, samples = {}, []
    keys = ("gsm", "model", "role", "batch", "cell_line", "cell_type", "tissue", "inducer")
    for name, (_, gsms, by_gene, meta) in zip(names, read):
        idx = {g: i for i, g in enumerate(gsms)}
        for g in gsms:
            if g in cols:
                raise ValueError(f"sample {g} appears in two sources")
            cols[g] = [by_gene[x][1][idx[g]] for x in genes]
        # "dose" is optional (e.g. a mutant mtDNA fraction); it is only present where the sample table has it
        samples += [{**{k: s[k] for k in keys}, "study": name, **({"dose": float(s["dose"]) if s["dose"] else None} if "dose" in s else {})}
                    for s in meta]
    return {"genes": genes, "symbols": [read[0][2][g][0] for g in genes], "log2cpm": cols, "samples": samples}


def controls_of(snap, model):
    return {s["gsm"] for s in snap["samples"] if s["model"] == model and s["role"] == "control"}


def training_models(snap, held_out, t=None):
    """Every model except the held-out one and any model that shares a control sample with it (shared
    controls would put the held-out model's control noise into a training fold change). A task may
    restrict training to some studies ("trainOn": [source names]), so it is scored on a lab it never saw."""
    only = set((t or {}).get("trainOn") or [])
    models = sorted({s["model"] for s in snap["samples"] if not only or s["study"] in only})
    same = (t or {}).get("holdOutSame") or []  # e.g. ["cell_line"]: leave out every model of the held-out donor
    if same:
        desc = {s["model"]: s for s in snap["samples"]}
        models = [m for m in models if m == held_out or all(desc[m][k] != desc[held_out][k] for k in same)]
    if (t or {}).get("trainBeforeDose"):  # time folds: only earlier time points (and models without a time)
        dose = {s["model"]: s.get("dose") for s in snap["samples"]}
        models = [m for m in models if m == held_out or dose[m] is None or dose[m] < dose[held_out]]
    if (t or {}).get("allowSharedControls"):  # one reference for every model (e.g. a wild-type line)
        return [m for m in models if m != held_out]
    c = controls_of(snap, held_out)
    return [m for m in models if m != held_out and not (controls_of(snap, m) & c)]


def fold_change(snap, model):
    """Mean log2(CPM + 1) of the model's perturbed samples (senescent or treated) minus that of its matched
    controls, per batch, averaged over batches. This is the truth a response task scores against."""
    out = None
    batches = sorted({s["batch"] for s in snap["samples"] if s["model"] == model})
    for b in batches:
        rows = [s for s in snap["samples"] if s["model"] == model and s["batch"] == b]
        mean = lambda role: [sum(v) / len(v) for v in zip(*(snap["log2cpm"][s["gsm"]] for s in rows if s["role"] == role))]
        pert = [sum(v) / len(v) for v in zip(*(snap["log2cpm"][s["gsm"]] for s in rows if s["role"] != "control"))]
        d = [x - y for x, y in zip(pert, mean("control"))]
        out = d if out is None else [a + x for a, x in zip(out, d)]
    return [x / len(batches) for x in out]
