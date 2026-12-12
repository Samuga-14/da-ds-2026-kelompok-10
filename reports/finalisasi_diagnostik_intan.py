"""Intan: #43 floor/area/zone, #47 security/parking/night rules, #30 recheck.
Outputs are internal research artifacts, not public API payloads.
"""
from __future__ import annotations
import pandas as pd
from diagnostic_support import (TARGET,DISTANCES,LIMITATIONS,load_snapshot,private_output,
    require,numeric,groups,correlation,kruskal,binary_test,bh,bar_plot,box_plot,scatter,
    dump,write_table,finish,parser,plt)

SECURITY=['Tidak Ada','CCTV','Penjaga/Satpam','Penjaga & CCTV']
PARKING=['Tidak Ada','Motor Saja','Mobil & Motor']
NIGHT=['Ada Batas Jam Malam','Bebas 24 Jam']
DISTANCE_TIERS=['<=500 m','501-1000 m','1001-3000 m','>3000 m','Tidak diketahui']


def analyze_floor_area(accepted):
    df=accepted.copy()
    require(df,['jumlah_lantai','kategori_lantai','tujuan_utama','kecamatan',DISTANCES[1][0]])
    floor=numeric(df.jumlah_lantai)
    if not floor.isin([1,2,3,4]).all(): raise ValueError('Lantai numeric tidak sesuai domain ETL')
    # Numeric floor is authoritative for this analysis; compare against source label.
    floor_label=numeric(df.kategori_lantai)
    df['floor_group']=floor.astype(int).astype(str)
    df['area_band']=pd.cut(df.luas_kamar_m2,[0,8,12,16,24,36],labels=['<=8','>8-12','>12-16','>16-24','>24-36'],include_lowest=True)
    d=numeric(df[DISTANCES[1][0]]); d=d.where(d.ge(0))
    df['activity_distance_band']=pd.cut(d,[-1,500,1000,3000,float('inf')],labels=DISTANCE_TIERS[:4]).astype('string').fillna(DISTANCE_TIERS[4])
    # 'near campus' applies only when the recorded activity destination is a campus.
    campus=df.tujuan_utama.astype('string').str.strip().str.casefold().isin(['kampus','kampus it del'])
    df['campus_zone']='Bukan tujuan kampus / tidak diketahui'
    df.loc[campus&d.isna(),'campus_zone']='Tujuan kampus, jarak tidak diketahui'
    df.loc[campus&d.le(500),'campus_zone']='Tujuan kampus <=500 m'
    df.loc[campus&d.gt(500),'campus_zone']='Tujuan kampus >500 m'
    tables={col:groups(df,col) for col in ['floor_group','area_band','activity_distance_band','campus_zone','kecamatan']}
    tests=bh([kruskal(df,'floor_group'),kruskal(df,'area_band'),kruskal(df,'activity_distance_band'),kruskal(df.loc[campus&d.notna()],'campus_zone')])
    corrs=bh([correlation(df,'luas_kamar_m2','pearson'),correlation(df,'luas_kamar_m2','spearman')])
    return df,{'cohort_n':len(df),'floor_definition':'jumlah_lantai numeric 1-4 dari ETL; bukan lantai unit jika survei tidak membedakan',
      'floor_label_mismatch_n':int((~floor.eq(floor_label)).sum()),'area_unit':'m2',
      'zone_definition':'Tujuan aktivitas kampus/sekolah/tempat kerja; <=500 m. Zona kampus hanya bila tujuan_utama Kampus/Kampus IT Del. Jarak staging telah melalui ETL.',
      'tables':tables,'correlations':corrs,'group_tests':tests,'test_family':'BH across executed Kruskal tests; Pearson/Spearman separate family','limitations':LIMITATIONS}


def analyze_security(accepted):
    df=accepted.copy(); cols=['keamanan_kos','lahan_parkir','aturan_jam_malam','ada_penjaga','ada_cctv','parkir_mobil','parkir_motor','bebas_24_jam']
    require(df,cols)
    for c in cols[3:]:
        df[c]=numeric(df[c]);
        if not df[c].isin([0,1]).all(): raise ValueError(f'Flag invalid {c}')
    # Canonical flags from ETL, do not infer missing values from names.
    sec_expected={'Tidak Ada':(0,0),'CCTV':(0,1),'Penjaga/Satpam':(1,0),'Penjaga & CCTV':(1,1)}
    park_expected={'Tidak Ada':(0,0),'Motor Saja':(0,1),'Mobil & Motor':(1,1)}
    night_expected={'Ada Batas Jam Malam':0,'Bebas 24 Jam':1}
    for col, mapping, flags in [('keamanan_kos',sec_expected,['ada_penjaga','ada_cctv']),('lahan_parkir',park_expected,['parkir_mobil','parkir_motor'])]:
        if not df[col].isin(mapping).all(): raise ValueError(f'Kategori {col} tidak dikenal')
        for i,flag in enumerate(flags):
            expect=df[col].map({k:v[i] for k,v in mapping.items()})
            if not df[flag].eq(expect).all(): raise ValueError(f'Flag {flag} tidak konsisten')
    if not df.aturan_jam_malam.isin(night_expected).all() or not df.bebas_24_jam.eq(df.aturan_jam_malam.map(night_expected)).all(): raise ValueError('Aturan malam tidak konsisten')
    tables={'keamanan_kos':groups(df,'keamanan_kos',SECURITY),'lahan_parkir':groups(df,'lahan_parkir',PARKING),'aturan_jam_malam':groups(df,'aturan_jam_malam',NIGHT)}
    tests=bh([kruskal(df,'keamanan_kos'),kruskal(df,'lahan_parkir')])
    binary=bh([binary_test(df,c,l) for c,l in [('ada_penjaga','Penjaga'),('ada_cctv','CCTV'),('parkir_mobil','Parkir mobil'),('parkir_motor','Parkir motor'),('bebas_24_jam','Bebas 24 jam')]])
    return df,{'cohort_n':len(df),'tables':tables,'group_tests':tests,'binary_tests':binary,
        'test_family':'BH across executed Kruskal tests; separate BH across executed binary tests','limitations':LIMITATIONS}


