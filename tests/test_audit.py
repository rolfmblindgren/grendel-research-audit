import unittest
from pathlib import Path
from src.audit import audit_article, classify, PATTERN, rounded_interval

def check(s,risk=False):
    return classify(PATTERN.search(s).groupdict(),risk)

class AuditTests(unittest.TestCase):
    def test_fixture(self):
        info,segments,rows,risk=audit_article(Path("tests/synthetic.xml").read_bytes())
        self.assertEqual([r["status"] for r in rows],["consistent_under_assumptions","candidate_inconsistency","consistent_under_assumptions","not_checkable"])
        self.assertEqual(len({r["source_anchor"] for r in rows}),4)
        self.assertTrue(all(r["segment_sha256"] for r in rows))
        self.assertFalse(risk)
    def test_preserve_precision(self):
        self.assertEqual(rounded_interval(".050"),(.0495,.0505))
    def test_negative_t(self):
        self.assertEqual(check("t(28) = -0.20, p = .84")["status"],"consistent_under_assumptions")
    def test_adjustment(self):
        row=check("z = 1.23, p = .03",True)
        self.assertEqual(row["status"],"not_checkable")
        self.assertGreater(row["computed_p"],.20)
    def test_inequality(self):
        self.assertEqual(check("z = 0.00, p < .05")["status"],"candidate_inconsistency")
    def test_wrong_df(self):
        self.assertEqual(check("F(2) = 4.20, p = .05")["status"],"not_checkable")
    def test_chi(self):
        self.assertEqual(check("χ²(1) = 3.84, p = .05")["status"],"consistent_under_assumptions")
    def test_domain(self):
        self.assertEqual(check("z = 1.23, p = 2.03")["status"],"not_checkable")
    def test_correlation(self):
        self.assertEqual(check("r(28) = .50, p < .01")["status"],"consistent_under_assumptions")
    def test_no_cross_cell(self):
        _,_,rows,_=audit_article(Path("tests/synthetic.xml").read_bytes())
        self.assertEqual(len(rows),4)
    def test_bad_xml(self):
        with self.assertRaises(Exception): audit_article(b"<html>error</html>")

if __name__=="__main__": unittest.main()
