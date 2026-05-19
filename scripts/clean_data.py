# scripts/clean_data.py
import pandas as pd
from scripts.load_data import load_all_data

def clean_kepadatan(df):
    """Membersihkan data kepadatan penduduk"""
    # Buat copy eksplisit untuk menghindari warning
    df = df.copy()
    
    # Ubah nama kolom agar lebih mudah diakses
    df.columns = ['Kabupaten_Kota', 'Kepadatan_jiwa_per_km2']
    
    # Hapus baris yang tidak perlu (total provinsi)
    df = df[~df['Kabupaten_Kota'].str.contains('Provinsi', na=False)]
    
    # Reset index setelah filtering
    df = df.reset_index(drop=True)
    
    # Ekstrak kode dan nama kab/kota
    split_result = df['Kabupaten_Kota'].str.split(' ', n=1, expand=True)
    df['Kode'] = split_result[0]
    df['Nama'] = split_result[1]
    
    return df

def clean_pdrb(df, nama_file):
    """Membersihkan data PDRB"""
    df = df.copy()
    
    df.columns = ['Kabupaten_Kota', f'PDRB_{nama_file}_Ribu_Rp']
    
    # Ekstrak kode dan nama
    split_result = df['Kabupaten_Kota'].str.split(' ', n=1, expand=True)
    df['Kode'] = split_result[0]
    df['Nama'] = split_result[1]
    
    return df

def merge_all_data():
    """Menggabungkan semua data menjadi satu DataFrame utuh"""
    
    # Load semua data
    dfs = load_all_data()
    
    # Bersihkan masing-masing
    df_kepadatan = clean_kepadatan(dfs['kepadatan'])
    df_pdrb_berlaku = clean_pdrb(dfs['pdrb_berlaku'], 'Berlaku')
    df_pdrb_konstan = clean_pdrb(dfs['pdrb_konstan'], 'Konstan')
    
    # Mulai dari data kepadatan
    df_final = df_kepadatan[['Kode', 'Nama', 'Kepadatan_jiwa_per_km2']].copy()
    
    # Gabung dengan PDRB Berlaku
    df_final = df_final.merge(
        df_pdrb_berlaku[['Kode', 'PDRB_Berlaku_Ribu_Rp']], 
        on='Kode', 
        how='left'
    )
    
    # Gabung dengan PDRB Konstan
    df_final = df_final.merge(
        df_pdrb_konstan[['Kode', 'PDRB_Konstan_Ribu_Rp']], 
        on='Kode', 
        how='left'
    )
    
    # Hapus duplikat jika ada
    df_final = df_final.drop_duplicates(subset=['Kode'])
    
    # Hapus baris dengan data kosong
    df_final = df_final.dropna()
    
    print(f"✅ Data berhasil digabungkan! {len(df_final)} kab/kota valid")
    return df_final

if __name__ == "__main__":
    df = merge_all_data()
    print("\n📊 Hasil penggabungan data:")
    print(df.to_string())