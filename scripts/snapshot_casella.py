#!/usr/bin/env python3
"""Build the pinned snapshot for the senescence-transfer task from GEO GSE130727 (Casella et al. 2019).

    python3 -I scripts/snapshot_casella.py [--raw DIR]

Downloads the series' raw archive (pinned by sha256 below) and the HGNC gene table, keeps the
protein-coding genes that are expressed in the control samples, and writes:

    data/casella2019/counts.csv.gz   ensembl,symbol,<one column of raw read counts per GSM>
    data/casella2019/samples.csv     one row per sample: which senescence model it belongs to, control
                                     or senescent, batch, cell line, cell type, tissue, inducer, and the
                                     library size over all 57,773 genes (for CPM)

and updates the entry in data/SOURCES.json. The sample table is curated here from the GEO titles and
characteristics; it is the only hand-written part. Re-running gives byte-identical files as long as the
HGNC table has not changed (its sha256 is recorded too).

The gene filter uses control samples only, so which genes are scored does not depend on any
senescent sample.
"""
import argparse, csv, gzip, hashlib, io, json, math, pathlib, tarfile, tempfile, urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "casella2019"
RAW_URL = "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE130nnn/GSE130727/suppl/GSE130727_RAW.tar"
RAW_SHA = "8ac887c26ac9b9ef4e07304a7060e9d744c351e10b54b5271efdba66ea4019bd"
HGNC_URL = "https://storage.googleapis.com/public-download-files/hgnc/tsv/tsv/hgnc_complete_set.txt"
MIN_CONTROL_CPM = 1.0  # mean CPM over all control samples

