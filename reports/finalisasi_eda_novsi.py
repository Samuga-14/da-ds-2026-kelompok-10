"""Novsiana: #15 quality/EDA verification + #26 facility associations.
Run with a fresh output directory outside the checkout. Source files are read only.
"""
from __future__ import annotations
import json
import sqlite3
from contextlib import closing
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from diagnostic_support import (ROOT,TARGET,FACILITIES,LIMITATIONS,blank,numeric,require,
    load_snapshot,private_output,dump,write_table,finish,parser,describe,groups,
    correlation,binary_test,bh,bar_plot,scatter,rp,fmt,plt,sha)


DEDUP_KEY=['nama_kost','kecamatan','jumlah_lantai','luas_kamar_m2',TARGET]


def quality_audit(raw,stage,accepted,quality,raw_parser):
    """Use the existing canonical parser for raw price/area; do not call normalization writes."""
    require(stage,[*DEDUP_KEY,'kategori_penghuni','keamanan_kos','tipe_kamar_mandi','lahan_parkir',
                   'aturan_jam_malam','kategori_lantai','harga_sewa','sewa_tahunan','kos_aktif','status_penyewa'])
    actions=quality['logical_cleaning_actions']; before=quality['quality_dimensions_before_after']
    raw_missing=int(raw.isna().sum().sum()); stage_missing=int(stage.isna().sum().sum())
    raw_duplicates=int(raw.duplicated(keep=False).sum()); logical=int(stage.duplicated(DEDUP_KEY,keep=False).sum())
    if raw_missing!=before['completeness']['raw_missing_cells'] or stage_missing!=before['completeness']['staging_missing_cells']:
        raise ValueError('Missingness tidak sesuai quality report')
    if raw_duplicates!=before['uniqueness']['exact_duplicates'] or logical!=quality['logical_duplicate_rows'] or logical:
        raise ValueError('Duplikasi tidak sesuai quality report')
    if len(raw)-int(actions['dropped_non_kos_rows'])-int(actions['dropped_kos_duplicate_rows'])!=len(stage):
        raise ValueError('Funnel raw/staging tidak sesuai log')
    parsed_annual=raw[raw_parser.find_column(raw,'periode pembayaran')].map(raw_parser.text_value).str.lower().eq('per tahun').astype(int)
    parsed_price=pd.Series([raw_parser.parse_rent_price(x,int(a)) for x,a in zip(raw[raw_parser.find_column(raw,'nominal harga sewa')],parsed_annual)],index=raw.index)
    raw_monthly=numeric(parsed_price).div(np.where(parsed_annual.eq(1),12,1)).round(0)
    raw_area=numeric(raw[raw_parser.find_column(raw,'luas kamar')].map(raw_parser.parse_room_area))
    before_valid=raw_monthly.between(150000,5000000)&raw_area.between(4,36)
    after_valid=numeric(stage[TARGET]).between(150000,5000000)&numeric(stage.luas_kamar_m2).between(4,36)
    if int(after_valid.sum())!=before['validity']['valid_numeric_rows'] or int(numeric(stage.kos_aktif).eq(1).sum())!=before['validity']['active_kos_rows']:
        raise ValueError('Validity tidak sesuai quality report')
    annual=numeric(stage.sewa_tahunan)
    if not annual.isin([0,1]).all(): raise ValueError('Flag tahunan invalid')
    calculated=numeric(stage.harga_sewa).div(np.where(annual.eq(1),12,1)).round(0)
    consistent=np.isclose(calculated,numeric(stage[TARGET]),rtol=0,atol=.01,equal_nan=True)
    if not consistent.all(): raise ValueError('Konversi tarif tahunan/bulanan berbeda')
    before_labels={'keamanan_kos':('keamanan kos',),'tipe_kamar_mandi':('tipe kamar mandi',),
                   'lahan_parkir':('lahan parkir',),'aturan_jam_malam':('aturan jam malam',),
                   'kategori_lantai':('lantai',)}
    label_audit=[]
    for col,phrases in before_labels.items():
        raw_col=raw[raw_parser.find_column(raw,*phrases)]
        label_audit.append({'variable':col,'raw_distinct_nonblank':int(raw_col[~blank(raw_col)].astype(str).nunique()),
            'staging_distinct_nonblank':int(stage.loc[~blank(stage[col]),col].astype(str).nunique()),
            'note':'Cardinality sebelum/sesudah; bukan ukuran kesalahan kategori.'})
    nulls=[{'column':str(c),'missing_nan':int(stage[c].isna().sum()),'blank_or_missing':int(blank(stage[c]).sum()),
            'accepted_blank_or_missing':int(blank(accepted[c]).sum())} for c in stage]
    return {'visibility':'internal_only','completeness':{'raw_missing_cells':raw_missing,'staging_missing_cells':stage_missing,
       'raw_blank_or_missing':sum(int(blank(raw[c]).sum()) for c in raw),
       'staging_blank_or_missing':sum(r['blank_or_missing'] for r in nulls),
       'accepted_rejection_reason_not_applicable':int(blank(accepted.rejection_reason).sum()),
       'accepted_other_blank_or_missing':sum(r['accepted_blank_or_missing'] for r in nulls if r['column']!='rejection_reason'),
       'note':'Raw/staging memiliki skema berbeda; perbandingan hitungan bukan persentase perbaikan.'},
       'validity':{'raw_n':len(raw),'raw_numeric_valid_after_canonical_parse_before_dedup':int(before_valid.sum()),
       'staging_n':len(stage),'staging_numeric_valid':int(after_valid.sum()),'accepted_n':len(accepted),
       'accepted_active':int(numeric(accepted.kos_aktif).eq(1).sum()),'iqr_flagged_staging':int(stage.price_anomaly_iqr.sum()),
       'iqr_flagged_accepted':int(accepted.price_anomaly_iqr.sum()),'iqr_bounds':quality['price_iqr_bounds']},
       'consistency':{'monthly_conversion_mismatch':int((~consistent).sum()),'category_cardinality':label_audit,
       'cleaning_actions':actions},'uniqueness':{'raw_exact_duplicate_rows_keep_false':raw_duplicates,
       'dropped_non_kos_rows':int(actions['dropped_non_kos_rows']),'dropped_logical_duplicate_rows':int(actions['dropped_kos_duplicate_rows']),
       'staging_exact_duplicate_rows':int(stage.duplicated(keep=False).sum()),'staging_logical_duplicate_rows':logical},
       'missing_by_column':nulls,'limitations':LIMITATIONS}


