from html import escape
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import time

from components import menu_olustur
from database import get_data  # Veritabanından aktif şehirleri çekmek için eklendi

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="HTBS | İstasyonlar", page_icon="🚉", layout="wide", initial_sidebar_state="collapsed")

menu_olustur()
st.markdown("""<div style="margin-bottom: 15px;"><label for="menu-toggle" style="font-size: 26px; cursor: pointer; color: #111;">☰ Menü</label></div>""", unsafe_allow_html=True)

# --- ÜST BAR ---
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(
    """<div style="display: flex; align-items: center; gap: 15px;">
    <h2 style='color: #0d47a1; margin: 0;'>🚉 İstasyonlar ve Harita</h2>
    </div>""", unsafe_allow_html=True)

st.markdown(
    "<p style='color: #666; margin-top: 5px;'>Türkiye genelindeki güncel HTBS istasyonlarını inceleyin, harita üzerinden detaylı konumlarına bakın.</p>",
    unsafe_allow_html=True)

# ==========================================
# 🚂 VERİTABANI ENTEGRASYONU: AKTİF ŞEHİRLER
# ==========================================
try:
    # Veritabanında seferi olan şehirleri çekiyoruz ki istasyon kartlarına "Aktif Sefer Var" yazabilelim
    df_aktif = get_data("SELECT DISTINCT kalkis FROM seferler")
    aktif_sehirler = df_aktif["kalkis"].tolist() if not df_aktif.empty else []
except Exception:
    aktif_sehirler = []

# --- GÜNCEL VERİ TABANIMIZA UYGUN İSTASYON LİSTESİ ---
istasyonlar_db = [
    {"id": 1, "isim": "Ankara YHT Garı", "sehir": "Ankara", "saat": "24 Saat Açık", "tel": "0312 309 05 15",
     "lat": 39.9360, "lon": 32.8423, "yogunluk": "Çok Yüksek",
     "hizmetler": "♿ Engelli Erişimi, 🅿️ Otopark, ☕ Kafe, 🛍️ AVM",
     "adres": "Celal Bayar Bulvarı No:78, Çankaya/Ankara"},

    {"id": 2, "isim": "Söğütlüçeşme YHT", "sehir": "İstanbul", "saat": "06:00 - 23:59", "tel": "0216 336 04 75",
     "lat": 40.9904, "lon": 29.0357, "yogunluk": "Çok Yüksek",
     "hizmetler": "♿ Engelli Erişimi, ☕ Kafe, 🚇 Metro Bağlantısı",
     "adres": "Hasanpaşa, Kadıköy/İstanbul"},

    {"id": 3, "isim": "Eskişehir Garı", "sehir": "Eskişehir", "saat": "24 Saat Açık", "tel": "0222 225 80 80",
     "lat": 39.7788, "lon": 30.5090, "yogunluk": "Normal", "hizmetler": "♿ Engelli Erişimi, 🅿️ Otopark, ☕ Kafe",
     "adres": "Hoşnudiye, İsmet İnönü-1 Cd., Tepebaşı/Eskişehir"},

    {"id": 4, "isim": "Konya YHT Garı", "sehir": "Konya", "saat": "06:00 - 23:00", "tel": "0332 322 01 71",
     "lat": 37.8667, "lon": 32.4833, "yogunluk": "Normal", "hizmetler": "♿ Engelli Erişimi, 🅿️ Otopark, ☕ Kafe",
     "adres": "Feritpaşa, Meram/Konya"},

    {"id": 5, "isim": "Sivas YHT Garı", "sehir": "Sivas", "saat": "07:00 - 22:00", "tel": "0346 221 10 91",
     "lat": 39.7423, "lon": 37.0145, "yogunluk": "Düşük", "hizmetler": "♿ Engelli Erişimi, 🅿️ Otopark",
     "adres": "Kadı Burhaneddin, Sivas Merkez/Sivas"},

    # EKLENEN YENİ İSTASYONLAR (Kendi verilerimize göre)
    {"id": 6, "isim": "Karaman Garı", "sehir": "Karaman", "saat": "07:00 - 21:00", "tel": "0338 213 33 60",
     "lat": 37.1811, "lon": 33.2222, "yogunluk": "Düşük", "hizmetler": "♿ Engelli Erişimi, 🅿️ Otopark, ☕ Büfe",
     "adres": "Alişahane Mah., Merkez/Karaman"},

    {"id": 7, "isim": "İzmir Basmane Garı", "sehir": "İzmir", "saat": "24 Saat Açık", "tel": "0232 484 86 38",
     "lat": 38.4237, "lon": 27.1428, "yogunluk": "Yüksek", "hizmetler": "♿ Engelli Erişimi, 🚇 Metro Bağlantısı, ☕ Kafe",
     "adres": "Etiler, 1264. Sk. No:2, Konak/İzmir"}
]

# --- ARAMA VE POPÜLER İSTASYONLAR ---
with st.container(border=True):
    col_ara, col_pop1, col_pop2, col_pop3 = st.columns([3, 1, 1, 1])

    with col_ara:
        arama = st.text_input("🔍 İstasyon veya Şehir Ara", placeholder="Örn: İzmir veya Ankara...")

    with col_pop1:
        st.markdown("<div style='margin-top: 28px;'></div>", unsafe_allow_html=True)
        if st.button("📍 Ankara Garı", use_container_width=True): arama = "Ankara"
    with col_pop2:
        st.markdown("<div style='margin-top: 28px;'></div>", unsafe_allow_html=True)
        if st.button("📍 İst. Söğütlüçeşme", use_container_width=True): arama = "Söğütlüçeşme"
    with col_pop3:
        st.markdown("<div style='margin-top: 28px;'></div>", unsafe_allow_html=True)
        if st.button("📍 İzmir Basmane", use_container_width=True): arama = "İzmir"