# Senescence models: (model id, cell line, cell type, tissue, inducer). Every model's senescent samples are
# compared with the matched controls of the same batch.
MODELS = {
    "haec-ir": ("HAEC", "endothelial", "aorta", "ionizing-radiation"),
    "huvec-ir": ("HUVEC", "endothelial", "umbilical-vein", "ionizing-radiation"),
    "imr90-ir": ("IMR-90", "fibroblast", "lung", "ionizing-radiation"),
    "imr90-rs": ("IMR-90", "fibroblast", "lung", "replicative-exhaustion"),
    "wi38-dox": ("WI-38", "fibroblast", "lung", "doxorubicin"),
    "wi38-ras": ("WI-38", "fibroblast", "lung", "oncogenic-ras"),
    "wi38-ir": ("WI-38", "fibroblast", "lung", "ionizing-radiation"),
    "wi38-rs": ("WI-38", "fibroblast", "lung", "replicative-exhaustion"),
}
# GSM -> (title, [(model, role, batch)]). The IMR-90 PDL15 controls serve both IMR-90 models.
SAMPLES = {
    "GSM3752521": ("HAEC IR- 1", [("haec-ir", "control", "a")]),
    "GSM3752522": ("HAEC IR- 2", [("haec-ir", "control", "a")]),
    "GSM3752523": ("HAEC IR+ 1", [("haec-ir", "senescent", "a")]),
    "GSM3752524": ("HAEC IR+ 2", [("haec-ir", "senescent", "a")]),
    "GSM3752525": ("HAEC IR+ 3", [("haec-ir", "senescent", "a")]),
    "GSM3752526": ("HUVEC IR- 1", [("huvec-ir", "control", "a")]),
    "GSM3752527": ("HUVEC IR- 2", [("huvec-ir", "control", "a")]),
    "GSM3752528": ("HUVEC IR- 3", [("huvec-ir", "control", "a")]),
    "GSM3752529": ("HUVEC IR+ 1", [("huvec-ir", "senescent", "a")]),
    "GSM3752530": ("HUVEC IR+ 2", [("huvec-ir", "senescent", "a")]),
    "GSM3752531": ("HUVEC IR+ 3", [("huvec-ir", "senescent", "a")]),
    "GSM3752532": ("IMR-90 PDL15 1", [("imr90-ir", "control", "a"), ("imr90-rs", "control", "a")]),
    "GSM3752533": ("IMR-90 PDL15 2", [("imr90-ir", "control", "a"), ("imr90-rs", "control", "a")]),
    "GSM3752534": ("IMR-90 IR+ 1", [("imr90-ir", "senescent", "a")]),
    "GSM3752535": ("IMR-90 IR+ 2", [("imr90-ir", "senescent", "a")]),
    "GSM3752536": ("IMR-90 PDL52 1", [("imr90-rs", "senescent", "a")]),
    "GSM3752537": ("IMR-90 PDL52 2", [("imr90-rs", "senescent", "a")]),
    "GSM3752538": ("WI-38 Dox- 1", [("wi38-dox", "control", "a")]),
    "GSM3752539": ("WI-38 Dox- 2", [("wi38-dox", "control", "a")]),
    "GSM3752540": ("WI-38 Dox+ 1", [("wi38-dox", "senescent", "a")]),
    "GSM3752541": ("WI-38 Dox+ 2", [("wi38-dox", "senescent", "a")]),
    "GSM3752542": ("WI-38 EV 1", [("wi38-ras", "control", "a")]),
    "GSM3752543": ("WI-38 EV 2", [("wi38-ras", "control", "a")]),
    "GSM3752544": ("WI-38 HRAS(G12v) 1", [("wi38-ras", "senescent", "a")]),
    "GSM3752545": ("WI-38 HRAS(G12v) 2", [("wi38-ras", "senescent", "a")]),
    "GSM3752546": ("WI-38 Dox- 1 Repeat", [("wi38-dox", "control", "b")]),
    "GSM3752547": ("WI-38 Dox- 2 Repeat", [("wi38-dox", "control", "b")]),
    "GSM3752548": ("WI-38 Dox+ 1 Repeat", [("wi38-dox", "senescent", "b")]),
    "GSM3752549": ("WI-38 Dox+ 2 Repeat", [("wi38-dox", "senescent", "b")]),
    "GSM3752550": ("WI-38 IR- 1", [("wi38-ir", "control", "b")]),
    "GSM3752551": ("WI-38 IR- 2", [("wi38-ir", "control", "b")]),
    "GSM3752552": ("WI-38 IR+ 1", [("wi38-ir", "senescent", "b")]),
    "GSM3752553": ("WI-38 IR+ 2", [("wi38-ir", "senescent", "b")]),
    "GSM3752554": ("WI-38 Replicative Exhaustion 1", [("wi38-rs", "senescent", "b")]),
    "GSM3752555": ("WI-38 Replicative Exhaustion 2", [("wi38-rs", "senescent", "b")]),
    "GSM3752556": ("WI-38 Proliferating Control 1", [("wi38-rs", "control", "b")]),
    "GSM3752557": ("WI-38 Proliferating Control 2", [("wi38-rs", "control", "b")]),
}


