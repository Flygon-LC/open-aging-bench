#!/usr/bin/env python3
"""Build the cell-loss fiber tables from the CC BY 4.0 supplementary workbook.

Reads data/cell-loss-fibers/source.xlsx (Supplementary Table, sheet "Myofiber count_IF") and writes
the public training rows, the public test features, and the referee labels. A donor is held out
when int(sha256(donor id).hexdigest(), 16) % 4 == 0. That rule is the split; do not reshuffle it.
"""
import csv, hashlib, zipfile, xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "cell-loss-fibers" / "source.xlsx"
OUT = ROOT / "data" / "cell-loss-fibers"
TYPES = (("MYH1+", "MYH1"), ("MYH2+MYH1+", "MYH2_MYH1"), ("MYH2+", "MYH2"), ("MYH7+", "MYH7"))
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def held_out(donor_id):
    return int(hashlib.sha256(donor_id.encode()).hexdigest(), 16) % 4 == 0


def sheet_cells(book, path):
    shared = []
    root = ET.fromstring(book.read("xl/sharedStrings.xml"))
    for item in root.findall(f"{NS}si"):
        shared.append("".join(node.text or "" for node in item.iter(f"{NS}t")))
    root = ET.fromstring(book.read(path))
    cells = {}
    for cell in root.iter(f"{NS}c"):
        ref, value = cell.attrib.get("r"), cell.find(f"{NS}v")
        if not ref or value is None or value.text is None:
            continue
        text = shared[int(value.text)] if cell.attrib.get("t") == "s" else value.text
        col = row = 0
        letters = ""
        for ch in ref:
            if ch.isalpha():
                letters += ch
            else:
                row = row * 10 + int(ch)
        for ch in letters:
            col = col * 26 + ord(ch) - 64
        cells[(col, row)] = text
    return cells


def donors(path):
    cells = sheet_cells(zipfile.ZipFile(path), "xl/worksheets/sheet2.xml")
    found = {}
    row = 4
    while (2, row) in cells:
        donor = cells[(2, row)]
        record = found.setdefault(donor, {"id": donor, "age_years": cells[(3, row)], "age_group": cells[(4, row)], "pct": {}})
        record["pct"][cells[(5, row)]] = cells[(6, row)]
        row += 1
    if len(found) < 8:
        raise SystemExit(f"expected the per-donor fiber table, found {len(found)} donors")
    return found


def write_csv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    table = donors(SRC)
    names = sorted(table)
    train = [d for d in names if not held_out(d)]
    test = [d for d in names if held_out(d)]
    if len(test) < 2 or len(train) < 4:
        raise SystemExit(f"split is too small: {len(train)} train, {len(test)} test")
    features = lambda d: [d, table[d]["age_years"], table[d]["age_group"]]
    labels = lambda d: [d] + [table[d]["pct"][src] for src, _ in TYPES]
    target = [name for _, name in TYPES]
    write_csv(OUT / "public" / "train-x.csv", ["id", "age_years", "age_group"], [features(d) for d in train])
    write_csv(OUT / "public" / "train-y.csv", ["id", *target], [labels(d) for d in train])
    write_csv(OUT / "public" / "test-x.csv", ["id", "age_years", "age_group"], [features(d) for d in test])
    write_csv(OUT / "referee" / "truth.csv", ["id", *target], [labels(d) for d in test])
    print(f"train {len(train)}: {', '.join(train)}")
    print(f"test {len(test)}: {', '.join(test)}")


if __name__ == "__main__":
    main()
