"""Intan #34/#20: join verified Novsi and Intan runs; draft internal diagnostic report.
Nothing is written to docs/ or served by the application automatically.
"""
from __future__ import annotations
import json
from pathlib import Path
import shutil
from diagnostic_support import (LIMITATIONS,parser,private_output,verify_run,finish,dump,rp,fmt)


def load_json(root,manifest,name):
    if name not in manifest['files']: raise ValueError(f'File required not in manifest: {name}')
    return json.loads((root/name).read_text(encoding='utf-8'))


def table(rows):
    return ['| Kelompok | n | Mean Rp/bulan | Median Rp/bulan |','| --- | ---: | ---: | ---: |']+[f"| {r['group']} | {r['n']} | {rp(r['mean_rp'])} | {rp(r['median_rp'])} |" for r in rows]


def corr_line(r):
    return f"{r['method']} r={fmt(r['r'])}, p={fmt(r['p'])}, n={r['n']} (dikeluarkan {r['excluded_n']})."


def test_line(r):
    return f"Kruskal-Wallis {r['variable']}: H={fmt(r['h'])}, p={fmt(r['p'])}, q BH={fmt(r.get('p_bh'))}, n={r['n']}; kelompok dikeluarkan: {r['excluded_groups']} (batas minimum n=5)."


