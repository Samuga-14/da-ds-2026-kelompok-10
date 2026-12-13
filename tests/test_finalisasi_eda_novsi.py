import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'reports'))
from diagnostic_fixture import fixture,FixtureParser
from diagnostic_support import EXPECTED,sha,verify_run
from finalisasi_eda_novsi import analyze,facilities

class NovsiTest(unittest.TestCase):
    def test_synthetic_full_run_read_only(self):
        with tempfile.TemporaryDirectory() as t:
            base=Path(t);root=base/'repo';fixture(root); inputs=[p for p in (root/'data').rglob('*') if p.is_file()]; hashes=[sha(p) for p in inputs];out=base/'novsi'
            m=analyze(root,out,raw_parser=FixtureParser,expected=EXPECTED);verify_run(out,'novsi_15_26');self.assertEqual(m['snapshot']['counts']['accepted_rows'],557)
            self.assertEqual(hashes,[sha(p) for p in inputs]);f=json.loads((out/'facility_summary.json').read_text());self.assertEqual(len(f['tests']),20);self.assertEqual(f['count_correlation']['n'],557)
            self.assertTrue((out/'BUKTI_NOVSI_15_26.md').is_file());q=json.loads((out/'quality_audit.json').read_text());self.assertEqual(q['completeness']['accepted_rejection_reason_not_applicable'],557)
    def test_count_mismatch(self):
        with tempfile.TemporaryDirectory() as t:
            df=fixture(Path(t)/'repo'); a=df.loc[df.accepted_for_analysis.eq(1)].copy();a.loc[a.index[0],'jumlah_fasilitas']=999
            with self.assertRaises(ValueError):facilities(a)

if __name__=='__main__':unittest.main()
