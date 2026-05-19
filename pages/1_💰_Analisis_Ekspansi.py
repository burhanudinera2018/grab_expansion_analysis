# pages/1_💰_Analisis_Ekspansi.py
import streamlit as st
import pandas as pd
import sys
import os

# Tambahkan path proyek
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.analysis import get_top_recommendations
from scripts.clean_data import merge_all_data

st.set_page_config(page_title="Analisis Ekspansi Grab", page_icon="💰", layout="wide")

st.title("💰 Analisis Detail Prioritas Ekspansi")
st.markdown("---")

# Load data
@st.cache_data
def load_data():
    df = merge_all_data()
    
    # Hitung skor sederhana (50:50)
    min_density = df['Kepadatan_jiwa_per_km2'].min()
    max_density = df['Kepadatan_jiwa_per_km2'].max()
    min_pdrb = df['PDRB_Berlaku_Ribu_Rp'].min()
    max_pdrb = df['PDRB_Berlaku_Ribu_Rp'].max()
    
    df['Score_Density'] = (df['Kepadatan_jiwa_per_km2'] - min_density) / (max_density - min_density) * 100
    df['Score_PDRB'] = (df['PDRB_Berlaku_Ribu_Rp'] - min_pdrb) / (max_pdrb - min_pdrb) * 100
    df['Total_Score'] = (df['Score_Density'] * 0.5) + (df['Score_PDRB'] * 0.5)
    df['Rank'] = df['Total_Score'].rank(ascending=False, method='min').astype(int)
    
    return df.sort_values('Total_Score', ascending=False)

df = load_data()

# Tampilkan TOP 5 dengan detail
st.markdown("## 🏆 TOP 5 PRIORITAS EKSPANSI GRAB")

top5 = df.head(5)

for idx, row in top5.iterrows():
    rank = idx + 1
    with st.expander(f"{rank}. {row['Nama']} - Skor {row['Total_Score']:.1f}"):
        col1, col2 = st.columns(2)
        with col1:
            st.metric("📍 Kepadatan Penduduk", f"{row['Kepadatan_jiwa_per_km2']:,.0f} jiwa/km²")
            st.metric("💰 PDRB per kapita", f"Rp {row['PDRB_Berlaku_Ribu_Rp']:,.0f} ribu")
        with col2:
            st.metric("📊 Skor Kepadatan", f"{row['Score_Density']:.1f}")
            st.metric("📈 Skor PDRB", f"{row['Score_PDRB']:.1f}")

# Tabel lengkap
st.markdown("---")
st.markdown("## 📋 Data Lengkap 35 Kabupaten/Kota")
st.dataframe(df[['Nama', 'Kepadatan_jiwa_per_km2', 'PDRB_Berlaku_Ribu_Rp', 'Total_Score', 'Rank']].round(1), use_container_width=True)

# Download button
csv = df[['Nama', 'Kepadatan_jiwa_per_km2', 'PDRB_Berlaku_Ribu_Rp', 'Total_Score', 'Rank']].to_csv(index=False)
st.download_button(
    label="📥 Download Data (CSV)",
    data=csv,
    file_name="grab_expansion_priority.csv",
    mime="text/csv"
)

# pages/1_💰_Analisis_Ekspansi.py - Tambahkan di akhir file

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