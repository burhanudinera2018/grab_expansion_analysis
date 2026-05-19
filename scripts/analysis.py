# scripts/analysis.py
import pandas as pd
from scripts.clean_data import merge_all_data

def calculate_scores(df):
    """
    Menghitung skor prioritas untuk setiap kab/kota
    Bobot: 50% Kepadatan + 50% PDRB (daya beli)
    """
    
    # Normalisasi kepadatan (skala 0-100)
    min_kepadatan = df['Kepadatan_jiwa_per_km2'].min()
    max_kepadatan = df['Kepadatan_jiwa_per_km2'].max()
    df['Skor_Kepadatan'] = (df['Kepadatan_jiwa_per_km2'] - min_kepadatan) / (max_kepadatan - min_kepadatan) * 100
    
    # Normalisasi PDRB Berlaku (skala 0-100)
    min_pdrb = df['PDRB_Berlaku_Ribu_Rp'].min()
    max_pdrb = df['PDRB_Berlaku_Ribu_Rp'].max()
    df['Skor_PDRB'] = (df['PDRB_Berlaku_Ribu_Rp'] - min_pdrb) / (max_pdrb - min_pdrb) * 100
    
    # Skor total (bobot sama: 50% kepadatan, 50% daya beli)
    df['Skor_Total'] = (df['Skor_Kepadatan'] * 0.5) + (df['Skor_PDRB'] * 0.5)
    
    # Peringkat
    df['Peringkat'] = df['Skor_Total'].rank(ascending=False, method='min').astype(int)
    
    # Urutkan berdasarkan skor tertinggi
    df_sorted = df.sort_values('Skor_Total', ascending=False).reset_index(drop=True)
    
    return df_sorted

def get_top_recommendations(df, n=5):
    """Mengambil N rekomendasi teratas"""
    top_n = df[['Nama', 'Kepadatan_jiwa_per_km2', 'PDRB_Berlaku_Ribu_Rp', 
                'Skor_Kepadatan', 'Skor_PDRB', 'Skor_Total', 'Peringkat']].head(n)
    return top_n

if __name__ == "__main__":
    # Load dan gabung data
    df_raw = merge_all_data()
    
    # Hitung skor
    df_result = calculate_scores(df_raw)
    
    # Tampilkan top 5 rekomendasi
    print("\n" + "="*60)
    print("🏆 TOP 5 PRIORITAS EKSPANSI GRAB DI JAWA TENGAH")
    print("="*60)
    
    top5 = get_top_recommendations(df_result, 5)
    for idx, row in top5.iterrows():
        print(f"\n{int(idx)+1}. {row['Nama']}")
        print(f"   📍 Kepadatan: {row['Kepadatan_jiwa_per_km2']:,.0f} jiwa/km²")
        print(f"   💰 PDRB per kapita: Rp {row['PDRB_Berlaku_Ribu_Rp']:,.0f} ribu")
        print(f"   ⭐ Skor Total: {row['Skor_Total']:.1f}")
    
    # Simpan ke file CSV
    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'output')
    os.makedirs(output_dir, exist_ok=True)
    
    df_result.to_csv(os.path.join(output_dir, 'hasil_analisis_ekspansi.csv'), index=False)
    print(f"\n✅ Hasil analisis disimpan di folder 'output/'")