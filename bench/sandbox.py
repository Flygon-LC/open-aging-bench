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

The senescent-cells task uses the same function with a different history. Training rows include
labels. Scored rows do not:

    history.features   list of feature names, matching the columns of the x arrays
    history.ids_train  compound ids with labels
    history.x_train    float array (n_train, n_features)
    history.y_train    float array (n_train,) of 0 or 1
    history.ids_score  compound ids to predict; their labels are not here
    history.x_score    float array (n_score, n_features)
    return             {id: probability in [0, 1]} for every id in history.ids_score
"""
import importlib.util, json, math, pathlib, sys, time
from types import SimpleNamespace

import numpy as np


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


def senescent_history(payload):
    train, score = payload["train"], payload["score"]
    return SimpleNamespace(
        features=list(payload["features"]),
        ids_train=np.array([r["id"] for r in train]),
        x_train=np.array([r["x"] for r in train], dtype=float),
        y_train=np.array([r["y"] for r in train], dtype=float),
        ids_score=np.array([r["id"] for r in score]),
        x_score=np.array([r["x"] for r in score], dtype=float),
        origin=payload["origin"])


def check_senescent(out, payload):
    if not isinstance(out, dict):
        raise TypeError(f"forecast() returned {type(out).__name__}, expected a dict")
    want = [r["id"] for r in payload["score"]]
    if set(out) != set(want):
        raise ValueError("forecast() keys differ from the scored compounds")
    clean = {}
    for i in want:
        p = float(out[i])
        if not math.isfinite(p) or p < 0 or p > 1:
            raise ValueError("a scored forecast is not a probability in [0, 1]")
        clean[i] = p
    return clean


def main(sub, in_dir, out_file):
    mod = load(sub)
    result = {"origins": {}}
    for f in sorted(pathlib.Path(in_dir).glob("origin-*.json")):
        payload = json.loads(f.read_text())
        t0 = time.monotonic()
        if "train" in payload and "score" in payload:
            out = mod.forecast(senescent_history(payload), payload["horizon"])
            forecast = check_senescent(out, payload)
        else:
            h, horizon = history(payload), payload["horizon"]
            out = mod.forecast(h, horizon)
            forecast = check(out, h, horizon)
        result["origins"][str(payload["origin"])] = {"seconds": round(time.monotonic() - t0, 3), "forecast": forecast}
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
