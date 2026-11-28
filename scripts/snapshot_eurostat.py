#!/usr/bin/env python3
"""Refresh the pinned Eurostat snapshot (data/eurostat/). Run by a maintainer, never by CI on a pull request.

Reads Eurostat's bulk TSV for demo_mlifetable (life tables by age and sex), keeps the age-specific death
rate (indic_de=DEATHRATE, the life table's m_x) for females and males, single ages 0-84, years from 1995,
for the countries every task uses, and writes data/eurostat/mx.csv.gz plus its entry in data/SOURCES.json
(retrieval time, last year with data, row count, sha256).

Usage:
  python3 -I scripts/snapshot_eurostat.py              download and write
  python3 -I scripts/snapshot_eurostat.py --from FILE  use a bulk file already downloaded (.tsv.gz)

Eurostat revises past values now and then, so a refresh can move every score a little: after one, re-run
the audit workflow so the ledger is re-scored against the new snapshot, and say so in the commit message.
Data: Eurostat, CC BY 4.0 (https://ec.europa.eu/eurostat/about-us/policies/copyright).
"""
import argparse, csv, datetime, gzip, hashlib, io, json, pathlib, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/demo_mlifetable?format=TSV&compressed=true"
PAGE = "https://ec.europa.eu/eurostat/databrowser/view/demo_mlifetable/default/table"
# Complete for 1995-2024 at single ages 0-84 in the Nov 2026 release, and populations above ~1 million
# (smaller ones such as IS, LU, MT, CY, LI are too noisy at single ages to score fairly).
COUNTRIES = ["AT", "BE", "BG", "CH", "CZ", "DE", "DK", "EE", "EL", "ES", "FI", "HU", "IE", "IT", "LT", "NL",
             "NO", "PL", "PT", "RO", "SE", "SI", "SK"]
FIRST_YEAR, MAX_AGE = 1995, 84
OUT = ROOT / "data" / "eurostat" / "mx.csv.gz"


def age_of(code):
    if code == "Y_LT1":
        return 0
    if code.startswith("Y") and code[1:].isdigit():
        return int(code[1:])
    return None


def rows(tsv):
    head = tsv.readline().rstrip("\n").split("\t")
    years = [int(y.strip()) for y in head[1:]]
    for line in tsv:
        cells = line.rstrip("\n").split("\t")
        freq, indic, sex, age, geo = cells[0].split(",")
        if indic != "DEATHRATE" or sex not in ("F", "M") or geo not in COUNTRIES:
            continue
        a = age_of(age)
        if a is None or a > MAX_AGE:
            continue
        for y, v in zip(years, cells[1:]):
            if y < FIRST_YEAR:
                continue
            v = v.strip().split(" ")[0]  # drop flags such as "b" (break in series) or "p" (provisional)
            yield geo, sex, a, y, ("" if v in (":", "") else v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="src")
    args = ap.parse_args()
    if args.src:
        raw = pathlib.Path(args.src).read_bytes()
    else:
        req = urllib.request.Request(URL, headers={"user-agent": "open-aging-bench-snapshot"})
        with urllib.request.urlopen(req, timeout=300) as r:
            raw = r.read()
    tsv = io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(raw)), encoding="utf-8")
    out = sorted(rows(tsv))
    if not out:
        sys.exit("no rows: has the bulk format changed?")
    last = max(y for *_, y, v in out if v)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["geo", "sex", "age", "year", "mx"])
    w.writerows(out)
    data = gzip.compress(buf.getvalue().encode(), mtime=0)  # mtime=0: same rows, same bytes
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(data)
    src_path = ROOT / "data" / "SOURCES.json"
    sources = json.loads(src_path.read_text()) if src_path.exists() else {}
    sources["eurostat-mx"] = {
        "file": str(OUT.relative_to(ROOT)),
        "title": "Eurostat demo_mlifetable: age-specific death rate m_x, females and males, ages 0-84",
        "page": PAGE, "url": URL,
        "license": "CC BY 4.0, Eurostat (https://ec.europa.eu/eurostat/about-us/policies/copyright)",
        "retrieved": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "countries": COUNTRIES, "firstYear": FIRST_YEAR, "lastYearWithData": last, "maxAge": MAX_AGE,
        "rows": len(out), "sha256": hashlib.sha256(data).hexdigest(),
    }
    src_path.write_text(json.dumps(sources, indent=2) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(out)} rows, last year with data {last}, sha256 {sources['eurostat-mx']['sha256'][:12]}")


if __name__ == "__main__":
    main()
