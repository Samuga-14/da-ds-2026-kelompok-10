import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'reports'))
from diagnostic_support import EXPECTED,bh,private_output,load_snapshot,verify_run,dump,finish,sha
from diagnostic_fixture import fixture

class DiagnosticCommonTest(unittest.TestCase):
    def test_bh(self):
        out=bh([{'p':.01},{'p':.04},{'p':.03},{'p':None}]); self.assertAlmostEqual(out[0]['p_bh'],.03);self.assertAlmostEqual(out[1]['p_bh'],.04);self.assertAlmostEqual(out[2]['p_bh'],.04);self.assertIsNone(out[3]['p_bh'])
    def test_snapshot_and_output_guard(self):
        with tempfile.TemporaryDirectory() as t:
            base=Path(t); root=base/'repo';fixture(root); raw,stage,accepted,q,meta=load_snapshot(root,expected=EXPECTED)
            self.assertEqual((len(raw),len(stage),len(accepted),int(stage.model_ready.sum())),(594,569,557,523))
            with self.assertRaisesRegex(ValueError,'Raw CSV'): load_snapshot(root)
            with self.assertRaises(ValueError): private_output(root,root/'bad')
            out=private_output(root,base/'private');dump(out/'result.json',{'n':557});finish(out,meta,'fixture');verify_run(out,'fixture')
            with self.assertRaises(FileExistsError):private_output(root,out)
            (out/'result.json').write_text('{}');
            with self.assertRaises(ValueError):verify_run(out,'fixture')
    def test_stale_quality_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/'repo';fixture(root);p=root/'data/quality/survey_quality_v1.json';q=json.loads(p.read_text());q['model_ready']=1;p.write_text(json.dumps(q));
            with self.assertRaises(ValueError):load_snapshot(root,expected=EXPECTED)

if __name__=='__main__':unittest.main()
