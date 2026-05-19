# pages/3_📈_Dynamic_Analysis.py
import streamlit as st
import pandas as pd
import numpy as np
import sys
import os
from datetime import datetime, timedelta

import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.dynamic_simulator import generate_dynamic_order_data, calculate_dynamic_priority
from scripts.clean_data import merge_all_data

st.set_page_config(page_title="Dynamic Analysis", page_icon="📈", layout="wide")

st.title("📈 Analisis Dinamis - Real-time Market Pulse")
st.markdown("""
Halaman ini mensimulasikan **sistem real-time** yang memperbarui prioritas ekspansi setiap hari, 
berdasarkan fluktuasi order, cuaca, dan event. Ini adalah konsep untuk **Strategic Early Warning System**.
""")

# Sidebar kontrol
with st.sidebar:
    st.markdown("## ⚙️ Simulasi Parameter")
    
    n_days = st.slider("📅 Rentang Data Historis (hari)", 30, 120, 60)
    
    weight_order = st.slider(
        "📊 Bobot Data Order Terkini", 
        min_value=0, 
        max_value=100, 
        value=70,
        help="Semakin tinggi, semakin responsif terhadap perubahan tren harian"
    ) / 100
    
    weight_pdrb = 1 - weight_order
    
    st.markdown(f"**💰 Bobot PDRB Fundamental:** {weight_pdrb*100:.0f}%")
    st.markdown("---")
    st.info("💡 **Insight:** Bobot order tinggi = sistem lebih responsif terhadap perubahan musiman/event.")

# Load data
with st.spinner("🔄 Menghitung analisis dinamis..."):
    df_orders = generate_dynamic_order_data(n_days)
    df_baseline = merge_all_data()
    df_priority = calculate_dynamic_priority(df_orders, df_baseline, weight_order, weight_pdrb)

# ============================================================
# TABEL PRIORITAS & INSIGHT (tetap seperti sebelumnya)
# ============================================================
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("## 🏆 Prioritas Ekspansi (Berdasarkan Data 7 Hari Terakhir)")
    
    display_df = df_priority[['kota', 'order_7_hari', 'pdrb', 'total_score', 'rank']].head(10).copy()
    display_df.columns = ['Kota', 'Order (7 Hari)', 'PDRB (Rp ribu)', 'Skor Dinamis', 'Rank']
    display_df['Order (7 Hari)'] = display_df['Order (7 Hari)'].apply(lambda x: f"{x:,.0f}")
    display_df['PDRB (Rp ribu)'] = display_df['PDRB (Rp ribu)'].apply(lambda x: f"Rp {x:,.0f}")
    display_df['Skor Dinamis'] = display_df['Skor Dinamis'].apply(lambda x: f"{x:.1f}")
    
    st.dataframe(display_df, use_container_width=True)

with col2:
    st.markdown("## 📊 Insight Real-time")
    
    # Pastikan kolom tanggal dalam format datetime
    df_orders['tanggal'] = pd.to_datetime(df_orders['tanggal'])
    
    # Hitung tanggal 7 dan 14 hari yang lalu
    today = datetime.now().date()
    seven_days_ago = today - timedelta(days=7)
    fourteen_days_ago = today - timedelta(days=14)
    
    # Filter data 7 hari terakhir
    last_week = df_orders[df_orders['tanggal'].dt.date >= seven_days_ago]
    
    # Filter data 14-7 hari yang lalu
    prev_week = df_orders[(df_orders['tanggal'].dt.date >= fourteen_days_ago) & 
                          (df_orders['tanggal'].dt.date < seven_days_ago)]
    
    last_week_sum = last_week.groupby('kota')['jumlah_order'].sum()
    prev_week_sum = prev_week.groupby('kota')['jumlah_order'].sum()
    
    # Hindari division by zero
    growth = ((last_week_sum - prev_week_sum) / prev_week_sum.replace(0, 1) * 100).fillna(0).sort_values(ascending=False)
    
    st.markdown("**🚀 Kota dengan Pertumbuhan Order Tertinggi (7 hari terakhir):**")
    for kota, persen in growth.head(3).items():
        arrow = "🔺" if persen > 0 else "🔻"
        st.markdown(f"- {arrow} **{kota}**: {persen:.1f}%")
    
    st.markdown("---")
    st.markdown("**⚠️ Alert Sistem:**")
    
    if not growth.empty and growth.iloc[0] > 15:
        st.warning(f"⚠️ **{growth.index[0]}** lonjakan order **{growth.iloc[0]:.1f}%**! Pertimbangkan ekspansi cepat.")
    else:
        st.info("✅ Tidak ada anomali signifikan. Trend stabil.")

# ============================================================
# 1. GRAFIK UTAMA (LINE CHART MULTI KOTA)
# ============================================================
st.markdown("---")
st.markdown("## 📈 1. Tren Order 5 Kota Prioritas (60 Hari Terakhir)")

import plotly.express as px

top5_cities = df_priority.head(5)['kota'].tolist()
df_top5 = df_orders[df_orders['kota'].isin(top5_cities)]

