"""Prepare a local whole-blood methylation transfer pilot from two GEO series matrices."""
import argparse
import csv
import gzip
from pathlib import Path

import numpy as np
import pandas as pd


def cohort(path):
    meta = {}
    probes = {}
    with gzip.open(path, "rt") as file:
        for row in csv.reader(file, delimiter="\t"):
            if not row:
                continue
            if row[0] == "!Sample_characteristics_ch1":
                name = row[1].split(": ", 1)[0]
                meta[name] = [s.split(": ", 1)[-1] for s in row[1:]]
            elif row[0] == "!Sample_geo_accession":
                ids = row[1:]
            elif row[0] == "ID_REF" and row[1:] != ids:
                raise ValueError("sample order differs between metadata and beta matrix")
            elif row[0].startswith("cg"):
                probes[row[0]] = pd.to_numeric(row[1:], errors="coerce")
    features = pd.DataFrame(probes, index=pd.Index(ids, name="id"))
    ages = pd.DataFrame({"age_years": [float(v.split()[0]) for v in meta["age"]]}, index=features.index)
    keep = np.array(meta["tissue"]) == ("whole blood" if "diseasestatus" in meta else "blood")
    if "diseasestatus" in meta:
        keep &= (np.array(meta["diseasestatus"]) == "1; control") & (np.array(meta["used_in_analysis"]) == "yes")
    return features.loc[keep], ages.loc[keep]


def prepare(raw, output):
    train, ages = cohort(raw / "GSE41037_series_matrix.txt.gz")
    test, labels = cohort(raw / "GSE20236_series_matrix.txt.gz")
    # Rank using the training cohort alone. Use shared platform probes and train-only imputation.
    pool = train.columns.intersection(test.columns)
    train = train[pool].replace([np.inf, -np.inf], np.nan)
    panel = train.corrwith(ages.age_years).abs().dropna().sort_values(ascending=False, kind="stable").head(32).index
    median = train[panel].median()
    public = output / "public"
    private = output / "referee"
    public.mkdir(parents=True, exist_ok=True)
    private.mkdir(parents=True, exist_ok=True)
    train[panel].fillna(median).to_csv(public / "train-x.csv")
    test[panel].fillna(median).to_csv(public / "test-x.csv")
    ages.to_csv(public / "train-y.csv")
    labels.to_csv(private / "truth.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    prepare(args.raw, args.output)
