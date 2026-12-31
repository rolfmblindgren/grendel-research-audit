"""Lock separate source-only reviews and verify adjudication coverage before linkage.

Locks establish file identity, not reviewer independence. No machine results enter
this workflow. Use the same copied source-only bundle for both reviewers.
"""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from src.audit import digest, utc
from src.reference import read_csv, write_csv, lock_reference, REF_FIELDS

MAP_FIELDS=["side","reference_id","disposition","adjudicated_id","reason"]
COMPLETE_FIELDS=["article_sha256","reviewer","completed_utc","scope_complete","limitations"]

def sha(path):
    return digest(path.read_bytes())

def reviewed(bundle,ref,completion,receipt):
    saved=json.loads(receipt.read_text())
    # Revalidate using the original lock procedure (including source anchors).
    with TemporaryDirectory() as tmp:
        expected=lock_reference(bundle,ref,completion,Path(tmp)/"receipt.json")
    for key in ("source_manifest_sha256","reference_sha256","completion_sha256","articles","reference_count"):
        if saved.get(key)!=expected[key]:
            raise ValueError("review lock mismatch: "+key)
    reviewers={r["reviewer"].strip().casefold() for r in read_csv(completion)}
    if len(reviewers)!=1:
        raise ValueError("one reviewer ID required for the complete inventory")
    return reviewers.pop(),read_csv(ref)

def inputs(bundle,a,b):
    ar,ra=reviewed(bundle,*a);br,rb=reviewed(bundle,*b)
    if ar==br:raise ValueError("reviewer IDs must be distinct")
    return ar,br,{"A":ra,"B":rb}

def prepare_pair(bundle,a,b,out):
    ar,br,rows=inputs(bundle,a,b)
    out.mkdir(parents=True,exist_ok=False)
    write_csv(out/"adjudication-map.csv",MAP_FIELDS,
              [{"side":side,"reference_id":r["reference_id"]} for side,rs in rows.items() for r in rs])
    write_csv(out/"adjudicated.csv",REF_FIELDS,[])
    articles=json.loads((bundle/"source-manifest.json").read_text())["articles"]
    write_csv(out/"completion.csv",COMPLETE_FIELDS,[{"article_sha256":r["sha256"]} for r in articles])

def finalize_pair(bundle,a,b,final,completion,mapping,out):
    ar,br,rows=inputs(bundle,a,b)
    adjudicator={r["reviewer"].strip().casefold() for r in read_csv(completion)}
    if len(adjudicator)!=1 or adjudicator & {ar,br}:
        raise ValueError("distinct adjudicator ID required")
    # Do not emit any receipt until both final reference and mapping validate.
    with TemporaryDirectory() as tmp:
        final_lock=lock_reference(bundle,final,completion,Path(tmp)/"lock.json")
    final_rows={r["reference_id"]:r for r in read_csv(final)}
    submitted={(side,r["reference_id"]):r for side,rs in rows.items() for r in rs}
    links=read_csv(mapping)
    if len(links)!=len(submitted) or {(r["side"],r["reference_id"]) for r in links}!=set(submitted):
        raise ValueError("every submitted review row must be adjudicated exactly once")
    matched={};dups=[];excluded={"A":0,"B":0}
    for r in links:
        side=r["side"];item=submitted[(side,r["reference_id"])];fid=r["adjudicated_id"]
        disposition=r["disposition"]
        if not r["reason"].strip():raise ValueError("adjudication reason required")
        if disposition=="exclude":
            if fid:raise ValueError("excluded row cannot have final ID")
            excluded[side]+=1;continue
        if disposition not in {"include","duplicate"} or fid not in final_rows:
            raise ValueError("invalid adjudication disposition or final ID")
        if item["article_sha256"]!=final_rows[fid]["article_sha256"]:
            raise ValueError("cross-article adjudication prohibited")
        key=(side,fid)
        if disposition=="duplicate":dups.append(key);continue
        if key in matched:raise ValueError("one primary row per reviewer and final result")
        matched[key]=item
    if any(k not in matched for k in dups):
        raise ValueError("duplicate must have primary row from same reviewer")
    both=[fid for fid in final_rows if ("A",fid) in matched and ("B",fid) in matched]
    agreement=sum(matched["A",fid]["truth"]==matched["B",fid]["truth"] for fid in both)
    added=[fid for fid in final_rows if not any((s,fid) in matched for s in ("A","B"))]
    if any("adjudicator-added:" not in final_rows[fid]["rationale"].lower() for fid in added):
        raise ValueError("adjudicator-only results require explicit adjudicator-added: rationale")
    result={"created_utc":utc(),"review_A_count":len(rows["A"]),"review_B_count":len(rows["B"]),
            "both_reviewers":len(both),"one_reviewer_only":len(final_rows)-len(both)-len(added),
            "adjudicator_added":len(added),"pre_adjudication_truth_agreement_count":agreement,
            "pre_adjudication_truth_agreement_denominator":len(both),
            "pre_adjudication_truth_agreement":agreement/len(both) if both else None,
            "excluded":excluded,"duplicates":len(dups),"final_count":len(final_rows),
            "review_A_lock_sha256":sha(a[2]),"review_B_lock_sha256":sha(b[2]),
            "adjudication_map_sha256":sha(mapping),"final_reference_lock":final_lock,
            "warning":"File locks and distinct reviewer IDs do not prove independence. Matched-only agreement omits inventory disagreements; report both counts."}
    out.mkdir(parents=True,exist_ok=False)
    (out/"pair-receipt.json").write_text(json.dumps(result,indent=2)+"\n")
    (out/"reference-lock.json").write_text(json.dumps(final_lock,indent=2)+"\n")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="action",required=True)
    for action in ("prepare","finalize"):
        s=sub.add_parser(action)
        s.add_argument("--bundle",type=Path,required=True)
        for side in ("a","b"):
            s.add_argument("--"+side,nargs=3,type=Path,metavar=("REFERENCE","COMPLETION","LOCK"),required=True)
        s.add_argument("--out",type=Path,required=True)
        if action=="finalize":
            for n in ("final","completion","mapping"):s.add_argument("--"+n,type=Path,required=True)
    q=p.parse_args()
    if q.action=="prepare":prepare_pair(q.bundle,q.a,q.b,q.out)
    else:print(json.dumps(finalize_pair(q.bundle,q.a,q.b,q.final,q.completion,q.mapping,q.out),indent=2))
if __name__=="__main__":main()