def audit_warehouse(root,accepted):
    db=Path(root)/'data/tobakost_survey_warehouse.db'
    if not db.is_file(): raise FileNotFoundError('Warehouse belum tersedia; jalankan ETL canonical pada salinan kerja.')
    digest=sha(db)
    with closing(sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True)) as con:
        integrity=con.execute('PRAGMA integrity_check').fetchall()
        fk=con.execute('PRAGMA foreign_key_check').fetchall()
        frame=pd.read_sql_query('SELECT harga_bulanan_norm, model_ready FROM vw_mart_kos_lengkap WHERE accepted_for_analysis=1',con)
        fact=con.execute('SELECT COUNT(*) FROM fact_sewa_kos').fetchone()[0]
    if sha(db)!=digest: raise RuntimeError('Warehouse berubah saat diaudit')
    if integrity!=[('ok',)] or fk or fact!=len(accepted) or len(frame)!=len(accepted) or int(frame.model_ready.sum())!=int(accepted.model_ready.sum()):
        raise ValueError('Warehouse/accepted/model_ready tidak konsisten')
    if not np.allclose(np.sort(numeric(frame[TARGET])),np.sort(numeric(accepted[TARGET])),rtol=0,atol=.01):
        raise ValueError('Distribusi target warehouse/staging berbeda')
    return {'integrity_check':'ok','foreign_key_violations':0,'fact_rows':fact,
        'accepted_rows':len(frame),'model_ready_rows':int(frame.model_ready.sum()),'target_multiset_match':True,
        'warehouse_sha256':digest,'note':'Kesesuaian hitungan dan multiset target; bukan verifikasi semua kolom/identitas.'}


