"""Run R/statcheck on the fixed ten-paper development corpus, never the pilot.

Raw article text and per-segment outputs remain in the run directory. The public
CI summary contains only article IDs, counts, segment ordinals, flags, hashes and tool versions.
"""
import argparse
import csv
from collections import Counter
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import urlencode
from src.audit import audit_article, parse_xml, get_article, metadata, segments, digest, fetch, EPMC, OAI, write_csv, utc

def input_hash(rows):
    # Ignore container-dependent XPath (OAI envelope), not order/type/text.
    return digest(json.dumps([[r["source_type"],r["text"]] for r in rows],ensure_ascii=False,separators=(",",":")).encode())

def verified_segments(raw, pmcid, expected):
    article=get_article(parse_xml(raw))
    meta=metadata(article)
    if not re.fullmatch(r"PMC\d+",pmcid) or not any(meta["ids"].get(k) in {pmcid,pmcid[3:]} for k in ("pmc","pmcid")):
        raise ValueError("article identity mismatch")
    if not meta["licenses"]:raise ValueError("explicit license missing")
    rows=list(segments(article))
    if len(rows)!=expected["segments"] or input_hash(rows)!=expected["input_sha256"]:
        raise ValueError("statcheck input differs from development snapshot")
    return rows

def retrieve_matching(pmcid, expected, work):
    """Try the original provider first, then the alternate, but accept only identical input."""
    if not re.fullmatch(r"PMC\d+",pmcid):raise ValueError("invalid PMCID")
    sources={"europe_pmc":EPMC+f"/{pmcid}/fullTextXML",
             "ncbi_oai":OAI+"?"+urlencode({"verb":"GetRecord","identifier":"oai:pubmedcentral.nih.gov:"+pmcid[3:],"metadataPrefix":"pmc"})}
    preferred=expected.get("preferred_source","europe_pmc")
    if preferred not in sources:raise ValueError("unknown preferred source")
    attempts=[]
    for provider in [preferred]+[x for x in sources if x!=preferred]:
        event={"provider":provider}
        try:
            raw=fetch(sources[provider],attempts=1)
            event["raw_sha256"]=digest(raw)
            rows=verified_segments(raw,pmcid,expected)
            event["status"]="verified"
            attempts.append(event)
            (work/"retrieval.json").write_text(json.dumps(attempts,indent=2))
            (work/"source.xml").write_bytes(raw)
            return raw,rows,attempts
        except Exception as e:
            event.update(status="rejected",reason=type(e).__name__)
            # Only known validation errors are exposed, never response bodies.
            if isinstance(e,ValueError) and str(e) in {"article identity mismatch","explicit license missing","statcheck input differs from development snapshot"}:
                event["reason"]=str(e)
            attempts.append(event)
    (work/"retrieval.json").write_text(json.dumps(attempts,indent=2))
    raise RuntimeError("No provider returned matching frozen input")

