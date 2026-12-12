"""SYNTHETIC ONLY: canonical-shaped fixture. Not the Toba survey and not proof of real ETL."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path
import numpy as np
import pandas as pd
from diagnostic_support import FACILITIES,DISTANCES,TARGET

class FixtureParser:
    @staticmethod
    def find_column(df,*phrases): return next(c for c in df if all(p in c.lower() for p in phrases))
    @staticmethod
    def text_value(v): return '' if pd.isna(v) else str(v).strip()
    @staticmethod
    def parse_rent_price(v,is_annual): return float(v)
    @staticmethod
    def parse_room_area(v): return float(v)


def fixture(root):
    root=Path(root); rng=np.random.default_rng(42); n=569; x=np.arange(n)
    for folder in ['data/raw','data/staging','data/quality']: (root/folder).mkdir(parents=True)
    price=np.round(440000+rng.integers(0,16,n)*30000,0); price[:21]=1250000; price[557:563]=1250000
    area=rng.integers(6,22,n); floor=np.where(x==555,3,np.where(x==556,4,1+x%2)); active=(x<557).astype(int)
    flag=((x<21)|((x>=557)&(x<563))).astype(int); current=(~((x>=21)&(x<34))).astype(int)
    annual=(x%6==0).astype(int); ready=((active==1)&(flag==0)&(current==1)).astype(int)
    frame=pd.DataFrame({'nama_kost':[f'SYNTHETIC_{i}' for i in x],'kecamatan':np.where(x%3==0,'Laguboti','Balige'),
      'desa_kelurahan':np.where(x%3==0,'Sitoluama','Synthetic Village'),'kategori_penghuni':np.array(['Putra','Putri','Campur'])[x%3],
      'status_penyewa':np.where(x%2==0,'Mahasiswa','Pekerja'),'tujuan_utama':np.where(x%2==0,'Kampus IT Del','Kantor'),
      'luas_kamar_m2':area,'jumlah_lantai':floor,'kategori_lantai':floor.astype(str),'harga_sewa':price*np.where(annual,12,1),TARGET:price,'sewa_tahunan':annual,
      'accepted_for_analysis':active,'kos_aktif':active,'harga_masih_berlaku':current,'model_ready':ready,
      'price_anomaly_iqr':flag,'rejection_reason':np.where(active==1,'','kos tidak beroperasi'),'exact_duplicate':0,'duplicate_logis':0,
      'keamanan_kos':np.array(['Tidak Ada','CCTV','Penjaga/Satpam','Penjaga & CCTV'])[x%4],
      'lahan_parkir':np.array(['Tidak Ada','Motor Saja','Mobil & Motor'])[x%3],
      'aturan_jam_malam':np.where(x%2==0,'Bebas 24 Jam','Ada Batas Jam Malam')})
    for c,_ in FACILITIES: frame[c]=rng.integers(0,2,n)
    frame['jumlah_fasilitas']=frame[[c for c,_ in FACILITIES]].sum(axis=1)
    frame['is_wifi']=rng.integers(0,2,n); frame['tipe_kamar_mandi']=np.where(frame.km_dalam.eq(1),'dalam','luar')
    frame['ada_penjaga']=frame.keamanan_kos.isin(['Penjaga/Satpam','Penjaga & CCTV']).astype(int)
    frame['ada_cctv']=frame.keamanan_kos.isin(['CCTV','Penjaga & CCTV']).astype(int)
    frame['parkir_mobil']=frame.lahan_parkir.eq('Mobil & Motor').astype(int);frame['parkir_motor']=frame.lahan_parkir.ne('Tidak Ada').astype(int)
    frame['bebas_24_jam']=frame.aturan_jam_malam.eq('Bebas 24 Jam').astype(int)
    for c,_ in DISTANCES: frame[c]=rng.integers(20,4500,n)
    frame=pd.concat([frame,pd.DataFrame({f'synthetic_extra_{i}':np.ones(n,dtype=int) for i in range(109-len(frame.columns))})],axis=1)
    stage_path=root/'data/staging/survey_clean_v1.csv';frame.to_csv(stage_path,index=False)
    raw=frame[['nama_kost','harga_sewa','luas_kamar_m2','keamanan_kos','tipe_kamar_mandi','lahan_parkir','aturan_jam_malam','kategori_lantai']].rename(columns={'nama_kost':'nama kos','harga_sewa':'nominal harga sewa','luas_kamar_m2':'luas kamar','keamanan_kos':'keamanan kos','tipe_kamar_mandi':'tipe kamar mandi','lahan_parkir':'lahan parkir','aturan_jam_malam':'aturan jam malam','kategori_lantai':'lantai'})
    raw['periode pembayaran']=np.where(annual,'per tahun','per bulan');raw=pd.concat([raw,raw.iloc[:25]],ignore_index=True)
    raw=pd.concat([raw,pd.DataFrame({f'synthetic_raw_extra_{i}':np.ones(len(raw),dtype=int) for i in range(35-len(raw.columns))})],axis=1);raw.to_csv(root/'data/raw/SurveyKosTobaNew.csv',index=False)
    s=pd.read_csv(stage_path);q={'raw_rows':len(raw),'raw_columns':35,'staging_rows':len(s),'staging_columns':109,
      'accepted_for_analysis':int(s.accepted_for_analysis.sum()),'model_ready':int(s.model_ready.sum()),'price_anomaly_iqr':int(s.price_anomaly_iqr.sum()),'exact_duplicates':0,'logical_duplicate_rows':0,
      'price_iqr_bounds':{'lower':175000,'upper':1175000},'logical_cleaning_actions':{'dropped_non_kos_rows':1,'dropped_kos_duplicate_rows':24},
      'quality_dimensions_before_after':{'completeness':{'raw_missing_cells':int(raw.isna().sum().sum()),'staging_missing_cells':int(s.isna().sum().sum())},'validity':{'valid_numeric_rows':len(s),'active_kos_rows':557},'uniqueness':{'exact_duplicates':int(raw.duplicated(keep=False).sum())}},'etl_execution':{'executed_at_utc':'SYNTHETIC'}}
    (root/'data/quality/survey_quality_v1.json').write_text(json.dumps(q),encoding='utf-8')
    with closing(sqlite3.connect(root/'data/tobakost_survey_warehouse.db')) as con:
        s.loc[s.accepted_for_analysis.eq(1),[TARGET,'model_ready','accepted_for_analysis']].to_sql('fact_sewa_kos',con,index=False)
        con.execute('CREATE VIEW vw_mart_kos_lengkap AS SELECT * FROM fact_sewa_kos')
        con.commit()
    return s
