#!/usr/bin/env python3
"""Build the pinned snapshot for senescence-cross-study from GEO GSE63577 (Marthandan et al. 2016).

    pip install xlrd==2.0.1 pandas==2.3.3        (the supplementary file is an old-format .xls)
    python3 -I scripts/snapshot_marthandan.py [--raw DIR]

Five fibroblast strains (BJ, HFF, MRC-5, WI-38, IMR-90), each young and replicatively senescent, three
replicates each, sequenced at the Jena Centre for Systems Biology of Ageing. It is a different lab,
protocol and sequencer from GSE130727, which is the point: senescence-cross-study trains on GSE130727 and
is scored here. Writes data/marthandan2016/counts.csv.gz and samples.csv and the SOURCES.json entry.
Genes: HGNC protein-coding with an Ensembl id and a mean CPM of at least 1 over the young samples.
"""
import argparse, csv, gzip, hashlib, io, json, pathlib, sys, tempfile, urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "marthandan2016"
RAW_URL = "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE63nnn/GSE63577/suppl/GSE63577_counts_rpkm_exvivo_jenage_data.xls.gz"
RAW_SHA = "48b525e052a5cb17f157b875cb466cc9603b706ef6e94358e83079ef84ca5375"
HGNC_URL = "https://storage.googleapis.com/public-download-files/hgnc/tsv/tsv/hgnc_complete_set.txt"
MIN_CONTROL_CPM = 1.0

# model id: (cell line, tissue, column prefix of the young samples, of the senescent samples, GSMs young, GSMs senescent)
MODELS = {
    "jena-bj-rs": ("BJ", "foreskin", ["BJ_Y1", "BJ_Y2", "BJ_Y3"], ["BJ_OLD_1", "BJ_OLD_2", "BJ_OLD_3"],
                   ["GSM1553088", "GSM1553089", "GSM1553090"], ["GSM1553091", "GSM1553092", "GSM1553093"]),
    "jena-hff-rs": ("HFF", "foreskin", ["HFF_PD16_1", "HFF_PD16_2", "HFF_PD16_3"], ["HFF_PD74_1", "HFF_PD74_2", "HFF_PD74_3"],
                    ["GSM1553094", "GSM1553095", "GSM1553096"], ["GSM1553097", "GSM1553098", "GSM1553099"]),
    "jena-imr90-rs": ("IMR-90", "lung", ["IMR90_Y1", "IMR90_Y2", "IMR90_Y3"], ["IMR90_O1", "IMR90_O2", "IMR90_O3"],
                      ["GSM1553100", "GSM1553101", "GSM1553102"], ["GSM1553103", "GSM1553104", "GSM1553105"]),
    "jena-mrc5-rs": ("MRC-5", "lung", ["MRC_5_PD32_1", "MRC_5_PD32_2", "MRC_5_PD32_3"], ["MRC_5_PD72_1", "MRC_5_PD72_2", "MRC_5_PD72_3"],
                     ["GSM1553082", "GSM1553083", "GSM1553084"], ["GSM1553085", "GSM1553086", "GSM1553087"]),
    "jena-wi38-rs": ("WI-38", "lung", ["WI_38_Y1", "WI_38_Y2", "WI_38_Y3"], ["WI_38_O1", "WI_38_O2", "WI_38_O3"],
                     ["GSM1553106", "GSM1553107", "GSM1553108"], ["GSM1553109", "GSM1553110", "GSM1553111"]),
}


def fetch(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "open-aging-bench-snapshot"})
    with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)


def protein_coding_ids(hgnc_path):
    with open(hgnc_path, newline="", encoding="utf-8") as f:
        return {r["ensembl_gene_id"]: r["symbol"] for r in csv.DictReader(f, delimiter="\t")
                if r["locus_group"] == "protein-coding gene" and r["ensembl_gene_id"]}


