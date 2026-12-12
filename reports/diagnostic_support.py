"""Read-only shared utilities for TobaKost #15/#26/#43/#47/#34/#20.
All real analysis artifacts belong outside the git checkout. No network/ETL/model writes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
BASELINE = '865100dceb89314cc791cbdb0822a2f7d1be4ffb'
TARGET = 'harga_bulanan_norm'
APPROVED_RAW_SHA256 = '618caa3ce5e75e17d5f50941737b2a9f380f80b2ede650837358be3f7d8b66c2'
EXPECTED = {'raw_rows': 594, 'raw_columns': 35, 'staging_rows': 569,
            'staging_columns': 109, 'accepted_rows': 557, 'model_ready_rows': 523,
            'iqr_flagged_staging': 27}
FACILITIES = [('ac', 'AC'), ('ada_dipan', 'Dipan'), ('ada_kasur', 'Kasur'),
    ('ada_lemari', 'Lemari'), ('ada_meja_belajar', 'Meja belajar'), ('ada_tv', 'Televisi'),
    ('ada_cermin', 'Cermin'), ('ada_kulkas_pribadi', 'Kulkas pribadi'),
    ('ada_ventilasi', 'Ventilasi'), ('ada_gorden', 'Gorden'), ('ada_rak_sepatu', 'Rak sepatu'),
    ('ada_gantungan_baju', 'Gantungan baju'), ('km_dalam', 'Kamar mandi dalam'),
    ('kloset_duduk', 'Kloset duduk'), ('kloset_jongkok', 'Kloset jongkok'),
    ('ada_shower', 'Shower'), ('ada_water_heater', 'Pemanas air'),
    ('ada_bak_mandi', 'Bak mandi'), ('ada_gayung', 'Gayung')]
DISTANCES = [('jarak_jalan_raya_m', 'Jalan raya'),
    ('jarak_kampus_sekolah_tempatkerja_m', 'Kampus/sekolah/tempat kerja'),
    ('jarak_pasar_minimarket_m', 'Pasar/minimarket'),
    ('jarak_fasilitas_kesehatan_m', 'Fasilitas kesehatan'),
    ('jarak_tempat_ibadah_m', 'Tempat ibadah'), ('jarak_laundry_m', 'Laundry'),
    ('jarak_pusat_kota_m', 'Pusat kota')]
LIMITATIONS = ('Eksploratif, bukan kausal. Observasi survei tidak selalu independen '
    'karena beberapa respons dapat berasal dari properti yang sama. P-value nominal/BH '
    'tidak memperbaiki clustering atau perancu. Jarak dan sebagian kategori telah '
    'diproses/imputasi ETL. Sampel tidak mewakili seluruh populasi secara otomatis. '
    'Kohort accepted berbeda dari kohort model-ready. Semua output internal; '
    'publikasi hanya setelah persetujuan #42.')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def require(df, cols):
    missing = sorted(set(cols) - set(df.columns))
    if missing:
        raise ValueError(f'Kolom tidak ada: {missing}')


def numeric(s):
    x = pd.to_numeric(s, errors='coerce').astype(float)
    return x.where(np.isfinite(x))


def blank(s):
    return s.isna() | s.astype('string').str.strip().eq('').fillna(False)


def finite(v):
    return float(v) if v is not None and np.isfinite(v) else None


def git_head(root):
    try:
        return subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'],
            text=True, stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return 'unavailable'


def parser(description):
    p = argparse.ArgumentParser(description=description)
    p.add_argument('--repo', type=Path, default=ROOT)
    p.add_argument('--output', type=Path, required=True,
        help='New directory outside checkout, e.g. ../TobaKost-private/novsi-run-01')
    return p


def private_output(root, output):
    root, out = Path(root).resolve(), Path(output).resolve()
    if out == root or root in out.parents or out in root.parents:
        raise ValueError('Output wajib direktori baru di luar repo, bukan parent repo itu sendiri.')
    if out.exists():
        raise FileExistsError(f'Output sudah ada; pilih run baru: {out}')
    out.mkdir(parents=True)
    return out


def load_snapshot(root, expected=None):
    """Strict current snapshot; expected override only for unit-test fixture."""
    root = Path(root).resolve()
    canonical_run = expected is None
    expected = EXPECTED if canonical_run else expected
    paths = {'raw': root/'data/raw/SurveyKosTobaNew.csv',
             'staging': root/'data/staging/survey_clean_v1.csv',
             'quality': root/'data/quality/survey_quality_v1.json'}
    for path in paths.values():
        if not path.is_file():
            raise FileNotFoundError(f'{path} tidak ada. Gunakan ETL canonical pada salinan kerja.')
    hashes = {k: sha(v) for k,v in paths.items()}
    raw_bytes = paths['raw'].read_bytes()
    raw_lf = raw_bytes.replace(b'\r\n', b'\n')
    raw_hash_variants = {hashes['raw'], hashlib.sha256(raw_lf).hexdigest(), hashlib.sha256(raw_lf.replace(b'\n', b'\r\n')).hexdigest()}
    if canonical_run and APPROVED_RAW_SHA256 not in raw_hash_variants:
        raise ValueError('Raw CSV tidak cocok hash #112 (termasuk varian LF/CRLF). Jangan ubah data; koordinasi #42.')
    raw, stage = pd.read_csv(paths['raw'], low_memory=False), pd.read_csv(paths['staging'], low_memory=False)
    quality = json.loads(paths['quality'].read_text(encoding='utf-8'))
    flags = ['accepted_for_analysis','model_ready','price_anomaly_iqr','exact_duplicate','duplicate_logis']
    require(stage, [TARGET,'luas_kamar_m2','rejection_reason',*flags])
    for col in flags:
        stage[col] = numeric(stage[col])
        if not stage[col].isin([0,1]).all():
            raise ValueError(f'Flag invalid: {col}')
    accept = stage.loc[stage.accepted_for_analysis.eq(1)].copy()
    if accept.empty or not blank(accept.rejection_reason).all():
        raise ValueError('accepted/rejection_reason tidak konsisten')
    if blank(stage.loc[stage.accepted_for_analysis.eq(0),'rejection_reason']).any():
        raise ValueError('Rejected tanpa alasan')
    if (stage.model_ready > stage.accepted_for_analysis).any():
        raise ValueError('model_ready di luar accepted')
    require(stage,['harga_masih_berlaku','kos_aktif'])
    ready = stage.model_ready.eq(1)
    price=numeric(stage[TARGET]); area=numeric(stage.luas_kamar_m2)
    expected_accepted=price.between(150000,5000000)&area.between(4,36)&numeric(stage.kos_aktif).eq(1)
    if not expected_accepted.eq(stage.accepted_for_analysis.eq(1)).all():
        raise ValueError('accepted_for_analysis tidak sesuai domain dan status aktif')
    expected_ready=expected_accepted & numeric(stage.harga_masih_berlaku).eq(1)&stage.price_anomaly_iqr.eq(0)&stage.duplicate_logis.eq(0)
    if not ready.eq(expected_ready).all():
        raise ValueError('model_ready tidak sesuai quality gate')
    bounds=quality['price_iqr_bounds']
    if not (~price.between(bounds['lower'],bounds['upper'])).eq(stage.price_anomaly_iqr.eq(1)).all():
        raise ValueError('Flag IQR tidak sesuai bounds pada laporan kualitas; audit presisi/source')
    accept[TARGET] = numeric(accept[TARGET]); accept['luas_kamar_m2'] = numeric(accept.luas_kamar_m2)
    if not accept[TARGET].between(150000,5000000).all() or not accept.luas_kamar_m2.between(4,36).all():
        raise ValueError('Domain harga/luas accepted invalid')
    counts = dict(raw_rows=len(raw),raw_columns=len(raw.columns),staging_rows=len(stage),
        staging_columns=len(stage.columns),accepted_rows=len(accept),model_ready_rows=int(stage.model_ready.sum()),
        iqr_flagged_staging=int(stage.price_anomaly_iqr.sum()))
    if any(counts[k] != v for k,v in expected.items()):
        raise ValueError(f'Snapshot berbeda dari baseline: {counts}; expected={expected}. Koordinasi #42 sebelum memakai data baru.')
    for key,value in {'raw_rows':len(raw),'raw_columns':len(raw.columns),'staging_rows':len(stage),
        'staging_columns':len(stage.columns),'accepted_for_analysis':len(accept),
        'model_ready':int(stage.model_ready.sum()),'price_anomaly_iqr':int(stage.price_anomaly_iqr.sum()),
        'exact_duplicates':int(stage.exact_duplicate.sum()),'logical_duplicate_rows':int(stage.duplicate_logis.sum())}.items():
        if quality.get(key) != value:
            raise ValueError(f'Quality JSON tidak cocok: {key}')
    if stage.exact_duplicate.any() or stage.duplicate_logis.any() or stage.duplicated(keep=False).any():
        raise ValueError('Duplikasi staging tersisa')
    if any(sha(path) != hashes[k] for k,path in paths.items()):
        raise RuntimeError('Input berubah saat dibaca')
    meta = {'baseline':BASELINE,'source_commit':git_head(root),'cohort':'accepted_for_analysis=1',
            'target':TARGET,'unit':'Rp/bulan ekuivalen','counts':counts,'input_sha256':hashes,
            'quality_semantic_sha256':hashlib.sha256(json.dumps({k:v for k,v in quality.items() if k not in {'raw_path','staging_path','etl_execution'}},sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest(),
            'iqr_flagged_accepted':int(accept.price_anomaly_iqr.sum()),
            'versions':{'pandas':pd.__version__,'numpy':np.__version__, 'scipy':__import__('scipy').__version__},
            'raw_matches_approved_112': APPROVED_RAW_SHA256 in raw_hash_variants,
            'visibility':'internal_only','generated_at_utc':datetime.now(timezone.utc).isoformat()}
    return raw,stage,accept,quality,meta


def dump(path, value):
    Path(path).write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')


def write_table(path, rows):
    pd.DataFrame(rows).to_csv(path,index=False)


def finish(out, meta, kind):
    manifest = {'kind':kind,'snapshot':meta,'files':{str(p.relative_to(out)):sha(p) for p in sorted(out.rglob('*')) if p.is_file() and p.name!='run_manifest.json'}}
    dump(out/'run_manifest.json',manifest)
    return manifest


def verify_run(path,kind):
    path = Path(path).resolve()
    m = json.loads((path/'run_manifest.json').read_text(encoding='utf-8'))
    if m['kind'] != kind or m['snapshot']['visibility'] != 'internal_only':
        raise ValueError('Jenis run salah')
    for name,digest in m['files'].items():
        f = (path/name).resolve()
        if path not in f.parents or not f.is_file() or sha(f)!=digest:
            raise ValueError(f'File run hilang/berubah: {name}')
    return m


def describe(s):
    x=numeric(pd.Series(s)).dropna()
    return {'n':int(len(x)), 'mean_rp':finite(x.mean()), 'median_rp':finite(x.median()),
            'q1_rp':finite(x.quantile(.25)), 'q3_rp':finite(x.quantile(.75))}


def groups(df,col,order=None):
    require(df,[col,TARGET]); key=df[col].astype('string').fillna('Tidak diketahui').str.strip().replace('','Tidak diketahui')
    names=list(order) if order is not None else sorted(key.unique())
    if not set(key.unique()).issubset(set(names)):
        raise ValueError(f'Kategori tak terduga: {col}')
    return [{'group':str(k),**describe(df.loc[key.eq(k),TARGET])} for k in names]


def correlation(df,col,method='spearman',minimum=None):
    x,y=numeric(df[col]),numeric(df[TARGET]); valid=x.notna()&y.notna()&y.gt(0)
    if minimum is not None: valid &= x.ge(minimum)
    x,y=x[valid],y[valid]
    r=p=None
    if len(x)>=3 and x.nunique()>1 and y.nunique()>1:
        result = stats.spearmanr(x,y) if method=='spearman' else stats.pearsonr(x,y)
        r,p=finite(result.statistic),finite(result.pvalue)
    return {'variable':col,'method':method,'n':len(x),'excluded_n':len(df)-len(x),'r':r,'p':p}


def binary_test(df,col,label,min_n=5):
    x=numeric(df[col]); y=numeric(df[TARGET]); valid=x.isin([0,1]) & y.notna() & y.gt(0)
    yes=y[valid&x.eq(1)]; no=y[valid&x.eq(0)]; a,b=describe(yes),describe(no)
    u=p=effect=None
    if min(len(yes),len(no))>=min_n and pd.concat([yes,no]).nunique()>1:
        res=stats.mannwhitneyu(yes,no,alternative='two-sided',method='auto')
        u,p=finite(res.statistic),finite(res.pvalue)
        effect=finite(2*u/(len(yes)*len(no))-1)
    return {'variable':col,'label':label,'n_present':len(yes),'n_absent':len(no),
        'excluded_n':len(df)-int(valid.sum()),'mean_present_rp':a['mean_rp'],'mean_absent_rp':b['mean_rp'],
        'median_present_rp':a['median_rp'],'median_absent_rp':b['median_rp'],
        'delta_median_rp':None if not len(yes) or not len(no) else a['median_rp']-b['median_rp'],
        'u':u,'p':p,'rank_biserial':effect,
        'test_note':'Exploratory MWU two-sided' if p is not None else f'Tidak diuji: kelompok < {min_n} atau konstan'}


def bh(rows,pkey='p'):
    vals=[(i,float(r[pkey])) for i,r in enumerate(rows) if r.get(pkey) is not None and np.isfinite(r[pkey])]
    for r in rows: r['p_bh']=None
    vals.sort(key=lambda t:t[1]); m=len(vals); ceiling=1.
    for rank in range(m,0,-1):
        i,p=vals[rank-1]; ceiling=min(ceiling,p*m/rank); rows[i]['p_bh']=ceiling
    return rows


def kruskal(df,col,min_n=5):
    key=df[col].astype('string').fillna('Tidak diketahui').str.strip().replace('','Tidak diketahui'); y=numeric(df[TARGET]); used=[]; omitted=[]
    for name in sorted(key.unique()):
        part=y[key.eq(name)].dropna(); item={'group':str(name),'n':len(part)}
        if name=='Tidak diketahui' or len(part)<min_n: omitted.append(item)
        else: used.append((item,part))
    h=p=None
    if len(used)>=2 and pd.concat([a[1] for a in used]).nunique()>1:
        res=stats.kruskal(*[a[1] for a in used]); h,p=finite(res.statistic),finite(res.pvalue)
    return {'variable':col,'method':'Kruskal-Wallis exploratory','groups_used':[a[0] for a in used],
        'excluded_groups':omitted,'n':sum(a[0]['n'] for a in used),'h':h,'p':p,
        'test_note':f'Kelompok minimum {min_n}; bukan uji semua kategori bila ada kelompok dikeluarkan.'}


def bar_plot(rows,path,title):
    fig,ax=plt.subplots(figsize=(10, max(3.5,.37*len(rows))))
    usable=[r for r in rows if r['median_rp'] is not None]
    if usable:
        ax.barh([f"{r['group']} (n={r['n']})" for r in usable], [r['median_rp'] for r in usable], color='#277c80')
        ax.invert_yaxis(); ax.set_xlabel('Median tarif (Rp/bulan)')
    else: ax.text(.5,.5,'Tidak ada data',ha='center',transform=ax.transAxes)
    ax.set_title(title+' | Internal'); fig.tight_layout(); fig.savefig(path,dpi=150); plt.close(fig)


def box_plot(df,col,path,title,min_n=5):
    key=df[col].astype('string').fillna('Tidak diketahui'); y=numeric(df[TARGET]); arrays=[]; labels=[]
    for k in sorted(key.unique()):
        z=y[key.eq(k)].dropna()
        if k!='Tidak diketahui' and len(z)>=min_n: arrays.append(z); labels.append(f'{k}\nn={len(z)}')
    fig,ax=plt.subplots(figsize=(10,4.5))
    if arrays:
        ax.boxplot(arrays,showfliers=False); ax.set_xticks(range(1,len(labels)+1)); ax.set_xticklabels(labels,rotation=20,ha='right'); ax.set_ylabel('Tarif Rp/bulan')
    else: ax.text(.5,.5,'Tidak ada kelompok layak',ha='center',transform=ax.transAxes)
    ax.set_title(f'{title} (n per kelompok >= {min_n}) | Internal'); fig.tight_layout(); fig.savefig(path,dpi=150); plt.close(fig)


def scatter(df,col,path,title):
    x,y=numeric(df[col]),numeric(df[TARGET]); ok=x.notna()&y.notna()
    fig,ax=plt.subplots(figsize=(8,4.5)); ax.scatter(x[ok],y[ok],s=14,alpha=.35,color='#277c80'); ax.set(xlabel=col,ylabel='Tarif Rp/bulan',title=f'{title} (n={int(ok.sum())}) | Internal'); fig.tight_layout(); fig.savefig(path,dpi=150); plt.close(fig)


def rp(v):
    return 'NA' if v is None else 'Rp'+f'{v:,.0f}'.replace(',','.')


def fmt(v):
    return 'NA' if v is None else f'{v:.4g}'
