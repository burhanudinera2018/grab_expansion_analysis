# scripts/load_data.py
import pandas as pd
import os

# Tentukan path ke folder data
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_RAW_DIR = os.path.join(BASE_DIR, 'data', 'raw')

def load_all_data():
    """Membaca semua file CSV dan mengembalikannya sebagai dictionary DataFrame"""
    
    print("📂 Membaca data dari folder:", DATA_RAW_DIR)
    
    dataframes = {}
    
    # File kepadatan penduduk
    df_kepadatan = pd.read_csv(
        os.path.join(DATA_RAW_DIR, 'kepadatan_penduduk.csv'),
        skiprows=1  # Skip baris pertama karena kosong/title
    )
    dataframes['kepadatan'] = df_kepadatan
    
    # File PDRB Harga Berlaku
    df_pdrb_berlaku = pd.read_csv(
        os.path.join(DATA_RAW_DIR, 'pdrb_berlaku.csv'),
        skiprows=1
    )
    dataframes['pdrb_berlaku'] = df_pdrb_berlaku
    
    # File PDRB Harga Konstan
    df_pdrb_konstan = pd.read_csv(
        os.path.join(DATA_RAW_DIR, 'pdrb_konstan.csv'),
        skiprows=1
    )
    dataframes['pdrb_konstan'] = df_pdrb_konstan
    
    # File Jumlah Penduduk Provinsi
    df_jumlah_penduduk = pd.read_csv(
        os.path.join(DATA_RAW_DIR, 'jumlah_penduduk_provinsi.csv'),
        skiprows=1
    )
    dataframes['jumlah_penduduk'] = df_jumlah_penduduk
    
    # File Laju Pertumbuhan
    df_laju_pertumbuhan = pd.read_csv(
        os.path.join(DATA_RAW_DIR, 'laju_pertumbuhan_provinsi.csv'),
        skiprows=1
    )
    dataframes['laju_pertumbuhan'] = df_laju_pertumbuhan
    
    print("✅ Semua data berhasil dimuat!")
    return dataframes

if __name__ == "__main__":
    # Test loading data
    dfs = load_all_data()
    for nama, df in dfs.items():
        print(f"\n📊 {nama}: {df.shape[0]} baris, {df.shape[1]} kolom")
        print(df.head(3))