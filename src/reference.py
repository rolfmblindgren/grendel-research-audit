"""Source-only reference inventory and conservative validation scoring.

Reference adjudication must precede candidate linkage. This module does not
automatically establish a gold standard or determine human independence.
"""
import argparse
import csv
import json
from datetime import datetime
from pathlib import Path
from html import escape
from src.audit import parse_xml, get_article, metadata, text_of, digest, utc
from src.review import load_candidates

REF_FIELDS = ["reference_id","article_sha256","anchor","result_identity","truth","rationale"]
LINK_FIELDS = ["candidate_id","reference_id","disposition","reason"]
TRUTH = {"consistent","inconsistent","not_checkable"}
PRED = {"consistent_under_assumptions":"consistent","candidate_inconsistency":"inconsistent","not_checkable":"not_checkable"}

def read_csv(path):
    with path.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))

def write_csv(path,fields,rows):
    with path.open("x",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def source_inventory(raw):
    root=parse_xml(raw);article=get_article(root);sha=digest(raw)
    # Not based on regex matches, candidate status, or prior segment filtering.
    # Include captions, labels, footnotes, table content, formulas, and abstracts.
    regions=article.xpath("./*[local-name()='front' or local-name()='body' or local-name()='back' or local-name()='floats-group']")
    rows=[]
    for region in regions:
        for node in region.xpath(".//*[local-name()='p' or local-name()='td' or local-name()='th' or local-name()='title' or local-name()='label' or local-name()='disp-formula' or local-name()='caption' or local-name()='graphic' or local-name()='fn' or local-name()='supplementary-material' or local-name()='table' or local-name()='table-wrap']"):
            if node.xpath("ancestor::*[local-name()='ref-list']"):continue
            rows.append({"article_sha256":sha,"anchor":node.getroottree().getpath(node),
                         "kind":node.tag.split("}")[-1],"text":text_of(node)})
    return metadata(article),rows

def prepare(xmls,out):
    out.mkdir(parents=True,exist_ok=False)
    articles=[];regions=[]
    for xml in xmls:
        raw=xml.read_bytes();meta,rows=source_inventory(raw);sha=digest(raw)
        if any(x["sha256"]==sha for x in articles):raise ValueError("repeated source article")
        articles.append({"sha256":sha,"title":meta["title"],"ids":meta["ids"],"regions":len(rows)})
        regions.extend(rows)
    write_csv(out/"source-regions.csv",["article_sha256","anchor","kind","text"],regions)
    write_csv(out/"reference.csv",REF_FIELDS,[])
    write_csv(out/"completion.csv",["article_sha256","reviewer","completed_utc","scope_complete","limitations"],
              [{"article_sha256":a["sha256"]} for a in articles])
    (out/"source-manifest.json").write_text(json.dumps({"articles":articles,"created_utc":utc(),
       "regions_sha256":digest((out/"source-regions.csv").read_bytes())},ensure_ascii=False,indent=2))
    # Private HTML: source-only, no automated predictions or candidate IDs.
    sections=[]
    for a in articles:
        items="".join(f'<p><code>{escape(r["anchor"])}</code> · {escape(r["kind"])}<br>{escape(r["text"])}</p>' for r in regions if r["article_sha256"]==a["sha256"])
        sections.append(f'<section><h2>{escape(a["title"])}</h2><code>{a["sha256"]}</code>{items}</section>')
    (out/"source-review.html").write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Source-only reference</title><style>body{font:16px system-ui;max-width:1000px;margin:32px auto;padding:0 20px}p{border-bottom:1px solid #ddd;padding:8px;overflow-wrap:anywhere}code{font-size:12px;color:#415b54}section{margin:40px 0}</style><h1>Source-only research review</h1><p>Enumerate all eligible tests, including nonstandard notation. Inspect original article for images, equations, and supplements; XML view alone is not a complete article. Record each unique result and source location in reference.csv.</p>'+"".join(sections),encoding="utf-8")
    return articles

def valid_utc(value):
    try:
        t=datetime.fromisoformat(value.replace("Z","+00:00"))
        return t.utcoffset() is not None and t.utcoffset().total_seconds()==0
    except ValueError:return False

def lock_reference(bundle,reference,completion,out):
    manifest=json.loads((bundle/"source-manifest.json").read_text())
    if digest((bundle/"source-regions.csv").read_bytes())!=manifest["regions_sha256"]:
        raise ValueError("source inventory changed")
    articles={a["sha256"] for a in manifest["articles"]}
    anchors={(r["article_sha256"],r["anchor"]) for r in read_csv(bundle/"source-regions.csv")}
    refs=read_csv(reference);complete=read_csv(completion)
    if len(complete)!=len(articles) or {r["article_sha256"] for r in complete}!=articles:
        raise ValueError("completion record required for every article, including zero-result articles")
    if not all(r["scope_complete"]=="yes" and r["reviewer"].strip() and valid_utc(r["completed_utc"]) and r["limitations"].strip() for r in complete):
        raise ValueError("reference scope must be reviewed; record limitations explicitly (or none)")
    ids=set();identities=set()
    for r in refs:
        key=(r["article_sha256"],r["result_identity"].strip())
        if not r["reference_id"].strip() or r["reference_id"] in ids or key in identities or not key[1]:
            raise ValueError("duplicate or missing reference identity")
        if (r["article_sha256"],r["anchor"]) not in anchors or r["truth"] not in TRUTH or not r["rationale"].strip():
            raise ValueError("invalid source anchor, truth or rationale")
        ids.add(r["reference_id"]);identities.add(key)
    result={"source_manifest_sha256":digest((bundle/"source-manifest.json").read_bytes()),
        "reference_sha256":digest(reference.read_bytes()),"completion_sha256":digest(completion.read_bytes()),
        "articles":sorted(articles),"reference_count":len(refs),"locked_utc":utc(),
        "warning":"Lock records a human assertion, not proof of independent or exhaustive review."}
    with out.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
    return result

def rate(num,den):return None if not den else num/den

def score(refs,candidates,links):
    """Score one rule family, hypothesis-test p-values, on adjudicated results."""
    ref={r["reference_id"]:r for r in refs}
    if len(ref)!=len(refs):raise ValueError("duplicate reference ID")
    if any(r["truth"] not in TRUTH for r in refs):raise ValueError("invalid truth")
    c={i:x for i,x in candidates.items() if x["kind"] in {"text","table"}}
    if len(links)!=len(c) or {x["candidate_id"] for x in links}!=set(c):
        raise ValueError("every hypothesis-test candidate needs one linkage disposition")
    matched={};duplicates=[];extraneous=0;excluded=0
    for l in links:
        item=c[l["candidate_id"]];d=l["disposition"];rid=l["reference_id"]
        if not l["reason"].strip():raise ValueError("linkage rationale required")
        if d in {"match","duplicate"}:
            if rid not in ref or item["row"]["article_sha256"]!=ref[rid]["article_sha256"]:
                raise ValueError("invalid cross-article linkage")
            if d=="duplicate":duplicates.append(rid);continue
            if rid in matched:raise ValueError("select a canonical match; mark others duplicate")
            if item["row"]["status"] not in PRED:raise ValueError("unknown machine status")
            matched[rid]=PRED[item["row"]["status"]]
        elif d in {"extraneous","out_of_scope"}:
            if rid:raise ValueError("unlinked candidate must have blank reference ID")
            if d=="extraneous":extraneous+=1
            else:excluded+=1
        else:raise ValueError("invalid disposition")
    if any(r not in matched for r in duplicates):raise ValueError("duplicate without canonical match")
    tp=fp=tn=fn=abstain_positive=abstain_negative=uncheckable_ref=0
    for rid,r in ref.items():
        t=r["truth"];p=matched.get(rid)
        if t=="not_checkable":uncheckable_ref+=1;continue
        if p not in {"consistent","inconsistent"}:
            if t=="inconsistent":abstain_positive+=1
            else:abstain_negative+=1
        elif t=="inconsistent":
            if p=="inconsistent":tp+=1
            else:fn+=1
        elif p=="inconsistent":fp+=1
        else:tn+=1
    return {"reference_results":len(ref),"matched_results":len(matched),"missed_results":len(ref)-len(matched),
        "extraction_recall":rate(len(matched),len(ref)),"extraction_precision_deduplicated":rate(len(matched),len(matched)+extraneous),
        "duplicate_candidates":len(duplicates),"extraneous_candidates":extraneous,"out_of_scope_candidates":excluded,
        "conditional_classification":{"tp":tp,"fp":fp,"tn":tn,"fn":fn,"sensitivity":rate(tp,tp+fn),"specificity":rate(tn,tn+fp)},
        "unclassified_reference_positives":abstain_positive,"unclassified_reference_negatives":abstain_negative,
        "reference_not_checkable":uncheckable_ref,"end_to_end_inconsistency_recall":rate(tp,tp+fn+abstain_positive),
        "classification_coverage":rate(tp+fp+tn+fn,tp+fp+tn+fn+abstain_positive+abstain_negative),
        "warning":"Conditional metrics exclude abstentions and misses. No article-level or population inference."}

def checked_inputs(bundle,reference,completion,lock,dirs):
    receipt=json.loads(lock.read_text())
    for key,path in (("source_manifest_sha256",bundle/"source-manifest.json"),("reference_sha256",reference),("completion_sha256",completion)):
        if receipt[key]!=digest(path.read_bytes()):raise ValueError("locked input changed: "+key)
    manifest=json.loads((bundle/"source-manifest.json").read_text())
    articles={a["sha256"] for a in manifest["articles"]}
    if articles!=set(receipt["articles"]):raise ValueError("locked article list mismatch")
    if digest((bundle/"source-regions.csv").read_bytes())!=manifest["regions_sha256"]:raise ValueError("source inventory changed")
    candidates={};loaded=set()
    for d in dirs:
        sha=digest((d/"source.xml").read_bytes())
        if sha in loaded:raise ValueError("duplicate article directory")
        # Do not interpret absent audit files as zero candidates.
        if not (d/"checks.csv").is_file() or not (d/"tables/table_checks.csv").is_file():
            raise ValueError("text and table audit required for each article")
        loaded.add(sha);candidates.update(load_candidates(d))
    if loaded!=articles:raise ValueError("candidate corpus does not match locked reference")
    return read_csv(reference),candidates

def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest="action",required=True)
    prep=s.add_parser("prepare");prep.add_argument("xml",nargs="+",type=Path);prep.add_argument("--out",type=Path,required=True)
    lock=s.add_parser("lock");lock.add_argument("--bundle",type=Path,required=True);lock.add_argument("--reference",type=Path,required=True);lock.add_argument("--completion",type=Path,required=True);lock.add_argument("--out",type=Path,required=True)
    for action in ("link","score"):
        q=s.add_parser(action)
        for name in ("bundle","reference","completion","lock","out"):q.add_argument("--"+name,type=Path,required=True)
        q.add_argument("dirs",type=Path,nargs="+")
        if action=="score":q.add_argument("--links",type=Path,required=True)
    a=p.parse_args()
    if a.action=="prepare":result=prepare(a.xml,a.out)
    elif a.action=="lock":result=lock_reference(a.bundle,a.reference,a.completion,a.out)
    else:
        refs,candidates=checked_inputs(a.bundle,a.reference,a.completion,a.lock,a.dirs)
        if a.action=="link":
            a.out.mkdir(parents=True,exist_ok=False)
            write_csv(a.out/"links.csv",LINK_FIELDS,[{"candidate_id":i} for i,c in candidates.items() if c["kind"] in {"text","table"}])
            with (a.out/"candidate-evidence.json").open("x",encoding="utf-8") as f:
                json.dump({i:c for i,c in candidates.items() if c["kind"] in {"text","table"}},f,ensure_ascii=False,indent=2)
            result={"reference_results":len(refs),"candidate_count":sum(c["kind"] in {"text","table"} for c in candidates.values())}
        else:
            result=score(refs,candidates,read_csv(a.links))
            with a.out.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
