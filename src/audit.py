"""Development prototype. Candidate flags are not verified reporting errors."""
import argparse
import csv
import hashlib
import json
import math
import re
import sys
import time
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from lxml import etree
from scipy import __version__ as scipy_version
from scipy.stats import t, f, chi2, norm

EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest"
OAI = "https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/"
RULE = "p-interval-v0.1"
DEVELOPMENT_QUERY = ('(TITLE_ABS:ADHD OR TITLE_ABS:"attention deficit hyperactivity disorder" '
                     'OR TITLE_ABS:"attention-deficit/hyperactivity disorder" '
                     'OR TITLE_ABS:"attention-deficit hyperactivity disorder") AND OPEN_ACCESS:y '
                     'AND FIRST_PDATE:[2015-01-01 TO 2015-12-31]')
NUMBER = r"[+−-]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+\-]?\d+)?"
PATTERN = re.compile(
    rf"(?<![\w])(?P<test>t|F|χ\s*[²2]|chi\s*2|z|r)\s*"
    rf"(?:\(\s*(?P<df1>{NUMBER})\s*(?:,\s*(?P<df2>{NUMBER})\s*)?\))?"
    rf"\s*=\s*(?P<stat>{NUMBER})\s*[,;]?\s*"
    rf"p\s*(?P<op><=|>=|[=<>≤≥])\s*(?P<p>{NUMBER})(?![\w]|\.\d)", re.I)
RISK = re.compile(r"one[- ](?:sided|tailed)|1[- ]tailed|adjusted\s+p|corrected\s+p|"
                  r"p[- ]values?\s+(?:were\s+)?(?:adjusted|corrected)|"
                  r"Bonferroni|Holm|FDR|Benjamini|permutation|bootstrap|"
                  r"multiple comparisons|Greenhouse.Geisser", re.I)

def utc():
    return datetime.now(timezone.utc).isoformat()

def digest(b):
    return hashlib.sha256(b).hexdigest()

def fetch(url, attempts=2):
    last = None
    for i in range(attempts):
        try:
            with urlopen(Request(url, headers={"User-Agent":"GrendelResearchAudit/0.1 (development research)"}), timeout=30) as response:
                return response.read()
        except Exception as exc:
            last = exc
            if i + 1 < attempts:
                time.sleep(2 ** i)
    raise RuntimeError(f"{url}: {last}") from last

def parse_xml(raw):
    return etree.fromstring(raw, parser=etree.XMLParser(resolve_entities=False, no_network=True, recover=False))

def get_article(root):
    if etree.QName(root).localname == "article":
        return root
    articles = root.xpath("//*[local-name()='article']")
    if len(articles) != 1:
        raise ValueError(f"expected one JATS article, got {len(articles)}")
    return articles[0]

def text_of(node):
    return re.sub(r"\s+", " ", "".join(node.itertext())).strip()

def metadata(article):
    nodes = article.xpath(".//*[local-name()='article-meta']/*[local-name()='permissions']//*[local-name()='license']")
    licenses = [{"text":text_of(n), "hrefs":[str(v) for v in n.xpath(".//@*[local-name()='href']")]} for n in nodes]
    ids = {n.get("pub-id-type"):text_of(n) for n in article.xpath(".//*[local-name()='article-meta']/*[local-name()='article-id']")}
    titles = article.xpath(".//*[local-name()='article-meta']//*[local-name()='article-title']")
    return {"ids":ids, "title":text_of(titles[0]) if titles else "", "licenses":licenses}

def segments(article):
    # Paragraphs and table cells are atomic units; no cross-cell stitching.
    nodes = article.xpath("./*[local-name()='body' or local-name()='front']//*[local-name()='p' or local-name()='td' or local-name()='th']")
    for n in nodes:
        if n.xpath("ancestor::*[local-name()='ref-list' or local-name()='td' or local-name()='th']"):
            continue
        txt = text_of(n)
        if txt:
            yield {"anchor":n.getroottree().getpath(n), "source_type":etree.QName(n).localname, "text":txt}

