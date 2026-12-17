from html import escape
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import time
import datetime

from components import menu_olustur
from database import get_data

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="HTBS | Turistik Trenler", page_icon="🚞", layout="wide",
                   initial_sidebar_state="collapsed")
menu_olustur()
st.markdown("""<div style="margin-bottom: 15px;"><label for="menu-toggle" style="font-size: 26px; cursor: pointer; color: #111;">☰ Menü</label></div>""", unsafe_allow_html=True)
# --- CSS: MODERN TASARIM VE RENKLİ HARİTA KENARI ---
st.markdown("""
<style>
[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"] { display: none !important; }
.stApp { background-color: #f8f9fa; color: #333; }

div[data-testid="stPageLink-NavLink"] { background-color: transparent !important; color: #555 !important; font-weight: bold; text-decoration: none; font-size: 16px; padding: 0; }
div[data-testid="stPageLink-NavLink"]:hover { color: #d32f2f !important; }

.hero-tour {
    background: linear-gradient(to bottom, rgba(0,0,0,0.3) 0%, rgba(0,0,0,0.8) 100%), 
                url('https://www.cukurovabulten.com/wp-content/uploads/2024/04/1583577518.jpg') center/cover;
    height: 450px; border-radius: 20px; color: white; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; padding-top: 50px; margin-bottom: 20px;
}
.hero-title { font-size: 52px; font-weight: 900; margin-bottom: 10px; text-shadow: 2px 2px 10px rgba(0,0,0,0.5); }
.hero-sub { font-size: 20px; font-weight: 300; letter-spacing: 1px; color: #e0e0e0; }

.promo-bar { background: linear-gradient(90deg, #d32f2f 0%, #ff5252 100%); color: white; text-align: center; padding: 12px; font-weight: bold; font-size: 16px; border-radius: 8px; margin: 20px 0; box-shadow: 0 4px 10px rgba(211,47,47,0.3); animation: pulse 2s infinite; }

.featured-card { background: white; border-radius: 16px; overflow: hidden; box-shadow: 0 10px 25px rgba(0,0,0,0.08); transition: 0.3s; height: 100%; border: 1px solid #eee; display: flex; flex-direction: column; }
.featured-card:hover { transform: translateY(-8px); box-shadow: 0 15px 35px rgba(0,0,0,0.15); }
.fc-img { width: 100%; height: 200px; object-fit: cover; }
.fc-content { padding: 20px; flex-grow: 1; display: flex; flex-direction: column; }
.fc-title { font-size: 22px; font-weight: 900; color: #111; margin-bottom: 5px; }
.fc-route { font-size: 14px; color: #0d47a1; font-weight: bold; margin-bottom: 10px; }
.fc-price { font-size: 24px; font-weight: 900; color: #d32f2f; float: right; }

.list-card { background: white; border-radius: 12px; padding: 20px; margin-bottom: 15px; box-shadow: 0 4px 12px rgba(0,0,0,0.04); border-left: 5px solid #ff9800; display: flex; justify-content: space-between; align-items: center;}
.service-badge { background-color: #f0f4f8; color: #555; padding: 5px 10px; border-radius: 20px; font-size: 12px; font-weight: bold; margin-right: 8px; display: inline-block; border: 1px solid #e0e0e0;}

.review-box { background: white; padding: 15px; border-radius: 10px; border-left: 4px solid #ffeb3b; font-style: italic; color: #555; font-size: 14px; margin-bottom: 10px; }
.stars { color: #fbc02d; font-size: 16px; }

#map-container { border-radius: 16px; overflow: hidden; border: 2px solid #ddd; box-shadow: 0 4px 15px rgba(0,0,0,0.1); }
</style>
""", unsafe_allow_html=True)


# ==========================================
# 🚀 YENİ YÖNLENDİRME MANTIĞI: DİREKT SEFER SEÇİMİNE ATAR
# ==========================================
def arama_sayfasina_git(nereden, nereye):
    st.session_state.nereden = nereden
    st.session_state.nereye = nereye
    st.session_state.yolcu_sayisi = 1
    if "gidis_tarihi" not in st.session_state:
        st.session_state.gidis_tarihi = datetime.date.today()




# --- 1. HERO ALANI ---
st.markdown("""
<div class="hero-tour">
    <div class="hero-title">Unutulmaz Tren Yolculukları</div>
    <div class="hero-sub">Sadece bir ulaşım değil, anılarla dolu benzersiz bir deneyim...</div>
</div>
""", unsafe_allow_html=True)

st.markdown(
    "<div class='promo-bar'>🔥 Erken Rezervasyon Fırsatı: Doğu Ekspresi biletlerinde %15 İndirim! Son Gün: Cuma</div>",
    unsafe_allow_html=True)

