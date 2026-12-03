"""Build the GSE146575 stage-transfer and held-out combination pilots (requires pyBigWig)."""
import argparse
import csv
import gzip
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import pyBigWig


def gene_panel(path):
    # One canonical interval per coding gene: longest autosomal RefSeq NM transcript.
    genes = {}
    with gzip.open(path, "rt") as file:
        for row in csv.reader(file, delimiter="\t"):
            _, transcript, chrom, _, start, end = row[:6]
            if not transcript.startswith("NM_") or chrom not in AUTOSOMES:
                continue
            start, end = int(start), int(end)
            candidate = (end - start, chrom, start, end)
            genes[row[12]] = max(candidate, genes.get(row[12], candidate))
    ordered = sorted(genes, key=lambda name: hashlib.sha256(name.encode()).digest())
    return {name: genes[name][1:] for name in ordered[:256]}


AUTOSOMES = {f"chr{i}" for i in range(1, 23)}


def expression(raw, sample, genes):
    signal = np.zeros(len(genes))
    for strand in ("pos", "neg"):
        files = list(raw.glob(f"{sample}_*tbp1{strand}.ucsc.bigWig"))
        if len(files) != 1:
            raise ValueError(f"expected one {strand} coverage file for {sample}")
        with pyBigWig.open(str(files[0])) as bw:
            for i, (chrom, start, end) in enumerate(genes.values()):
                total = bw.stats(chrom, start, end, type="sum", exact=True)[0]
                signal[i] += abs(total or 0) / (end - start)
    return np.log1p(signal)


def prepare(raw, output):
    genes = gene_panel(raw / "refGene.txt.gz")
    rows, deltas, ids = [], [], []
    for stage in range(3):
        first = 4395604 + stage * 4
        control = expression(raw, f"GSM{first}", genes)
        for offset in range(1, 4):
            sample = f"GSM{first + offset}"
            ids.append(sample)
            rows.append([int(offset in (1, 3)), int(offset in (2, 3)), stage, *control])
            deltas.append(expression(raw, sample, genes) - control)
    ix = pd.Index(ids, name="id")
    x = pd.DataFrame(rows, index=ix, columns=["epz", "rapamycin", "stage", *genes])
    y = pd.DataFrame(deltas, index=ix, columns=list(genes))
    splits = {"aging-transfer": x.stage == 2, "split-comparison": (x.epz == 1) & (x.rapamycin == 1)}
    for track, test in splits.items():
        public = output / track / "public"
        referee = output / track / "referee"
        public.mkdir(parents=True, exist_ok=True)
        referee.mkdir(parents=True, exist_ok=True)
        x.loc[~test].to_csv(public / "train-x.csv")
        y.loc[~test].to_csv(public / "train-y.csv")
        x.loc[test].to_csv(public / "test-x.csv")
        y.loc[test].to_csv(referee / "truth.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    prepare(args.raw, args.output)
