# scripts/dynamic_simulator.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_dynamic_order_data(n_days=60):
    """
    Membuat data order harian untuk 5 kota prioritas.
    Data ini akan berubah setiap hari karena efek:
    - Weekday (lebih rendah) vs Weekend (lebih tinggi)
    - Efek musiman (hujan, liburan) - kita simulasikan dengan random spike
    - Pertumbuhan organik perlahan (jika Grab makin populer)
    """
    
    # Data dasar kota (prioritas dari hasil analisismu)
    cities = {
        'Kota Surakarta (Solo)': {
            'base_order': 5000,      # order per hari
            'volatility': 0.2,       # fluktuasi harian
            'growth_rate': 0.0005    # pertumbuhan 0.05% per hari (organik)
        },
        'Kota Semarang': {
            'base_order': 4800,
            'volatility': 0.15,
            'growth_rate': 0.0004
        },
        'Kota Magelang': {
            'base_order': 2200,
            'volatility': 0.25,
            'growth_rate': 0.0006
        },
        'Kota Tegal': {
            'base_order': 1900,
            'volatility': 0.22,
            'growth_rate': 0.0005
        },
        'Kabupaten Kudus': {
            'base_order': 1600,
            'volatility': 0.18,
            'growth_rate': 0.0007
        }
    }
    
    # Buat rentang tanggal
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=n_days - 1)
    dates = [start_date + timedelta(days=i) for i in range(n_days)]
    
    all_data = []
    
    for city, params in cities.items():
        for i, date in enumerate(dates):
            # 1. Basic order
            daily_order = params['base_order']
            
            # 2. Efek pertumbuhan organik (semakin lama semakin naik)
            growth_factor = 1 + (params['growth_rate'] * i)
            daily_order = daily_order * growth_factor
            
            # 3. Efek weekend (order naik)
            is_weekend = date.weekday() >= 5  # Sabtu = 5, Minggu = 6
            if is_weekend:
                daily_order = daily_order * np.random.uniform(1.2, 1.4)
            
            # 4. Efek musiman / event (simulasi random spike)
            random_effect = np.random.normal(1, params['volatility'])
            daily_order = daily_order * random_effect
            
            # 5. Bonus: efek hujan (kita simulasi dengan random 20% chance)
            is_raining = np.random.random() < 0.2  # 20% chance hujan
            if is_raining:
                daily_order = daily_order * 1.15  # Order naik saat hujan
            
            all_data.append({
                'tanggal': date,
                'kota': city,
                'jumlah_order': int(daily_order),
                'is_weekend': is_weekend,
                'is_raining': is_raining,
                'hari_ke': i + 1
            })
    
    df = pd.DataFrame(all_data)
    return df

def calculate_dynamic_priority(df_orders, df_baseline, weight_order=0.7, weight_pdrb=0.3):
    """
    Hitung prioritas ekspansi berdasarkan data order terkini.
    Bobot sekarang dinamis: bisa diatur dari luar.
    
    Parameters:
    - df_orders: DataFrame hasil generate_dynamic_order_data()
    - df_baseline: DataFrame dari merge_all_data() (berisi PDRB)
    - weight_order: bobot untuk data order (default 0.7)
    - weight_pdrb: bobot untuk data PDRB (default 0.3)
    """
    
    # Ambil order total 7 hari terakhir untuk setiap kota
    from datetime import datetime, timedelta
    
    last_7_days = df_orders[df_orders['tanggal'] >= (datetime.now().date() - timedelta(days=7))]
    recent_orders = last_7_days.groupby('kota')['jumlah_order'].sum().reset_index()
    recent_orders.columns = ['kota', 'order_7_hari']
    
    # Normalisasi order (skala 0-100)
    min_order = recent_orders['order_7_hari'].min()
    max_order = recent_orders['order_7_hari'].max()
    
    # Hindari division by zero jika semua order sama
    if max_order == min_order:
        recent_orders['score_order'] = 50  # nilai tengah jika semua sama
    else:
        recent_orders['score_order'] = (recent_orders['order_7_hari'] - min_order) / (max_order - min_order) * 100
    
    # Ambil PDRB dari data baseline
    df_pdrb = df_baseline[['Nama', 'PDRB_Berlaku_Ribu_Rp']].copy()
    df_pdrb.columns = ['kota', 'pdrb']
    
    # Normalisasi PDRB
    min_pdrb = df_pdrb['pdrb'].min()
    max_pdrb = df_pdrb['pdrb'].max()
    
    if max_pdrb == min_pdrb:
        df_pdrb['score_pdrb'] = 50
    else:
        df_pdrb['score_pdrb'] = (df_pdrb['pdrb'] - min_pdrb) / (max_pdrb - min_pdrb) * 100
    
    # Gabungkan
    df_priority = recent_orders.merge(df_pdrb, on='kota')
    
    # Bobot dinamis
    df_priority['total_score'] = (df_priority['score_order'] * weight_order) + (df_priority['score_pdrb'] * weight_pdrb)
    df_priority['rank'] = df_priority['total_score'].rank(ascending=False, method='min').astype(int)
    df_priority = df_priority.sort_values('total_score', ascending=False)
    
    # Di akhir fungsi calculate_dynamic_priority()
    return df_priority[['kota', 'order_7_hari', 'pdrb', 'total_score', 'rank']]

if __name__ == "__main__":
    # Test simulator
    print("🌦️ Menjalankan Simulator Dinamis...")
    
    # Generate data order
    df_orders = generate_dynamic_order_data(60)
    
    print(f"✅ Data order generated: {len(df_orders)} records")
    print("\n📊 Sample data order (5 hari terakhir):")
    print(df_orders.tail(10))
    
    # Load baseline data (data BPS yang sudah kamu olah)
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    try:
        from scripts.clean_data import merge_all_data
        df_baseline = merge_all_data()
        
        # Gunakan bobot default (0.7 dan 0.3)
        df_priority = calculate_dynamic_priority(df_orders, df_baseline)
        
        print("\n" + "="*60)
        print("🏆 PRIORITAS EKSPANSI GRAB - VERSI DINAMIS (terbaru)")
        print("="*60)
        print(df_priority[['kota', 'order_7_hari', 'pdrb', 'total_score', 'rank']].head())
    
    except Exception as e:
        print(f"⚠️ Baseline data not found: {e}")
        print("   (Normal, karena mungkin file belum siap)")