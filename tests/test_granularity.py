from decimal import Decimal, localcontext
from itertools import combinations_with_replacement
import random
import unittest
from src.granularity import grim, grimmer, check_row, interval, reachable

OK="consistent_under_assumptions"
BAD="candidate_inconsistency"
UNKNOWN="not_checkable"

def fmt(d):
    return str(d.quantize(Decimal(".01")))

def summary(xs):
    with localcontext() as ctx:
        ctx.prec=60
        mean=sum(map(Decimal,xs))/len(xs)
        sd=(sum((Decimal(x)-mean)**2 for x in xs)/(len(xs)-1)).sqrt()
        return mean,sd

def possible(mean,sd,truth):
    m=Decimal(mean); d=Decimal(sd); half=Decimal(".005")
    return any(abs(x-m)<=half and abs(y-d)<=half for x,y in truth)

class GranularityTests(unittest.TestCase):
    def test_grim_100_positive_and_negative(self):
        rng=random.Random(7021)
        for i in range(100):
            n=rng.randint(2,9)
            xs=[rng.randint(-2,4) for _ in range(n)]
            m=fmt(Decimal(sum(xs))/n)
            with self.subTest(positive=i):
                self.assertEqual(grim(m,n,lower=-2,upper=4).status,OK)
            # Independent enumeration of all possible totals; pick impossible rounded value.
            impossible=[f"{k/100:.2f}" for k in range(-200,401)
                if not any(abs(Decimal(k)/100-Decimal(s)/n)<=Decimal(".005")
                           for s in range(-2*n,4*n+1))]
            q=rng.choice(impossible)
            with self.subTest(negative=i):
                self.assertEqual(grim(q,n,lower=-2,upper=4).status,BAD)

    def test_grimmer_100_positive_and_negative(self):
        rng=random.Random(7022)
        truth={n:[summary(xs) for xs in combinations_with_replacement(range(-1,4),n)] for n in range(2,7)}
        for i in range(100):
            n=rng.randint(2,6)
            m,s=map(fmt,rng.choice(truth[n]))
            with self.subTest(positive=i):
                self.assertEqual(grimmer(m,s,n,-1,3).status,OK)
            # Hold mean fixed and sample impossible SD within the numerical domain.
            while True:
                d=f"{rng.randrange(0,401)/100:.2f}"
                if not possible(m,d,truth[n]): break
            with self.subTest(negative=i):
                self.assertEqual(grimmer(m,d,n,-1,3).status,BAD)

    def test_precision_and_negative_ties(self):
        self.assertEqual(grim("0.1",4).status,BAD)
        self.assertEqual(grim("-0.13",8).status,OK)
        self.assertEqual(grim("-0.12",8).status,OK)
        self.assertEqual(grim(".100",10).status,OK)
        self.assertNotEqual(interval("0.1"),interval("0.10"))

    def test_grim_items(self):
        self.assertEqual(grim("1.25",2,2,1,5).status,OK)
        self.assertEqual(grim("1.20",2,2,1,5).status,BAD)

    def test_grimmer_variance_bounds(self):
        self.assertEqual(grimmer("1.0","0.00",4,1,5).status,OK)
        self.assertEqual(grimmer("1.0","1.00",4,1,5).status,BAD)
        self.assertEqual(grimmer("7.3","2.51",12).status,BAD)

    def test_unknowns_and_limits(self):
        self.assertIsNone(reachable(100,100,work_limit=1))
        self.assertEqual(grimmer("50","20",1000,0,100).status,UNKNOWN)
        self.assertEqual(grimmer("2","1",5,sd_definition="population").status,UNKNOWN)
        self.assertEqual(grim(1.0,4).status,UNKNOWN)
        self.assertEqual(grim("1.00",0).status,UNKNOWN)

    def test_csv_guard(self):
        row={"article_id":"synthetic","source_anchor":"/x","n_anchor":"/n",
             "scale_anchor":"/scale","sd_anchor":"/sd","article_sha256":"a"*64,
             "mean":"1.25","sd":"0.50","n":"4","items":"1","lower":"1","upper":"5",
             "data_type":"integer","sd_definition":"sample"}
        outputs=list(check_row(row))
        self.assertEqual([r["status"] for r in outputs],[OK,OK])
        self.assertEqual(outputs[1]["source_anchor"],"/x")
        outputs=list(check_row({**row,"n_anchor":""}))
        self.assertEqual([r["status"] for r in outputs],[UNKNOWN,UNKNOWN])
        outputs=list(check_row({**row,"data_type":"unweighted_integer_item_average","items":"2"}))
        self.assertEqual(outputs[1]["status"],UNKNOWN)

if __name__=="__main__":
    unittest.main()