if not df_top5.empty and len(top5_cities) > 0:
    fig_main = px.line(
        df_top5, 
        x='tanggal', 
        y='jumlah_order', 
        color='kota',
        title='Perbandingan Tren Order Harian (Dinamis)',
        labels={'tanggal': 'Tanggal', 'jumlah_order': 'Jumlah Order', 'kota': 'Kota'},
        template='plotly_white',
        markers=True
    )
    fig_main.update_layout(
        legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01, bgcolor='rgba(255,255,255,0.8)'),
        hovermode='x unified',
        height=500
    )
    st.plotly_chart(fig_main, use_container_width=True)
    st.caption("💡 **Tips:** Hover ke garis grafik untuk melihat detail. Setiap warna mewakili satu kota.")
else:
    st.warning("⚠️ Data tidak mencukupi untuk menampilkan grafik utama.")

# ============================================================
# 2. FACET GRID (GRAFIK TERPISAH PER KOTA)
# ============================================================
st.markdown("---")
st.markdown("## 📊 2. Grafik Terpisah per Kota (Facet Grid)")
st.markdown("*Tampilan ini memudahkan melihat pola masing-masing kota secara individu.*")

if not df_top5.empty:
    fig_facet = px.line(
        df_top5,
        x='tanggal',
        y='jumlah_order',
        color='kota',
        facet_col='kota',
        facet_col_wrap=2,
        title='Tren Order per Kota (Terpisah)',
        labels={'tanggal': 'Tanggal', 'jumlah_order': 'Jumlah Order'},
        template='plotly_white'
    )
    fig_facet.update_layout(height=600)
    st.plotly_chart(fig_facet, use_container_width=True)
else:
    st.warning("⚠️ Data tidak mencukupi untuk menampilkan facet grid.")

# ============================================================
# 3. AREA CHART (VOLUME ORDER)
# ============================================================
st.markdown("---")
st.markdown("## 📈 3. Area Chart: Kontribusi Order per Kota")
st.markdown("*Area chart menunjukkan total volume order dan kontribusi setiap kota.*")

if not df_top5.empty:
    fig_area = px.area(
        df_top5,
        x='tanggal',
        y='jumlah_order',
        color='kota',
        title='Kontribusi Order per Kota (Area Chart)',
        labels={'tanggal': 'Tanggal', 'jumlah_order': 'Jumlah Order', 'kota': 'Kota'},
        template='plotly_white'
    )
    fig_area.update_layout(height=450)
    st.plotly_chart(fig_area, use_container_width=True)
else:
    st.warning("⚠️ Data tidak mencukupi untuk menampilkan area chart.")

# ============================================================
# 4. BAR CHART RANKING 7 HARI TERAKHIR (DIPERBAIKI LABELNYA)
# ============================================================
st.markdown("---")
st.markdown("## 🏆 4. Ranking Total Order (7 Hari Terakhir)")

# Pastikan kolom tanggal dalam format datetime
df_orders['tanggal'] = pd.to_datetime(df_orders['tanggal'])

# Hitung tanggal 7 hari yang lalu
seven_days_ago = datetime.now() - timedelta(days=7)
seven_days_ago = seven_days_ago.date()

# Filter data 7 hari terakhir
df_last_7 = df_orders[df_orders['tanggal'].dt.date >= seven_days_ago]

if df_last_7.empty:
    st.warning("⚠️ Tidak ada data order dalam 7 hari terakhir.")
else:
    order_summary = df_last_7.groupby('kota')['jumlah_order'].sum().reset_index()
    order_summary = order_summary.sort_values('jumlah_order', ascending=True)
    
    # Format angka dengan pemisah ribuan untuk ditampilkan sebagai teks
    order_summary['order_formatted'] = order_summary['jumlah_order'].apply(lambda x: f"{x:,.0f}")
    
    fig_bar = px.bar(
        order_summary,
        x='jumlah_order',
        y='kota',
        orientation='h',
        title='Total Order 7 Hari Terakhir',
        labels={'jumlah_order': 'Total Order', 'kota': 'Kota'},
        text='order_formatted',  # ← Gunakan kolom teks yang sudah diformat
        template='plotly_white',
        color='jumlah_order',
        color_continuous_scale='Blues'
    )
    
    # Perbaiki tampilan teks pada bar
    fig_bar.update_traces(
        textposition='outside',
        textfont=dict(size=12, color='darkblue')
    )
    
    fig_bar.update_layout(
        height=500,
        xaxis=dict(title='Total Order', tickformat=',.0f'),  # Format sumbu x dengan ribuan
        yaxis=dict(title='')
    )
    
    st.plotly_chart(fig_bar, use_container_width=True)
    
    # Tambahkan caption interpretasi
    st.caption("💡 **Interpretasi:** Semakin panjang bar, semakin tinggi total order dalam 7 hari terakhir.")

