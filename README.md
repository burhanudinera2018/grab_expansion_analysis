# 🚀 Grab Expansion Priority Analysis - Jawa Tengah

**Analisis prioritas ekspansi GrabFood & GrabCar di 35 kabupaten/kota Jawa Tengah**  
📅 2026 | 👨‍💻 **Burhanudin Badiuzaman** | 📊 Data Analyst Portfolio Project

---

## 📌 Ringkasan Proyek

Proyek ini bertujuan untuk **menentukan kabupaten/kota prioritas ekspansi Grab** di Jawa Tengah berdasarkan data real dari **BPS (Badan Pusat Statistik)**. Analisis menggunakan bobot kepadatan penduduk dan PDRB per kapita.

**Fitur Utama:**
- ✅ Analisis statis dengan data real BPS
- ✅ Dashboard interaktif Streamlit
- ✅ Peta prioritas ekspansi dengan Folium
- ✅ Simulasi dinamis (real-time order tracking)
- ✅ 5 jenis visualisasi: Line Chart, Area Chart, Bar Chart, Facet Grid, Heatmap

---

## 🛠️ Tools & Teknologi
```mermaid
| Tools | Kegunaan |
|-------|----------|
| **Python 3.11** | Bahasa pemrograman utama |
| **Pandas** | Data processing & cleaning |
| **Streamlit** | Live interactive dashboard |
| **Plotly** | Visualisasi interaktif |
| **Folium** | Peta interaktif |
| **Matplotlib** | Heatmap |
```
---

## 📊 Hasil Analisis

### Top 5 Prioritas Ekspansi Grab
```mermaid
| Peringkat | Kota | Skor |
|-----------|------|------|
| 1 | Kota Surakarta (Solo) | 88.7 |
| 2 | Kota Semarang | 69.4 |
| 3 | Kota Magelang | 59.0 |
| 4 | Kota Tegal | 54.9 |
| 5 | Kabupaten Kudus | 51.4 |
```
---

## 🚀 Live Dashboard

🔗 **Akses dashboard di sini:** [Streamlit Cloud Link]  
*(Link akan aktif setelah deploy)*

---

## 📁 Struktur Proyek

```mermaid

grab_expansion_analysis/
├── data/raw/ # Data BPS (tidak diupload ke GitHub)
├── scripts/ # Script Python (load, clean, analysis)
├── pages/ # Halaman Streamlit dashboard
├── app.py # Main dashboard
├── requirements.txt # Dependencies
└── README.md # File ini

```

---

## 🚀 Cara Menjalankan di Lokal

```bash
git clone https://github.com/burhanudinera2018/grab_expansion_analysis.git
cd grab_expansion_analysis
python -m venv venv
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows
pip install -r requirements.txt
streamlit run app.py
```

📝 Lisensi
MIT License © 2026 Burhanudin Badiuzaman

📧 Kontak
Portfolio: https://burhanudinera2018.github.io/portfolio/

LinkedIn: https://www.linkedin.com/in/burhanudin-badiuzaman4a9204161/

Email: burhanudinera2018@gmail.com
