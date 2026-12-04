#!/usr/bin/env python3
"""Build the pinned snapshot for senescence-onset (virtual human ladder rung 2) from GEO GSE226225.

    python3 -I scripts/snapshot_wechter.py [--raw DIR] [--pseudobulk CACHE.json]

Single-cell RNA-seq (10x) of WI-38 lung fibroblasts: an etoposide time course (50 uM; days 0 [DMSO],
1, 2, 4, 7 and 10) and, against a proliferating control (PDL 24), replicative senescence (PDL 57) and
10 Gy irradiation, two replicates each. Wechter N. et al., Aging (Albany NY) 15(8):2824-2851 (2023),
doi:10.18632/aging.204666.

Each sample's cells are summed into one pseudobulk profile (every cell the authors deposited). The
matrices are large (about 900 MB), so each one is downloaded, checked against its pinned sha256, summed
and deleted. --pseudobulk reads or writes a cache of the sums so the matrices need not be fetched twice.
Genes: HGNC protein-coding Ensembl ids with a mean CPM of at least 1 over the two control samples (day 0
and PDL 24). Writes data/wechter2023/ and the SOURCES.json entry.
"""
import argparse, csv, gzip, hashlib, io, json, pathlib, sys, tempfile, urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "wechter2023"
URL = "https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM7068nnn/{g}/suppl/{g}_{n}_{k}"
HGNC_URL = "https://storage.googleapis.com/public-download-files/hgnc/tsv/tsv/hgnc_complete_set.txt"
MIN_CPM = 1.0
# GSM, file stem, model, role, dose (days of etoposide; None for the endpoint models)
SAMPLES = [
    ("GSM7068361", "ETO_day_0", None, "control", None),
    ("GSM7068362", "ETO_day_1", "eto-d01", "treated", 1),
    ("GSM7068363", "ETO_day_2", "eto-d02", "treated", 2),
    ("GSM7068364", "ETO_day_4", "eto-d04", "treated", 4),
    ("GSM7068365", "ETO_day_7", "eto-d07", "treated", 7),
    ("GSM7068366", "ETO_day_10", "eto-d10", "treated", 10),
    ("GSM7068354", "CTRL_2", None, "control", None),
    ("GSM7068355", "RS_1", "rs-pdl57", "treated", None),
    ("GSM7068356", "RS_2", "rs-pdl57", "treated", None),
    ("GSM7068357", "IR_1", "ir-10gy", "treated", None),
    ("GSM7068358", "IR_2", "ir-10gy", "treated", None),
]


def fetch(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "open-aging-bench-snapshot"})
    with urllib.request.urlopen(req, timeout=600) as r, open(dest, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)