st.markdown("<br>", unsafe_allow_html=True)

# --- FİLTRELEME ---
filtrelenmis_istasyonlar = [
    ist for ist in istasyonlar_db
    if arama.lower() in ist["isim"].lower() or arama.lower() in ist["sehir"].lower()
]

# --- EKRANI BÖL (SOL: LİSTE | SAĞ: YENİ NESİL HARİTA) ---
col_liste, col_harita = st.columns([1.2, 1], gap="large")

with col_liste:
    st.markdown(f"#### 📑 İstasyon Listesi ({len(filtrelenmis_istasyonlar)} Sonuç)")

    if len(filtrelenmis_istasyonlar) == 0:
        st.warning("Aramanıza uygun istasyon bulunamadı.")

    for ist in filtrelenmis_istasyonlar:
        with st.container(border=True):
            if ist["yogunluk"] == "Çok Yüksek":
                yogunluk_class = "badge-busy"
                yogunluk_ikon = "🔥"
            elif ist["yogunluk"] == "Yüksek" or ist["yogunluk"] == "Normal":
                yogunluk_class = "badge-normal"
                yogunluk_ikon = "⚡"
            else:
                yogunluk_class = "badge-low"
                yogunluk_ikon = "🟢"

            # Veritabanında bu şehirden kalkan bir tren varsa rozet ekle
            aktif_rozet = ""
            if ist["sehir"] in aktif_sehirler:
                aktif_rozet = "<span class='badge badge-active-route'>✨ Aktif Sefer Bulunuyor</span>"

            st.markdown(f"""
                <div class="station-title">{escape(str(ist['isim']))}</div>
                <div>
                    <span class="badge badge-city">📍 {escape(str(ist['sehir']))}</span>
                    <span class="badge {yogunluk_class}">{yogunluk_ikon} Yoğunluk: {escape(str(ist['yogunluk']))}</span>
                    {aktif_rozet}
                </div>
                <div style="margin-top: 10px;">
                    <div class="station-info">🕐 <b>Çalışma Saatleri:</b> {escape(str(ist['saat']))}</div>
                    <div class="station-info">📞 <b>İletişim:</b> {escape(str(ist['tel']))}</div>
                </div>
            """, unsafe_allow_html=True)

            with st.expander("ℹ️ Adres ve Hizmet Detayları"):
                st.markdown(f"**Adres:** {ist['adres']}")
                st.markdown(f"**Hizmetler:** {ist['hizmetler']}")

            if st.button("🎫 Bu İstasyondan Sefer Ara", key=f"btn_{ist['id']}", type="primary"):
                # Seçilen şehri hafızaya alıp Ana Sayfaya (Arama ekranına) gönderir
                st.session_state.nereden = "İstanbul" if ist["sehir"] == "İstanbul" else ist["sehir"]
                with st.spinner("Arama ekranına yönlendiriliyorsunuz..."):
                    time.sleep(0.5)
                st.switch_page("anaSayfa.py")

with col_harita:
    st.markdown("#### 🗺️ Detaylı İstasyon Konumları")

    if len(filtrelenmis_istasyonlar) > 0:
        # Haritayı istasyonlara göre ortala ve yakınlaştır
        center_lat = sum([ist["lat"] for ist in filtrelenmis_istasyonlar]) / len(filtrelenmis_istasyonlar)
        center_lon = sum([ist["lon"] for ist in filtrelenmis_istasyonlar]) / len(filtrelenmis_istasyonlar)
        zoom_level = 13 if len(filtrelenmis_istasyonlar) == 1 else 5.5

        # JS için marker kodlarını oluştur
        markers_js = ""
        for ist in filtrelenmis_istasyonlar:
            durum_rengi = "#d32f2f" if ist["sehir"] in aktif_sehirler else "#0d47a1"  # Aktif olanları kırmızı pin yap
            markers_js += f"""
            var marker = L.marker([{ist['lat']}, {ist['lon']}]).addTo(map);
            marker.bindPopup('<b style="color:{durum_rengi};font-size:15px;">{ist['isim']}</b><br><b>{ist['sehir']}</b>');
            """

        # GERÇEK OPENSTREETMAP ENTEGRASYONU (HTML/JS ile)
        map_html = f"""
        <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
        <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>

        <div id="map" style="width: 100%; height: 500px; border-radius: 12px; border: 2px solid #ddd; box-shadow: 0 4px 10px rgba(0,0,0,0.1);"></div>

        <script>
            // Haritayı başlat
            var map = L.map('map').setView([{center_lat}, {center_lon}], {zoom_level});

            // Gerçek sokak ve şehir detaylarını getiren katman
            L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                maxZoom: 19,
                attribution: '© OpenStreetMap'
            }}).addTo(map);

            // İstasyonların pinlerini ekle
            {markers_js}
        </script>
        """
        components.html(map_html, height=520)
    else:
        st.info("Haritada gösterilecek konum bulunamadı.")