"""Write the sandbox's inputs: for each forecast origin, the history up to and including that year, and
nothing later. Trusted code, outside the sandbox. The years being scored never enter the sandbox."""
import json, math, pathlib

from bench.data import load_mx, load_senolytics, senolytic_holdout


def senescent_inputs(t):
    """One split. Training rows carry labels. Scored rows do not."""
    rows, features, _ = load_senolytics(t)
    train = [{"id": r["id"], "x": r["x"], "y": r["y"]} for r in rows if not senolytic_holdout(r["id"])]
    score = [{"id": r["id"], "x": r["x"]} for r in rows if senolytic_holdout(r["id"])]
    payload = {"task": t["id"], "origin": 0, "horizon": 1, "features": features, "train": train, "score": score}
    return [(0, payload)]


def inputs(t):
    """[(origin, payload)]. Mortality payloads carry series. The senolytic payload carries train and score."""
    if t["metric"]["name"] == "balanced_mae":
        return senescent_inputs(t)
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


def write(t, directory):
    d = pathlib.Path(directory)
    d.mkdir(parents=True, exist_ok=True)
    names = []
    for origin, payload in inputs(t):
        name = f"origin-{origin}.json"
        (d / name).write_text(json.dumps(payload, separators=(",", ":"), allow_nan=False))
        names.append(name)
    return names
