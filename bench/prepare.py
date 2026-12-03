"""Write the sandbox's inputs: for each forecast origin, the history up to and including that year, and
nothing later. Trusted code, outside the sandbox. The years being scored never enter the sandbox."""
import json, math, pathlib

from bench.data import load_mx, table_root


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


def write(t, directory):
    if t.get("format") == "table":
        return write_table(t, directory)
    d = pathlib.Path(directory)
    d.mkdir(parents=True, exist_ok=True)
    names = []
    for origin, payload in inputs(t):
        name = f"origin-{origin}.json"
        (d / name).write_text(json.dumps(payload, separators=(",", ":"), allow_nan=False))
        names.append(name)
    return names
