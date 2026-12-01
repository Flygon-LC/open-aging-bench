"""Score a sandbox output against the pinned data. Trusted code, outside the sandbox."""
import json, math

from bench.data import load_mx, load_senolytics, senolytic_holdout


def score_balanced(t, output):
    """Balanced mean absolute error of probabilities against the held-out 0/1 labels. Lower is better."""
    rows, _, _ = load_senolytics(t)
    hold = {r["id"]: r["y"] for r in rows if senolytic_holdout(r["id"])}
    origins = output.get("origins") if isinstance(output, dict) else None
    if not isinstance(origins, dict) or sorted(origins) != sorted(str(o) for o in t["origins"]):
        raise ValueError("output does not cover exactly the task's origins")
    fc = origins["0"]["forecast"]
    if set(fc) != set(hold):
        raise ValueError("forecast does not cover exactly the scored compounds")
    pos, neg = [], []
    for i, y in hold.items():
        p = fc[i]
        if isinstance(p, bool) or not isinstance(p, (int, float)) or not math.isfinite(p) or not 0 <= p <= 1:
            raise ValueError("a scored forecast is not a probability in [0, 1]")
        (pos if y == 1 else neg).append(abs(float(p) - y))
    if not pos or not neg:
        raise ValueError("the scored split has no positive or no negative label")
    bal = 0.5 * (sum(pos) / len(pos) + sum(neg) / len(neg))
    return {"score": round(bal, 6), "perOrigin": {"0": round(bal, 6)}, "cells": len(hold)}


def score(t, output):
    """Returns {"score", "perOrigin", "cells"} or, for a prospective task whose target year is not in the
    snapshot yet, {"score": None, "pending": True}. Raises ValueError on malformed output."""
    if t["metric"]["name"] == "balanced_mae":
        return score_balanced(t, output)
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


def forecast_sha(output):
    import hashlib
    return hashlib.sha256(json.dumps({k: v["forecast"] for k, v in output["origins"].items()}, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()
