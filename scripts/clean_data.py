# scripts/clean_data.py
import pandas as pd
from scripts.load_data import load_all_data

def clean_kepadatan(df):
    """Membersihkan data kepadatan penduduk"""
    if df.empty:
        return pd.DataFrame()
    
    df = df.copy()
    
    # Cek apakah kolom sudah sesuai
    if len(df.columns) >= 2:
        # Hapus baris pertama jika masih ada header duplikat
        if 'Kabupaten dan Kota' in df.columns[0]:
            df.columns = ['Kabupaten_Kota', 'Kepadatan_jiwa_per_km2']
        elif df.columns[0] == 'Kabupaten_Kota' or 'Kabupaten' in str(df.columns[0]):
            # Kolom sudah ok
            pass
        else:
            # Default: ambil dua kolom pertama
            df = df.iloc[:, :2]
            df.columns = ['Kabupaten_Kota', 'Kepadatan_jiwa_per_km2']
    
    # Hapus baris yang tidak perlu (total provinsi)
    df = df[~df['Kabupaten_Kota'].astype(str).str.contains('Provinsi', na=False)]
    df = df.dropna()
    
    # Reset index
    df = df.reset_index(drop=True)
    
    # Ekstrak kode dan nama
    split_result = df['Kabupaten_Kota'].astype(str).str.split(' ', n=1, expand=True)
    if len(split_result.columns) >= 2:
        df['Kode'] = split_result[0]
        df['Nama'] = split_result[1]
    else:
        df['Kode'] = df['Kabupaten_Kota']
        df['Nama'] = df['Kabupaten_Kota']
    
    return df

def clean_pdrb(df, nama_file):
    """Membersihkan data PDRB"""
    if df.empty:
        return pd.DataFrame()
    
    df = df.copy()
    
    if len(df.columns) >= 2:
        # Hapus baris pertama jika masih ada header duplikat
        if 'Kabupaten' in str(df.columns[0]) or df.columns[0] == 'Kabupaten/Kota':
            df.columns = ['Kabupaten_Kota', f'PDRB_{nama_file}_Ribu_Rp']
        else:
            df = df.iloc[:, :2]
            df.columns = ['Kabupaten_Kota', f'PDRB_{nama_file}_Ribu_Rp']
    
    # Hapus baris total
    df = df[~df['Kabupaten_Kota'].astype(str).str.contains('Provinsi|Total|Indonesia', na=False)]
    df = df.dropna()
    
    # Reset index
    df = df.reset_index(drop=True)
    
    # Ekstrak kode dan nama
    split_result = df['Kabupaten_Kota'].astype(str).str.split(' ', n=1, expand=True)
    if len(split_result.columns) >= 2:
        df['Kode'] = split_result[0]
        df['Nama'] = split_result[1]
    else:
        df['Kode'] = df['Kabupaten_Kota']
        df['Nama'] = df['Kabupaten_Kota']
    
    return df

def merge_all_data():
    """Menggabungkan semua data menjadi satu DataFrame utuh"""
    
    # Load semua data
    dfs = load_all_data()
    
    # Bersihkan masing-masing (hanya jika tidak kosong)
    df_kepadatan = clean_kepadatan(dfs['kepadatan']) if not dfs['kepadatan'].empty else pd.DataFrame()
    df_pdrb_berlaku = clean_pdrb(dfs['pdrb_berlaku'], 'Berlaku') if not dfs['pdrb_berlaku'].empty else pd.DataFrame()
    df_pdrb_konstan = clean_pdrb(dfs['pdrb_konstan'], 'Konstan') if not dfs['pdrb_konstan'].empty else pd.DataFrame()
    
    # Jika semua data kosong (sangat tidak mungkin karena ada sintetis)
    if df_kepadatan.empty or df_pdrb_berlaku.empty:
        print("❌ Data tidak tersedia")
        return pd.DataFrame()
    
    # Mulai dari data kepadatan
    df_final = df_kepadatan[['Kode', 'Nama', 'Kepadatan_jiwa_per_km2']].copy()
    
    # Gabung dengan PDRB Berlaku
    if 'PDRB_Berlaku_Ribu_Rp' in df_pdrb_berlaku.columns:
        df_final = df_final.merge(
            df_pdrb_berlaku[['Kode', 'PDRB_Berlaku_Ribu_Rp']], 
            on='Kode', 
            how='left'
        )
    
    # Gabung dengan PDRB Konstan
    if 'PDRB_Konstan_Ribu_Rp' in df_pdrb_konstan.columns:
        df_final = df_final.merge(
            df_pdrb_konstan[['Kode', 'PDRB_Konstan_Ribu_Rp']], 
            on='Kode', 
            how='left'
        )
    
    # Hapus duplikat dan baris kosong
    df_final = df_final.drop_duplicates(subset=['Kode'])
    df_final = df_final.dropna(subset=['Kepadatan_jiwa_per_km2'])
    
    # Isi nilai PDRB yang kosong dengan rata-rata (jika ada)
    if 'PDRB_Berlaku_Ribu_Rp' in df_final.columns:
        df_final['PDRB_Berlaku_Ribu_Rp'] = df_final['PDRB_Berlaku_Ribu_Rp'].fillna(df_final['PDRB_Berlaku_Ribu_Rp'].mean())
    
    print(f"✅ Data berhasil digabungkan! {len(df_final)} kab/kota valid")
    return df_final

if __name__ == "__main__":
    df = merge_all_data()
    if not df.empty:
        print("\n📊 Hasil penggabungan data:")
        print(df.head(10))