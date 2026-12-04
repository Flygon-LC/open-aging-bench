#!/usr/bin/env python3
"""Build the pinned snapshot for mtdna-heteroplasmy from GEO GSE56158 (Picard et al., PNAS 2014).

    python3 -I scripts/snapshot_picard.py [--raw DIR]

143B osteosarcoma cybrids: one nuclear background, mitochondria carrying 0, 20, 30, 50, 60, 90 or 100% of
the m.3243A>G tRNA-Leu(UUR) mutation that causes MELAS, plus the parental rho0 line with no mtDNA. The
paper reports that expression does not change gradually with the mutant fraction but jumps between
states (Picard et al., PNAS 111:E4033-E4042, 2014, doi:10.1073/pnas.1414028111). One cell line per level,
sequenced in three runs ("n = 3 runs per sample"); the deposited table is RPKM per run.

Values are stored as RPKM with a library size of 1e6, so the bench's log2(CPM + 1) is log2(RPKM + 1).
Gene symbols (2014) are mapped to Ensembl ids with the HGNC table: approved protein-coding symbols, then
unambiguous previous symbols. Genes: mean RPKM of at least 1 over the 0% (wild-type) runs. Each level is
a model whose controls are the three 0% runs (shared by every model; the task sets allowSharedControls).
Writes data/picard2014/ and the SOURCES.json entry.
"""
import argparse, csv, gzip, hashlib, io, json, pathlib, sys, tempfile, urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "picard2014"
URL = "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE56nnn/GSE56158/suppl/GSE56158_RPKM_cybrids_normalized_readgroups.txt.gz"
SHA = "00e186decc55a0ea394f981897b3d13a795eae8478f87c84392314a3e17d24cd"
HGNC_URL = "https://storage.googleapis.com/public-download-files/hgnc/tsv/tsv/hgnc_complete_set.txt"
MIN_WT_RPKM = 1.0
LEVELS = {"20%": 20, "30%": 30, "50%": 50, "60%": 60, "90%": 90, "100%": 100, "Rho 0": None}


def fetch(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "open-aging-bench-snapshot"})
    with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw")
    a = ap.parse_args()
    raw = pathlib.Path(a.raw or tempfile.mkdtemp(prefix="picard-"))
    raw.mkdir(parents=True, exist_ok=True)
    path, hgnc = raw / "GSE56158_RPKM_cybrids_normalized_readgroups.txt.gz", raw / "hgnc_complete_set.txt"
    if not path.exists():
        fetch(URL, path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        sys.exit(f"{path.name} does not match the pinned sha256")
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

    rows = [l.split("\t") for l in gzip.decompress(path.read_bytes()).decode().splitlines()]
    genes = rows[0][1:]
    runs, seen = {}, {}
    for r in rows[1:]:
        label = r[0]
        seen[label] = seen.get(label, 0) + 1
        runs[(label, seen[label])] = [float(x) for x in r[1:]]
    wt = [runs[("0%", i)] for i in (1, 2, 3)]
    mapped = {}
    for j, g in enumerate(genes):
        hit = approved.get(g) or (next(iter(previous[g])) if len(previous.get(g, ())) == 1 else None)
        if hit and sum(w[j] for w in wt) / 3 >= MIN_WT_RPKM:
            mapped.setdefault(hit, []).append(j)
    keep = sorted((ens, sym, js[0]) for (ens, sym), js in mapped.items() if len(js) == 1)  # drop ids hit by two symbols

    def sid(label, i):
        return ("WT" if label == "0%" else "RHO0" if label == "Rho 0" else "H" + label.rstrip("%")) + f"_r{i}"

    order = [("0%", i) for i in (1, 2, 3)] + [(lab, i) for lab in LEVELS for i in (1, 2, 3)]
    OUT.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["ensembl", "symbol", *(sid(*k) for k in order)])
    for ens, sym, j in keep:
        w.writerow([ens, sym, *(f"{runs[k][j]:.3f}" for k in order)])
    counts_bytes = gzip.compress(buf.getvalue().encode(), mtime=0)
    (OUT / "counts.csv.gz").write_bytes(counts_bytes)

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["gsm", "title", "model", "role", "batch", "cell_line", "cell_type", "tissue", "inducer", "dose", "library_size"])
    for label, dose in LEVELS.items():
        model = "rho0" if dose is None else f"het-{dose:03d}"
        inducer = "no-mtdna" if dose is None else "m.3243A>G"
        for i in (1, 2, 3):
            w.writerow([sid("0%", i), f"0% m.3243A>G run {i}", model, "control", "a", "143B cybrid", "osteosarcoma-cybrid", "bone", inducer, "" if dose is None else dose, 1000000])
        for i in (1, 2, 3):
            w.writerow([sid(label, i), f"{label} run {i}", model, "treated", "a", "143B cybrid", "osteosarcoma-cybrid", "bone", inducer, "" if dose is None else dose, 1000000])
    samples_bytes = buf.getvalue().encode()
    (OUT / "samples.csv").write_bytes(samples_bytes)

    src_path = ROOT / "data" / "SOURCES.json"
    sources = json.loads(src_path.read_text())
    sources["picard2014-heteroplasmy"] = {
        "file": "data/picard2014/counts.csv.gz",
        "samples": "data/picard2014/samples.csv",
        "title": "GSE56158, Picard et al. 2014: RNA-seq of 143B cybrids with 0-100% m.3243A>G mtDNA and the rho0 parent, three runs each",
        "page": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE56158",
        "paper": "https://doi.org/10.1073/pnas.1414028111",
        "url": URL,
        "rawSha256": SHA,
        "annotation": HGNC_URL,
        "annotationSha256": hgnc_sha,
        "license": "NCBI places no restrictions on the use or distribution of GEO data (https://www.ncbi.nlm.nih.gov/home/about/policies/); "
                   "cite Picard et al., PNAS 111:E4033-E4042 (2014). HGNC symbols are CC0.",
        "retrieved": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "genes": len(keep),
        "geneFilter": f"HGNC protein-coding (approved or unambiguous previous symbol), mean RPKM >= {MIN_WT_RPKM:g} over the three 0% runs",
        "values": "RPKM per run as deposited; library_size 1e6",
        "sha256": hashlib.sha256(counts_bytes).hexdigest(),
        "samplesSha256": hashlib.sha256(samples_bytes).hexdigest(),
    }
    src_path.write_text(json.dumps(sources, indent=2) + "\n")
    print(f"{len(keep)} genes x {len(order)} runs -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