# --- 4. ÖNE ÇIKAN TURLAR ---
st.markdown("<h3 style='color:#111;'>🌟 Öne Çıkan Rotalar</h3>", unsafe_allow_html=True)
c_f1, c_f2, c_f3 = st.columns(3)

with c_f1:
    st.markdown("""
    <div class="featured-card">
        <img src="https://ebilet.tcddtasimacilik.gov.tr/src/images/touristic-train-slider/slider-6.jpg" class="fc-img">
        <div class="fc-content">
            <span class="stars">⭐⭐⭐⭐⭐ 4.9</span>
            <div class="fc-title">Turistik Doğu Ekspresi</div>
            <div class="fc-route">📍 Ankara ➔ Kars</div>
            <p style="color:#666; font-size:13px; line-height:1.4;">Masalsı kış manzaraları eşliğinde, yataklı vagon konforuyla 32 saatlik büyüleyici bir Anadolu yolculuğu.</p>
            <div style="margin-top: 15px;">
                <span class="service-badge">🛏️ Yataklı</span>
                <span class="service-badge">🍽️ Yemekli</span>
            </div>
            <div style="margin-top: auto; border-top: 1px solid #eee; padding-top: 15px;">
                <span style="font-size:13px; color:#888;">Başlangıç</span>
                <div class="fc-price">2.450 ₺</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Hemen Bilet Al", key="btn_dogu", type="primary", use_container_width=True):
        arama_sayfasina_git("Ankara", "Kars")
        st.switch_page("pages/seferSecim.py")  # Anasayfayı es geçip direkt sonuca atar

with c_f2:
    st.markdown("""
    <div class="featured-card">
        <img src="https://cdn.trav3l.net/seyahat53.com/files/actv/212/b10d960c-81ce-4abf-843c-6312f1c1b1ce-f.JPEG" class="fc-img">
        <div class="fc-content">
            <span class="stars">⭐⭐⭐⭐⭐ 4.8</span>
            <div class="fc-title">Mezopotamya Ekspresi</div>
            <div class="fc-route">📍 Ankara ➔ Diyarbakır</div>
            <p style="color:#666; font-size:13px; line-height:1.4;">Tarihin sıfır noktasına, medeniyetlerin beşiğine uzanan eşsiz bir kültür ve lezzet turu.</p>
            <div style="margin-top: 15px;">
                <span class="service-badge">🛏️ Yataklı</span>
                <span class="service-badge">🗺️ Rehber</span>
            </div>
            <div style="margin-top: auto; border-top: 1px solid #eee; padding-top: 15px;">
                <span style="font-size:13px; color:#888;">Başlangıç</span>
                <div class="fc-price">1.850 ₺</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Hemen Bilet Al", key="btn_mezo", type="primary", use_container_width=True):
        arama_sayfasina_git("Ankara", "Diyarbakır")
        st.switch_page("pages/seferSecim.py")

with c_f3:
    st.markdown("""
    <div class="featured-card">
        <img src="https://cdnuploads.aa.com.tr/uploads/Contents/2019/10/24/thumbs_b_c_821db60d2b7740fcb2434e3415cf2bc2.jpg" class="fc-img">
        <div class="fc-content">
            <span class="stars">⭐⭐⭐⭐☆ 4.7</span>
            <div class="fc-title">Göller Ekspresi Turu</div>
            <div class="fc-route">📍 İzmir ➔ Isparta</div>
            <p style="color:#666; font-size:13px; line-height:1.4;">Ege'den Akdeniz'in gizli cenneti Göller Yöresine, doğa ile iç içe, huzur dolu bir hafta sonu kaçamağı.</p>
            <div style="margin-top: 15px;">
                <span class="service-badge">💺 Pulman</span>
                <span class="service-badge">📸 Fotoğraf</span>
            </div>
            <div style="margin-top: auto; border-top: 1px solid #eee; padding-top: 15px;">
                <span style="font-size:13px; color:#888;">Başlangıç</span>
                <div class="fc-price">950 ₺</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Hemen Bilet Al", key="btn_gol", type="primary", use_container_width=True):
        arama_sayfasina_git("İzmir", "Isparta")
        st.switch_page("pages/seferSecim.py")

st.markdown("<br><hr style='border-color:#eee;'><br>", unsafe_allow_html=True)

# --- 5 & 2. FİLTRELEME VE DİNAMİK LİSTELEME EKRANI (YHT'LER KALDIRILDI) ---
col_filtre, col_liste = st.columns([1, 2.5], gap="large")

with col_filtre:
    st.markdown("#### 🔍 Tur Filtrele")
    filtre_bolge = st.selectbox("Kalkış Bölgesi", ["Tümü", "İç Anadolu", "Ege", "Marmara"])
    filtre_konsept = st.selectbox("Tur Konsepti", ["Tümü", "Kış & Kar", "Kültür & Tarih", "Doğa Manzarası"])
    filtre_fiyat = st.slider("Maksimum Fiyat (₺)", min_value=500, max_value=5000, value=5000, step=100)
    st.button("Filtreleri Uygula", use_container_width=True)

    st.markdown("<br>#### 💬 Yolcu Yorumları", unsafe_allow_html=True)
    st.markdown("""
    <div class="review-box">"Doğu Ekspresi hayatımda yaptığım en iyi tatildi. Yataklı vagonlar sıcacık ve tertemizdi."<br><b>- Ayşe T.</b></div>
    <div class="review-box">"Mezopotamya turunda rehberimiz harikaydı, yemekli vagondaki lezzetler inanılmazdı."<br><b>- Caner Y.</b></div>
    """, unsafe_allow_html=True)

with col_liste:
    st.markdown("#### 🚂 Tüm Turistik Seferler (Canlı Veri)")

    # 🚀 YHT'LERİ GİZLEME VE TURİSTİKLERİ ÇEKME SORGUSU
    query = """
            SELECT sefer_id, kalkis, varis, tarih, saat, fiyat, tren_tipi
            FROM seferler
            WHERE (tren_tipi ILIKE '%Turistik%' OR tren_tipi ILIKE '%Ekspres%' OR tren_tipi ILIKE '%Mavi%')
              AND tren_tipi NOT ILIKE '%YHT%'
            ORDER BY tarih ASC, saat ASC
                LIMIT 10 \
            """
    try:
        turistik_df = get_data(query)
    except Exception:
        turistik_df = pd.DataFrame()

    if not turistik_df.empty:
        filtrelenmis_df = turistik_df[turistik_df['fiyat'] <= filtre_fiyat]

        if filtrelenmis_df.empty:
            st.warning(f"{filtre_fiyat} ₺ altında sefer bulunamadı. Lütfen filtreyi genişletin.")
        else:
            for index, row in filtrelenmis_df.iterrows():
                st.markdown(f"""
                <div class="list-card">
                    <div style="width: 70%;">
                        <div style="font-size:18px; font-weight:bold; color:#111;">{escape(str(row['kalkis']))} - {escape(str(row['varis']))} {escape(str(row['tren_tipi']))}</div>
                        <div style="font-size:13px; color:#666; margin-bottom:8px;">📍 {escape(str(row['kalkis']))} ➔ {escape(str(row['varis']))} &nbsp;|&nbsp; 📅 {escape(str(row['tarih']))} &nbsp;|&nbsp; 🕒 {escape(str(row['saat']))}</div>
                        <span class="service-badge">🚆 {escape(str(row['tren_tipi']))}</span><span class="service-badge">🎟️ Online Bilet</span>
                    </div>
                    <div style="text-align:right;">
                        <div style="font-size:22px; font-weight:900; color:#d32f2f; margin-bottom:5px;">{escape(str(row['fiyat']))} ₺</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Kartın altına Buton Ekle
                if st.button(f"🎫 Bu Sefere Bilet Al", key=f"btn_dinamik_{row['sefer_id']}", type="secondary"):
                    arama_sayfasina_git(row['kalkis'], row['varis'])
                    st.switch_page("pages/seferSecim.py")  # Anasayfa yerine direkt sonuçlara yönlendir
    else:
        st.info("📌 Şu anda veritabanında aktif bir 'Turistik' veya 'Ekspres' tren seferi bulunmamaktadır.")

# --- 9. İNTERAKTİF ROTA HARİTASI ---
st.markdown("<br><hr style='border-color:#eee;'><br>", unsafe_allow_html=True)
st.markdown("#### 🗺️ Efsanevi Doğu Ekspresi Rotası")
st.markdown(
    "<p style='color:#666;'>Ankara'dan başlayıp Kars'ta son bulan 1310 kilometrelik eşsiz yolculuğun güzergahını inceleyin.</p>",
    unsafe_allow_html=True)

map_html = """
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<div id="map-container">
    <div id="map" style="width: 100%; height: 400px;"></div>
</div>
<script>
    var map = L.map('map').setView([39.9, 38.0], 6); 

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© HTBS Turizm'
    }).addTo(map);

    var latlngs = [
        [39.9360, 32.8423], [39.8453, 33.5063], [38.7205, 35.4826], [39.7500, 37.0167], [39.7392, 39.4893], [39.9000, 41.2700], [40.6000, 43.1000]
    ];
    var polyline = L.polyline(latlngs, {color: '#d32f2f', weight: 4, dashArray: '10, 10'}).addTo(map);
    L.marker([39.9360, 32.8423]).addTo(map).bindPopup('<b>Başlangıç:</b> Ankara Garı');
    L.marker([40.6000, 43.1000]).addTo(map).bindPopup('<b>Bitiş:</b> Kars Garı').openPopup();
    map.fitBounds(polyline.getBounds());
</script>
"""
components.html(map_html, height=420)