def facilities(accepted):
    cols=[c for c,_ in FACILITIES]; require(accepted,[*cols,'jumlah_fasilitas','is_wifi'])
    counted=accepted[cols].apply(numeric); count=numeric(accepted.jumlah_fasilitas)
    mismatch=(~counted.isin([0,1]).all(axis=1))|(~count.eq(counted.sum(axis=1)))
    wifi_invalid=~numeric(accepted.is_wifi).isin([0,1])
    if mismatch.any() or wifi_invalid.any():
        raise ValueError(f'Indikator/jumlah fasilitas tidak konsisten: {int(mismatch.sum())}; wifi invalid={int(wifi_invalid.sum())}')
    tests=bh([binary_test(accepted,c,l) for c,l in FACILITIES+[('is_wifi','Wi-Fi')]])
    return {'cohort_n':len(accepted),'count_components':19,'wifi_outside_count':True,
        'count_correlation':correlation(accepted,'jumlah_fasilitas'), 'tests':tests,
        'tested_n':sum(r['p'] is not None for r in tests),'test_family':'BH across executed binary facility tests; min group n=5',
        'limitations':LIMITATIONS}


def analyze(root,out,raw_parser=None,expected=None):
    raw,stage,accepted,quality,meta=load_snapshot(root,expected)
    if raw_parser is None:
        sys.path.insert(0,str(Path(root).resolve()))
        from etl import normalize_survey as raw_parser
    q=quality_audit(raw,stage,accepted,quality,raw_parser); q['warehouse']=audit_warehouse(root,accepted)
    f=facilities(accepted)
    out=private_output(root,out)
    dump(out/'quality_audit.json',q); write_table(out/'missing_by_column.csv',q['missing_by_column'])
    write_table(out/'category_consistency.csv',q['consistency']['category_cardinality'])
    dump(out/'facility_summary.json',f); write_table(out/'facility_tests.csv',f['tests'])
    summary=describe(accepted[TARGET]); summary.update({'cohort_n':len(accepted)})
    for col in ['kecamatan','kategori_penghuni','kategori_lantai','sewa_tahunan']:
        rows=groups(accepted,col); write_table(out/f'tarif_{col}.csv',rows); bar_plot(rows,out/f'tarif_{col}.png',f'Tarif menurut {col}')
    accepted=accepted.copy(); accepted['area_band']=pd.cut(accepted.luas_kamar_m2,[0,8,12,16,24,36],labels=['<=8','>8-12','>12-16','>16-24','>24-36'],include_lowest=True)
    rows=groups(accepted,'area_band'); write_table(out/'tarif_area_band.csv',rows); bar_plot(rows,out/'tarif_area_band.png','Tarif menurut luas (m2)')
    fig,ax=plt.subplots(figsize=(8,4.3)); ax.hist(accepted[TARGET],bins=14,color='#277c80',edgecolor='white'); ax.set(xlabel='Rp/bulan',ylabel='n',title=f'Distribusi tarif n={len(accepted)} | Internal'); fig.tight_layout(); fig.savefig(out/'distribusi_tarif.png',dpi=150); plt.close(fig)
    scatter(accepted,'jumlah_fasilitas',out/'jumlah_fasilitas_vs_tarif.png','Jumlah fasilitas (19 indikator)')
    # Descriptive facility median differences, including test group sizes, from same table.
    plotted=[r for r in f['tests'] if r['delta_median_rp'] is not None and min(r['n_present'],r['n_absent'])>=5]
    if plotted:
        fig,ax=plt.subplots(figsize=(10,max(4,len(plotted)*.36))); ax.barh([f"{r['label']} ({r['n_present']}/{r['n_absent']})" for r in plotted],[r['delta_median_rp'] for r in plotted],color=['#277c80' if r['delta_median_rp']>=0 else '#b06c4d' for r in plotted]); ax.axvline(0,color='black',lw=.8); ax.set(xlabel='Median ada - tidak ada (Rp/bulan)',title='Perbandingan fasilitas | Internal'); fig.tight_layout(); fig.savefig(out/'facility_median_delta.png',dpi=150); plt.close(fig)
    dump(out/'eda_summary.json',summary)
    district=sorted(groups(accepted,'kecamatan'),key=lambda r:r['n'],reverse=True)
    occupants=groups(accepted,'kategori_penghuni'); annual=groups(accepted,'sewa_tahunan'); ac=next(r for r in f['tests'] if r['variable']=='ac'); km=next(r for r in f['tests'] if r['variable']=='km_dalam'); c=f['count_correlation']
    lines=['# Bukti penerimaan #15 dan #26 (internal)', '',f"Snapshot accepted n={len(accepted)}; model-ready={meta['counts']['model_ready_rows']}. Lihat run_manifest.json.",'',
      '## Lima temuan EDA berbasis hasil run',f"1. Median {rp(summary['median_rp'])}, mean {rp(summary['mean_rp'])}, n={summary['n']} ([distribusi](distribusi_tarif.png)).",
      f"2. Kecamatan dengan jumlah respons terbesar: {district[0]['group']} (n={district[0]['n']}); median {rp(district[0]['median_rp'])} ([tabel](tarif_kecamatan.csv)).",
      '3. Kategori penghuni: '+'; '.join(f"{r['group']} n={r['n']}, median {rp(r['median_rp'])}" for r in occupants)+' ([tabel](tarif_kategori_penghuni.csv)).',
      '4. Kontrak sewa (0 bulanan/1 tahunan): '+'; '.join(f"{r['group']} n={r['n']}, median {rp(r['median_rp'])}" for r in annual)+' ([tabel](tarif_sewa_tahunan.csv)).',
      f"5. AC: n={ac['n_present']}/{ac['n_absent']}, selisih median {rp(ac['delta_median_rp'])}; KM dalam: n={km['n_present']}/{km['n_absent']}, selisih median {rp(km['delta_median_rp'])} ([tabel](facility_tests.csv)).",'',
      '## #15 kualitas',f"Raw/staging missing NaN {q['completeness']['raw_missing_cells']}/{q['completeness']['staging_missing_cells']}. Blank rejection_reason pada accepted = {q['completeness']['accepted_rejection_reason_not_applicable']} (tidak berlaku). Dimensi lain dan verifikasi warehouse: [quality audit](quality_audit.json). Flag IQR staging/accepted: {q['validity']['iqr_flagged_staging']}/{q['validity']['iqr_flagged_accepted']}; tidak dikeluarkan dari EDA.",'',
      '## #26 fasilitas',f"Spearman jumlah fasilitas vs tarif: rho={fmt(c['r'])}, p={fmt(c['p'])}, n={c['n']}. Wi-Fi diuji terpisah dari hitungan 19 indikator. BH untuk {f['tested_n']} uji yang dapat dilakukan. MWU menguji perbedaan distribusi, bukan langsung median. [Grafik](jumlah_fasilitas_vs_tarif.png) dan [tabel](facility_tests.csv).",'',
      '## Batasan',LIMITATIONS,'','## Review manual yang masih wajib','- Cocokkan dengan laporan EDA dan grafik lama; jelaskan setiap perbedaan.', '- Run All notebook 01 dan 02 pada salinan kerja privat; catat hasil/traceback aktual.', '- Intan menerima direktori run Novsi lengkap melalui kanal internal. Jangan commit output mentah.']
    (out/'BUKTI_NOVSI_15_26.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return finish(out,meta,'novsi_15_26')


if __name__=='__main__':
    args=parser(__doc__).parse_args(); m=analyze(args.repo,args.output); print('OK #15/#26:',m['snapshot']['counts']); print('Internal:',args.output)
