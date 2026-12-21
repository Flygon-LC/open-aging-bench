#!/usr/bin/env python3
"""Immutable query provenance logger for primary biological databases and literature APIs.

Supports UniProt, PubMed (esummary / efetch XML), PMC (efetch XML), PubChem, ClinVar,
and AlphaFold DB. Writes compact, SHA-256-sealed provenance logs into kinetics/provenance/.
"""
import argparse
import datetime as _dt
import hashlib
import json
import os
import pathlib
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

SUPPORTED_SOURCES = ("uniprot", "pubmed", "pmc", "pubchem", "clinvar", "alphafold")
USER_AGENT = "FlygonLabs-OpenAgingBench/1.0 (https://github.com/Flygon-LC/open-aging-bench)"
REQUIRED_LOG_FIELDS = (
    "log_id",
    "source",
    "query_id",
    "url",
    "retrieved_utc",
    "http_status",
    "response_bytes",
    "response_sha256",
    "summary",
    "log_sha256",
)


def utc_now_iso():
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_url(source, query_id, *, mode=None):
    """Build the canonical HTTPS primary API URL for a supported database query."""
    src = str(source or "").strip().lower()
    qid = str(query_id or "").strip()
    if src not in SUPPORTED_SOURCES:
        raise ValueError(f"unsupported source {source!r}; expected one of {SUPPORTED_SOURCES}")
    if not qid:
        raise ValueError("query_id must be non-empty")
    enc = urllib.parse.quote(qid, safe="")
    if src == "uniprot":
        return f"https://rest.uniprot.org/uniprotkb/{enc}.json"
    if src == "pubmed":
        if mode == "xml":
            return f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={enc}&retmode=xml"
        return f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id={enc}&retmode=json"
    if src == "pmc":
        norm = qid if qid.upper().startswith("PMC") else f"PMC{qid}"
        return f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={urllib.parse.quote(norm, safe='')}&retmode=xml"
    if src == "pubchem":
        return (
            f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{enc}"
            "/property/MolecularWeight,CanonicalSMILES,InChIKey/JSON"
        )
    if src == "clinvar":
        return f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=clinvar&id={enc}&retmode=json"
    if src == "alphafold":
        return f"https://alphafold.ebi.ac.uk/api/prediction/{enc}"
    raise ValueError(f"unhandled source {src!r}")


