"""Reproducible Europe PMC candidate manifests; no pilot analysis or screening decisions.

Default query is 2015 development data only. Pilot query is intentionally not
automated until the preregistration and screening protocol are frozen.
"""
import argparse
import csv
from hashlib import sha256
from datetime import datetime
import json
from pathlib import Path
from urllib.parse import urlencode, unquote
from src.audit import EPMC, DEVELOPMENT_QUERY, fetch, utc, digest

SEED="grendel-adhd-pilot-v1"
DEV_SEED="grendel-adhd-development-v1"
FIELDS=["rank","canonical_id","doi","pmcid","pmid","title","year","first_publication_date",
        "journal","source_record_ids","duplicate_count","screening_decision","exclusion_reason","reviewer","screened_utc"]

def doi_norm(raw):
    s=unquote(str(raw or "")).strip().lower()
    for prefix in ("https://doi.org/","http://doi.org/","https://dx.doi.org/","http://dx.doi.org/","doi:"):
        if s.startswith(prefix): s=s[len(prefix):].strip();break
    return s if s.startswith("10.") and "/" in s else ""

def pmc_norm(raw):
    s=str(raw or "").strip().upper()
    return s if s.startswith("PMC") and s[3:].isdigit() else ""

def record_id(r):
    return str(r.get("source",""))+":"+str(r.get("id",""))

def identifiers(r):
    return [f"doi:{d}" for d in [doi_norm(r.get("doi"))] if d]+[f"pmcid:{p}" for p in [pmc_norm(r.get("pmcid"))] if p]

def dedup(records,seed):
    """Connect all DOI/PMCID identifiers, flag conflicting identities rather than guess."""
    parents=list(range(len(records)))
    def root(i):
        while parents[i]!=i:
            parents[i]=parents[parents[i]]; i=parents[i]
        return i
    seen={}
    for i,r in enumerate(records):
        ids=identifiers(r)
        # Fall back to the exact source:id record only, never title similarity.
        if r.get("source") and r.get("id"):
            ids.append("record:"+record_id(r))
        elif not ids:
            raise ValueError("candidate missing all stable identifiers")
        for ident in ids:
            if ident in seen:
                parents[root(i)]=root(seen[ident])
            else: seen[ident]=i
    groups={}
    for i,r in enumerate(records):groups.setdefault(root(i),[]).append(r)
    out=[]
    for group in groups.values():
        dois=sorted({doi_norm(r.get("doi")) for r in group if doi_norm(r.get("doi"))})
        pmcs=sorted({pmc_norm(r.get("pmcid")) for r in group if pmc_norm(r.get("pmcid"))})
        ids=sorted({record_id(r) for r in group})
        conflict=len(dois)>1 or len(pmcs)>1
        canonical=f"doi:{dois[0]}" if dois else f"pmcid:{pmcs[0]}" if pmcs else f"record:{ids[0]}"
        # Duplicate conflict is explicit; no arbitrary selection of conflicting version.
        best=sorted(group,key=lambda r:(not bool(pmc_norm(r.get("pmcid"))),not bool(r.get("doi")),record_id(r),json.dumps(r,sort_keys=True)))[0]
        out.append({"canonical_id":canonical,"doi":";".join(dois),"pmcid":";".join(pmcs),"pmid":best.get("pmid",""),
            "title":best.get("title",""),"year":best.get("pubYear",""),"first_publication_date":best.get("firstPublicationDate",""),
            "journal":best.get("journalTitle",""),"source_record_ids":";".join(ids),"duplicate_count":len(group)-1,
            "screening_decision":"identity_conflict" if conflict else "pending","exclusion_reason":"","reviewer":"","screened_utc":""})
    ordered=sorted(out,key=lambda r:(sha256((seed+"|"+r["canonical_id"]).encode("utf-8")).hexdigest(),r["canonical_id"]))
    return [{"rank":i,**r} for i,r in enumerate(ordered,1)]

