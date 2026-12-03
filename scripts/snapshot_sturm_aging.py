#!/usr/bin/env python3
"""Build the pinned snapshot for culture-aging-trajectory (virtual human ladder rung 2) from GEO GSE179848.

    python3 -I scripts/snapshot_sturm_aging.py [--raw DIR]

The Cellular Lifespan Study (Sturm et al., Sci. Data 9:751, 2022, CC BY 4.0) grew primary human
fibroblasts for months, sampling every ~2 weeks, until they stopped dividing. This snapshot takes the
untreated (control) time course of six lines: three healthy donors (HC1, HC2, HC3) and three donors with
SURF1 mutations, a nuclear-encoded complex IV assembly defect that causes Leigh syndrome (SURF1_1-3).
For each line, the "early" samples are its first three time points (about days 21-55) and the "late"
samples are its last two, when growth has nearly stopped. The task predicts the late-minus-early change.

Uses the same pinned file as scripts/snapshot_sturm.py (the authors' tximport length-scaled gene
counts). Sample ids S<n> are the GEO sample descriptions Sample_<n>. Genes: HGNC protein-coding (approved
symbol) with a mean CPM of at least 1 over the early samples. Writes data/sturm2022-aging/ and the
SOURCES.json entry.
"""
import argparse, csv, gzip, hashlib, io, json, pathlib, sys, tempfile, urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "sturm2022-aging"
COUNTS_URL = "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE179nnn/GSE179848/suppl/GSE179848_txi_gene_count_lengthScaledTPM.csv.gz"
COUNTS_SHA = "2d997f50b9b6344e4df9e988e6fd5ed2f483ad64605a8a178b32deadc1a9c3ef"
HGNC_URL = "https://storage.googleapis.com/public-download-files/hgnc/tsv/tsv/hgnc_complete_set.txt"
MIN_EARLY_CPM = 1.0

# line: (biopsy site, condition, [(day, sample id), ...] of the untreated 21% O2 culture used, in order),
# from the GEO characteristics (HC1/HC2: replicate line 1; others: replicate line 0; study part 2).
LINES = {
    "HC1": ("breast", "healthy", [(21, 21), (37, 22), (53, 23), (68, 24), (83, 25), (98, 26), (115, 27), (135, 28), (158, 29), (181, 30), (202, 31)]),
    "HC2": ("breast", "healthy", [(22, 32), (38, 33), (53, 34), (68, 35), (83, 36), (98, 37), (115, 38), (136, 39), (158, 40), (182, 41), (202, 42)]),
    "HC3": ("foreskin", "healthy", [(22, 43), (39, 44), (55, 45), (70, 46), (85, 47), (100, 48), (140, 49)]),
    "SURF1_1": ("forearm", "surf1", [(22, 1), (39, 2), (55, 3), (70, 4), (85, 5), (100, 6), (140, 7)]),
    "SURF1_2": ("forearm", "surf1", [(21, 8), (38, 9), (54, 10), (69, 11), (84, 12), (116, 13), (136, 14)]),
    "SURF1_3": ("forearm", "surf1", [(22, 15), (38, 16), (53, 17), (68, 18), (83, 19), (98, 20)]),
}
EARLY, LATE = 3, 2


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

    samples = []  # (id, line, role, day)
    for line, (_, _, course) in LINES.items():
        samples += [(f"S{sid}", line, "control", day) for day, sid in course[:EARLY]]
        samples += [(f"S{sid}", line, "late", day) for day, sid in course[-LATE:]]
    rows = list(csv.reader(gzip.decompress(path.read_bytes()).decode().splitlines()))
    header = [h.replace("_lenscaleTPM", "") for h in rows[0][1:]]
    col = {s: header.index(s[1:]) for s, _, _, _ in samples}
    lib = {s: sum(float(r[1 + col[s]]) for r in rows[1:]) for s in col}
    early = [s for s, _, role, _ in samples if role == "control"]
    keep = []
    for r in rows[1:]:
        ens = sym2ens.get(r[0])
        if ens and sum(float(r[1 + col[s]]) / lib[s] * 1e6 for s in early) / len(early) >= MIN_EARLY_CPM:
            keep.append((ens, r[0], r))
    keep.sort()
    if len({e for e, _, _ in keep}) != len(keep):
        sys.exit("two symbols map to one Ensembl id")

    OUT.mkdir(parents=True, exist_ok=True)
    ids = [s for s, _, _, _ in samples]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["ensembl", "symbol", *ids])
    for ens, sym, r in keep:
        w.writerow([ens, sym, *(f"{float(r[1 + col[s]]):.2f}" for s in ids)])
    counts_bytes = gzip.compress(buf.getvalue().encode(), mtime=0)
    (OUT / "counts.csv.gz").write_bytes(counts_bytes)

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["gsm", "title", "model", "role", "batch", "cell_line", "cell_type", "tissue", "inducer", "library_size"])
    for sid, line, role, day in samples:
        site, condition = LINES[line][0], LINES[line][1]
        w.writerow([sid, f"{line} day {day}", f"{line.lower().replace('_', '')}-aging", role, "a", line,
                    "fibroblast" if condition == "healthy" else "fibroblast-surf1", site, "culture-aging", f"{lib[sid]:.2f}"])
    samples_bytes = buf.getvalue().encode()
    (OUT / "samples.csv").write_bytes(samples_bytes)

    src_path = ROOT / "data" / "SOURCES.json"
    sources = json.loads(src_path.read_text())
    sources["sturm2022-aging"] = {
        "file": "data/sturm2022-aging/counts.csv.gz",
        "samples": "data/sturm2022-aging/samples.csv",
        "title": "GSE179848, Cellular Lifespan Study (Sturm et al.): untreated time courses of three healthy and three SURF1-mutant primary fibroblast lines, first three and last two time points",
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
        "geneFilter": f"HGNC protein-coding (approved symbol), mean CPM >= {MIN_EARLY_CPM:g} over the {len(early)} early samples",
        "sha256": hashlib.sha256(counts_bytes).hexdigest(),
        "samplesSha256": hashlib.sha256(samples_bytes).hexdigest(),
    }
    src_path.write_text(json.dumps(sources, indent=2) + "\n")
    print(f"{len(keep)} genes x {len(ids)} samples -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
