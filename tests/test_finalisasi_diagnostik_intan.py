import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'reports'))
from diagnostic_fixture import fixture,FixtureParser
from diagnostic_support import EXPECTED,verify_run,finish,dump,load_snapshot
from finalisasi_diagnostik_intan import analyze,analyze_floor_area,analyze_security,analyze_distances
from assemble_diagnostics_intan import assemble

class IntanTest(unittest.TestCase):
    def test_floor_groups_and_distance(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/'repo';df=fixture(root);a=df.loc[df.accepted_for_analysis.eq(1)].copy();_,r=analyze_floor_area(a)
            self.assertEqual(r['cohort_n'],557); self.assertEqual(sum(g['n'] for g in r['tables']['floor_group']),557)
            self.assertEqual(len(r['group_tests'][0]['excluded_groups']),2)
            self.assertEqual(len(analyze_distances(a)['correlations']),7)
    def test_security_flag_mismatch(self):
        with tempfile.TemporaryDirectory() as t:
            df=fixture(Path(t)/'repo');a=df.loc[df.accepted_for_analysis.eq(1)].copy();a.loc[a.index[0],'ada_cctv']=1-a.iloc[0].ada_cctv
            with self.assertRaises(ValueError):analyze_security(a)
    def test_synthetic_run_and_mismatch_reject(self):
        with tempfile.TemporaryDirectory() as t:
            base=Path(t);root=base/'repo';fixture(root);out=base/'intan';m=analyze(root,out,expected=EXPECTED);verify_run(out,'intan_43_47');self.assertTrue((out/'43_floor_boxplot.png').is_file())
            novsi=base/'novsi';novsi.mkdir();meta={**m['snapshot'],'input_sha256':{**m['snapshot']['input_sha256'],'staging':'wrong'}};dump(novsi/'placeholder.json',{});finish(novsi,meta,'novsi_15_26')
            with self.assertRaisesRegex(ValueError,'berbeda snapshot'):assemble(root,novsi,out,base/'combined')
    def test_full_join_if_novsi_code_installed(self):
        try:from finalisasi_eda_novsi import analyze as analyze_novsi
        except ImportError:self.skipTest('Run after Novsi code is available; isolated package test.')
        with tempfile.TemporaryDirectory() as t:
            base=Path(t);root=base/'repo';fixture(root);e=base/'novsi';n=base/'intan';o=base/'combined';analyze_novsi(root,e,raw_parser=FixtureParser,expected=EXPECTED)
            # Independent ETL timestamps/path metadata may differ with identical data.
            qp=root/'data/quality/survey_quality_v1.json';q=json.loads(qp.read_text());q['etl_execution']['executed_at_utc']='OTHER';qp.write_text(json.dumps(q))
            analyze(root,n,expected=EXPECTED);assemble(root,e,n,o);m=verify_run(o,'intan_34_20');self.assertTrue((o/'laporan-fasilitas-aksesibilitas.md').exists());self.assertGreaterEqual(len([k for k in m['files'] if k.endswith('.png')]),4)
            handoff=json.loads((o/'handoff_storytelling_45_internal.json').read_text());self.assertTrue(handoff['not_for_public_api']);self.assertEqual(len(handoff['findings']),5)

if __name__=='__main__':unittest.main()
