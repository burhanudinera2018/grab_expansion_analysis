# pages/2_🗺️_Visualisasi_Peta.py
import streamlit as st
import pandas as pd
import folium
from streamlit_folium import folium_static
import sys
import os

# Tambahkan path proyek
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.clean_data import merge_all_data

st.set_page_config(page_title="Visualisasi Peta", page_icon="🗺️", layout="wide")

st.title("🗺️ Peta Prioritas Ekspansi Grab")
st.markdown("""
**Interpretasi Warna:**
- 🔴 **Merah** → Prioritas Tertinggi (Skor > 70)
- 🟠 **Oranye** → Prioritas Tinggi (Skor 50-70)
- 🟡 **Kuning** → Prioritas Sedang (Skor 30-50)
- 🟢 **Hijau** → Prioritas Rendah (Skor < 30)
""")
st.markdown("---")

# Load data dan hitung skor
@st.cache_data
def load_data():
    df = merge_all_data()
    
    min_density = df['Kepadatan_jiwa_per_km2'].min()
    max_density = df['Kepadatan_jiwa_per_km2'].max()
    min_pdrb = df['PDRB_Berlaku_Ribu_Rp'].min()
    max_pdrb = df['PDRB_Berlaku_Ribu_Rp'].max()
    
    df['Score_Density'] = (df['Kepadatan_jiwa_per_km2'] - min_density) / (max_density - min_density) * 100
    df['Score_PDRB'] = (df['PDRB_Berlaku_Ribu_Rp'] - min_pdrb) / (max_pdrb - min_pdrb) * 100
    df['Total_Score'] = (df['Score_Density'] * 0.5) + (df['Score_PDRB'] * 0.5)
    
    return df

df = load_data()

# Koordinat estimasi pusat kota (untuk plotting)
# Data koordinat ini estimasi, bisa diganti dengan data real dari Geoportal Jateng
coordinates = {
    'Kota Semarang': (-6.9667, 110.4167),
    'Kota Surakarta': (-7.5667, 110.8167),
    'Kota Magelang': (-7.4706, 110.2175),
    'Kota Tegal': (-6.8667, 109.1333),
    'Kabupaten Kudus': (-6.8000, 110.8333),
    'Kota Pekalongan': (-6.8883, 109.6753),
    'Kabupaten Sukoharjo': (-7.6833, 110.8333),
    'Kabupaten Semarang': (-7.2000, 110.4000),
    'Kabupaten Kendal': (-6.9833, 110.2000),
    'Kabupaten Karanganyar': (-7.6167, 111.0667),
    # Default untuk yang lain
}

# Buat peta pusat Jateng
m = folium.Map(location=[-7.0, 110.5], zoom_start=8, tiles='OpenStreetMap')

# Tambahkan marker untuk setiap kab/kota
for idx, row in df.iterrows():
    nama = row['Nama']
    score = row['Total_Score']
    kepadatan = row['Kepadatan_jiwa_per_km2']
    pdrb = row['PDRB_Berlaku_Ribu_Rp']
    
    # Tentukan warna berdasarkan skor
    if score >= 70:
        color = 'red'
        icon_color = 'darkred'
    elif score >= 50:
        color = 'orange'
        icon_color = 'orange'
    elif score >= 30:
        color = 'yellow'
        icon_color = 'darkgreen'
    else:
        color = 'green'
        icon_color = 'green'
    
    # Cari koordinat (jika tidak ada, lewati)
    if nama in coordinates:
        lat, lon = coordinates[nama]
        
        popup_text = f"""
        <b>{nama}</b><br>
        🎯 Skor Prioritas: {score:.1f}<br>
        📍 Kepadatan: {kepadatan:,.0f} jiwa/km²<br>
        💰 PDRB: Rp {pdrb:,.0f} ribu
        """
        
        folium.Marker(
            [lat, lon],
            popup=folium.Popup(popup_text, max_width=300),
            tooltip=f"{nama} (Skor: {score:.1f})",
            icon=folium.Icon(color=color, icon='info-sign')
        ).add_to(m)

# Tambahkan legend
legend_html = '''
<div style="position: fixed; 
            bottom: 50px; left: 50px; width: 200px; height: 150px; 
            background-color: white; border:2px solid grey; z-index:9999; 
            font-size:14px; padding: 10px; border-radius: 8px;">
<b>🎯 Prioritas Ekspansi</b><br>
🔴 <span style="color:red">Sangat Tinggi (≥70)</span><br>
🟠 <span style="color:orange">Tinggi (50-69)</span><br>
🟡 <span style="color:gold">Sedang (30-49)</span><br>
🟢 <span style="color:green">Rendah (≤29)</span><br>
</div>
'''
st.markdown(legend_html, unsafe_allow_html=True)

# Tampilkan peta
folium_static(m, width=1000, height=600)

# Tabel ringkas di bawah peta
st.markdown("---")
st.markdown("## 📊 Data Lengkap dengan Skor")

display_df = df[['Nama', 'Kepadatan_jiwa_per_km2', 'PDRB_Berlaku_Ribu_Rp', 'Total_Score']].copy()
display_df = display_df.sort_values('Total_Score', ascending=False)
display_df['Total_Score'] = display_df['Total_Score'].apply(lambda x: f"{x:.1f}")
display_df['Kepadatan_jiwa_per_km2'] = display_df['Kepadatan_jiwa_per_km2'].apply(lambda x: f"{x:,.0f}")
display_df['PDRB_Berlaku_Ribu_Rp'] = display_df['PDRB_Berlaku_Ribu_Rp'].apply(lambda x: f"Rp {x:,.0f}")

st.dataframe(display_df, use_container_width=True)

# pages/2_🗺️_Visualisasi_Peta.py - Tambahkan di akhir file, setelah st.dataframe

# ========== FOOTER COPYRIGHT ==========
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666666; padding: 20px;'>
        <hr style='margin: 10px 0;'>
        <p>© 2026 by <strong>Burhanudin Badiuzaman</strong>. All Rights Reserved.</p>
        <p style='font-size: 12px;'>📍 Koordinat estimasi pusat kota | Data: BPS Jawa Tengah</p>
        <p style='font-size: 12px;'>🗺️ Peta interaktif menggunakan Folium & OpenStreetMap</p>
    </div>
    """,
    unsafe_allow_html=True
)