def pseudobulk(raw):
    out = {}
    for g, n, *_ in SAMPLES:
        shas = {}
        for k in ("features.tsv.gz", "barcodes.tsv.gz", "matrix.mtx.gz"):
            p = raw / f"{g}_{n}_{k}"
            if not p.exists():
                fetch(URL.format(g=g, n=n, k=k), p)
            shas[k] = hashlib.sha256(p.read_bytes()).hexdigest()
        feats = [l.split("\t")[:2] for l in gzip.decompress((raw / f"{g}_{n}_features.tsv.gz").read_bytes()).decode().splitlines()]
        sums, cells, header = [0] * len(feats), 0, True
        with gzip.open(raw / f"{g}_{n}_matrix.mtx.gz", "rt") as f:
            for line in f:
                if line[0] == "%":
                    continue
                if header:
                    cells, header = int(line.split()[1]), False
                    continue
                i, _, v = line.split()
                sums[int(i) - 1] += int(float(v))
        (raw / f"{g}_{n}_matrix.mtx.gz").unlink()
        out[g] = {"name": n, "cells": cells, "genes": [x[0] for x in feats], "symbols": [x[1] for x in feats], "sums": sums, "sha256": shas}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw")
    ap.add_argument("--pseudobulk")
    a = ap.parse_args()
    raw = pathlib.Path(a.raw or tempfile.mkdtemp(prefix="wechter-"))
    raw.mkdir(parents=True, exist_ok=True)
    cache = pathlib.Path(a.pseudobulk) if a.pseudobulk else None
    if cache and cache.exists():
        pb = json.loads(cache.read_text())
    else:
        pb = pseudobulk(raw)
        if cache:
            cache.write_text(json.dumps(pb))
    if set(pb) != {s[0] for s in SAMPLES}:
        sys.exit("the pseudobulk cache does not cover every sample")
    genes = pb[SAMPLES[0][0]]["genes"]
    if any(pb[g]["genes"] != genes for g in pb):
        sys.exit("feature lists differ between samples")
    hgnc = raw / "hgnc_complete_set.txt"
    if not hgnc.exists():
        fetch(HGNC_URL, hgnc)
    hgnc_sha = hashlib.sha256(hgnc.read_bytes()).hexdigest()
    with open(hgnc, newline="", encoding="utf-8") as f:
        coding = {r["ensembl_gene_id"]: r["symbol"] for r in csv.DictReader(f, delimiter="\t")
                  if r["locus_group"] == "protein-coding gene" and r["ensembl_gene_id"]}
    lib = {g: sum(pb[g]["sums"]) for g in pb}
    controls = [s[0] for s in SAMPLES if s[3] == "control"]
    keep = [i for i, e in enumerate(genes)
            if e in coding and sum(pb[c]["sums"][i] / lib[c] * 1e6 for c in controls) / len(controls) >= MIN_CPM]

    OUT.mkdir(parents=True, exist_ok=True)
    ids = [s[0] for s in SAMPLES]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["ensembl", "symbol", *ids])
    for i in keep:
        w.writerow([genes[i], coding[genes[i]], *(pb[g]["sums"][i] for g in ids)])
    counts_bytes = gzip.compress(buf.getvalue().encode(), mtime=0)
    (OUT / "counts.csv.gz").write_bytes(counts_bytes)

    rows = []
    for g, n, model, role, dose in SAMPLES:
        if role == "treated":
            ctrl = "GSM7068361" if model.startswith("eto") else "GSM7068354"
            rows.append((ctrl, model, "control", dose))
            rows.append((g, model, "treated", dose))
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["gsm", "title", "model", "role", "batch", "cell_line", "cell_type", "tissue", "inducer", "dose", "library_size"])
    seen = set()
    for g, model, role, dose in rows:
        key = (g, model)
        if key in seen:
            continue
        seen.add(key)
        inducer = {"eto": "etoposide", "rs-": "replicative-exhaustion", "ir-": "ionizing-radiation"}[model[:3]]
        w.writerow([g, f"{pb[g]['name']} ({pb[g]['cells']} cells)", model, role, "a", "WI-38", "fibroblast", "lung", inducer,
                    "" if dose is None else dose, lib[g]])
    samples_bytes = buf.getvalue().encode()
    (OUT / "samples.csv").write_bytes(samples_bytes)

    src_path = ROOT / "data" / "SOURCES.json"
    sources = json.loads(src_path.read_text())
    sources["wechter2023-sc"] = {
        "file": "data/wechter2023/counts.csv.gz",
        "samples": "data/wechter2023/samples.csv",
        "title": "GSE226225, Wechter et al. 2023: single-cell RNA-seq of WI-38 fibroblasts over 10 days of etoposide, and replicative and irradiation-induced senescence, summed per sample",
        "page": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE226225",
        "paper": "https://doi.org/10.18632/aging.204666",
        "url": "https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM7068nnn/",
        "rawSha256": {pb[g]["name"]: pb[g]["sha256"] for g in ids},
        "cells": {pb[g]["name"]: pb[g]["cells"] for g in ids},
        "annotation": HGNC_URL,
        "annotationSha256": hgnc_sha,
        "license": "NCBI places no restrictions on the use or distribution of GEO data (https://www.ncbi.nlm.nih.gov/home/about/policies/); "
                   "the paper is CC BY. Cite Wechter et al., Aging 15(8):2824-2851 (2023). HGNC symbols are CC0.",
        "retrieved": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "genes": len(keep),
        "geneFilter": f"HGNC protein-coding Ensembl ids, mean CPM >= {MIN_CPM:g} over the two control samples",
        "values": "pseudobulk: UMI counts summed over every deposited cell of a sample",
        "sha256": hashlib.sha256(counts_bytes).hexdigest(),
        "samplesSha256": hashlib.sha256(samples_bytes).hexdigest(),
    }
    src_path.write_text(json.dumps(sources, indent=2) + "\n")
    print(f"{len(keep)} genes x {len(ids)} samples -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
