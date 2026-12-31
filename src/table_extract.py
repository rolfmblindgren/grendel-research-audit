"""Conservative JATS table extraction; preserve anchors, do not infer data type/n."""
import argparse
import csv
import json
import re
from dataclasses import dataclass
from pathlib import Path
from src.audit import (NUMBER, PATTERN, RISK, classify, digest, get_article,
                       parse_xml, text_of, segments, metadata)

NUM = re.compile(rf"^{NUMBER}$")
PVAL = re.compile(rf"^(?:p\s*)?(?P<op><=|>=|[=<>≤≥])?\s*(?P<value>{NUMBER})$",re.I)
STAT = re.compile(rf"^(?P<test>t|F|χ\s*[²2]|chi\s*2|z|r)\s*(?:\(\s*(?P<df1>{NUMBER})\s*(?:,\s*(?P<df2>{NUMBER})\s*)?\))?\s*=\s*(?P<stat>{NUMBER})$",re.I)
PAIR = re.compile(rf"^(?P<mean>{NUMBER})\s*(?:±\s*(?P<sd1>{NUMBER})|\(\s*(?P<sd2>{NUMBER})\s*\))$")
N = re.compile(r"\b[nN]\s*=\s*(\d+)\b")
PH = {"p","p value","p values","p-value","p-values","pvalue","pvalues"}
STAT_H = {"test statistic","statistic","test statistics","anova or chi-square","test","test value"}
DF_H = {"df","df1","df2","df 1","df 2","numerator df","denominator df"}
MEAN_H={"mean","m"}
SD_H={"sd","standard deviation","standard deviations"}
MAX_CELLS=100_000

@dataclass(frozen=True)
class Cell:
    anchor:str
    text:str
    is_header:bool

def anchor(n):
    return n.getroottree().getpath(n)

def headers_for(grid,header_count,column):
    cells=[]
    for i in range(header_count):
        c=grid[i][column]
        if c and c not in cells: cells.append(c)
    return cells

def normalize(x):
    return " ".join(x.lower().replace("–","-").split())

def build_grid(table):
    """Expand HTML rowspan/colspan while preserving the physical cell anchor."""
    if table.xpath(".//*[local-name()='table']"):
        raise ValueError("nested tables unsupported")
    rows=table.xpath("./*[local-name()='tr']|./*[local-name()='thead' or local-name()='tbody' or local-name()='tfoot']/*[local-name()='tr']")
    if not rows:
        raise ValueError("no HTML table rows")
    filled={}
    header_rows=0
    for i,tr in enumerate(rows):
        nodes=tr.xpath("./*[local-name()='td' or local-name()='th']")
        head=(tr.getparent().tag.split("}")[-1]=="thead" or bool(nodes) and all(n.tag.split("}")[-1]=="th" for n in nodes))
        if head and i==header_rows: header_rows+=1
        col=0
        for node in nodes:
            while (i,col) in filled: col+=1
            rs=int(node.get("rowspan","1")); cs=int(node.get("colspan","1"))
            if rs<1 or cs<1 or i+rs>len(rows) or rs*cs>MAX_CELLS or len(filled)+rs*cs>MAX_CELLS:
                raise ValueError("invalid or excessive cell span")
            cell=Cell(anchor(node),text_of(node),node.tag.split("}")[-1]=="th")
            for ri in range(i,i+rs):
                for ci in range(col,col+cs):
                    if (ri,ci) in filled: raise ValueError("overlapping spans")
                    filled[ri,ci]=cell
            col+=cs
    if not filled: raise ValueError("empty grid")
    width=1+max(c for _,c in filled)
    if len(rows)*width>MAX_CELLS: raise ValueError("excessive grid geometry")
    grid=[[filled.get((i,j)) for j in range(width)] for i in range(len(rows))]
    if not header_rows: raise ValueError("no explicit header rows")
    if header_rows==len(rows): raise ValueError("no data rows")
    if any(c is None for row in grid for c in row): raise ValueError("ragged grid; association ambiguous")
    return grid,header_rows,rows

def unique_col(labels,allowed):
    found=[i for i,v in enumerate(labels) if v in allowed]
    return found[0] if len(found)==1 else None

def n_in_headers(cells):
    vals=[(int(m.group(1)),c.anchor) for c in cells for m in N.finditer(c.text)]
    nums={n for n,_ in vals}
    if len(nums)==1:
        return str(vals[0][0]),";".join(dict.fromkeys(a for _,a in vals))
    return "",""