def paginate(query,out,page_size=1000):
    """Save original responses independently, validate page/cursor consistency."""
    if not 1<=page_size<=1000: raise ValueError("page size must be 1–1000")
    out.mkdir(parents=True,exist_ok=False)
    (out/"retrieval-progress.json").write_text(json.dumps({"query":query,"complete":False,"pages":[]},indent=2))
    cursor="*";visited=set();records=[];pages=[];hit_count=None
    while True:
        if cursor in visited: raise ValueError("cursor repeated; incomplete snapshot")
        visited.add(cursor)
        params={"query":query,"format":"json","resultType":"lite","pageSize":page_size,"cursorMark":cursor}
        url=EPMC+"/search?"+urlencode(params)
        raw=fetch(url); data=json.loads(raw)
        filename=f"page-{len(pages)+1:04}.json";(out/filename).write_bytes(raw)
        if hit_count is None: hit_count=data["hitCount"]
        elif hit_count!=data["hitCount"]: raise ValueError("hit count changed during cursor snapshot")
        rows=data["resultList"]["result"]; records.extend(rows)
        nxt=data.get("nextCursorMark")
        pages.append({"page":filename,"sha256":digest(raw),"request_url":url,"retrieved_utc":utc(),"records":len(rows),"next_cursor":nxt})
        (out/"retrieval-progress.json").write_text(json.dumps({"query":query,"hit_count":hit_count,"pages":pages,"records_received":len(records),"complete":False},indent=2))
        if len(records)>=hit_count:break
        if not rows or not nxt: raise ValueError("cursor ended prematurely")
        cursor=nxt
    # Duplicate records across cursor pages indicate potential unstable paging.
    keys=[record_id(r) for r in records]
    if len(keys)!=len(set(keys)): raise ValueError("repeated source record across search pages; snapshot rejected")
    if len(records)!=hit_count: raise ValueError("record count differs from advertised hit count")
    (out/"retrieval-progress.json").write_text(json.dumps({"query":query,"hit_count":hit_count,"pages":pages,"records_received":len(records),"complete":True},indent=2))
    return records

def write_manifest(records,out,seed):
    path=out/"screening-manifest.csv"
    if any((out/name).exists() for name in ("screening-manifest.csv","screening-decisions.csv","manifest-summary.json")):
        raise FileExistsError("manifest or screening record already exists; use a new directory")
    ranked=dedup(records,seed)
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(ranked)
    summary={"seed":seed,"raw_records":len(records),"unique_candidates":len(ranked),"duplicate_records":len(records)-len(ranked),
             "identity_conflicts":sum(r["screening_decision"]=="identity_conflict" for r in ranked),
             "manifest_sha256":digest(path.read_bytes()),"screened":0,"included":0,
             "note":"Ordered candidates, not eligible or selected articles. Human screening required."}
    (out/"manifest-summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    with (out/"screening-decisions.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["rank","canonical_id","decision","exclusion_reason","reviewer","screened_utc"])
        w.writeheader()
        for r in ranked:w.writerow({"rank":r["rank"],"canonical_id":r["canonical_id"],"decision":"","exclusion_reason":"","reviewer":"","screened_utc":""})
    return summary

def select_first_eligible(ranked,decisions,target):
    """Validate ordered human screening; stop at the target, never bypass pending rows."""
    if target<1:raise ValueError("target must be positive")
    by_rank={}
    for r in decisions:
        rank=int(r["rank"])
        if rank in by_rank:raise ValueError("duplicate screening rank")
        if rank<1 or rank>len(ranked) or r["canonical_id"]!=ranked[rank-1]["canonical_id"]:
            raise ValueError("screening record does not match frozen manifest")
        by_rank[rank]=r
    included=[]
    for i,record in enumerate(ranked,1):
        if int(record["rank"])!=i:raise ValueError("noncanonical rank order")
        if record["screening_decision"]=="identity_conflict":raise ValueError("unresolved identity conflict; reconcile before selection")
        r=by_rank.get(i,{})
        decision=r.get("decision","")
        if decision not in {"include","exclude"}:raise ValueError(f"rank {i} not screened; cannot skip")
        if not r.get("reviewer","").strip():raise ValueError(f"rank {i} lacks reviewer")
        try:
            ts=datetime.fromisoformat(r.get("screened_utc","").replace("Z","+00:00"))
            if ts.utcoffset() is None or ts.utcoffset().total_seconds()!=0:raise ValueError
        except ValueError:raise ValueError(f"rank {i} lacks valid UTC timestamp") from None
        if decision=="exclude" and not r.get("exclusion_reason","").strip():raise ValueError(f"rank {i} lacks exclusion reason")
        if decision=="include":
            included.append(record)
            if len(included)==target:return included
    raise ValueError("fewer eligible records than target; do not silently expand frame")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",required=True,type=Path)
    args=parser.parse_args()
    records=paginate(DEVELOPMENT_QUERY,args.out)
    print(json.dumps(write_manifest(records,args.out,DEV_SEED)))
if __name__=="__main__":main()
