#!/usr/bin/env python3
"""Build the pinned snapshot for lysosomal-storage-response from GEO GSE106928 (Samarani et al. 2018).

    python3 -I scripts/snapshot_samarani.py [--raw DIR]

Primary skin fibroblasts from three healthy people (F1, L37, L40) grown for 14 days with or without
88 mM sucrose. Human cells cannot digest sucrose, so it accumulates in lysosomes ("sucrosomes"), a simple
model of the indigestible lysosomal material LysoSENS is about; the loaded cells stop dividing.
Samarani M. et al., FASEB J. 32(10):5685-5702 (2018), doi:10.1096/fj.201701512RR.

Two deposited CPM tables. From the first (all three donors, 14 days) every sample is used. From the second
(donor L40 only) the 2-day experiment and the 14-day arm with sucrose plus beta-glucosidase inhibitors
(GEO: "sucrose+AMP+DNM") are used, with that table's own controls; its 14-day sucrose samples are the
same libraries as in the first table and are not repeated.

Values are stored as CPM with a library size of 1e6. Gene symbols (2017) are mapped to Ensembl ids with
the HGNC table: approved protein-coding symbols, then unambiguous previous symbols. Genes: mean CPM of at
least 1 over the untreated samples. Writes data/samarani2018/ and the SOURCES.json entry.
"""
import argparse, csv, gzip, hashlib, io, json, pathlib, sys, tempfile, urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "samarani2018"
BASE = "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE106nnn/GSE106928/suppl/"
FILES = {"GSE106928_CPM_TABLE_14d_3lines.txt.gz": "2db699a4946b7d8a5956eed3271dc8e7b68dab5420f44307c42d217de057b65b",
         "GSE106928_CPM_TABLE_L40.txt.gz": "950666cbc0eac8c93a863c44a608468339ba8d489d72c320c46f6a9258b928ea"}
HGNC_URL = "https://storage.googleapis.com/public-download-files/hgnc/tsv/tsv/hgnc_complete_set.txt"
MIN_CPM = 1.0
# (table, column, sample id, model, role, batch, donor, inducer, days)
SAMPLES = []
for donor, reps in (("F1", 2), ("L37", 2), ("L40", 3)):
    for r in range(1, reps + 1):
        SAMPLES.append(("GSE106928_CPM_TABLE_14d_3lines.txt.gz", f"Rep{r}_ctr_{donor}", f"{donor}_ctr_14d_r{r}", f"{donor.lower()}-sucrose-14d", "control", "a", donor, "sucrose", 14))
    for r in range(1, reps + 1):
        SAMPLES.append(("GSE106928_CPM_TABLE_14d_3lines.txt.gz", f"Rep{r}_sucr_{donor}", f"{donor}_sucr_14d_r{r}", f"{donor.lower()}-sucrose-14d", "treated", "a", donor, "sucrose", 14))
for r in (1, 2, 3):
    SAMPLES.append(("GSE106928_CPM_TABLE_L40.txt.gz", f"Rep{r}_ctr_2d", f"L40_ctr_2d_r{r}", "l40-sucrose-2d", "control", "a", "L40", "sucrose", 2))
for r in (1, 2, 3):
    SAMPLES.append(("GSE106928_CPM_TABLE_L40.txt.gz", f"Rep{r}_sucr_2d", f"L40_sucr_2d_r{r}", "l40-sucrose-2d", "treated", "a", "L40", "sucrose", 2))
for r in (1, 2, 3):
    SAMPLES.append(("GSE106928_CPM_TABLE_L40.txt.gz", f"Rep{r}_ctr_14d", f"L40b_ctr_14d_r{r}", "l40-sucrose-inhibitors-14d", "control", "b", "L40", "sucrose+gba-inhibitors", 14))
for r in (1, 2, 3):
    SAMPLES.append(("GSE106928_CPM_TABLE_L40.txt.gz", f"Rep{r}_inib_14d", f"L40b_inib_14d_r{r}", "l40-sucrose-inhibitors-14d", "treated", "b", "L40", "sucrose+gba-inhibitors", 14))


