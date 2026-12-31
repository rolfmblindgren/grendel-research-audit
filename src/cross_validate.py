"""Generate a frozen-data-free, independent synthetic comparison for scrutiny."""
import argparse
import csv
from decimal import Decimal, localcontext
from pathlib import Path
import random
from src.granularity import grim, grimmer

FIELDS=["case_id","rule","mean","sd","n","digits_x","digits_sd","items","expected","python_status","python_proof"]

def cases():
    rng=random.Random(19841993)
    for rule in ("GRIM","GRIMMER"):
        for positive in (True,False):
            for i in range(100):
                n=rng.randint(3,6)
                items=rng.randint(1,3) if rule=="GRIM" else 1
                if positive:
                    vals=[Decimal(rng.randrange(0,3)) for _ in range(n*items)]
                    with localcontext() as ctx:
                        ctx.prec=60
                        m=sum(vals)/len(vals)
                        sd=(sum((x-m)**2 for x in vals)/(n-1)).sqrt() if rule=="GRIMMER" else None
                    mean=str(m.quantize(Decimal(".01")))
                    sd=str(sd.quantize(Decimal(".01"))) if sd is not None else ""
                elif rule=="GRIM":
                    # A strictly positive mean <= .04 cannot be an integer
                    # total divided by at most 18 (nearest positive >=1/18).
                    mean=f"0.0{rng.randint(1,4)}";sd=""
                else:
                    # Integer mean + tiny positive sample SD: n<=6, nonconstant
                    # integer observations with this mean need Q-S²/n >=2.
                    mean=f"{rng.randint(0,2)}.00";sd=f"0.0{rng.randint(1,4)}"
                result=grim(mean,n,items) if rule=="GRIM" else grimmer(mean,sd,n)
                yield {"case_id":f"{rule}-{positive}-{i:03}","rule":rule,"mean":mean,"sd":sd,"n":n,
                    "digits_x":2,"digits_sd":2,"items":items,"expected":"consistent_under_assumptions" if positive else "candidate_inconsistency",
                    "python_status":result.status,"python_proof":result.proof}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",required=True,type=Path)
    args=p.parse_args();args.out.parent.mkdir(parents=True,exist_ok=True)
    rows=list(cases())
    with args.out.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
    bad=[r for r in rows if r["expected"]!=r["python_status"]]
    print(f"{len(rows)} cases; Python agrees with construction in {len(rows)-len(bad)}")
    if bad:raise SystemExit(f"Unexpected Python outcomes: {bad[:3]}")
if __name__=="__main__":main()