def fetch(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "open-aging-bench-snapshot"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    return hashlib.sha256(pathlib.Path(dest).read_bytes()).hexdigest()


def read_counts(tar_path):
    counts, genes = {}, None
    with tarfile.open(tar_path) as tf:
        for m in tf.getmembers():
            gsm = m.name.split("_")[0]
            if gsm not in SAMPLES:
                raise SystemExit(f"unexpected file {m.name}")
            rows = gzip.decompress(tf.extractfile(m).read()).decode().splitlines()
            ids, vals = [], []
            for line in rows[1:]:
                g, c = line.split("\t")
                ids.append(g)
                vals.append(int(c))
            if genes is None:
                genes = ids
            elif ids != genes:
                raise SystemExit(f"{m.name}: gene list differs from the other samples")
            counts[gsm] = vals
    if set(counts) != set(SAMPLES):
        raise SystemExit(f"missing samples: {sorted(set(SAMPLES) - set(counts))}")
    return genes, counts


def protein_coding(hgnc_path):
    out = {}
    with open(hgnc_path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["locus_group"] == "protein-coding gene" and r["ensembl_gene_id"]:
                out[r["ensembl_gene_id"]] = r["symbol"]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", help="directory holding GSE130727_RAW.tar and hgnc_complete_set.txt (downloaded if absent)")
    a = ap.parse_args()
    raw = pathlib.Path(a.raw or tempfile.mkdtemp(prefix="casella-"))
    raw.mkdir(parents=True, exist_ok=True)
    tar_path, hgnc_path = raw / "GSE130727_RAW.tar", raw / "hgnc_complete_set.txt"
    if not tar_path.exists():
        fetch(RAW_URL, tar_path)
    if hashlib.sha256(tar_path.read_bytes()).hexdigest() != RAW_SHA:
        raise SystemExit("GSE130727_RAW.tar does not match the pinned sha256")
    if not hgnc_path.exists():
        fetch(HGNC_URL, hgnc_path)
    hgnc_sha = hashlib.sha256(hgnc_path.read_bytes()).hexdigest()

    genes, counts = read_counts(tar_path)
    gsms = sorted(SAMPLES)
    lib = {g: sum(counts[g]) for g in gsms}
    controls = [g for g in gsms if any(role == "control" for _, role, _ in SAMPLES[g][1])]
    coding = protein_coding(hgnc_path)
    keep = []
    for i, gene in enumerate(genes):
        if gene not in coding:
            continue
        mean_cpm = sum(counts[g][i] / lib[g] * 1e6 for g in controls) / len(controls)
        if mean_cpm >= MIN_CONTROL_CPM:
            keep.append(i)

    OUT.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["ensembl", "symbol", *gsms])
    for i in keep:
        w.writerow([genes[i], coding[genes[i]], *(counts[g][i] for g in gsms)])
    counts_bytes = gzip.compress(buf.getvalue().encode(), mtime=0)
    (OUT / "counts.csv.gz").write_bytes(counts_bytes)

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["gsm", "title", "model", "role", "batch", "cell_line", "cell_type", "tissue", "inducer", "library_size"])
    for g in gsms:
        title, uses = SAMPLES[g]
        for model, role, batch in uses:
            line, ctype, tissue, inducer = MODELS[model]
            w.writerow([g, title, model, role, batch, line, ctype, tissue, inducer, lib[g]])
    samples_bytes = buf.getvalue().encode()
    (OUT / "samples.csv").write_bytes(samples_bytes)

    src_path = ROOT / "data" / "SOURCES.json"
    sources = json.loads(src_path.read_text())
    sources["casella2019-senescence"] = {
        "file": "data/casella2019/counts.csv.gz",
        "samples": "data/casella2019/samples.csv",
        "title": "GSE130727, Casella et al. 2019: RNA-seq of eight models of cellular senescence and their controls "
                 "(WI-38, IMR-90, HUVEC, HAEC; ionizing radiation, replicative exhaustion, doxorubicin, oncogenic RAS)",
        "page": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE130727",
        "paper": "https://doi.org/10.1093/nar/gkz555",
        "url": RAW_URL,
        "rawSha256": RAW_SHA,
        "annotation": HGNC_URL,
        "annotationSha256": hgnc_sha,
        "license": "NCBI places no restrictions on the use or distribution of GEO data (https://www.ncbi.nlm.nih.gov/home/about/policies/); "
                   "cite Casella et al., Nucleic Acids Res. 47(14):7294-7305 (2019). HGNC symbols are CC0.",
        "retrieved": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "genes": len(keep),
        "geneFilter": f"HGNC protein-coding with an Ensembl id, mean CPM >= {MIN_CONTROL_CPM:g} over the {len(controls)} control samples",
        "sha256": hashlib.sha256(counts_bytes).hexdigest(),
        "samplesSha256": hashlib.sha256(samples_bytes).hexdigest(),
    }
    src_path.write_text(json.dumps(sources, indent=2) + "\n")
    print(f"{len(keep)} genes x {len(gsms)} samples -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