def main():
    import pandas as pd  # snapshot-only dependency, with xlrd
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw")
    a = ap.parse_args()
    raw = pathlib.Path(a.raw or tempfile.mkdtemp(prefix="marthandan-"))
    raw.mkdir(parents=True, exist_ok=True)
    xls, hgnc = raw / "GSE63577_counts_rpkm_exvivo_jenage_data.xls.gz", raw / "hgnc_complete_set.txt"
    if not xls.exists():
        fetch(RAW_URL, xls)
    if hashlib.sha256(xls.read_bytes()).hexdigest() != RAW_SHA:
        sys.exit(f"{xls.name} does not match the pinned sha256")
    if not hgnc.exists():
        fetch(HGNC_URL, hgnc)
    hgnc_sha = hashlib.sha256(hgnc.read_bytes()).hexdigest()

    df = pd.read_excel(io.BytesIO(gzip.decompress(xls.read_bytes())), sheet_name="counts", engine="xlrd")
    df.columns = [str(c).strip() for c in df.columns]
    cols = {}  # GSM -> (column, model, role)
    for model, (_, _, young, old, gy, go) in MODELS.items():
        for c, g in zip(young, gy):
            cols[g] = (c, model, "control")
        for c, g in zip(old, go):
            cols[g] = (c, model, "senescent")
    gsms = sorted(cols)
    lib = {g: int(df[cols[g][0]].sum()) for g in gsms}
    coding = protein_coding_ids(hgnc)
    young = [g for g in gsms if cols[g][2] == "control"]
    keep = []
    for i, gene in enumerate(df["ensembl_gene_id"]):
        if gene in coding and sum(int(df[cols[g][0]].iat[i]) / lib[g] * 1e6 for g in young) / len(young) >= MIN_CONTROL_CPM:
            keep.append(i)

    OUT.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["ensembl", "symbol", *gsms])
    for i in keep:
        gene = df["ensembl_gene_id"].iat[i]
        w.writerow([gene, coding[gene], *(int(df[cols[g][0]].iat[i]) for g in gsms)])
    counts_bytes = gzip.compress(buf.getvalue().encode(), mtime=0)
    (OUT / "counts.csv.gz").write_bytes(counts_bytes)

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["gsm", "title", "model", "role", "batch", "cell_line", "cell_type", "tissue", "inducer", "library_size"])
    for g in gsms:
        col, model, role = cols[g]
        line, tissue = MODELS[model][0], MODELS[model][1]
        w.writerow([g, col, model, role, "a", line, "fibroblast", tissue, "replicative-exhaustion", lib[g]])
    samples_bytes = buf.getvalue().encode()
    (OUT / "samples.csv").write_bytes(samples_bytes)

    src_path = ROOT / "data" / "SOURCES.json"
    sources = json.loads(src_path.read_text())
    sources["marthandan2016-senescence"] = {
        "file": "data/marthandan2016/counts.csv.gz",
        "samples": "data/marthandan2016/samples.csv",
        "title": "GSE63577, Marthandan et al. 2016: RNA-seq of young and replicatively senescent BJ, HFF, MRC-5, WI-38 and IMR-90 fibroblasts (JenAge)",
        "page": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE63577",
        "paper": "https://doi.org/10.1371/journal.pone.0154531",
        "url": RAW_URL,
        "rawSha256": RAW_SHA,
        "annotation": HGNC_URL,
        "annotationSha256": hgnc_sha,
        "license": "NCBI places no restrictions on the use or distribution of GEO data (https://www.ncbi.nlm.nih.gov/home/about/policies/); "
                   "cite Marthandan et al., PLoS One 11(5):e0154531 (2016). HGNC symbols are CC0.",
        "retrieved": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "genes": len(keep),
        "geneFilter": f"HGNC protein-coding with an Ensembl id, mean CPM >= {MIN_CONTROL_CPM:g} over the {len(young)} young samples",
        "sha256": hashlib.sha256(counts_bytes).hexdigest(),
        "samplesSha256": hashlib.sha256(samples_bytes).hexdigest(),
    }
    src_path.write_text(json.dumps(sources, indent=2) + "\n")
    print(f"{len(keep)} genes x {len(gsms)} samples -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
