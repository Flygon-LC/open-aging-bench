#!/usr/bin/env python3
"""Build the senescent-cell screen tables from the CC BY 4.0 Zenodo training file.

A compound is held out when int(sha256(name).hexdigest(), 16) % 4 == 0. Library and Source
are dropped: in this file they identify the label, so they are not features.
"""
import csv, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "senescent-cells-screen" / "source.csv"
OUT = ROOT / "data" / "senescent-cells-screen"
LEAK = {"senolytic", "Library", "Source"}


def held_out(name):
    return int(hashlib.sha256(name.encode()).hexdigest(), 16) % 4 == 0


def main():
    with SRC.open(newline="") as handle:
        rows = list(csv.DictReader(handle))
        fields = [c for c in rows[0].keys() if c not in LEAK and c != "Name"]
    if len({r["Name"] for r in rows}) != len(rows):
        raise SystemExit("compound names are not unique")
    train = [r for r in rows if not held_out(r["Name"])]
    test = [r for r in rows if held_out(r["Name"])]
    if sum(r["senolytic"] == "1" for r in test) < 5 or sum(r["senolytic"] == "1" for r in train) < 5:
        raise SystemExit("the split stranded a class")

    def write(path, header, body):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(body)

    write(OUT / "public" / "train-x.csv", ["id", *fields], [[r["Name"], *[r[c] for c in fields]] for r in train])
    write(OUT / "public" / "train-y.csv", ["id", "senolytic"], [[r["Name"], r["senolytic"]] for r in train])
    write(OUT / "public" / "test-x.csv", ["id", *fields], [[r["Name"], *[r[c] for c in fields]] for r in test])
    write(OUT / "referee" / "truth.csv", ["id", "senolytic"], [[r["Name"], r["senolytic"]] for r in test])
    print(f"train {len(train)} ({sum(r['senolytic']=='1' for r in train)} senolytic)")
    print(f"test {len(test)} ({sum(r['senolytic']=='1' for r in test)} senolytic)")


if __name__ == "__main__":
    main()
