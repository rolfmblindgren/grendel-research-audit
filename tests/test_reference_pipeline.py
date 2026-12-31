"""End-to-end exercise of a known synthetic missed result, not a real audit."""
import json
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from src.audit import audit, digest
from src.reference import prepare,lock_reference,write_csv,REF_FIELDS,LINK_FIELDS,checked_inputs,score
from src.audit import parse_xml

class ReferencePipelineTests(TestCase):
    def test_pipeline_detects_missed_table_inconsistency(self):
        with TemporaryDirectory() as d:
            p=Path(d);article=p/"article";article.mkdir()
            xml=article/"source.xml";shutil.copyfile("tests/synthetic.xml",xml)
            audit(xml,article)
            subprocess.run([sys.executable,"-m","src.table_extract",str(xml),"--out",str(article/"tables")],check=True,capture_output=True)
            bundle=p/"bundle";prepare([xml],bundle)
            raw=xml.read_bytes();sha=digest(raw);root=parse_xml(raw)
            # Known synthetic input: deliberately omitted header makes final test invisible.
            entries=[("correct","consistent"),("wrong","inconsistent"),("inequality","consistent"),("missing","not_checkable")]
            refs=[]
            for tag,truth in entries:
                node=root.xpath(f'//*[@id="{tag}"]')[0]
                refs.append({"reference_id":tag,"article_sha256":sha,"anchor":node.getroottree().getpath(node),"result_identity":tag,"truth":truth,"rationale":"Known synthetic fixture; standard reference distribution where specified"})
            td=root.xpath("//td")[0]
            refs.append({"reference_id":"table","article_sha256":sha,"anchor":td.getroottree().getpath(td),"result_identity":"table comparison","truth":"inconsistent","rationale":"Synthetic two-sided t(28)=0.20 cannot yield p=.03"})
            ref=p/"reference.csv";write_csv(ref,REF_FIELDS,refs)
            comp=p/"completion.csv";write_csv(comp,["article_sha256","reviewer","completed_utc","scope_complete","limitations"],
                [{"article_sha256":sha,"reviewer":"synthetic-fixture","completed_utc":"2026-12-31T12:00:00Z","scope_complete":"yes","limitations":"synthetic source only"}])
            lock=p/"lock.json";lock_reference(bundle,ref,comp,lock)
            refs,c=checked_inputs(bundle,ref,comp,lock,[article])
            by_anchor={r["anchor"]:r["reference_id"] for r in refs}
            links=[{"candidate_id":i,"reference_id":by_anchor[x["row"]["source_anchor"]],"disposition":"match","reason":"exact synthetic anchor"} for i,x in c.items()]
            metrics=score(refs,c,links)
            self.assertEqual(metrics["extraction_recall"],.8)
            self.assertEqual(metrics["conditional_classification"]["sensitivity"],1)
            self.assertEqual(metrics["end_to_end_inconsistency_recall"],.5)
            self.assertEqual(metrics["missed_results"],1)
            print("Synthetic reference pipeline:",json.dumps(metrics))
            ref.write_text(ref.read_text()+"\n")
            with self.assertRaisesRegex(ValueError,"locked input changed"):
                checked_inputs(bundle,ref,comp,lock,[article])
