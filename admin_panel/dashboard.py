import streamlit as st
import pandas as pd
from database import get_data


def goster():
    st.markdown("### 🏠 Ana Sayfa (Canlı Sistem Verileri)\n<hr>", unsafe_allow_html=True)

    # --- VERİTABANINDAN CANLI VERİLERİ ÇEK ---

    # 1. Toplam Kullanıcı Sayısı
    kullanici_df = get_data("SELECT COUNT(*) as toplam FROM kullanicilar")
    toplam_kullanici = kullanici_df.iloc[0]['toplam'] if not kullanici_df.empty else 0

    # 2. Satılan Bilet ve Toplam Gelir (İptal edilmeyenler)
    bilet_df = get_data(
        "SELECT COUNT(*) as toplam_bilet, SUM(fiyat) as toplam_gelir FROM biletler WHERE bilet_durumu NOT LIKE '%Iptal%'")
    toplam_bilet = bilet_df.iloc[0]['toplam_bilet'] if not bilet_df.empty else 0
    toplam_gelir = bilet_df.iloc[0]['toplam_gelir'] if not bilet_df.empty and pd.notna(
        bilet_df.iloc[0]['toplam_gelir']) else 0

    # 3. Aktif Sefer Sayısı
    sefer_df = get_data("SELECT COUNT(*) as toplam_sefer FROM seferler")
    toplam_sefer = sefer_df.iloc[0]['toplam_sefer'] if not sefer_df.empty else 0

    # 4. Bildirimler İçin Dolu Seferleri Tespit Et
    dolu_sefer_df = get_data("SELECT COUNT(*) as dolu FROM seferler WHERE kapasite <= satilan AND kapasite > 0")
    dolu_sefer = dolu_sefer_df.iloc[0]['dolu'] if not dolu_sefer_df.empty else 0

    # 5. Trend Grafiği İçin Günlük Bilet Satışları
    trend_df = get_data("""
                        SELECT CAST(islem_tarihi AS DATE) as tarih, COUNT(*) as bilet_satisi
                        FROM biletler
                        WHERE bilet_durumu NOT LIKE '%Iptal%'
                        GROUP BY CAST(islem_tarihi AS DATE)
                        ORDER BY tarih ASC LIMIT 7
                        """)

    # Geliri M/K formatında şık göstermek için
    if toplam_gelir >= 1000000:
        gelir_formatli = f"{toplam_gelir / 1000000:.1f}M ₺"
    elif toplam_gelir >= 1000:
        gelir_formatli = f"{toplam_gelir / 1000:.1f}K ₺"
    else:
        gelir_formatli = f"{toplam_gelir:,.0f} ₺"

    # --- KPI KARTLARI (Tasarım) ---
    st.markdown(f"""
    <style>
    .kpi-container {{ display: flex; gap: 15px; flex-wrap: wrap; margin-bottom: 25px; }} 
    .kpi-card {{ flex: 1; min-width: 150px; padding: 20px; border-radius: 12px; color: white; box-shadow: 0 5px 15px rgba(0,0,0,0.1); }} 
    .kpi-title {{ font-size: 14px; font-weight: 600; margin-bottom: 10px; opacity: 0.9;}} 
    .kpi-val {{ font-size: 28px; font-weight: 900; }} 
    .bg-blue {{ background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); }} 
    .bg-green {{ background: linear-gradient(135deg, #2e7d32 0%, #4caf50 100%); }} 
    .bg-orange {{ background: linear-gradient(135deg, #ef6c00 0%, #ff9800 100%); }} 
    .bg-purple {{ background: linear-gradient(135deg, #6a1b9a 0%, #ab47bc 100%); }}
    </style>

    <div class="kpi-container">
        <div class="kpi-card bg-blue"><div class="kpi-title">👤 Toplam Kullanıcı</div><div class="kpi-val">{toplam_kullanici}</div></div>
        <div class="kpi-card bg-green"><div class="kpi-title">🎫 Satılan Bilet</div><div class="kpi-val">{toplam_bilet}</div></div>
        <div class="kpi-card bg-orange"><div class="kpi-title">🚆 Aktif Sefer</div><div class="kpi-val">{toplam_sefer}</div></div>
        <div class="kpi-card bg-purple"><div class="kpi-title">💰 Toplam Gelir</div><div class="kpi-val">{gelir_formatli}</div></div>
    </div>
    """, unsafe_allow_html=True)

    # --- ALT BÖLÜM (Grafik ve Bildirimler) ---
    c1, c2 = st.columns([2.5, 1])

    with c1:
        st.markdown("#### 📈 Bilet Satış Trendi")
        if not trend_df.empty:
            # Pandas ile veriyi Streamlit grafiğine uygun hale getir
            trend_df = trend_df.set_index('tarih')
            st.line_chart(trend_df["bilet_satisi"])
        else:
            # Eğer hiç bilet satılmadıysa uyarı göster
            st.info("📊 Henüz bilet satışı yapılmadığı için trend grafiği oluşturulamıyor.")

    with c2:
        st.markdown("#### ⚡ Sistem Bildirimleri")

        # 1. Sefer Doluluk Bildirimi
        if dolu_sefer > 0:
            st.error(f"🔴 {dolu_sefer} Sefer tamamen kapasitesine ulaştı!")
        else:
            st.success("🟢 Tüm seferlerde boş yer mevcut.")

        # 2. Yeni Kayıt Bildirimi
        if toplam_kullanici == 1:
            st.warning("⚠️ Sistemde sadece Admin bulunuyor.")
        else:
            st.info(f"👥 Kullanıcı tabanı büyüyor ({toplam_kullanici} Kişi).")