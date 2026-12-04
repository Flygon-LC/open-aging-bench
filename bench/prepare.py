"""Write the sandbox's inputs. Trusted code, outside the sandbox; the scored values never enter it.

Forecast tasks: for each forecast origin, the history up to and including that year, and nothing later.
Response tasks: for each held-out model (fold), every training model's samples and only the held-out
model's control samples and description. Its perturbed (senescent or treated) samples are never written."""
import json, math, pathlib

from bench.data import controls_of, kind_of, load_mx, load_response, table_root, training_models


def inputs(t):
    """[(origin, {"origin", "horizon", "ages", "years", "series": {"GEO|SEX": [[m_x by age] by year]}})]."""
    mx, _ = load_mx(t)
    a0, a1 = t["inputAges"]
    out = []
    for origin in t["origins"]:
        years = list(range(t["firstYear"], origin + 1))
        series = {}
        for (geo, sex), by_year in sorted(mx.items()):
            rows = [by_year.get(y, [math.nan] * (a1 - a0 + 1)) for y in years]
            series[f"{geo}|{sex}"] = [[None if math.isnan(v) else v for v in row] for row in rows]  # missing = null
        out.append((origin, {"task": t["id"], "origin": origin, "horizon": t["horizon"], "ages": list(range(a0, a1 + 1)),
                             "years": years, "series": series}))
    return out


def write_table(t, directory):
    """Copy the public tables only. The referee file stays outside the sandbox."""
    d = pathlib.Path(directory)
    d.mkdir(parents=True, exist_ok=True)
    names = []
    for name in ("train-x.csv", "train-y.csv", "test-x.csv"):
        (d / name).write_bytes((table_root(t) / "public" / name).read_bytes())
        names.append(name)
    return names


def response_inputs(t):
    """[(fold, payload)] for a response task, one per held-out model in t["folds"]."""
    snap = load_response(t)
    keys = ("study", "model", "cell_line", "cell_type", "tissue", "inducer", "dose")
    out = []
    for fold in t["folds"]:
        train_models = set(training_models(snap, fold, t))
        rows = [s for s in snap["samples"] if s["model"] in train_models]
        desc = next(s for s in snap["samples"] if s["model"] == fold)
        ctrl = [s["gsm"] for s in snap["samples"] if s["model"] == fold and s["role"] == "control"]  # sample-table order (time order)
        batch = {s["gsm"]: s["batch"] for s in snap["samples"] if s["model"] == fold}
        out.append((fold, {
            "task": t["id"], "fold": fold, "genes": snap["genes"], "symbols": snap["symbols"],
            "train": {"samples": rows, "log2cpm": [snap["log2cpm"][s["gsm"]] for s in rows]},
            "target": {**{k: desc[k] for k in keys if k in desc}, "controls": [{"gsm": g, "batch": batch[g]} for g in ctrl],
                       "control_log2cpm": [snap["log2cpm"][g] for g in ctrl]},
        }))
    return out


def write(t, directory):
    if t.get("format") == "table":
        return write_table(t, directory)
    d = pathlib.Path(directory)
    d.mkdir(parents=True, exist_ok=True)
    names = []
    if kind_of(t) == "response":
        for fold, payload in response_inputs(t):
            name = f"fold-{fold}.json"
            (d / name).write_text(json.dumps(payload, separators=(",", ":"), allow_nan=False))
            names.append(name)
        return names
    for origin, payload in inputs(t):
        name = f"origin-{origin}.json"
        (d / name).write_text(json.dumps(payload, separators=(",", ":"), allow_nan=False))
        names.append(name)
    return names
