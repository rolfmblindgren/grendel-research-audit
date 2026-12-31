from unittest import TestCase
from pathlib import Path
from tempfile import TemporaryDirectory
from src.statcheck_dev import input_hash,verified_segments,summarize

class StatcheckDevTests(TestCase):
    def test_hash_ignores_anchor_but_not_text_or_order(self):
        r=[{"anchor":"a","source_type":"p","text":"t = 1"},{"anchor":"b","source_type":"p","text":"other"}]
        self.assertEqual(input_hash(r),input_hash([{**x,"anchor":"x"} for x in r]))
        self.assertNotEqual(input_hash(r),input_hash(r[::-1]))
        self.assertNotEqual(input_hash(r),input_hash([{**r[0],"text":"new"},r[1]]))
    def test_article_identity_and_content(self):
        xml=b"<article><front><article-meta><article-id pub-id-type='pmc'>123</article-id><permissions><license>CC BY</license></permissions></article-meta></front><body><p>Example</p></body></article>"
        expected={"segments":1,"input_sha256":input_hash([{"source_type":"p","text":"Example"}])}
        self.assertEqual(len(verified_segments(xml,"PMC123",expected)),1)
        with self.assertRaisesRegex(ValueError,"identity"):verified_segments(xml,"PMC124",expected)
        with self.assertRaisesRegex(ValueError,"differs"):verified_segments(xml.replace(b"Example",b"Changed"),"PMC123",expected)
    def test_na_not_negative(self):
        with TemporaryDirectory() as d:
            p=Path(d)/"report.csv"
            p.write_text("source_anchor,error,decision_error\na,TRUE,FALSE\nb,FALSE,FALSE\nc,NA,NA\n")
            s=summarize(p)
            self.assertEqual(s["flagged"],1);self.assertEqual(s["unclassified"],1)
            self.assertEqual(s["statcheck_candidates"],3)
    def test_schema(self):
        with TemporaryDirectory() as d:
            p=Path(d)/"report.csv";p.write_text("foo,bar\n1,2\n")
            with self.assertRaises(ValueError):summarize(p)

    def test_fallback_rejects_changed_text_and_accepts_expected(self):
        from unittest.mock import patch
        from src.statcheck_dev import retrieve_matching
        xml=b"<article><front><article-meta><article-id pub-id-type='pmc'>123</article-id><permissions><license>CC BY</license></permissions></article-meta></front><body><p>Example</p></body></article>"
        expected={"segments":1,"input_sha256":input_hash([{"source_type":"p","text":"Example"}]),"preferred_source":"ncbi_oai"}
        with TemporaryDirectory() as d, patch("src.statcheck_dev.fetch",side_effect=[xml.replace(b"Example",b"Changed"),xml]) as fetch:
            raw,rows,attempts=retrieve_matching("PMC123",expected,Path(d))
            self.assertEqual(raw,xml)
            self.assertEqual(attempts[0]["reason"],"statcheck input differs from development snapshot")
            self.assertEqual(attempts[1]["status"],"verified")
            self.assertIn("ncbi.nlm.nih.gov",fetch.call_args_list[0].args[0])
    def test_fallback_fails_closed(self):
        from unittest.mock import patch
        from src.statcheck_dev import retrieve_matching
        expected={"segments":1,"input_sha256":"not-matching","preferred_source":"europe_pmc"}
        with TemporaryDirectory() as d, patch("src.statcheck_dev.fetch",side_effect=RuntimeError("network failure")):
            with self.assertRaisesRegex(RuntimeError,"No provider"):
                retrieve_matching("PMC123",expected,Path(d))
            self.assertFalse((Path(d)/"source.xml").exists())

    def test_compare_hits_exact_raw_same_anchor_only(self):
        from src.statcheck_dev import compare_hits
        rows=[{"anchor":"a"},{"anchor":"b"}]
        hits=[{"source_anchor":"a","raw":"test","status":"consistent_under_assumptions"},
              {"source_anchor":"b","raw":"test","status":"not_checkable"}]
        with TemporaryDirectory() as d:
            p=Path(d)/"r.csv"
            p.write_text("source_anchor,raw,error,decision_error\na,test,TRUE,FALSE\nb,other,FALSE,FALSE\n")
            result=compare_hits(p,rows,hits)
            self.assertEqual(result["python_text_candidates"],2)
            first,second=result["statcheck_hits"]
            self.assertEqual(first["python_exact_raw_statuses"],["consistent_under_assumptions"])
            self.assertEqual(second["python_exact_raw_statuses"],[])
            self.assertEqual(second["python_same_segment_candidates"],1)
            self.assertNotIn("raw",first)

    def test_compare_hits_empty(self):
        from src.statcheck_dev import compare_hits
        with TemporaryDirectory() as d:
            p=Path(d)/"r.csv"
            p.write_text("source_anchor,raw,error\n")
            self.assertEqual(compare_hits(p,[],[])["statcheck_hits"],[])
