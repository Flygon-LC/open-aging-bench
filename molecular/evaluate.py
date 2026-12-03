"""Offline scoring of numeric submissions. Run with --help for the CLI."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler


TRACKS = ("prospective", "aging-transfer", "split-comparison", "methylation-age")
PUBLIC = ("train-x.csv", "train-y.csv", "test-x.csv")


def matrix(path):
    with path.open(newline="") as file:
        header = next(csv.reader(file), [])
    if len(header) < 2 or header[0] != "id" or len(set(header)) != len(header) or "" in header:
        raise ValueError(f"{path}: expected id followed by unique named columns")
    frame = pd.read_csv(path, dtype={"id": str}, index_col="id", keep_default_na=False)
    if frame.empty or not frame.index.is_unique or "" in frame.index:
        raise ValueError(f"{path}: expected nonempty unique row IDs")
    frame = frame.astype(float)
    if not np.isfinite(frame.to_numpy()).all():
        raise ValueError(f"{path}: all values must be finite")
    return frame


def align(frame, rows, cols):
    if set(frame.index) != set(rows) or set(frame.columns) != set(cols):
        raise ValueError("row IDs or column names differ from the declared split")
    return frame.loc[rows, cols]


def inputs(folder, track):
    x, y, query = [matrix(folder / name) for name in PUBLIC]
    y = align(y, x.index, y.columns)
    query = align(query, query.index, x.columns)
    if not x.index.intersection(query.index).empty:
        raise ValueError("training and test IDs overlap")
    if track == "methylation-age":
        if list(y.columns) != ["age_years"]:
            raise ValueError("expected age_years")
    elif len(y.columns) < 2:
        raise ValueError("Pearson delta needs at least two genes")
    return x, y, query


def baseline(track, method, x, y, query):
    if method == "linear":
        scale = StandardScaler().fit(x)
        reg = Ridge(alpha=1.0).fit(scale.transform(x), y)
        values = reg.predict(scale.transform(query)).reshape(len(query), len(y.columns))
    else:
        typical = y.median() if track == "methylation-age" else y.mean()
        values = np.tile(typical, (len(query), 1))
    return pd.DataFrame(values, index=query.index, columns=y.columns)


def score(track, pred, truth):
    truth = align(truth, pred.index, pred.columns)
    if track == "methylation-age":
        return {"median_absolute_error_years": float(np.median(np.abs(truth - pred)))}
    rows = {}
    for key in pred.index:
        actual = truth.loc[key].to_numpy()
        guess = pred.loc[key].to_numpy()
        if np.ptp(actual) == 0:
            raise ValueError(f"{key}: constant reference delta, invalid scoring panel")
        rows[key] = float(np.corrcoef(actual, guess)[0, 1]) if np.ptp(guess) else 0.0
    return {"mean_pearson_delta": float(np.mean(list(rows.values()))), "by_condition": rows}


def deadline(folder):
    manifest = json.loads((folder / "round.json").read_text())
    for field in ("study", "outcome_source", "preprocessing", "model_cutoff", "closes"):
        if not isinstance(manifest.get(field), str) or not manifest[field].strip():
            raise ValueError(f"round.json requires {field}")
    close = datetime.fromisoformat(manifest["closes"].replace("Z", "+00:00"))
    if close.utcoffset() is None:
        raise ValueError("round closing time must include its UTC offset")
    return close


def commitment(track, folder, prediction, method):
    # Commit exact file bytes, including case order and displayed numeric precision.
    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()
    contents = {name: digest(folder / name) for name in PUBLIC}
    if track == "prospective":
        contents["round"] = digest(folder / "round.json")
    contents.update(track=track, method=method, prediction=digest(prediction), protocol=1)
    return hashlib.sha256(json.dumps(contents, sort_keys=True).encode()).hexdigest()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("track", choices=TRACKS)
    cli.add_argument("public", type=Path)
    commands = cli.add_subparsers(dest="cmd", required=True)
    base = commands.add_parser("baseline")
    base.add_argument("method", choices=("average", "linear"))
    base.add_argument("output", type=Path)
    ref = commands.add_parser("reference-age", help="apply the measured-data clock to a predicted beta matrix")
    ref.add_argument("betas", type=Path, help="sample-conditioned methylation fractions for the frozen panel")
    ref.add_argument("output", type=Path)
    for name in ("freeze", "score"):
        sub = commands.add_parser(name)
        sub.add_argument("prediction", type=Path)
        sub.add_argument("--method", required=True, help="model and immutable revision or baseline version")
        if name == "score":
            sub.add_argument("truth", type=Path)
            sub.add_argument("--digest", help="previously published forecast commitment")
    args = cli.parse_args()
    x, y, query = inputs(args.public, args.track)
    if args.cmd == "reference-age":
        if args.track != "methylation-age":
            cli.error("reference-age requires the methylation-age track")
        betas = align(matrix(args.betas), query.index, x.columns)
        if ((betas < 0) | (betas > 1)).any().any():
            cli.error("expected methylation beta fractions between zero and one")
        baseline(args.track, "linear", x, y, betas).to_csv(args.output)
        return
    if args.cmd == "baseline":
        baseline(args.track, args.method, x, y, query).to_csv(args.output)
        return
    if args.track == "prospective":
        close = deadline(args.public)
        now = datetime.now(timezone.utc)
        if args.cmd == "freeze" and now >= close:
            cli.error("round closed")
        if args.cmd == "score" and now < close:
            cli.error("round is still open")
    pred = align(matrix(args.prediction), query.index, y.columns)
    digest = commitment(args.track, args.public, args.prediction, args.method)
    result = {"track": args.track, "method": args.method, "sha256": digest, "cases": len(pred)}
    if args.cmd == "score":
        if args.track == "prospective" and not args.digest:
            cli.error("prospective scoring requires the published pre-release digest")
        if args.digest is not None and args.digest != digest:
            cli.error("forecast commitment mismatch")
        result.update(score(args.track, pred, matrix(args.truth)))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
