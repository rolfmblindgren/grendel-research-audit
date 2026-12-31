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
