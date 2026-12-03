"""Runs INSIDE the sandbox: imports one submission and asks it for forecasts.

    python -I bench/sandbox.py SUBMISSION.py INPUT_DIR OUTPUT.json

In CI the sandbox is a container with no network, a read-only file system, no secrets, a memory and
process cap, and only INPUT_DIR (the history up to each origin, never the scored years) mounted.
This file is the whole interface a submission sees:

    def forecast(history, horizon):
        history.years   numpy int array, ascending (firstYear .. origin)
        history.ages    numpy int array (0 .. 84)
        history.series  dict {(geo, sex): numpy float array, shape (n_years, n_ages)}: death rates m_x,
                        nan where Eurostat has no value
        history.origin  the last year in the history
        return          dict {(geo, sex): array-like, shape (horizon, n_ages)}: forecast m_x for the years
                        origin+1 .. origin+horizon, finite and > 0, for every key in history.series

The same history object is passed for every population at once, so multi-population (coherent) models
are possible. Randomness must be seeded inside forecast(): the same inputs must give the same outputs.

A table task mounts train-x.csv, train-y.csv and test-x.csv instead, and calls:

    def forecast(train_x, train_y, test_x):
        each argument is a pandas DataFrame indexed by id
        train_y holds the training labels
        return a DataFrame with test_x's index and train_y's columns, or an array of that shape

The scored labels are not in the sandbox.
"""
import importlib.util, json, math, pathlib, sys, time
from types import SimpleNamespace

import numpy as np
import pandas as pd


def load(path):
    spec = importlib.util.spec_from_file_location("submission", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not callable(getattr(mod, "forecast", None)):
        raise TypeError("the submission defines no forecast(history, horizon)")
    return mod


def history(payload):
    series = {}
    for k, rows in payload["series"].items():
        geo, sex = k.split("|")
        series[(geo, sex)] = np.array([[math.nan if v is None else v for v in row] for row in rows], dtype=float)
    return SimpleNamespace(years=np.array(payload["years"], dtype=int), ages=np.array(payload["ages"], dtype=int),
                           series=series, origin=payload["origin"])


def check(out, h, horizon):
    if not isinstance(out, dict):
        raise TypeError(f"forecast() returned {type(out).__name__}, expected a dict")
    want = set(h.series)
    if set(out) != want:
        miss, extra = sorted(want - set(out)), sorted(set(out) - want)
        raise ValueError(f"forecast() keys differ from history.series (missing {miss[:3]}, extra {extra[:3]})")
    clean = {}
    for k in sorted(want):
        a = np.asarray(out[k], dtype=float)
        if a.shape != (horizon, len(h.ages)):
            raise ValueError(f"forecast for {k} has shape {a.shape}, expected {(horizon, len(h.ages))}")
        if not np.all(np.isfinite(a)) or np.any(a <= 0):
            raise ValueError(f"forecast for {k} has values that are not finite and positive")
        clean["|".join(k)] = a.tolist()
    return clean


def run_table(mod, in_dir, out_file):
    def frame(name):
        df = pd.read_csv(pathlib.Path(in_dir) / name)
        if "id" not in df.columns:
            raise ValueError(f"{name} has no id column")
        if df["id"].duplicated().any():
            raise ValueError(f"{name} repeats an id")
        return df.set_index("id")

    train_x, train_y, test_x = frame("train-x.csv"), frame("train-y.csv"), frame("test-x.csv")
    if not train_x.index.equals(train_y.index):
        raise ValueError("train-x and train-y ids differ")
    t0 = time.monotonic()
    pred = mod.forecast(train_x, train_y, test_x)
    seconds = round(time.monotonic() - t0, 3)
    if isinstance(pred, pd.DataFrame):
        if list(pred.columns) != list(train_y.columns):
            raise ValueError(f"forecast columns {list(pred.columns)} differ from {list(train_y.columns)}")
        pred = pred.reindex(test_x.index)
        values = pred.to_numpy(dtype=float)
    else:
        values = np.asarray(pred, dtype=float)
    if values.shape != (len(test_x), train_y.shape[1]):
        raise ValueError(f"forecast has shape {values.shape}, expected {(len(test_x), train_y.shape[1])}")
    if not np.all(np.isfinite(values)):
        raise ValueError("forecast has values that are not finite")
    result = {"seconds": seconds, "ids": [str(i) for i in test_x.index], "columns": [str(c) for c in train_y.columns],
              "values": values.tolist()}
    pathlib.Path(out_file).write_text(json.dumps(result, separators=(",", ":")))


def main(sub, in_dir, out_file):
    if (pathlib.Path(in_dir) / "train-x.csv").is_file():
        run_table(load(sub), in_dir, out_file)
        return
    mod = load(sub)
    result = {"origins": {}}
    for f in sorted(pathlib.Path(in_dir).glob("origin-*.json")):
        payload = json.loads(f.read_text())
        h, horizon = history(payload), payload["horizon"]
        t0 = time.monotonic()
        out = mod.forecast(h, horizon)
        result["origins"][str(payload["origin"])] = {"seconds": round(time.monotonic() - t0, 3), "forecast": check(out, h, horizon)}
    pathlib.Path(out_file).write_text(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    try:
        main(*sys.argv[1:])
    except Exception as e:  # the message is the contributor's feedback; the traceback stays in the log
        import traceback
        traceback.print_exc()
        print(f"SUBMISSION_ERROR: {type(e).__name__}: {e}"[:600], file=sys.stderr)
        sys.exit(3)
