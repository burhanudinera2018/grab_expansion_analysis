# run_analysis.py
"""
Proyek: Analisis Prioritas Ekspansi Grab di Jawa Tengah
Author: Burhanudin Badiuzaman
Python Version: 3.11
"""

import os
import sys

# Tambahkan path proyek ke sys.path agar bisa import scripts
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scripts.analysis import merge_all_data, calculate_scores, get_top_recommendations

def main():
    print("="*60)
    print("🚀 GRAB EXPANSION ANALYSIS - JAWA TENGAH")
    print("="*60)
    print(f"Python version: {sys.version}")
    print(f"Working directory: {os.getcwd()}")
    print("-"*60)
    
    # Step 1: Load dan gabung data
    print("\n📂 Step 1: Loading and merging data...")
    df_raw = merge_all_data()
    print(f"   ✅ {len(df_raw)} kabupaten/kota berhasil dimuat")
    
    # Step 2: Hitung skor
    print("\n📊 Step 2: Calculating priority scores...")
    df_result = calculate_scores(df_raw)
    print("   ✅ Perhitungan selesai")
    
    # Step 3: Tampilkan Top 5
    print("\n" + "="*60)
    print("🏆 TOP 5 PRIORITAS EKSPANSI GRAB DI JAWA TENGAH")
    print("="*60)
    
    top5 = get_top_recommendations(df_result, 5)
    for idx, row in top5.iterrows():
        print(f"\n{int(idx)+1}. {row['Nama']}")
        print(f"   📍 Kepadatan: {row['Kepadatan_jiwa_per_km2']:,.0f} jiwa/km²")
        print(f"   💰 PDRB per kapita: Rp {row['PDRB_Berlaku_Ribu_Rp']:,.0f} ribu")
        print(f"   ⭐ Skor Total: {row['Skor_Total']:.1f}")
    
    # Step 4: Simpan ke file
    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    os.makedirs(output_dir, exist_ok=True)
    
    output_file = os.path.join(output_dir, 'hasil_analisis_ekspansi.csv')
    df_result.to_csv(output_file, index=False)
    print(f"\n💾 Hasil analisis disimpan di: {output_file}")
    
    # Simpan juga dalam format Excel (lebih mudah dibaca)
    excel_file = os.path.join(output_dir, 'hasil_analisis_ekspansi.xlsx')
    df_result.to_excel(excel_file, index=False)
    print(f"📊 Juga dalam format Excel: {excel_file}")
    
    print("\n" + "="*60)
    print("✅ ANALISIS SELESAI!")
    print("="*60)

if __name__ == "__main__":
    main()