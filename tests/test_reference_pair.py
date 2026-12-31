from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from src.reference import prepare,read_csv,write_csv,lock_reference,REF_FIELDS
from src.reference_pair import prepare_pair,finalize_pair,MAP_FIELDS,COMPLETE_FIELDS

class PairTests(TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.p=Path(self.tmp.name);self.bundle=self.p/"bundle"
        a=prepare([Path("tests/synthetic.xml")],self.bundle)[0]
        self.sha=a["sha256"];self.anchor=read_csv(self.bundle/"source-regions.csv")[0]["anchor"]
        self.a=self.review("reviewA",[self.row("a1","consistent"),self.row("a2","inconsistent")])
        self.b=self.review("reviewB",[self.row("b1","inconsistent")])
        self.final=self.review("adjudicator",[self.row("f1","consistent"),self.row("f2","inconsistent")])
        self.links=[dict(side="A",reference_id="a1",disposition="include",adjudicated_id="f1",reason="same result"),
                    dict(side="A",reference_id="a2",disposition="include",adjudicated_id="f2",reason="missed by B"),
                    dict(side="B",reference_id="b1",disposition="include",adjudicated_id="f1",reason="same result, disagreement")]
    def row(self,rid,truth):
        return dict(reference_id=rid,article_sha256=self.sha,anchor=self.anchor,result_identity=rid,truth=truth,rationale="synthetic")
    def review(self,name,rows):
        folder=self.p/name;folder.mkdir();r=folder/"ref.csv";c=folder/"completion.csv";l=folder/"lock.json"
        write_csv(r,REF_FIELDS,rows);write_csv(c,COMPLETE_FIELDS,[dict(article_sha256=self.sha,reviewer=name,completed_utc="2026-12-31T12:00:00Z",scope_complete="yes",limitations="synthetic only")])
        lock_reference(self.bundle,r,c,l)
        return r,c,l
    def finish(self):
        m=self.p/"mapping.csv";write_csv(m,MAP_FIELDS,self.links)
        return finalize_pair(self.bundle,self.a,self.b,self.final[0],self.final[1],m,self.p/"result")
    def test_pair(self):
        out=self.p/"draft";prepare_pair(self.bundle,self.a,self.b,out)
        self.assertEqual(len(read_csv(out/"adjudication-map.csv")),3)
        r=self.finish();self.assertEqual(r["both_reviewers"],1)
        self.assertEqual(r["one_reviewer_only"],1);self.assertEqual(r["pre_adjudication_truth_agreement"],0)
        self.assertTrue((self.p/"result"/"reference-lock.json").exists())
    def test_omission(self):
        self.links.pop()
        with self.assertRaisesRegex(ValueError,"every submitted"):self.finish()
    def test_modified_review(self):
        self.a[0].write_text(self.a[0].read_text()+"\n")
        with self.assertRaisesRegex(ValueError,"lock mismatch"):self.finish()
    def test_same_review(self):
        self.b=self.a
        with self.assertRaisesRegex(ValueError,"distinct"):self.finish()
    def test_duplicate_without_primary(self):
        self.links[1]["disposition"]="duplicate"
        with self.assertRaisesRegex(ValueError,"duplicate must"):self.finish()
    def test_adjudicator_alone_needs_reason(self):
        self.links[1].update(disposition="exclude",adjudicated_id="")
        with self.assertRaisesRegex(ValueError,"adjudicator-only"):self.finish()