# ============================================================
# 5. HEATMAP DENGAN MATPLOTLIB (ALTERNATIF - TERJAMIN MUNCUL)
# ============================================================
st.markdown("---")
st.markdown("## 🗺️ 5. Heatmap: Pola Order (Senin-Minggu)")
st.markdown("*Heatmap ini menunjukkan intensitas order berdasarkan hari. Merah = tertinggi, Kuning = sedang, Biru = rendah.*")

# Data simulasi yang sudah dipastikan valid
days = ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu']

# Ambil 4 kota dari top5_cities (pastikan ada)
cities_for_heatmap = top5_cities[:4] if len(top5_cities) >= 4 else top5_cities + ['Kota Sample'] * (4 - len(top5_cities))

# Data heatmap (4 kota x 7 hari) - nilai intensitas
heatmap_data = [
    [65, 70, 85, 90, 95, 120, 130],   # Kota ke-1 (biasanya Semarang)
    [55, 60, 70, 75, 80, 100, 110],   # Kota ke-2 (Magelang)
    [45, 50, 65, 70, 75, 95, 105],    # Kota ke-3 (Tegal)
    [60, 65, 80, 85, 90, 115, 125],   # Kota ke-4 (Kudus)
]

# Sesuaikan dengan jumlah kota yang sebenarnya
heatmap_data = heatmap_data[:len(cities_for_heatmap)]

# DEBUG (opsional) - bisa dihapus setelah berhasil
with st.expander("🔍 Debug Heatmap (klik untuk lihat data)"):
    st.write(f"Jumlah kota: {len(cities_for_heatmap)}")
    st.write(f"Nama kota: {cities_for_heatmap}")
    st.write(f"Shape data heatmap: {len(heatmap_data)} kota x {len(heatmap_data[0]) if heatmap_data else 0} hari")

# Buat heatmap dengan matplotlib
if heatmap_data and len(heatmap_data) > 0:
    fig, ax = plt.subplots(figsize=(10, 5))
    
    # Plot heatmap
    im = ax.imshow(heatmap_data, cmap='YlOrRd', aspect='auto')
    
    # Set label sumbu
    ax.set_xticks(range(len(days)))
    ax.set_yticks(range(len(cities_for_heatmap)))
    ax.set_xticklabels(days)
    ax.set_yticklabels(cities_for_heatmap)
    
    # Rotasi label sumbu x agar tidak bertumpuk
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")
    
    # Tambahkan nilai angka di dalam setiap sel
    for i in range(len(cities_for_heatmap)):
        for j in range(len(days)):
            text_color = "white" if heatmap_data[i][j] > 100 else "black"
            ax.text(j, i, heatmap_data[i][j],
                    ha="center", va="center", 
                    color=text_color,
                    fontsize=10, fontweight='bold')
    
    # Tambahkan colorbar
    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label('Intensitas Order', rotation=270, labelpad=20)
    
    # Judul dan penyesuaian akhir
    ax.set_title('Intensitas Order per Hari (Simulasi) - Grab Expansion Analysis', fontsize=12)
    
    # Tampilkan di Streamlit
    st.pyplot(fig)
    
    # Interpretasi singkat
    st.caption("📌 **Interpretasi:** Warna merah tua (nilai tinggi) = intensitas order puncak (biasanya Sabtu-Minggu). Warna kuning/biru = intensitas rendah. Heatmap ini membantu menentukan hari terbaik untuk promosi.")
else:
    st.error("❌ Data heatmap kosong. Tidak dapat menampilkan visualisasi.")

# ============================================================
# KESIMPULAN DINAMIS
# ============================================================
st.markdown("---")
st.markdown("## 🧠 Kesimpulan Dinamis")

top_city = df_priority.iloc[0]['kota']
second_city = df_priority.iloc[1]['kota'] if len(df_priority) > 1 else "kota lain"

if top_city != 'Kota Surakarta (Solo)':
    st.success(f"""
    🔔 **Sistem mendeteksi perubahan prioritas!** 
    
    Saat ini, **{top_city}** menjadi prioritas utama berdasarkan data 7 hari terakhir, 
    disusul oleh **{second_city}**. 
    
    Rekomendasi: Alokasikan sumber daya promosi ke {top_city} untuk memaksimalkan momentum pertumbuhan.
    """)
else:
    st.info(f"""
    📊 **Prioritas masih stabil.** 
    
    **{top_city}** tetap menjadi prioritas utama, konsisten dengan analisis fundamental. 
    Namun, pantau terus **{second_city}** karena berpotensi menyalin dalam 2-3 minggu ke depan.
    """)

# ============================================================
# FOOTER
# ============================================================
st.markdown(
    """
    ---
    <div style='text-align: center; color: #666666; padding: 20px;'>
        <p>© 2026 by <strong>Burhanudin Badiuzaman</strong>. All Rights Reserved.</p>
        <p style='font-size: 12px;'>⚠️ Halaman ini adalah konsep untuk menunjukkan kemampuan merancang sistem analisis dinamis dan real-time.</p>
        <p style='font-size: 12px;'>Data order bersifat sintetis (simulasi) untuk keperluan portfolio.</p>
    </div>
    """,
    unsafe_allow_html=True
)