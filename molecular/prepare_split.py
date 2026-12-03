"""Apply an externally supplied condition-level split to harmonized matrices."""
import argparse
from pathlib import Path

import pandas as pd

from evaluate import align, matrix


def prepare(features, responses, membership, dest):
    x = matrix(features)
    y = matrix(responses)
    assignments = pd.read_csv(membership, dtype=str, keep_default_na=False)
    if list(assignments.columns) != ["id", "split"] or assignments.id.duplicated().any():
        raise ValueError("expected unique id,split rows")
    if set(assignments.split) != {"train", "test"} or set(assignments.id) != set(x.index):
        raise ValueError("membership must assign every case to train or test")
    y = align(y, x.index, y.columns)
    train = assignments.loc[assignments.split == "train", "id"]
    test = assignments.loc[assignments.split == "test", "id"]
    public, referee = dest / "public", dest / "referee"
    public.mkdir(parents=True, exist_ok=True)
    referee.mkdir(parents=True, exist_ok=True)
    x.loc[train].to_csv(public / "train-x.csv")
    x.loc[test].to_csv(public / "test-x.csv")
    y.loc[train].to_csv(public / "train-y.csv")
    y.loc[test].to_csv(referee / "truth.csv")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("features", "deltas", "membership", "output"):
        cli.add_argument(name, type=Path)
    args = cli.parse_args()
    prepare(args.features, args.deltas, args.membership, args.output)
