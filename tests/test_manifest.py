import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,mock
from src.manifest import dedup,paginate,doi_norm,DEV_SEED

class ManifestTests(TestCase):
    def setUp(self):
        self.rows=[{"source":"MED","id":"1","doi":"https://doi.org/10.123/a","pmcid":"PMC1","title":"a"},
            {"source":"PMC","id":"PMC1","doi":"10.123/A","pmcid":"PMC1","title":"a"},
            {"source":"MED","id":"2","doi":"10.123/b","pmcid":"PMC2","title":"b"}]
    def test_dedup_order_independent(self):
        a=dedup(self.rows,DEV_SEED); b=dedup(list(reversed(self.rows)),DEV_SEED)
        self.assertEqual(a,b);self.assertEqual(len(a),2)
        self.assertEqual(sum(r["duplicate_count"] for r in a),1)
        self.assertTrue(all(r["screening_decision"]=="pending" for r in a))
    def test_transitive_conflict(self):
        rows=self.rows+[{"source":"MED","id":"3","doi":"10.123/a","pmcid":"PMC2"}]
        d=dedup(rows,DEV_SEED)
        self.assertEqual(len(d),1);self.assertEqual(d[0]["screening_decision"],"identity_conflict")
    def test_doi(self):
        self.assertEqual(doi_norm(" HTTPS://DOI.ORG/10.123/Abc "),"10.123/abc")
    def test_pagination(self):
        def page(rows,nxt):return json.dumps({"hitCount":3,"nextCursorMark":nxt,"resultList":{"result":rows}}).encode()
        with TemporaryDirectory() as d:
            p=Path(d)/"snapshot"
            with mock.patch("src.manifest.fetch",side_effect=[page(self.rows[:2],"abc"),page(self.rows[2:],"def")]):
                self.assertEqual(paginate("dev",p,page_size=2),self.rows)
            self.assertTrue(json.loads((p/"retrieval-progress.json").read_text())["complete"])
    def test_cursor_repeat_fails(self):
        page=json.dumps({"hitCount":3,"nextCursorMark":"*","resultList":{"result":self.rows[:1]}}).encode()
        with TemporaryDirectory() as d:
            p=Path(d)/"snapshot"
            with mock.patch("src.manifest.fetch",return_value=page):
                with self.assertRaises(ValueError):paginate("dev",p)
            self.assertFalse(json.loads((p/"retrieval-progress.json").read_text())["complete"])
    def test_screening_cannot_skip_pending(self):
        from src.manifest import select_first_eligible
        ranked=dedup(self.rows,DEV_SEED)
        d=[dict(rank=r["rank"],canonical_id=r["canonical_id"],decision="include",reviewer="reviewer",screened_utc="2026-12-31T00:00:00Z") for r in ranked]
        self.assertEqual(select_first_eligible(ranked,d,1),ranked[:1])
        with self.assertRaises(ValueError):select_first_eligible(ranked,d[1:],1)
        with self.assertRaises(ValueError):select_first_eligible(ranked,[{**d[0],"decision":"exclude"},d[1]],1)
        self.assertEqual(select_first_eligible(ranked,[{**d[0],"decision":"exclude","exclusion_reason":"not eligible"},d[1]],1),ranked[1:])

    def test_duplicate_page_rejected(self):
        page=lambda rows,nxt:json.dumps({"hitCount":3,"nextCursorMark":nxt,"resultList":{"result":rows}}).encode()
        with TemporaryDirectory() as d:
            p=Path(d)/"snapshot"
            with mock.patch("src.manifest.fetch",side_effect=[page(self.rows[:2],"next"),page(self.rows[1:],"end")]):
                with self.assertRaisesRegex(ValueError,"repeated source record"):paginate("dev",p,2)
            self.assertFalse(json.loads((p/"retrieval-progress.json").read_text())["complete"])
    def test_manifest_no_overwrite(self):
        from src.manifest import write_manifest
        with TemporaryDirectory() as d:
            p=Path(d)
            write_manifest(self.rows,p,DEV_SEED)
            decisions=p/"screening-decisions.csv"
            decisions.write_text("human reviewed")
            with self.assertRaises(FileExistsError):write_manifest(self.rows,p,DEV_SEED)
            self.assertEqual(decisions.read_text(),"human reviewed")