def analyze_distances(accepted):
    require(accepted,[c for c,_ in DISTANCES]+['desa_kelurahan','kecamatan'])
    rows=[]; tiers={}; df=accepted.copy()
    sitoluama=df.desa_kelurahan.astype('string').str.strip().str.casefold().eq('sitoluama') & df.kecamatan.astype('string').str.strip().str.casefold().eq('laguboti')
    for col,label in DISTANCES:
        row=correlation(df,col,minimum=0); row['label']=label; row['unit']='m';
        row['rho_excluding_laguboti_sitoluama']=correlation(df.loc[~sitoluama],col,minimum=0)['r']; row['n_excluding_laguboti_sitoluama']=correlation(df.loc[~sitoluama],col,minimum=0)['n']; rows.append(row)
        d=numeric(df[col]); band=pd.cut(d.where(d.ge(0)),[-1,500,1000,3000,float('inf')],labels=DISTANCE_TIERS[:4]).astype('string').fillna(DISTANCE_TIERS[4]);
        tiers[col]=groups(df.assign(distance_band=band),'distance_band',DISTANCE_TIERS)
    bh(rows)
    return {'cohort_n':len(df),'correlations':rows,'tier_tables':tiers,
        'sensitivity_excluded_n':int(sitoluama.sum()),'sensitivity_definition':'kecamatan Laguboti AND desa Sitoluama (exact after case/space normalization)',
        'test_family':'BH across 7 executed main Spearman tests; sensitivity descriptive only','limitations':LIMITATIONS}


def analyze(root,out,expected=None):
    _,_,accepted,_,meta=load_snapshot(root,expected)
    df43,a=analyze_floor_area(accepted); df47,b=analyze_security(accepted); d=analyze_distances(accepted)
    out=private_output(root,out)
    for name,obj in [('issue43_summary',a),('issue47_summary',b),('distance_summary',d)]: dump(out/f'{name}.json',obj)
    for name,obj in [('43',a),('47',b)]:
        for key,rows in obj['tables'].items(): write_table(out/f'issue{name}_{key}.csv',rows)
        tests=[{**r,'groups_used':str(r['groups_used']),'excluded_groups':str(r['excluded_groups'])} for r in obj['group_tests']]; write_table(out/f'issue{name}_kruskal.csv',tests)
    write_table(out/'issue43_correlations.csv',a['correlations']); write_table(out/'issue47_binary_tests.csv',b['binary_tests']); write_table(out/'distance_correlations.csv',d['correlations'])
    for col,rows in d['tier_tables'].items(): write_table(out/f'distance_tiers_{col}.csv',rows)
    scatter(df43,'luas_kamar_m2',out/'43_area_scatter.png','Luas kamar vs tarif')
    box_plot(df43,'floor_group',out/'43_floor_boxplot.png','Tarif menurut lantai')
    bar_plot(a['tables']['campus_zone'],out/'43_campus_zone.png','Tarif menurut zona tujuan kampus')
    bar_plot(a['tables']['activity_distance_band'],out/'43_activity_distance.png','Tarif menurut jarak tujuan aktivitas')
    for col,title in [('keamanan_kos','Kategori keamanan'),('lahan_parkir','Kategori parkir'),('aturan_jam_malam','Aturan jam malam')]:
        bar_plot(b['tables'][col],out/f'47_{col}.png',title)
        box_plot(df47,col,out/f'47_{col}_box.png',title)
    usable=[r for r in d['correlations'] if r['r'] is not None]
    fig,ax=plt.subplots(figsize=(9,4.6))
    if usable:
        ax.barh([f"{r['label']} (n={r['n']})" for r in usable],[r['r'] for r in usable],color=['#277c80' if r['r']>=0 else '#b06c4d' for r in usable]); ax.axvline(0,color='black',lw=.8); ax.set_xlabel('Spearman rho')
    else: ax.text(.5,.5,'Tidak ada korelasi yang dapat dihitung',ha='center')
    ax.set_title('Jarak dan tarif | Internal');fig.tight_layout();fig.savefig(out/'30_distance_correlations.png',dpi=150);plt.close(fig)
    (out/'README_INTERNAL.txt').write_text('Analisis #43/#47 dan verifikasi #30. Semua tabel/grafik untuk audit internal. Gabungkan dengan run Novsi melalui assemble_diagnostics_intan.py. Jangan commit data riil sebelum #42.\n'+LIMITATIONS+'\n',encoding='utf-8')
    return finish(out,meta,'intan_43_47')


if __name__=='__main__':
    args=parser(__doc__).parse_args(); m=analyze(args.repo,args.output); print('OK #43/#47:',m['snapshot']['counts']);print('Internal:',args.output)
