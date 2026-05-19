# app.py
"""
GRAB EXPANSION ANALYSIS - STREAMLIT DASHBOARD
Author: Burhanudin Badiuzaman
"""

import streamlit as st
import pandas as pd
import sys
import os

# Tambahkan path proyek
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from scripts.analysis import calculate_scores, get_top_recommendations
from scripts.clean_data import merge_all_data

# Konfigurasi halaman
st.set_page_config(
    page_title="Grab Expansion Analysis - Jateng",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Title
st.title("🚀 Grab Expansion Priority Analysis")
st.subheader("Jawa Tengah & DIY - Strategic Planning Assistant Manager")
st.markdown("---")

# Sidebar
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/3/3b/Grab_logo.svg/2560px-Grab_logo.svg.png", width=150)
    st.markdown("## ⚙️ Pengaturan Bobot")
    st.markdown("Atur bobot prioritas di bawah ini:")
    
    # Slider bobot
    weight_density = st.slider(
        "📊 Bobot Kepadatan Penduduk", 
        min_value=0, 
        max_value=100, 
        value=50,
        step=10,
        help="Semakin tinggi bobot, semakin penting daerah padat penduduk"
    )
    
    weight_pdrb = 100 - weight_density
    
    st.markdown(f"**💰 Bobot PDRB per kapita:** {weight_pdrb}%")
    
    st.markdown("---")
    st.markdown("**📊 Data Sumber:** BPS Jawa Tengah 2025-2026")
    st.markdown("**📅 Last Update:** Mei 2026")
    st.markdown("**👨‍💻 Analyst:** Burhanudin Badiuzaman")

# Load data
@st.cache_data
def load_and_process(weight_density, weight_pdrb):
    """Load data dan hitung skor dengan bobot dinamis"""
    df = merge_all_data()
    
    # Hitung skor dengan bobot custom
    min_density = df['Kepadatan_jiwa_per_km2'].min()
    max_density = df['Kepadatan_jiwa_per_km2'].max()
    min_pdrb = df['PDRB_Berlaku_Ribu_Rp'].min()
    max_pdrb = df['PDRB_Berlaku_Ribu_Rp'].max()
    
    df['Score_Density'] = (df['Kepadatan_jiwa_per_km2'] - min_density) / (max_density - min_density) * 100
    df['Score_PDRB'] = (df['PDRB_Berlaku_Ribu_Rp'] - min_pdrb) / (max_pdrb - min_pdrb) * 100
    
    df['Total_Score'] = (df['Score_Density'] * weight_density/100) + (df['Score_PDRB'] * weight_pdrb/100)
    df['Rank'] = df['Total_Score'].rank(ascending=False, method='min').astype(int)
    
    df_sorted = df.sort_values('Total_Score', ascending=False).reset_index(drop=True)
    return df_sorted

# Load dan proses data
with st.spinner("🔄 Memuat data dan menghitung analisis..."):
    df_result = load_and_process(weight_density, weight_pdrb)

# ========== DUA KOLOM UTAMA ==========
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("## 🗺️ Peta Prioritas Ekspansi Grab")
    st.markdown("*Warna merah = prioritas tertinggi, kuning = sedang, biru = rendah*")
    
    # Peta akan ditampilkan di sini (kita buat di file terpisah)
    st.info("🗺️ **Peta Interaktif** akan muncul di halaman terpisah. Klik menu di sebelah kiri → **🗺️ Visualisasi Peta**")
    
    # Preview table
    st.markdown("## 📊 TOP 10 Kabupaten/Kota Prioritas")
    
    top10 = df_result[['Rank', 'Nama', 'Kepadatan_jiwa_per_km2', 'PDRB_Berlaku_Ribu_Rp', 'Total_Score']].head(10).copy()
    top10['Kepadatan_jiwa_per_km2'] = top10['Kepadatan_jiwa_per_km2'].apply(lambda x: f"{x:,.0f}")
    top10['PDRB_Berlaku_Ribu_Rp'] = top10['PDRB_Berlaku_Ribu_Rp'].apply(lambda x: f"Rp {x:,.0f} ribu")
    top10['Total_Score'] = top10['Total_Score'].apply(lambda x: f"{x:.1f}")
    
    st.dataframe(top10, use_container_width=True)

with col2:
    st.markdown("## 📈 Insight Cepat")
    st.markdown("---")
    
    # Statistik ringkas
    total_kota = len(df_result)
    st.metric("🏙️ Total Kab/Kota Dianalisis", total_kota)
    
    # TOP 3
    top3 = df_result.head(3)['Nama'].tolist()
    st.markdown("**🥇 Top 3 Prioritas:**")
    for i, kota in enumerate(top3, 1):
        st.markdown(f"{i}. **{kota}**")
    
    st.markdown("---")
    st.markdown("**💡 Rekomendasi Awal:**")
    st.markdown("""
    - **Solo** memiliki kepadatan tertinggi + daya beli kuat
    - **Semarang** sebagai pusat bisnis & PDRB tertinggi
    - **Kudus** daerah industri dengan daya beli tinggi
    """)

# app.py - Tambahkan ini di bagian akhir, sebelum st.markdown("---") terakhir

# ========== FOOTER COPYRIGHT ==========
st.markdown("---")
# Footer elegan dengan icon copyright
st.markdown(
    """
    <div style='text-align: center; background-color: #f0f2f6; padding: 15px; border-radius: 10px; margin-top: 30px;'>
        <p style='margin: 0; color: #333333;'>
            <span style='font-size: 16px;'>©</span> 2026 
            <strong>Burhanudin Badiuzaman</strong> | 
            <span style='font-size: 12px; color: #666666;'>Data Analyst | Strategic Planning Enthusiast</span>
        </p>
        <p style='margin: 5px 0 0 0; font-size: 11px; color: #888888;'>
            📊 Data: BPS Jawa Tengah (2025-2026) | 🛠️ Tools: Python, Streamlit, Folium | 📅 Last Update: Mei 2026
        </p>
    </div>
    """,
    unsafe_allow_html=True
)