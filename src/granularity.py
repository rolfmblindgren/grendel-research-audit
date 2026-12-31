"""Exact rational consistency checks for documented discrete data.

Closed rounding intervals deliberately permit either tie convention. No result
is evidence of misconduct. Inputs are curated, source-anchored observations.
"""
from dataclasses import asdict, dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from functools import lru_cache
import argparse
import csv
import json
import math
from pathlib import Path

RULE_VERSION = "granularity-v0.2"
MAX_N = 100_000
MAX_SUMS = 10_000
MAX_DP_WORK = 500_000
MAX_DP_STATES = 50_000

@dataclass(frozen=True)
class Result:
    status: str
    reason: str
    proof: str
    witness_sum: int | None = None
    witness_sum_squares: int | None = None

def unknown(reason):
    return Result("not_checkable", reason, "none")

def bad(reason):
    return Result("candidate_inconsistency", reason, "necessary_condition_failed")

def interval(raw):
    # Preserve printed precision; reject floats (lost trailing zeroes).
    if not isinstance(raw, str) or not raw.strip() or len(raw) > 50:
        raise ValueError("printed decimal string required")
    try:
        d = Decimal(raw.strip().replace("−", "-"))
    except InvalidOperation as exc:
        raise ValueError("invalid printed decimal") from exc
    if not d.is_finite() or abs(d.as_tuple().exponent) > 12 or abs(d) > 10**12:
        raise ValueError("unsupported decimal magnitude or precision")
    value = Fraction(d)
    half = Fraction(Decimal(1).scaleb(d.as_tuple().exponent)) / 2
    return value-half, value+half

def bounds(n, items, lower, upper):
    if type(n) is not int or not 1 <= n <= MAX_N:
        raise ValueError("positive integral n required within implementation limit")
    if type(items) is not int or not 1 <= items <= MAX_N:
        raise ValueError("positive integral items required within implementation limit")
    if (lower is None) != (upper is None):
        raise ValueError("both score bounds or neither required")
    if lower is not None:
        if type(lower) is not int or type(upper) is not int or lower > upper:
            raise ValueError("ordered integer score bounds required")
        if max(abs(lower), abs(upper)) > 10**6:
            raise ValueError("score bounds exceed implementation limit")

def sum_range(mean, n, items, lower, upper):
    lo, hi = interval(mean)
    den = n*items
    start, end = math.ceil(lo*den), math.floor(hi*den)
    if lower is not None:
        start, end = max(start, den*lower), min(end, den*upper)
    return start, end

def grim(mean, n, items=1, lower=None, upper=None):
    """Unweighted mean of n observations, each averaging items integer scores."""
    try:
        bounds(n, items, lower, upper)
        start, end = sum_range(mean, n, items, lower, upper)
    except ValueError as e:
        return unknown(str(e))
    if start > end:
        return bad("no integer total in the reported mean's rounding interval")
    return Result("consistent_under_assumptions", "at least one integer total is feasible",
                  "integer_total_witness", start)

def min_q(n, total):
    # Convexity: spread the integer total as evenly as possible.
    a, r = divmod(total, n)
    return (n-r)*a*a + r*(a+1)*(a+1)

def max_q(n, total, lower, upper):
    # Convexity: concentrate remaining mass at the endpoints.
    if upper == lower:
        return n*lower*lower
    k, r = divmod(total-n*lower, upper-lower)
    return k*upper*upper + (lower+r)**2 + (n-k-1)*lower*lower if r else k*upper*upper+(n-k)*lower*lower

@lru_cache(maxsize=8)
def reachable(n, width, work_limit=MAX_DP_WORK):
    """All (sum, sum of squares) for n integers in [0,width], or None if capped."""
    if n*(width+1) > work_limit or width > MAX_DP_STATES:
        return None
    states={(0,0)}
    work=0
    for _ in range(n):
        work+=len(states)*(width+1)
        if work>work_limit:
            return None
        states={(s+x,q+x*x) for s,q in states for x in range(width+1)}
        if len(states)>MAX_DP_STATES:
            return None
    return frozenset(states)

