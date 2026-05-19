# scripts/load_data.py
import pandas as pd
import os
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_RAW_DIR = os.path.join(BASE_DIR, 'data', 'raw')

def generate_synthetic_data():
    """
    Membuat data sintetis (simulasi) jika file CSV tidak ditemukan.
    Ini digunakan untuk keperluan deployment di Streamlit Cloud.
    """
    print("⚠️ File CSV tidak ditemukan. Menggunakan data sintetis (simulasi).")
    
    # Data sintetis 35 kabupaten/kota di Jawa Tengah
    cities = [
        '3301 Kabupaten Cilacap', '3302 Kabupaten Banyumas', '3303 Kabupaten Purbalingga',
        '3304 Kabupaten Banjarnegara', '3305 Kabupaten Kebumen', '3306 Kabupaten Purworejo',
        '3307 Kabupaten Wonosobo', '3308 Kabupaten Magelang', '3309 Kabupaten Boyolali',
        '3310 Kabupaten Klaten', '3311 Kabupaten Sukoharjo', '3312 Kabupaten Wonogiri',
        '3313 Kabupaten Karanganyar', '3314 Kabupaten Sragen', '3315 Kabupaten Grobogan',
        '3316 Kabupaten Blora', '3317 Kabupaten Rembang', '3318 Kabupaten Pati',
        '3319 Kabupaten Kudus', '3320 Kabupaten Jepara', '3321 Kabupaten Demak',
        '3322 Kabupaten Semarang', '3323 Kabupaten Temanggung', '3324 Kabupaten Kendal',
        '3325 Kabupaten Batang', '3326 Kabupaten Pekalongan', '3327 Kabupaten Pemalang',
        '3328 Kabupaten Tegal', '3329 Kabupaten Brebes', '3371 Kota Magelang',
        '3372 Kota Surakarta', '3373 Kota Salatiga', '3374 Kota Semarang',
        '3375 Kota Pekalongan', '3376 Kota Tegal'
    ]
    
    # Generate synthetic data
    np.random.seed(42)  # Supaya data konsisten setiap kali run
    
    synthetic_data = {
        'Kabupaten_Kota': cities,
        'Kepadatan_jiwa_per_km2': np.random.randint(500, 12000, len(cities)),
        'PDRB_Berlaku_Ribu_Rp': np.random.randint(20000, 170000, len(cities)),
        'PDRB_Konstan_Ribu_Rp': np.random.randint(15000, 110000, len(cities)),
    }
    
    df = pd.DataFrame(synthetic_data)
    
    # Atur beberapa kota agar lebih realistis (Solo dan Semarang tinggi)
    df.loc[df['Kabupaten_Kota'].str.contains('Surakarta'), 'Kepadatan_jiwa_per_km2'] = 11343
    df.loc[df['Kabupaten_Kota'].str.contains('Surakarta'), 'PDRB_Berlaku_Ribu_Rp'] = 130017
    
    df.loc[df['Kabupaten_Kota'].str.contains('Semarang'), 'Kepadatan_jiwa_per_km2'] = 4691
    df.loc[df['Kabupaten_Kota'].str.contains('Semarang'), 'PDRB_Berlaku_Ribu_Rp'] = 167236
    
    return df

def load_all_data():
    """Membaca semua file CSV atau menggunakan data sintetis jika tidak ada"""
    
    print(f"📂 Mencari data di folder: {DATA_RAW_DIR}")
    
    # Cek apakah file CSV ada
    kepadatan_file = os.path.join(DATA_RAW_DIR, 'kepadatan_penduduk.csv')
    pdrb_berlaku_file = os.path.join(DATA_RAW_DIR, 'pdrb_berlaku.csv')
    pdrb_konstan_file = os.path.join(DATA_RAW_DIR, 'pdrb_konstan.csv')
    
    if not os.path.exists(kepadatan_file):
        print("⚠️ File CSV tidak ditemukan. Menggunakan data sintetis...")
        df_sintetis = generate_synthetic_data()
        return {
            'kepadatan': df_sintetis[['Kabupaten_Kota', 'Kepadatan_jiwa_per_km2']].copy(),
            'pdrb_berlaku': df_sintetis[['Kabupaten_Kota', 'PDRB_Berlaku_Ribu_Rp']].copy(),
            'pdrb_konstan': df_sintetis[['Kabupaten_Kota', 'PDRB_Konstan_Ribu_Rp']].copy(),
            'jumlah_penduduk': pd.DataFrame(),
            'laju_pertumbuhan': pd.DataFrame()
        }
    
    # Jika file ada, baca seperti biasa
    print("✅ File CSV ditemukan. Membaca data real...")
    
    dataframes = {}
    
    df_kepadatan = pd.read_csv(kepadatan_file, skiprows=1)
    dataframes['kepadatan'] = df_kepadatan
    
    df_pdrb_berlaku = pd.read_csv(pdrb_berlaku_file, skiprows=1)
    dataframes['pdrb_berlaku'] = df_pdrb_berlaku
    
    df_pdrb_konstan = pd.read_csv(pdrb_konstan_file, skiprows=1)
    dataframes['pdrb_konstan'] = df_pdrb_konstan
    
    # Optional files (jika ada)
    jumlah_file = os.path.join(DATA_RAW_DIR, 'jumlah_penduduk_provinsi.csv')
    if os.path.exists(jumlah_file):
        dataframes['jumlah_penduduk'] = pd.read_csv(jumlah_file, skiprows=1)
    else:
        dataframes['jumlah_penduduk'] = pd.DataFrame()
    
    laju_file = os.path.join(DATA_RAW_DIR, 'laju_pertumbuhan_provinsi.csv')
    if os.path.exists(laju_file):
        dataframes['laju_pertumbuhan'] = pd.read_csv(laju_file, skiprows=1)
    else:
        dataframes['laju_pertumbuhan'] = pd.DataFrame()
    
    print("✅ Semua data berhasil dimuat!")
    return dataframes

if __name__ == "__main__":
    dfs = load_all_data()
    for nama, df in dfs.items():
        if not df.empty:
            print(f"\n📊 {nama}: {df.shape[0]} baris, {df.shape[1]} kolom")