def _default_fetcher(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return getattr(resp, "status", 200), resp.read()


def summarize_response(source, query_id, raw_bytes):
    """Extract compact structured provenance metadata without dumping bulky raw payloads."""
    src = source.lower()
    if src == "uniprot":
        doc = json.loads(raw_bytes.decode("utf-8"))
        genes = [g.get("geneName", {}).get("value") for g in doc.get("genes", []) if g.get("geneName")]
        seq = doc.get("sequence", {})
        ec = []
        for desc in doc.get("proteinDescription", {}).get("recommendedName", {}).get("ecNumbers", []):
            if desc.get("value"):
                ec.append(desc["value"])
        xrefs = [
            x.get("id")
            for x in doc.get("uniProtKBCrossReferences", [])
            if x.get("database") == "PubMed" and x.get("id")
        ][:10]
        return {
            "primaryAccession": doc.get("primaryAccession"),
            "uniProtkbId": doc.get("uniProtkbId"),
            "organism": doc.get("organism", {}).get("scientificName"),
            "taxonId": doc.get("organism", {}).get("taxonId"),
            "genes": genes,
            "ecNumbers": ec,
            "sequenceLength_aa": seq.get("length"),
            "sequenceMass_da": seq.get("molWeight"),
            "sequenceCrc64": seq.get("crc64"),
            "samplePubMedIds": xrefs,
        }
    if src == "pubmed":
        text = raw_bytes.decode("utf-8", errors="replace")
        if text.lstrip().startswith("<"):
            root = ET.fromstring(text)
            title = "".join(root.find(".//ArticleTitle").itertext()) if root.find(".//ArticleTitle") is not None else ""
            abstract = " ".join("".join(el.itertext()) for el in root.findall(".//AbstractText"))
            doi = ""
            for aid in root.findall(".//ArticleId"):
                if aid.attrib.get("IdType") == "doi" and aid.text:
                    doi = aid.text.strip()
                    break
            return {"pmid": str(query_id), "doi": doi, "title": title, "abstractSnippet": abstract[:1000]}
        doc = json.loads(text)
        res = doc.get("result", {}).get(str(query_id), {})
        doi = ""
        for aid in res.get("articleids", []):
            if aid.get("idtype") == "doi":
                doi = aid.get("value", "")
                break
        return {
            "pmid": str(query_id),
            "doi": doi,
            "title": res.get("title"),
            "source": res.get("source"),
            "pubdate": res.get("pubdate"),
        }
    if src == "pmc":
        root = ET.fromstring(raw_bytes.decode("utf-8", errors="replace"))
        title_el = root.find(".//article-title")
        title = "".join(title_el.itertext()).strip() if title_el is not None else ""
        doi = ""
        for aid in root.findall(".//article-id"):
            if aid.attrib.get("pub-id-type") == "doi" and aid.text:
                doi = aid.text.strip()
                break
        return {"pmcid": str(query_id), "doi": doi, "title": title}
    if src == "pubchem":
        doc = json.loads(raw_bytes.decode("utf-8"))
        props = doc.get("PropertyTable", {}).get("Properties", [])
        return {"cid": str(query_id), "properties": props[0] if props else {}}
    if src == "clinvar":
        doc = json.loads(raw_bytes.decode("utf-8"))
        res = doc.get("result", {}).get(str(query_id), {})
        return {
            "uid": str(query_id),
            "title": res.get("title"),
            "clinical_significance": res.get("clinical_significance", {}).get("description"),
        }
    if src == "alphafold":
        doc = json.loads(raw_bytes.decode("utf-8"))
        first = doc[0] if isinstance(doc, list) and doc else {}
        return {
            "entryId": first.get("entryId"),
            "uniprotAccession": first.get("uniprotAccession"),
            "organismScientificName": first.get("organismScientificName"),
            "latestVersion": first.get("latestVersion"),
        }
    return {}


def compute_log_sha256(payload):
    """Compute canonical SHA-256 over the provenance log payload excluding log_sha256."""
    body = {k: v for k, v in payload.items() if k != "log_sha256"}
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def make_log_id(source, query_id, mode=None):
    slug = re.sub(r"[^a-z0-9_-]+", "_", f"{source}_{query_id}".lower()).strip("_")
    if mode:
        slug = f"{slug}_{re.sub(r'[^a-z0-9]+', '_', mode.lower()).strip('_')}"
    return slug


def fetch_and_log(source, query_id, out_dir, *, mode=None, fetcher=None, retrieved_utc=None, extra_summary=None):
    """Execute a query against a primary biological API and write a hash-sealed provenance log."""
    url = build_url(source, query_id, mode=mode)
    fetch = fetcher or _default_fetcher
    status, raw_bytes = fetch(url)
    if not isinstance(raw_bytes, (bytes, bytearray)):
        raise TypeError("fetcher must return (status, bytes)")
    raw_bytes = bytes(raw_bytes)
    if int(status) < 200 or int(status) >= 300:
        raise RuntimeError(f"query failed with HTTP {status} for {url}")

    log_id = make_log_id(source, query_id, mode=mode)
    summary = summarize_response(source, query_id, raw_bytes)
    if extra_summary:
        summary.update(extra_summary)

    payload = {
        "log_id": log_id,
        "source": source.lower(),
        "query_id": str(query_id),
        "url": url,
        "retrieved_utc": retrieved_utc or utc_now_iso(),
        "http_status": int(status),
        "response_bytes": len(raw_bytes),
        "response_sha256": hashlib.sha256(raw_bytes).hexdigest(),
        "summary": summary,
    }
    payload["log_sha256"] = compute_log_sha256(payload)

    dest_dir = pathlib.Path(out_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / f"{log_id}.json"
    tmp_path = dest_dir / f"{log_id}.json.tmp"
    tmp_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp_path, dest_path)
    return payload


def verify_provenance_log(path):
    """Verify required fields and log_sha256 seal of a provenance log JSON file."""
    p = pathlib.Path(path)
    if not p.is_file():
        return [f"missing provenance log: {p}"]
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"{p}: invalid JSON ({exc})"]
    if not isinstance(data, dict):
        return [f"{p}: provenance log must be a JSON object"]

    errors = []
    for field in REQUIRED_LOG_FIELDS:
        if field not in data:
            errors.append(f"{p}: missing field {field!r}")
    if data.get("source") not in SUPPORTED_SOURCES:
        errors.append(f"{p}: unsupported source {data.get('source')!r}")
    url = str(data.get("url", ""))
    if not url.startswith("https://"):
        errors.append(f"{p}: url must use https:// (got {url!r})")
    for sha_field in ("response_sha256", "log_sha256"):
        if not re.fullmatch(r"[0-9a-f]{64}", str(data.get(sha_field, ""))):
            errors.append(f"{p}: invalid {sha_field}")
    if not errors:
        expected = compute_log_sha256(data)
        if data["log_sha256"] != expected:
            errors.append(f"{p}: log_sha256 mismatch (expected {expected}, got {data['log_sha256']})")
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description="Science Skills query provenance logger.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_fetch = sub.add_parser("fetch", help="Fetch a primary API record and save an immutable provenance log.")
    p_fetch.add_argument("--source", required=True, choices=SUPPORTED_SOURCES)
    p_fetch.add_argument("--query", required=True)
    p_fetch.add_argument("--mode", default=None, help="Optional mode, e.g. 'xml' for PubMed efetch.")
    p_fetch.add_argument("--out-dir", default="kinetics/provenance")

    p_ver = sub.add_parser("verify", help="Verify all provenance log files in a directory.")
    p_ver.add_argument("--dir", default="kinetics/provenance")

    args = parser.parse_args(argv)
    if args.cmd == "fetch":
        log = fetch_and_log(args.source, args.query, args.out_dir, mode=args.mode)
        print(f"ok: logged {log['log_id']} (sha256={log['response_sha256'][:12]}...)")
        return 0

    prov_dir = pathlib.Path(args.dir)
    if not prov_dir.is_dir():
        print(f"ERROR: provenance directory not found: {prov_dir}", file=sys.stderr)
        return 1
    files = sorted(prov_dir.glob("*.json"))
    all_errors = []
    for f in files:
        all_errors.extend(verify_provenance_log(f))
    if all_errors:
        for err in all_errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print(f"ok: {len(files)} provenance log(s) verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
