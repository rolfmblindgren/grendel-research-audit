import sqlite3
import tempfile
from pathlib import Path
from unittest import TestCase
from src.audit import audit
from src.review import load_candidates, open_log, record, export_log, render_candidate, bind_manifest

class ReviewTests(TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)
        self.xml=Path("tests/synthetic.xml")
        audit(self.xml,self.path)
        self.c=load_candidates(self.path,self.xml)
        self.cid=next(iter(self.c))
        self.db=open_log(self.path/"review.db")
        self.addCleanup(self.db.close)
    def test_load_and_blind(self):
        self.assertEqual(len(self.c),4)
        self.assertTrue(all(c["evidence"] for c in self.c.values()))
        self.assertNotIn("Automatisk resultat",render_candidate(self.c[self.cid],"token"))
        self.assertIn("Automatisk resultat",render_candidate(self.c[self.cid],"token",True))
    def test_valid_review_and_no_overwrite(self):
        record(self.db,self.c,self.cid,"A","not_checkable","Insufficient df")
        self.assertEqual(export_log(self.db)[0]["reviewer"],"A")
        with self.assertRaises(sqlite3.IntegrityError):
            record(self.db,self.c,self.cid,"A","consistent","New label")
        record(self.db,self.c,self.cid,"B","consistent","Recalculated")
        self.assertEqual(len(export_log(self.db)),2)
    def test_missing_rationale_rejected(self):
        with self.assertRaises(ValueError):
            record(self.db,self.c,self.cid,"A","consistent"," ")
    def test_hash_mismatch(self):
        bad=self.path/"bad.xml"
        bad.write_bytes(self.xml.read_bytes()+b"\n")
        with self.assertRaisesRegex(ValueError,"hash mismatch"):
            load_candidates(self.path,bad)
    def test_escaping(self):
        c=dict(self.c[self.cid],evidence={"anchor":"<script>alert(1)</script>"})
        self.assertIn("&lt;script&gt;",render_candidate(c,"token"))
        self.assertNotIn("<script>",render_candidate(c,"token"))
    def test_manifest_binding(self):
        bind_manifest(self.db,self.c)
        bind_manifest(self.db,self.c)
        with self.assertRaisesRegex(ValueError,"different candidate manifest"):
            bind_manifest(self.db,{self.cid:self.c[self.cid]})