def fetch(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "open-aging-bench-snapshot"})
    with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw")
    a = ap.parse_args()
    raw = pathlib.Path(a.raw or tempfile.mkdtemp(prefix="samarani-"))
    raw.mkdir(parents=True, exist_ok=True)
    tables = {}
    for name, sha in FILES.items():
        p = raw / name
        if not p.exists():
            fetch(BASE + name, p)
        if hashlib.sha256(p.read_bytes()).hexdigest() != sha:
            sys.exit(f"{name} does not match the pinned sha256")
        rows = [l.split("\t") for l in gzip.decompress(p.read_bytes()).decode().splitlines()]
        head = rows[4]  # condition, replicate, subject, time, then the column names
        if head[0] != "gene":  # the L40 table's name row has no first-column label
            head = ["gene"] + head
        start = 5
        tables[name] = ({h: i for i, h in enumerate(head)}, {r[0]: r for r in rows[start:]})
    hgnc = raw / "hgnc_complete_set.txt"
    if not hgnc.exists():
        fetch(HGNC_URL, hgnc)
    hgnc_sha = hashlib.sha256(hgnc.read_bytes()).hexdigest()
    approved, previous = {}, {}
    with open(hgnc, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["locus_group"] != "protein-coding gene" or not r["ensembl_gene_id"]:
                continue
            approved[r["symbol"]] = (r["ensembl_gene_id"], r["symbol"])
            for p in r["prev_symbol"].strip('"').split("|"):
                if p:
                    previous.setdefault(p, set()).add((r["ensembl_gene_id"], r["symbol"]))

    common = set.intersection(*(set(t[1]) for t in tables.values()))
    value = lambda s, g: float(tables[s[0]][1][g][tables[s[0]][0][s[1]]])
    controls = [s for s in SAMPLES if s[4] == "control"]
    mapped = {}
    for g in sorted(common):
        hit = approved.get(g) or (next(iter(previous[g])) if len(previous.get(g, ())) == 1 else None)
        if hit and sum(value(s, g) for s in controls) / len(controls) >= MIN_CPM:
            mapped.setdefault(hit, []).append(g)
    keep = sorted((ens, sym, gs[0]) for (ens, sym), gs in mapped.items() if len(gs) == 1)

    OUT.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["ensembl", "symbol", *(s[2] for s in SAMPLES)])
    for ens, sym, g in keep:
        w.writerow([ens, sym, *(f"{value(s, g):.3f}" for s in SAMPLES)])
    counts_bytes = gzip.compress(buf.getvalue().encode(), mtime=0)
    (OUT / "counts.csv.gz").write_bytes(counts_bytes)

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["gsm", "title", "model", "role", "batch", "cell_line", "cell_type", "tissue", "inducer", "dose", "library_size"])
    for table, colname, sid, model, role, batch, donor, inducer, days in SAMPLES:
        w.writerow([sid, f"{table.split('_TABLE_')[1].split('.')[0]}:{colname}", model, role, batch, donor, "fibroblast", "skin", inducer, days, 1000000])
    samples_bytes = buf.getvalue().encode()
    (OUT / "samples.csv").write_bytes(samples_bytes)

    src_path = ROOT / "data" / "SOURCES.json"
    sources = json.loads(src_path.read_text())
    sources["samarani2018-sucrose"] = {
        "file": "data/samarani2018/counts.csv.gz",
        "samples": "data/samarani2018/samples.csv",
        "title": "GSE106928, Samarani et al. 2018: RNA-seq of three healthy donors' skin fibroblasts loaded with sucrose (lysosomal storage) for 2 or 14 days",
        "page": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE106928",
        "paper": "https://doi.org/10.1096/fj.201701512RR",
        "url": BASE,
        "rawSha256": FILES,
        "annotation": HGNC_URL,
        "annotationSha256": hgnc_sha,
        "license": "NCBI places no restrictions on the use or distribution of GEO data (https://www.ncbi.nlm.nih.gov/home/about/policies/); "
                   "cite Samarani et al., FASEB J. 32(10):5685-5702 (2018). HGNC symbols are CC0.",
        "retrieved": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "genes": len(keep),
        "geneFilter": f"HGNC protein-coding (approved or unambiguous previous symbol), mean CPM >= {MIN_CPM:g} over the {len(controls)} untreated samples",
        "values": "deposited CPM; library_size 1e6",
        "sha256": hashlib.sha256(counts_bytes).hexdigest(),
        "samplesSha256": hashlib.sha256(samples_bytes).hexdigest(),
    }
    src_path.write_text(json.dumps(sources, indent=2) + "\n")
    print(f"{len(keep)} genes x {len(SAMPLES)} samples -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