def rounded_interval(raw):
    d = Decimal(raw.replace("−","-"))
    quantum = Decimal(1).scaleb(d.as_tuple().exponent)
    return float(d-quantum/2), float(d+quantum/2)

def probability(kind, stat, d1, d2):
    if kind == "t":
        return 2*t.sf(abs(stat), d1)
    if kind == "z":
        return 2*norm.sf(abs(stat))
    if kind == "f":
        return f.sf(stat, d1, d2)
    if kind == "chi2":
        return chi2.sf(stat, d1)
    if kind == "r":
        if abs(stat) >= 1:
            return 0.0
        return 2*t.sf(abs(stat)*math.sqrt(d1/(1-stat**2)), d1)
    raise ValueError(kind)

def classify(g, context_risk=False):
    kind = g["test"].lower().replace(" ","")
    if kind.startswith(("χ", "chi")): kind = "chi2"
    vals = {k:float(g[k].replace("−","-")) if g[k] else None for k in ("df1","df2","stat","p")}
    d1,d2,s,p = (vals[x] for x in ("df1","df2","stat","p"))
    op = g["op"].replace("≤","<=").replace("≥",">=")
    out = {"test":kind, "df1":g["df1"], "df2":g["df2"], "reported_stat":g["stat"],
           "reported_p":g["p"], "comparison":op, "rule":RULE,
           "status":"not_checkable", "reason":"", "computed_p":None,
           "computed_p_min":None, "computed_p_max":None}
    if not 0 <= p <= 1 or not all(math.isfinite(v) for v in vals.values() if v is not None):
        out["reason"]="reported values outside numerical domain"; return out
    if kind in {"t","chi2","r","f"} and (d1 is None or d1 <= 0):
        out["reason"]="missing or invalid degrees of freedom"; return out
    if kind == "f" and (d2 is None or d2 <= 0):
        out["reason"]="missing or invalid denominator degrees of freedom"; return out
    if kind not in {"f"} and d2 is not None:
        out["reason"]="unexpected second degrees of freedom"; return out
    if kind == "z" and d1 is not None:
        out["reason"]="unexpected degrees of freedom"; return out
    if kind in {"f","chi2"} and s < 0 or kind == "r" and abs(s) > 1:
        out["reason"]="statistic outside numerical domain"; return out
    low,high = rounded_interval(g["stat"])
    if kind in {"f","chi2"}: low=max(0,low)
    if kind == "r": low=max(-1,low); high=min(1,high)
    candidates=[probability(kind,x,d1,d2) for x in [low,high]+([0.] if low<=0<=high else [])]
    a,b=min(candidates),max(candidates)
    pl,ph=rounded_interval(g["p"])
    # Equality permits rounding; report inequalities as given (no invented extra precision).
    epsilon=1e-12
    pl=max(0,pl); ph=min(1,ph)
    compatible = {"=": a <= ph+epsilon and b >= pl-epsilon,
                  "<": a < p+epsilon, "<=":a<=p+epsilon,
                  ">":b>p-epsilon, ">=":b>=p-epsilon}[op]
    out.update(computed_p=probability(kind,s,d1,d2),computed_p_min=a,computed_p_max=b,
               status="consistent_under_assumptions" if compatible else "candidate_inconsistency",
               reason="standard reference distribution; two-sided t/z/r; printed statistic rounding; verify context")
    if context_risk:
        out.update(status="not_checkable", reason="reference calculation only; possible adjustment, alternative distribution or sidedness; review context")
    return out

def audit_article(raw):
    article=get_article(parse_xml(raw))
    info=metadata(article)
    seg=list(segments(article))
    # Conservative whole-article risk detection avoids falsely treating adjusted p as unadjusted.
    risk=bool(RISK.search(" ".join(s["text"] for s in seg)))
    rows=[]
    for piece in seg:
        for m in PATTERN.finditer(piece["text"]):
            row=classify(m.groupdict(), risk)
            row.update(source_anchor=piece["anchor"], source_type=piece["source_type"],
                       raw=m.group(), offset_start=m.start(), offset_end=m.end(),
                       segment_sha256=digest(piece["text"].encode()),
                       article_sha256=digest(raw))
            rows.append(row)
    return info,seg,rows,risk

