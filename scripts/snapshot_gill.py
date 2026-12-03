#!/usr/bin/env python3
"""Build the pinned snapshot for reprogramming-response from GEO GSE165177 (Gill et al., eLife 2022).

    python3 -I scripts/snapshot_gill.py [--raw DIR]

Maturation phase transient reprogramming (MPTR): dermal fibroblasts from three middle-aged donors (38, 53
and 53 years) express OSKM from a doxycycline-inducible cassette for 10, 13, 15 or 17 days, are sorted for
the cells that started to reprogram (SSEA4+ CD13-), and are then grown without doxycycline for 4-5 weeks,
after which they are fibroblasts again: "transiently reprogrammed fibroblasts". The paper reports their
transcriptome rejuvenated by about 30 years. Controls are "negative control" fibroblasts from the same
donor: mock-infected, sorted and cultured for the same time. Each transiently reprogrammed sample is
paired with the negative control of the same donor, experiment and reprogramming length.

The authors deposited log2 RPM per gene (SeqMonk), not counts, in two files. This script converts back to
RPM (2^x) and stores it with a library size of 1e6, so the bench's log2(CPM + 1) is log2(RPM + 1).
Genes: HGNC protein-coding Ensembl ids with a mean RPM of at least 1 over the paired controls.
Writes data/gill2022/counts.csv.gz and samples.csv and the SOURCES.json entry.
"""
import argparse, csv, gzip, hashlib, io, json, pathlib, sys, tempfile, urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "gill2022"
BASE = "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE165nnn/GSE165177/suppl/"
FILES = {
    "GSE165177_Log2_RPM_Transient_reprogramming.txt.gz": "e6f055a491900a8f8563a339d1f18d99a92690af53d8ff44d7cc9a164b66209c",
    "GSE165177_Log2_RPM_Transient_reprogramming_part2_170621.txt.gz": "fca65676b19599491e139c583971a88f6bf2d177592d49558e57689e18e067e8",
}
HGNC_URL = "https://storage.googleapis.com/public-download-files/hgnc/tsv/tsv/hgnc_complete_set.txt"
MIN_CONTROL_RPM = 1.0
DONORS = {"O1": 53, "O2": 53, "O3": 38}  # chronological age, from GEO
# (donor, experiment, days of reprogramming) with both a transiently reprogrammed and a negative-control sample
PAIRS = [("O1", "exp1", 17), ("O2", "exp1", 13), ("O2", "exp1", 17), ("O3", "exp1", 13), ("O3", "exp1", 15), ("O3", "exp1", 17),
         ("O1", "exp2", 10), ("O2", "exp2", 10), ("O2", "exp2", 13), ("O3", "exp2", 10), ("O3", "exp2", 13), ("O3", "exp2", 15),
         ("O3", "exp2", 17)]


def fetch(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "open-aging-bench-snapshot"})
    with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw")
    a = ap.parse_args()
    raw = pathlib.Path(a.raw or tempfile.mkdtemp(prefix="gill-"))
    raw.mkdir(parents=True, exist_ok=True)
    tables = {}
    for name, sha in FILES.items():
        p = raw / name
        if not p.exists():
            fetch(BASE + name, p)
        if hashlib.sha256(p.read_bytes()).hexdigest() != sha:
            sys.exit(f"{name} does not match the pinned sha256")
        rows = [l.split("\t") for l in gzip.decompress(p.read_bytes()).decode().splitlines()]
        head = rows[0]
        tables[name] = {h: i for i, h in enumerate(head)}, {r[6]: r for r in rows[1:] if r[6].startswith("ENSG")}
    hgnc = raw / "hgnc_complete_set.txt"
    if not hgnc.exists():
        fetch(HGNC_URL, hgnc)
    hgnc_sha = hashlib.sha256(hgnc.read_bytes()).hexdigest()
    with open(hgnc, newline="", encoding="utf-8") as f:
        coding = {r["ensembl_gene_id"]: r["symbol"] for r in csv.DictReader(f, delimiter="\t")
                  if r["locus_group"] == "protein-coding gene" and r["ensembl_gene_id"]}

    def column(title):
        for name, (cols, _) in tables.items():
            if title in cols:
                return name, cols[title]
        sys.exit(f"no column {title}")

    samples = []  # (id, model, role, batch, donor)
    for donor, exp, days in PAIRS:
        for role, label in (("control", "negative_control"), ("treated", "transiently_reprogrammed")):
            samples.append((f"{donor}_{label}_{days}days_{exp}", f"{donor.lower()}-mptr", role, f"{exp}-d{days:02d}", donor))
    where = {s[0]: column(s[0]) for s in samples}
    genes = sorted(set.intersection(*(set(t[1]) for t in tables.values())) & set(coding))
    rpm = {sid: {g: 2 ** float(tables[f][1][g][c]) for g in genes} for sid, (f, c) in where.items()}
    controls = [s[0] for s in samples if s[2] == "control"]
    keep = [g for g in genes if sum(rpm[c][g] for c in controls) / len(controls) >= MIN_CONTROL_RPM]

    OUT.mkdir(parents=True, exist_ok=True)
    ids = [s[0] for s in samples]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["ensembl", "symbol", *ids])
    for g in keep:
        w.writerow([g, coding[g], *(f"{rpm[s][g]:.3f}" for s in ids)])
    counts_bytes = gzip.compress(buf.getvalue().encode(), mtime=0)
    (OUT / "counts.csv.gz").write_bytes(counts_bytes)

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["gsm", "title", "model", "role", "batch", "cell_line", "cell_type", "tissue", "inducer", "library_size"])
    for sid, model, role, batch, donor in samples:
        w.writerow([sid, f"{donor}, age {DONORS[donor]}", model, role, batch, donor, "fibroblast", "skin",
                    "transient-oskm", 1000000])
    samples_bytes = buf.getvalue().encode()
    (OUT / "samples.csv").write_bytes(samples_bytes)

    src_path = ROOT / "data" / "SOURCES.json"
    sources = json.loads(src_path.read_text())
    sources["gill2022-mptr"] = {
        "file": "data/gill2022/counts.csv.gz",
        "samples": "data/gill2022/samples.csv",
        "title": "GSE165177, Gill et al. 2022: RNA-seq of maturation phase transient reprogramming (MPTR) in dermal fibroblasts from three middle-aged donors",
        "page": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE165177",
        "paper": "https://doi.org/10.7554/eLife.71624",
        "url": BASE,
        "rawSha256": FILES,
        "annotation": HGNC_URL,
        "annotationSha256": hgnc_sha,
        "license": "NCBI places no restrictions on the use or distribution of GEO data (https://www.ncbi.nlm.nih.gov/home/about/policies/); "
                   "the paper is CC BY. Cite Gill et al., eLife 11:e71624 (2022). HGNC symbols are CC0.",
        "retrieved": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "genes": len(keep),
        "geneFilter": f"HGNC protein-coding Ensembl ids, mean RPM >= {MIN_CONTROL_RPM:g} over the {len(controls)} paired negative controls",
        "values": "RPM = 2^(authors' log2 RPM); library_size 1e6",
        "sha256": hashlib.sha256(counts_bytes).hexdigest(),
        "samplesSha256": hashlib.sha256(samples_bytes).hexdigest(),
    }
    src_path.write_text(json.dumps(sources, indent=2) + "\n")
    print(f"{len(keep)} genes x {len(ids)} samples -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
