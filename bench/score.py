"""Score a sandbox output against the pinned data. Trusted code, outside the sandbox."""
import csv, hashlib, json, math, statistics

from bench.data import fold_change, kind_of, load_mx, load_response, table_root, training_models


def pearson(a, b):
    """Pearson correlation; 0 when either side is constant (a constant prediction carries no information)."""
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    da, db = [x - ma for x in a], [y - mb for y in b]
    va, vb = sum(x * x for x in da), sum(y * y for y in db)
    if va <= 1e-24 or vb <= 1e-24:
        return 0.0
    return sum(x * y for x, y in zip(da, db)) / math.sqrt(va * vb)


def score_response(t, output):
    """Mean over folds of the Pearson correlation, across genes, between the predicted and the measured fold
    change of the held-out model. Also reports "residual": the same correlation after subtracting the mean
    fold change of that fold's training models from both sides, i.e. what a method gets right beyond the
    average senescence response (the mean-shift baseline scores 0 on it)."""
    snap = load_response(t)
    origins = output.get("origins") if isinstance(output, dict) else None
    if not isinstance(origins, dict) or sorted(origins) != sorted(t["folds"]):
        raise ValueError("output does not cover exactly the task's folds")
    n = len(snap["genes"])
    truth = {m: fold_change(snap, m) for m in sorted({s["model"] for s in snap["samples"]})}  # every model: folds and training
    per, resid = {}, {}
    for fold in t["folds"]:
        pred = origins[fold]["forecast"]
        if not isinstance(pred, list) or len(pred) != n or not all(isinstance(x, (int, float)) and math.isfinite(x) for x in pred):
            raise ValueError(f"prediction for {fold} is not {n} finite numbers")
        tr = training_models(snap, fold, t)
        mu = [sum(v) / len(tr) for v in zip(*(truth[m] for m in tr))]
        per[fold] = round(pearson(pred, truth[fold]), 6)
        rp = [p - m for p, m in zip(pred, mu)]
        # below 1e-4 everywhere is the mean shift itself plus rounding: no information beyond the average response
        resid[fold] = 0.0 if max(abs(x) for x in rp) < 1e-4 else round(pearson(rp, [y - m for y, m in zip(truth[fold], mu)]), 6)
    k = len(t["folds"])
    full = round(sum(per.values()) / k, 6)
    res = round(sum(resid.values()) / k, 6)
    if t["metric"]["name"] == "mean_pearson_residual":  # ranked on the part beyond the average response
        return {"score": res, "perOrigin": resid, "cells": n * k, "residual": res, "residualPerFold": resid,
                "pearson": full, "pearsonPerFold": per}
    return {"score": full, "perOrigin": per, "cells": n * k, "residual": res, "residualPerFold": resid}


def score(t, output):
    if kind_of(t) == "response":
        return score_response(t, output)
    return score_mx(t, output)


def score_mx(t, output):
    """Returns {"score", "perOrigin", "cells"} or, for a prospective task whose target year is not in the
    snapshot yet, {"score": None, "pending": True}. Raises ValueError on malformed output."""
    if t.get("format") == "table":
        return score_table(t, output)
    mx, _ = load_mx(t)
    a0, a1 = t["inputAges"]
    s0, s1 = t["scoredAges"]
    floor = t["metric"]["floor"]
    origins = output.get("origins") if isinstance(output, dict) else None
    if not isinstance(origins, dict) or sorted(origins) != sorted(str(o) for o in t["origins"]):
        raise ValueError("output does not cover exactly the task's origins")
    per, total, n_total, pending = {}, 0.0, 0, False
    for origin in t["origins"]:
        fc = origins[str(origin)]["forecast"]
        err, n = 0.0, 0
        for (geo, sex), by_year in mx.items():
            rows = fc[f"{geo}|{sex}"]
            for h in range(t["horizon"]):
                truth = by_year.get(origin + 1 + h)
                if truth is None or all(math.isnan(v) for v in truth):
                    pending = True
                    continue
                for age in range(s0, s1 + 1):
                    m = truth[age - a0]
                    if math.isnan(m):
                        continue
                    err += abs(math.log(max(rows[h][age - a0], floor)) - math.log(max(m, floor)))
                    n += 1
        per[str(origin)] = round(err / n, 6) if n else None
        total += err
        n_total += n
    if t["kind"] == "prospective" and (pending or not n_total):
        return {"score": None, "pending": True, "perOrigin": per, "cells": 0}
    if not n_total:
        raise ValueError("no scored cells: the snapshot has no data for the scored years")
    return {"score": round(total / n_total, 6), "perOrigin": per, "cells": n_total}


def score_table(t, output):
    """Mean or median absolute error between the prediction and referee/truth.csv. Lower is better."""
    cols = t["target"]
    ids, got, values = output.get("ids"), output.get("columns"), output.get("values")
    if got != cols or not isinstance(ids, list) or not isinstance(values, list):
        raise ValueError("output does not carry the task's target columns")
    truth = {}
    with (table_root(t) / "referee" / "truth.csv").open(newline="") as handle:
        for row in csv.DictReader(handle):
            truth[row["id"]] = [float(row[c]) for c in cols]
    if sorted(map(str, ids)) != sorted(truth):
        raise ValueError("output ids do not match the held-out rows")
    err = []
    for donor, row in zip(ids, values):
        if not isinstance(row, list) or len(row) != len(cols):
            raise ValueError("a prediction row has the wrong number of columns")
        for pred, actual in zip(row, truth[str(donor)]):
            pred = float(pred)
            if not math.isfinite(pred):
                raise ValueError("a prediction is not finite")
            err.append(abs(pred - actual))
    if not err:
        raise ValueError("no scored cells")
    agg = t["metric"].get("aggregation", "mean")
    if agg == "balanced_error":
        if len(cols) != 1:
            raise ValueError("balanced error needs one target column")
        labels, called = [], []
        for donor, row in zip(ids, values):
            labels.append(1 if truth[str(donor)][0] >= 0.5 else 0)
            called.append(1 if float(row[0]) >= 0.5 else 0)
        positives, negatives = sum(labels), len(labels) - sum(labels)
        if not positives or not negatives:
            raise ValueError("balanced error needs both classes in the held-out rows")
        missed = sum(1 for label, call in zip(labels, called) if label == 1 and call == 0) / positives
        false = sum(1 for label, call in zip(labels, called) if label == 0 and call == 1) / negatives
        value, cells = 0.5 * (missed + false), len(labels)
    elif agg == "mean":
        value, cells = sum(err) / len(err), len(err)
    elif agg == "median":
        value, cells = statistics.median(err), len(err)
    else:
        raise ValueError(f"unknown aggregation {agg}")
    return {"score": round(float(value), 6), "perOrigin": {}, "cells": cells}


def forecast_sha(output):
    if "origins" in output:
        payload = {k: v["forecast"] for k, v in output["origins"].items()}
    else:
        payload = {"ids": output["ids"], "columns": output["columns"], "values": output["values"]}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