def save_json(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def write_csv(path,rows,fields):
    with path.open("w", newline="",encoding="utf-8") as fp:
        w=csv.DictWriter(fp,fieldnames=fields,extrasaction="ignore")
        w.writeheader(); w.writerows(rows)

FIELDS=["source_anchor","source_type","offset_start","offset_end","raw","segment_sha256","article_sha256","rule","test","df1","df2","reported_stat","comparison","reported_p","computed_p","computed_p_min","computed_p_max","status","reason"]

def query(out):
    url=EPMC+"/search?"+urlencode({"query":DEVELOPMENT_QUERY,"format":"json","pageSize":100})
    raw=fetch(url); result=json.loads(raw)
    (out/"search.json").write_bytes(raw)
    save_json(out/"search_manifest.json",{"query":DEVELOPMENT_QUERY,"url":url,"retrieved_utc":utc(),
         "sha256":digest(raw),"hit_count":result["hitCount"],"note":"Development query only; first 100 hits, not frozen pilot sample."})
    print("Development query:",result["hitCount"],"hits (first 100 metadata records saved)")

def download(id,out):
    if not re.fullmatch(r"PMC\d+",id): raise ValueError("invalid PMCID")
    sources=[EPMC+f"/{id}/fullTextXML",OAI+"?"+urlencode({"verb":"GetRecord","identifier":"oai:pubmedcentral.nih.gov:"+id[3:],"metadataPrefix":"pmc"})]
    events=[]
    for url in sources:
        try:
            raw=fetch(url,attempts=1)
            article=get_article(parse_xml(raw))
            meta=metadata(article)
            if meta["ids"].get("pmc") not in {id,id[3:]} and meta["ids"].get("pmcid") not in {id,id[3:]}:
                raise ValueError("Article identity not verified")
            if not meta["licenses"]:
                raise ValueError("No explicit license found; manual review required")
            events.append({"url":url,"status":"ok","sha256":digest(raw),"retrieved_utc":utc()})
            (out/"source.xml").write_bytes(raw)
            save_json(out/"retrieval.json",events)
            return
        except Exception as exc:
            events.append({"url":url,"status":"technical_error","reason":str(exc),"retrieved_utc":utc()})
            save_json(out/"retrieval.json",events)
    raise RuntimeError("No verified JATS article downloaded; see retrieval.json")

def audit(xml,out):
    raw=xml.read_bytes()
    info, seg, rows, risk=audit_article(raw)
    write_csv(out/"segments.csv",seg,["anchor","source_type","text"])
    write_csv(out/"checks.csv",rows,FIELDS)
    statuses={s:sum(r["status"]==s for r in rows) for s in ("consistent_under_assumptions","candidate_inconsistency","not_checkable")}
    save_json(out/"report.json",{"created_utc":utc(),"source_sha256":digest(raw),"metadata":info,
        "rule":RULE,"scipy":scipy_version,"segments":len(seg),"matches":len(rows),"statuses":statuses,
        "whole_article_context_risk":risk,"coverage":"unknown; regex-only prototype, no claim of all tests captured",
        "interpretation":"Development output, not verified errors; all flags need human review."})
    print(json.dumps({"segments":len(seg),"matches":len(rows),"statuses":statuses},ensure_ascii=False))

def main():
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest="cmd",required=True)
    for cmd in ("search-dev","fetch","audit"):
        a=sub.add_parser(cmd); a.add_argument("--out",type=Path,required=True)
        if cmd=="fetch": a.add_argument("pmcid")
        if cmd=="audit": a.add_argument("xml",type=Path)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    if args.cmd=="search-dev": query(args.out)
    elif args.cmd=="fetch": download(args.pmcid,args.out)
    else: audit(args.xml,args.out)

if __name__=="__main__":
    try: main()
    except Exception as exc:
        print(f"ERROR: {exc}",file=sys.stderr); sys.exit(1)