def table_rows(raw):
    article=get_article(parse_xml(raw)); meta=metadata(article)
    article_id=meta["ids"].get("pmc") or meta["ids"].get("pmcid") or meta["ids"].get("doi") or "unknown"
    sha=digest(raw); global_risk=bool(RISK.search(" ".join(s["text"] for s in segments(article))))
    checks=[]; summaries=[]; table_log=[]
    for wrap in article.xpath(".//*[local-name()='table-wrap']"):
        tw=anchor(wrap)
        tables=wrap.xpath("./*[local-name()='table']")
        if len(tables)!=1:
            table_log.append({"table_anchor":tw,"status":"not_extracted","reason":"expected one HTML table"});continue
        try:
            grid,nh,physical=build_grid(tables[0])
        except (ValueError,TypeError) as e:
            table_log.append({"table_anchor":tw,"status":"not_extracted","reason":str(e)});continue
        h=[headers_for(grid,nh,i) for i in range(len(grid[0]))]
        labels=[normalize(cells[-1].text) if cells else "" for cells in h]
        context=" ".join(text_of(n) for n in wrap.xpath("./*[local-name()='caption' or local-name()='table-wrap-foot']"))
        risk=global_risk or bool(RISK.search(context)) or bool(re.search(r"\b(?:GLMM|GLM|Wald|likelihood ratio|robust|mixed model|adjusted)\b",context,re.I))
        pcol=unique_col(labels,PH); statcol=unique_col(labels,STAT_H)
        stat_numeric=[i for i,l in enumerate(labels) if l in {"t","f","z","r","χ²","χ2","chi2","f-value","t-value"}]
        d1col=unique_col(labels,{"df","df1","df 1","numerator df"}); d2col=unique_col(labels,{"df2","df 2","denominator df"})
        ncol=unique_col(labels,{"n","sample size"})
        mcol=unique_col(labels,MEAN_H); sdcol=unique_col(labels,SD_H)
        for ri,row in enumerate(grid[nh:], nh):
            # Repeated rowspans never synthesize a test linking the same cell to another row.
            row_anchor=anchor(physical[ri])
            def here(i):
                return i is not None and row[i].anchor.startswith(row_anchor+"/")
            def baseline():
                return {"article_id":article_id,"article_sha256":sha,"table_anchor":tw,"row_anchor":row_anchor}
            if here(pcol):
                pm=PVAL.fullmatch(row[pcol].text)
                g=None; stat_anchor=""; dfanchors=[]
                if pm and here(statcol):
                    sm=STAT.fullmatch(row[statcol].text)
                    if sm:
                        g=sm.groupdict();stat_anchor=row[statcol].anchor
                        if g["df1"] or g["df2"]: dfanchors=[stat_anchor]
                if pm and g is None and len(stat_numeric)==1:
                    si=stat_numeric[0]
                    if here(si) and NUM.fullmatch(row[si].text):
                        st=labels[si].replace("-value","")
                        g={"test":st,"stat":row[si].text,"df1":None,"df2":None}
                        stat_anchor=row[si].anchor
                        for key,i in (("df1",d1col),("df2",d2col)):
                            if here(i) and NUM.fullmatch(row[i].text):
                                g[key]=row[i].text;dfanchors.append(row[i].anchor)
                if g:
                    g.update(op=pm["op"] or "=",p=pm["value"])
                    result=classify(g,risk)
                    # Even explicit table headers may be misleading; candidate status only.
                    checks.append({**baseline(),**result,"stat_anchor":stat_anchor,
                        "p_anchor":row[pcol].anchor,"df_anchors":";".join(dfanchors),
                        "context_review":"required","extraction_method":"table-explicit-v0.3"})
            # Descriptive candidates first; n is merely reported header/row n, never verified.
            for i,c in enumerate(row):
                if not here(i):continue
                paired=PAIR.fullmatch(c.text)
                if paired and i not in {statcol,pcol}:
                    evidence="±" in c.text or bool(re.search(r"\b(?:SD|standard deviation)\b",context+" "+row[0].text+" "+" ".join(x.text for x in h[i]), re.I))
                    if not evidence: continue
                    mean=paired["mean"]; sd=paired["sd1"] or paired["sd2"]; sc=c.anchor
                    pair_kind="paired_values_sd_unconfirmed"
                elif mcol==i and here(sdcol) and NUM.fullmatch(c.text) and NUM.fullmatch(row[sdcol].text) and [x.text for x in h[i][:-1] if x.text]==[x.text for x in h[sdcol][:-1] if x.text]:
                    mean=c.text;sd=row[sdcol].text;sc=row[sdcol].anchor;pair_kind="separate_mean_sd_headers"
                else:continue
                n,na=n_in_headers(h[i])
                if here(ncol) and row[ncol].text.isdigit():
                    if n and n!=row[ncol].text:
                        n,na="",""
                    else:
                        n,na=row[ncol].text,row[ncol].anchor
                summaries.append({**baseline(),"source_anchor":c.anchor,"sd_anchor":sc,
                    "n_anchor":na,"scale_anchor":"","mean":mean,"sd":sd,"n":n,"items":"",
                    "lower":"","upper":"","data_type":"","sd_definition":"",
                    "candidate_kind":pair_kind,"review_status":"requires_manual_confirmation",
                    "column_header":" / ".join(x.text for x in h[i])})
        table_log.append({"table_anchor":tw,"status":"extracted","rows":len(grid)-nh,"columns":len(grid[0])})
    return checks,summaries,table_log

def write(path,rows,fields):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("xml",type=Path);p.add_argument("--out",type=Path,required=True)
    args=p.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    checks,summaries,log=table_rows(args.xml.read_bytes())
    write(args.out/"table_checks.csv",checks,["article_id","article_sha256","table_anchor","row_anchor","stat_anchor","p_anchor","df_anchors","rule","test","df1","df2","reported_stat","comparison","reported_p","computed_p","computed_p_min","computed_p_max","status","reason","context_review","extraction_method"])
    write(args.out/"granularity_candidates.csv",summaries,["article_id","article_sha256","table_anchor","row_anchor","source_anchor","sd_anchor","n_anchor","scale_anchor","mean","sd","n","items","lower","upper","data_type","sd_definition","candidate_kind","review_status","column_header"])
    summary={"tables":len(log),"tables_extracted":sum(t["status"]=="extracted" for t in log),
             "test_candidates":len(checks),"test_statuses":{k:sum(c["status"]==k for c in checks) for k in ("consistent_under_assumptions","candidate_inconsistency","not_checkable")},
             "descriptive_candidates":len(summaries),"with_reported_n":sum(bool(c["n"]) for c in summaries),"table_log":log}
    (args.out/"table_report.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:v for k,v in summary.items() if k!="table_log"}))

if __name__=="__main__":main()
