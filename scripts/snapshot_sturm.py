#!/usr/bin/env python3
"""Build the pinned snapshot for mito-stress-response from GEO GSE179848 (the Cellular Lifespan Study).

    python3 -I scripts/snapshot_sturm.py [--raw DIR]

Primary human fibroblasts from three healthy donors (HC1, HC2, HC3) grown for months under two
chronic mitochondrial stresses, each sampled at the same days as an untreated culture of the same donor:

- oligomycin, 1 nM every passage: inhibits ATP synthase (complex V), the classic oxidative phosphorylation
  (OXPHOS) defect;
- mitoNUITs, mitochondrial nutrient uptake inhibitors: UK5099 (pyruvate carrier), etomoxir (CPT-1, fatty
  acids) and BPTES (glutaminase), which starve the TCA cycle and inhibit OXPHOS upstream of the
  respiratory chain.

Sturm et al., Sci. Data 9:751 (2022), doi:10.1038/s41597-022-01852-y (CC BY 4.0), and Commun. Biol. 6:22
(2023), doi:10.1038/s42003-022-04303-x. Each treated sample is paired with the control sample of the same
donor grown the same number of days (every pair matches exactly); pairs after day 125 are left out so the
response is to the stress, not to the end of replicative lifespan.

Sample ids S<n> are the GEO sample descriptions Sample_<n>. Uses the authors' gene-level counts (tximport, length-scaled TPM counts, keyed by gene symbol). Symbols
are mapped to Ensembl ids with the HGNC table (current approved symbols only). Writes
data/sturm2022/counts.csv.gz and samples.csv and the SOURCES.json entry. Genes: HGNC protein-coding with
a mean CPM of at least 1 over the control samples used.
"""
import argparse, csv, gzip, hashlib, io, json, pathlib, sys, tempfile, urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "sturm2022"
COUNTS_URL = "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE179nnn/GSE179848/suppl/GSE179848_txi_gene_count_lengthScaledTPM.csv.gz"
COUNTS_SHA = "2d997f50b9b6344e4df9e988e6fd5ed2f483ad64605a8a178b32deadc1a9c3ef"
HGNC_URL = "https://storage.googleapis.com/public-download-files/hgnc/tsv/tsv/hgnc_complete_set.txt"
MIN_CONTROL_CPM = 1.0

# Day-matched pairs, (rnaseq sample id of the treated culture, of the same-day control), from the GEO
# sample characteristics (cell_line, treatments, days_grown_udays, rnaseq_sampleid; study part 2, 21% O2;
# controls: HC1 and HC2 replicate line 1, HC3 replicate line 0). Day = days grown.
PAIRS = {
    ("HC1", "oligomycin"): [(21, 151, 21), (37, 152, 22), (53, 153, 23), (68, 154, 24), (83, 155, 25), (115, 156, 27)],
    ("HC1", "mitonuits"): [(21, 101, 21), (37, 102, 22), (53, 103, 23), (68, 104, 24), (83, 105, 25), (98, 106, 26)],
    ("HC2", "oligomycin"): [(22, 157, 32), (38, 158, 33), (53, 159, 34), (68, 160, 35), (83, 161, 36), (115, 162, 38)],
    ("HC2", "mitonuits"): [(22, 111, 32), (38, 112, 33), (53, 113, 34), (68, 114, 35), (83, 115, 36), (98, 116, 37), (115, 117, 38)],
    ("HC3", "oligomycin"): [(22, 167, 43), (39, 168, 44), (85, 169, 47)],
    ("HC3", "mitonuits"): [(22, 119, 43), (39, 120, 44), (55, 121, 45), (70, 122, 46)],
}
DONORS = {"HC1": "breast", "HC2": "breast", "HC3": "foreskin"}  # biopsy site, from the GEO cell_type