def assemble(root,novsi,intan,out):
    novsi,intan=Path(novsi).resolve(),Path(intan).resolve()
    a=verify_run(novsi,'novsi_15_26'); b=verify_run(intan,'intan_43_47')
    sa,sb=a['snapshot'],b['snapshot']
    if sa['counts']!=sb['counts'] or any(sa['input_sha256'][k]!=sb['input_sha256'][k] for k in ('raw','staging')) or sa['quality_semantic_sha256']!=sb['quality_semantic_sha256'] or sa['target']!=sb['target'] or sa['cohort']!=sb['cohort']:
        raise ValueError('Run Novsi dan Intan berbeda snapshot. Reconcile sebelum menggabungkan.')
    q=load_json(novsi,a,'quality_audit.json'); f=load_json(novsi,a,'facility_summary.json'); eda=load_json(novsi,a,'eda_summary.json')
    floor=load_json(intan,b,'issue43_summary.json'); sec=load_json(intan,b,'issue47_summary.json'); dist=load_json(intan,b,'distance_summary.json')
    n=sa['counts']['accepted_rows']
    if any(x['cohort_n']!=n for x in (f,eda,floor,sec,dist)): raise ValueError('Kohort hasil tidak sama')
    out=private_output(root,out)
    # Copy just the manifested analysis artifacts for a self-contained private bundle.
    # No raw CSV, named records, warehouse or per-ID predictions included.
    for source,manifest,folder in [(novsi,a,'novsi'),(intan,b,'intan')]:
        dest=out/'evidence'/folder; dest.mkdir(parents=True)
        for name in manifest['files']:
            dst=dest/name; dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(source/name,dst)
        shutil.copy2(source/'run_manifest.json',dest/'run_manifest.json')
    def note(path,label): return f'[{label}](evidence/{path})'
    lines=['# Laporan diagnostik faktor penentu tarif kos (#34 / #20)', '',
        '**Draf internal untuk review, bukan laporan publik.**', '',
        f"Kohort accepted n={n} dari {sa['counts']['staging_rows']} staging; model-ready={sa['counts']['model_ready_rows']}. Tarif ekuivalen Rp/bulan. Raw SHA256 `{sa['input_sha256']['raw']}`; staging SHA256 `{sa['input_sha256']['staging']}`. Kode Novsi `{sa['source_commit']}`, Intan `{sb['source_commit']}`.",
        '',f"Median keseluruhan {rp(eda['median_rp'])}, mean {rp(eda['mean_rp'])}. Flag IQR staging/accepted {q['validity']['iqr_flagged_staging']}/{q['validity']['iqr_flagged_accepted']}; tidak dihapus dari EDA.",
        '', '## 1. Bagaimana lantai terkait tarif?', floor['floor_definition'], *table(floor['tables']['floor_group']),
        test_line(floor['group_tests'][0]),note('intan/43_floor_boxplot.png','Boxplot lantai')+'; '+note('intan/issue43_floor_group.csv','tabel sumber')+'.',
        '', '## 2. Bagaimana luas kamar terkait tarif?',*[corr_line(r) for r in floor['correlations']],*table(floor['tables']['area_band']),
        note('intan/43_area_scatter.png','Scatter luas')+'; '+note('intan/issue43_correlations.csv','korelasi')+'.',
        '', '## 3. Bagaimana fasilitas terkait tarif?',corr_line(f['count_correlation']), f"Jumlah fasilitas adalah 19 indikator; Wi-Fi di luar jumlah. BH pada {f['tested_n']} MWU yang layak."]
    facilities=[r for r in f['tests'] if r['variable'] in ('ac','is_wifi','km_dalam','ada_shower','ada_water_heater','ada_meja_belajar')]
    lines+=['| Fasilitas | n ada/tidak | Median ada | Median tidak | Delta median | q BH |','| --- | --- | ---: | ---: | ---: | ---: |']
    lines += [f"| {r['label']} | {r['n_present']}/{r['n_absent']} | {rp(r['median_present_rp'])} | {rp(r['median_absent_rp'])} | {rp(r['delta_median_rp'])} | {fmt(r['p_bh'])} |" for r in facilities]
    lines += [note('novsi/jumlah_fasilitas_vs_tarif.png','Grafik fasilitas')+'; '+note('novsi/facility_tests.csv','seluruh uji fasilitas')+'.','', '## 4. Bagaimana keamanan, parkir dan jam malam terkait tarif?']
    for col in ['keamanan_kos','lahan_parkir','aturan_jam_malam']:
        lines += ['',f'### {col}',*table(sec['tables'][col]),note(f'intan/47_{col}.png','Grafik')+'; '+note(f'intan/issue47_{col}.csv','tabel')+'.']
    lines += [*[test_line(r) for r in sec['group_tests']],note('intan/issue47_binary_tests.csv','Uji binary MWU dan BH')+'.','', '## 5. Bagaimana aksesibilitas dan zona lokasi terkait tarif?',floor['zone_definition'],*table(floor['tables']['campus_zone']),
        '', '| Jarak (m) | n | rho | p | q BH | rho tanpa Laguboti-Sitoluama |','| --- | ---: | ---: | ---: | ---: | ---: |']
    lines += [f"| {r['label']} | {r['n']} | {fmt(r['r'])} | {fmt(r['p'])} | {fmt(r['p_bh'])} | {fmt(r['rho_excluding_laguboti_sitoluama'])} |" for r in dist['correlations']]
    lines += [f"Sensitivitas: mengecualikan {dist['sensitivity_excluded_n']} observasi sesuai definisi {dist['sensitivity_definition']}; perbandingan deskriptif, bukan kontrol kausal.",note('intan/30_distance_correlations.png','Grafik jarak')+'; '+note('intan/distance_correlations.csv','tabel sumber')+'; '+note('intan/43_campus_zone.png','grafik zona')+'.',
      '', '## Implikasi untuk penyewa dan pemilik',
      '- Penyewa: bandingkan tarif dengan kelompok fasilitas, luas, zona dan keamanan yang cukup terwakili. Gunakan ukuran kelompok serta median sebagai konteks, bukan daftar tarif wajib.',
      '- Pemilik: pertimbangkan preferensi fasilitas dan skenario prediksi dengan model produksi. Delta median kelompok bukan estimasi manfaat investasi atau kenaikan pendapatan yang pasti.',
      '- Hasil wilayah/fasilitas dipengaruhi komposisi sampel dan faktor perancu. Jangan memakai hasil ini untuk menilai kos individual atau mengklaim harga wajar empiris.',
      '', '## Batasan dan syarat publikasi',LIMITATIONS,
      'Semua tabel exact, scatter, boxplot dan kelompok kecil bersifat internal, termasuk file evidence. Revisi label dan narasi lama 923/581 berdasarkan sumber yang sesuai, bukan find-replace. Jangan menyalin seluruh laporan ini ke repository publik.',
      '', '## Checklist penerimaan manual', '- Cocokkan #26/#43/#47 dengan notebook dan bukti lama; catat perbedaan.', '- Review lima jawaban, bukti grafik, n, unit, dan keterbatasan bersama Novsi dan Samuel.', '- Untuk #45, gunakan hanya statistik yang diizinkan setelah audit #42. Esthefany tetap owner integrasi API/UI storytelling.', '- Commit kode/tes dan versi laporan yang telah ditinjau; simpan laporan internal melalui kanal berwenang. Jangan auto-close issue.']
    (out/'laporan-fasilitas-aksesibilitas.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    # Candidate handoff: precise statistics for internal reviewers only. Explicitly not a runtime payload.
    evidence={'status':'draft_internal_review_required','not_for_public_api':True,'cohort_n':n,'unit':'Rp/bulan','input_sha256':sa['input_sha256'],
      'sources':{'novsi':'evidence/novsi/run_manifest.json','intan':'evidence/intan/run_manifest.json'},
      'findings':[{'topic':'floor','evidence':'evidence/intan/issue43_floor_group.csv'}, {'topic':'area','evidence':'evidence/intan/issue43_correlations.csv'}, {'topic':'facilities','evidence':'evidence/novsi/facility_tests.csv'}, {'topic':'security','evidence':'evidence/intan/issue47_keamanan_kos.csv'}, {'topic':'accessibility','evidence':'evidence/intan/distance_correlations.csv'}],
      'publication_checks':['izin #42','fixed aggregates/anti-differencing review','no small group disclosure','approved wording and scope','reference model from manifest for #22 if discussing price fairness'],
      'limitations':LIMITATIONS}
    dump(out/'handoff_storytelling_45_internal.json',evidence)
    return finish(out,{**sa,'intan_source_commit':sb['source_commit']},'intan_34_20')


if __name__=='__main__':
    p=parser(__doc__);p.add_argument('--novsi-run',type=Path,required=True);p.add_argument('--intan-run',type=Path,required=True);args=p.parse_args()
    m=assemble(args.repo,args.novsi_run,args.intan_run,args.output);print('OK #34/#20:',m['snapshot']['counts']);print('Internal:',args.output)
