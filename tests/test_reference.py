from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from src.reference import prepare,lock_reference,write_csv,read_csv,score,REF_FIELDS

class ReferenceTests(TestCase):
    def test_source_only_and_lock(self):
        with TemporaryDirectory() as d:
            p=Path(d)/"reference"
            articles=prepare([Path("tests/synthetic.xml")],p)
            sha=articles[0]["sha256"]
            regions=read_csv(p/"source-regions.csv")
            self.assertTrue(any(r["kind"]=="td" for r in regions))
            self.assertNotIn("candidate_id",(p/"source-review.html").read_text())
            with self.assertRaises(ValueError):
                lock_reference(p,p/"reference.csv",p/"completion.csv",p/"lock.json")
            completion=p/"completed.csv"
            write_csv(completion,["article_sha256","reviewer","completed_utc","scope_complete","limitations"],
                      [{"article_sha256":sha,"reviewer":"synthetic","completed_utc":"2026-12-31T12:00:00Z","scope_complete":"yes","limitations":"fixture only"}])
            ref=p/"adjudicated.csv"
            write_csv(ref,REF_FIELDS,[{"reference_id":"r1","article_sha256":sha,"anchor":regions[0]["anchor"],
                "result_identity":"fixture result","truth":"consistent","rationale":"synthetic test of locking, not gold standard"}])
            self.assertEqual(lock_reference(p,ref,completion,p/"lock.json")["reference_count"],1)
            with self.assertRaises(FileExistsError):lock_reference(p,ref,completion,p/"lock.json")
    def test_score_abstention_and_duplicate(self):
        refs=[{"reference_id":str(i),"article_sha256":"a","truth":t} for i,t in enumerate(["inconsistent","inconsistent","consistent","consistent","not_checkable","inconsistent"])]
        statuses=["candidate_inconsistency","consistent_under_assumptions","consistent_under_assumptions","not_checkable","not_checkable","candidate_inconsistency","candidate_inconsistency"]
        c={str(i):{"kind":"text","row":{"article_sha256":"a","status":s}} for i,s in enumerate(statuses)}
        links=[{"candidate_id":str(i),"reference_id":str(i),"disposition":"match","reason":"fixture"} for i in range(5)]
        links += [{"candidate_id":"5","reference_id":"0","disposition":"duplicate","reason":"same test"},
                  {"candidate_id":"6","reference_id":"","disposition":"extraneous","reason":"wrong association"}]
        m=score(refs,c,links)
        self.assertEqual(m["matched_results"],5)
        self.assertEqual(m["missed_results"],1)
        self.assertEqual(m["conditional_classification"]["sensitivity"],.5)
        self.assertAlmostEqual(m["end_to_end_inconsistency_recall"],1/3)
        self.assertEqual(m["classification_coverage"],3/5)
        self.assertEqual(m["duplicate_candidates"],1)
        with self.assertRaises(ValueError):score(refs,c,links[:-1])
    def test_empty_denominators(self):
        m=score([],{},[])
        self.assertIsNone(m["extraction_recall"])
        self.assertIsNone(m["conditional_classification"]["specificity"])
    def test_duplicate_requires_match(self):
        ref=[{"reference_id":"r","article_sha256":"a","truth":"consistent"}]
        c={"c":{"kind":"text","row":{"article_sha256":"a","status":"consistent_under_assumptions"}}}
        with self.assertRaises(ValueError):
            score(ref,c,[{"candidate_id":"c","reference_id":"r","disposition":"duplicate","reason":"fixture"}])