def summarize(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        if not reader.fieldnames or "error" not in reader.fieldnames or "source_anchor" not in reader.fieldnames:
            raise ValueError("unexpected statcheck result schema")
        rows=list(reader)
    # The package emits TRUE/FALSE/NA. NA is not a negative finding.
    def logical(r,key):
        v=r.get(key)
        if v in ("TRUE","FALSE","NA","",None):return v
        raise ValueError("unexpected boolean value")
    for r in rows:
        logical(r,"error");logical(r,"decision_error")
        if not r["source_anchor"]:raise ValueError("missing source anchor")
    return {"statcheck_candidates":len(rows),
        "flagged":sum(r.get("error")=="TRUE" for r in rows),
        "decision_flags":sum(r.get("decision_error")=="TRUE" for r in rows),
        "unclassified":sum(r.get("error") not in {"TRUE","FALSE"} for r in rows),
        "decision_unclassified":sum(r.get("decision_error") not in {"TRUE","FALSE"} for r in rows)}

def compare_hits(path, rows, python_hits):
    """Exact same-segment/raw match, not semantic linkage or reference truth."""
    anchors={r["anchor"]:i for i,r in enumerate(rows,1)}
    if len(anchors)!=len(rows):raise ValueError("duplicate segment anchor")
    def fingerprint(raw):
        return digest(raw.encode("utf-8"))
    index={}
    per_segment=Counter()
    for hit in python_hits:
        key=(anchors[hit["source_anchor"]],fingerprint(hit["raw"]))
        index.setdefault(key,[]).append(hit["status"])
        per_segment[key[0]]+=1
    with path.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        if not {"raw","source_anchor","error","decision_error"}.issubset(reader.fieldnames or []):
            # The empty result has no decision_error field; no data may follow.
            if list(reader):raise ValueError("missing statcheck evidence fields")
            return {"python_text_candidates":len(python_hits),"statcheck_hits":[]}
        evidence=[]
        for r in reader:
            ordinal=anchors[r["source_anchor"]]
            h=fingerprint(r["raw"])
            evidence.append({"segment_ordinal":ordinal,"raw_sha256":h,
                             "error":r["error"],"decision_error":r["decision_error"],
                             "python_same_segment_candidates":per_segment[ordinal],
                             "python_exact_raw_statuses":index.get((ordinal,h),[])})
    return {"python_text_candidates":len(python_hits),"statcheck_hits":evidence}

def run(manifest,out,local_root=None):
    expected=json.loads(manifest.read_text())
    if len(expected)!=10 or len({r["pmcid"] for r in expected})!=10:raise ValueError("expected ten unique development articles")
    out.mkdir(parents=True,exist_ok=False)
    summary=[]
    for item in expected:
        pmcid=item["pmcid"]
        if not re.fullmatch(r"PMC\d+",pmcid):raise ValueError("invalid PMCID")
        work=out/pmcid;work.mkdir()
        status={"pmcid":pmcid,"expected_segments":item["segments"],"status":"not_run"}
        try:
            if local_root is None:
                raw,rows,attempts=retrieve_matching(pmcid,item,work)
                status["retrieval_attempts"]=attempts
            else:
                raw=(local_root/pmcid/"source.xml").read_bytes()
                rows=verified_segments(raw,pmcid,item)
            status["raw_sha256"]=digest(raw)
            write_csv(work/"segments.csv",rows,["anchor","source_type","text"])
            # No raw source extracts in public runner logs.
            p=subprocess.run(["Rscript","R/statcheck_segments.R",str(work/"segments.csv"),str(work/"statcheck.csv")],
                          capture_output=True,text=True,timeout=300)
            (work/"r.log").write_text(p.stdout+"\n"+p.stderr)
            if p.returncode!=0:raise RuntimeError("R/statcheck failed; inspect local r.log")
            status.update(summarize(work/"statcheck.csv"))
            _,_,python_hits,_=audit_article(raw)
            status.update(compare_hits(work/"statcheck.csv",rows,python_hits))
            status.update(status="complete",input_sha256=input_hash(rows))
        except Exception as e:
            # Network/system exceptions can include untrusted response details; no raw contents in summary.
            status.update(status="not_completed",reason=type(e).__name__)
            if (work/"retrieval.json").is_file():
                status["retrieval_attempts"]=json.loads((work/"retrieval.json").read_text())
            (work/"failure.txt").write_text(str(e))
        summary.append(status)
        print(json.dumps(status),flush=True)
    result={"created_utc":utc(),"statcheck_version":"1.6.1","articles":summary,
            "complete":sum(r["status"]=="complete" for r in summary),
            "interpretation":"Candidate flags, not verified errors; no inference from the purposive corpus."}
    (out/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest",type=Path,default=Path("protocol/development-statcheck-manifest.json"))
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--local-root",type=Path)
    a=p.parse_args();result=run(a.manifest,a.out,a.local_root)
    if result["complete"]!=10:raise SystemExit(1)
if __name__=="__main__":main()