def fetch(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "open-aging-bench-snapshot"})
    with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw")
    a = ap.parse_args()
    raw = pathlib.Path(a.raw or tempfile.mkdtemp(prefix="sturm-"))
    raw.mkdir(parents=True, exist_ok=True)
    path, hgnc = raw / "GSE179848_txi_gene_count_lengthScaledTPM.csv.gz", raw / "hgnc_complete_set.txt"
    if not path.exists():
        fetch(COUNTS_URL, path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != COUNTS_SHA:
        sys.exit(f"{path.name} does not match the pinned sha256")
    if not hgnc.exists():
        fetch(HGNC_URL, hgnc)
    hgnc_sha = hashlib.sha256(hgnc.read_bytes()).hexdigest()
    with open(hgnc, newline="", encoding="utf-8") as f:
        sym2ens = {r["symbol"]: r["ensembl_gene_id"] for r in csv.DictReader(f, delimiter="\t")
                   if r["locus_group"] == "protein-coding gene" and r["ensembl_gene_id"]}

    rows = list(csv.reader(gzip.decompress(path.read_bytes()).decode().splitlines()))
    header = [h.replace("_lenscaleTPM", "") for h in rows[0][1:]]
    ids = sorted({str(t) for v in PAIRS.values() for _, t, c in v for t in (t, c)}, key=int)
    col = {sid: header.index(sid) for sid in ids}
    lib = {sid: sum(float(r[1 + col[sid]]) for r in rows[1:]) for sid in ids}
    controls = sorted({str(c) for v in PAIRS.values() for _, _, c in v}, key=int)
    keep = []
    for r in rows[1:]:
        ens = sym2ens.get(r[0])
        if ens and sum(float(r[1 + col[c]]) / lib[c] * 1e6 for c in controls) / len(controls) >= MIN_CONTROL_CPM:
            keep.append((ens, r[0], r))
    keep.sort()
    if len({e for e, _, _ in keep}) != len(keep):
        sys.exit("two symbols map to one Ensembl id")

    OUT.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["ensembl", "symbol", *(f"S{sid}" for sid in ids)])
    for ens, sym, r in keep:
        w.writerow([ens, sym, *(f"{float(r[1 + col[sid]]):.2f}" for sid in ids)])
    counts_bytes = gzip.compress(buf.getvalue().encode(), mtime=0)
    (OUT / "counts.csv.gz").write_bytes(counts_bytes)

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["gsm", "title", "model", "role", "batch", "cell_line", "cell_type", "tissue", "inducer", "library_size"])
    for (donor, stress), pairs in sorted(PAIRS.items()):
        model = f"{donor.lower()}-{stress}"
        for day, t, c in pairs:
            for sid, role in ((c, "control"), (t, "treated")):
                w.writerow([f"S{sid}", f"{donor} {stress if role == 'treated' else 'control'} day {day}", model, role, f"d{day:03d}",
                            donor, "fibroblast", DONORS[donor], stress, f"{lib[str(sid)]:.2f}"])
    samples_bytes = buf.getvalue().encode()
    (OUT / "samples.csv").write_bytes(samples_bytes)

    src_path = ROOT / "data" / "SOURCES.json"
    sources = json.loads(src_path.read_text())
    sources["sturm2022-mito"] = {
        "file": "data/sturm2022/counts.csv.gz",
        "samples": "data/sturm2022/samples.csv",
        "title": "GSE179848, Cellular Lifespan Study (Sturm et al.): primary human fibroblasts under chronic oligomycin or mitochondrial nutrient uptake inhibitors, with same-day untreated controls",
        "page": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE179848",
        "paper": "https://doi.org/10.1038/s41597-022-01852-y",
        "url": COUNTS_URL,
        "rawSha256": COUNTS_SHA,
        "annotation": HGNC_URL,
        "annotationSha256": hgnc_sha,
        "license": "NCBI places no restrictions on the use or distribution of GEO data (https://www.ncbi.nlm.nih.gov/home/about/policies/); "
                   "the data descriptor is CC BY 4.0. Cite Sturm et al., Sci. Data 9:751 (2022). HGNC symbols are CC0.",
        "retrieved": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "genes": len(keep),
        "geneFilter": f"HGNC protein-coding (approved symbol), mean CPM >= {MIN_CONTROL_CPM:g} over the {len(controls)} control samples",
        "sha256": hashlib.sha256(counts_bytes).hexdigest(),
        "samplesSha256": hashlib.sha256(samples_bytes).hexdigest(),
    }
    src_path.write_text(json.dumps(sources, indent=2) + "\n")
    print(f"{len(keep)} genes x {len(ids)} samples -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