def grimmer(mean, sd, n, lower=None, upper=None, sd_definition="sample"):
    """Integer observations (not multi-item averages); exact sample-SD constraints.

    Without completed bounded enumeration, passing analytic conditions is *not*
    proof of feasibility. Exceeding a cap never yields an inconsistency.
    """
    try:
        bounds(n,1,lower,upper)
        if n<2 or sd_definition!="sample":
            return unknown("n>=2 and documented sample SD (n-1 divisor) required")
        slo, shi=interval(sd)
        if Decimal(sd.replace("−","-"))<0:
            return unknown("negative reported SD outside domain")
        slo=max(Fraction(0),slo)
        start,end=sum_range(mean,n,1,lower,upper)
    except (ValueError, InvalidOperation) as e:
        return unknown(str(e))
    if start>end:
        return bad("mean fails GRIM")
    if end-start+1>MAX_SUMS:
        return unknown("too many candidate integer totals")
    # Q = (n-1)*s² + S²/n. Q and S have identical parity.
    candidates={}
    for s in range(start,end+1):
        qlo=max(math.ceil((n-1)*slo*slo+Fraction(s*s,n)), min_q(n,s))
        qhi=math.floor((n-1)*shi*shi+Fraction(s*s,n))
        if lower is not None:
            qhi=min(qhi,max_q(n,s,lower,upper))
        qlo+=(s-qlo)%2
        if qlo<=qhi:
            candidates[s]=(qlo,qhi)
    if not candidates:
        return bad("no integer sum of squares satisfies SD interval, parity and attainable moment bounds")
    if lower is None:
        # Even without declared bounds, Q gives a finite absolute bound. Only
        # use exact enumeration if the derived bound is computationally tractable.
        extent=math.isqrt(max(qhi for _,qhi in candidates.values()))
        lb,ub=-extent,extent
    else:
        lb,ub=lower,upper
    states=reachable(n,ub-lb)
    if states is None:
        return Result("not_checkable","analytic necessary conditions passed; exact enumeration exceeded work limit",
                      "necessary_conditions_passed")
    for shifted_s,shifted_q in sorted(states):
        s=shifted_s+n*lb
        q=shifted_q+2*lb*shifted_s+n*lb*lb
        if s in candidates and candidates[s][0]<=q<=candidates[s][1]:
            return Result("consistent_under_assumptions","at least one integer sample realizes both rounding intervals",
                          "exact_moment_witness",s,q)
    return Result("candidate_inconsistency","exhaustive integer state search found no feasible sample",
                  "exhaustive_moment_search")

FIELDS=["article_id","source_anchor","n_anchor","scale_anchor","sd_anchor","article_sha256",
        "mean","sd","n","items","lower","upper","data_type","sd_definition"]
def integer(value, optional=False):
    if optional and not value:
        return None
    return int(value)

def check_row(row):
    """No statistical result is associated across cells unless a reviewer supplies anchors."""
    base={k:(row.get(k) or "") for k in FIELDS}
    def emit(rule,result):
        return {**base,"rule":rule,"rule_version":RULE_VERSION,**asdict(result)}
    unknown_input=None
    required=["article_id","source_anchor","n_anchor","scale_anchor","article_sha256"]
    if not all(base[k].strip() for k in required):
        unknown_input="missing source, n, scale or provenance anchor"
    elif len(base["article_sha256"])!=64 or any(c not in "0123456789abcdef" for c in base["article_sha256"].lower()):
        unknown_input="invalid article SHA-256"
    elif base["data_type"] not in {"integer","unweighted_integer_item_average"}:
        unknown_input="unconfirmed discrete data type"
    try:
        n=integer(base["n"]); items=integer(base["items"])
        lo=integer(base["lower"],True); hi=integer(base["upper"],True)
        if base["data_type"]=="integer" and items!=1:
            unknown_input="integer observations require items=1"
    except (ValueError,TypeError):
        unknown_input="invalid or missing n, items or bounds"
    g=unknown(unknown_input) if unknown_input else grim(base["mean"],n,items,lo,hi)
    yield emit("GRIM",g)
    if base["sd"].strip():
        problem=unknown_input
        if not problem and not base["sd_anchor"].strip(): problem="missing SD source anchor"
        if not problem and (base["data_type"]!="integer" or items!=1): problem="GRIMMER restricted to integer observation-level data"
        if not problem and base["sd_definition"]!="sample": problem="sample SD divisor not documented"
        yield emit("GRIMMER",unknown(problem) if problem else grimmer(base["mean"],base["sd"],n,lo,hi,base["sd_definition"]))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path)
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    with args.input.open(newline="",encoding="utf-8") as f:
        reader=csv.DictReader(f)
        if not set(FIELDS).issubset(reader.fieldnames or []):
            p.error("input columns must contain: "+", ".join(FIELDS))
        rows=[result for row in reader for result in check_row(row)]
    args.out.parent.mkdir(parents=True,exist_ok=True)
    fields=FIELDS+["rule","rule_version","status","reason","proof","witness_sum","witness_sum_squares"]
    with args.out.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields)
        w.writeheader(); w.writerows(rows)
    print(json.dumps({k:sum(r["status"]==k for r in rows) for k in
        ("consistent_under_assumptions","candidate_inconsistency","not_checkable")}))

if __name__=="__main__":
    main()
