from datetime import date, timedelta
import time
import streamlit as st
import pandas as pd
from database import init_db, get_data
from components import menu_olustur  # 🚀 YENİ: Menü modülümüzü içeri aktardık!

# Uygulama başlarken veritabanı tablolarını kontrol et/oluştur
init_db()

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="HTBS | Ana Sayfa", page_icon="🚄", layout="wide", initial_sidebar_state="collapsed")

# --- SESSION STATE (KALICI HAFIZA) ---
if "nereden" not in st.session_state: st.session_state.nereden = "Seçiniz..."
if "nereye" not in st.session_state: st.session_state.nereye = "Seçiniz..."
if "gidis_tarihi" not in st.session_state: st.session_state.gidis_tarihi = date.today()
if "donus_tarihi" not in st.session_state: st.session_state.donus_tarihi = date.today() + timedelta(days=2)
if "yolcu_sayisi" not in st.session_state: st.session_state.yolcu_sayisi = 1
if "yolculuk_tipi" not in st.session_state: st.session_state.yolculuk_tipi = "Tek Yön"
if "logged_in" not in st.session_state: st.session_state.logged_in = False
if "lang" not in st.session_state: st.session_state.lang = "TR"

dil = st.session_state.lang


# --- YARDIMCI FONKSİYONLAR ---
def sehirleri_degistir():
    if "home_nereden" in st.session_state and "home_nereye" in st.session_state:
        st.session_state.home_nereden, st.session_state.home_nereye = st.session_state.home_nereye, st.session_state.home_nereden


def rota_sec(nereden, nereye):
    st.session_state.nereden = nereden
    st.session_state.nereye = nereye
    st.session_state.secilen_sefer = None
    st.session_state.yeni_arama = True


def tarih_sec(gun_ekle):
    yeni_tarih = date.today() + timedelta(days=gun_ekle)
    st.session_state.gidis_tarihi = yeni_tarih
    if "home_tarih" in st.session_state:
        st.session_state.home_tarih = yeni_tarih


# ==========================================
# 🌐 ÇEVİRİ SÖZLÜĞÜ
# ==========================================
T = {
    "TR": {
        "alert": "⚠️ Bayram yoğunluğu nedeniyle biletlerinizi erkenden almanız önerilir!",
        "btn_ist": "🚉 İstasyonlar", "btn_yar": "🎧 Yardım", "btn_ilet": "📞 İletişim", "btn_login": "🔑 Üye Girişi",
        "hero_h1": "Yolculuk Başlasın!", "hero_p": "Türkiye'nin dört bir yanına hızlı, güvenli ve konforlu seyahat.",
        "rad_yon": ["Tek Yön", "Gidiş - Dönüş"], "btn_bugun": "Bugün", "btn_yarin": "Yarın",
        "lbl_nereden": "Nereden", "lbl_nereye": "Nereye", "lbl_tarih": "Gidiş", "lbl_donus": "Dönüş",
        "lbl_yolcu": "Yolcu",
        "btn_ara": "SEFERLERİ LİSTELE ➔", "err_secim": "⚠️ Lütfen kalkış ve varış noktalarını seçiniz.",
        "stat_1": "Aktif Sefer", "stat_2": "Doluluk Oranı", "stat_3": "Zamanında Kalkış", "stat_4": "Güvenli Yolcu",
        "pop_rot": "🗺️ Popüler Rotalar", "kam_bas": "🌟 Güncel Kampanyalar"
    },
    "EN": {
        "alert": "⚠️ We recommend buying tickets early due to the holiday rush!",
        "btn_ist": "🚉 Stations", "btn_yar": "🎧 Help", "btn_ilet": "📞 Contact", "btn_login": "🔑 Login",
        "hero_h1": "Let the Journey Begin!", "hero_p": "Fast, safe, and comfortable travel all around Turkey.",
        "rad_yon": ["One Way", "Round Trip"], "btn_bugun": "Today", "btn_yarin": "Tomorrow",
        "lbl_nereden": "From", "lbl_nereye": "To", "lbl_tarih": "Depart", "lbl_donus": "Return",
        "lbl_yolcu": "Passenger",
        "btn_ara": "FIND TICKETS ➔", "err_secim": "⚠️ Please select departure and arrival points.",
        "stat_1": "Active Trains", "stat_2": "Occupancy Rate", "stat_3": "On-Time Dep.", "stat_4": "Safe Passengers",
        "pop_rot": "🗺️ Popular Routes", "kam_bas": "🌟 Current Campaigns"
    }
}

# 🚀 YENİ: Tek satırla menüyü çağırıyoruz!
menu_olustur()

# --- CSS: ANA TASARIM ---
st.markdown("""
    <style>
    .stApp { background-color: #f4f6f9; color: #333333; }
    .top-alert { background-color: #d32f2f; color: white; text-align: center; padding: 8px; font-weight: bold; font-size: 14px; margin-bottom: 10px; }
    .hero-box {
        background: linear-gradient(rgba(13, 71, 161, 0.65), rgba(10, 15, 50, 0.8)), 
                    url('https://images.unsplash.com/photo-1474487548417-781cb71495f3?q=80&w=2000&auto=format&fit=crop') center/cover;
        height: 380px; border-radius: 12px; color: white; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; margin-bottom: 0px; 
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:nth-of-type(1) { margin-top: -80px !important; background-color: #ffffff !important; border-radius: 12px !important; padding: 20px 25px !important; box-shadow: 0 10px 30px rgba(0,0,0,0.08) !important; z-index: 99 !important; position: relative !important; border: 1px solid #eaeaea !important; }
    .swap-btn button { background: transparent !important; border: 1px solid #ccc !important; color: #333 !important; border-radius: 50% !important; height: 42px !important; width: 42px !important; padding: 0 !important; margin-top: 28px !important; }
    .stats-bar { display: flex; justify-content: center; gap: 40px; padding: 20px 0; border-bottom: 1px solid #ddd; margin-bottom: 30px; color: #666; font-size: 15px; }
    .stats-bar span { font-weight: 900; color: #111; font-size: 16px; }
    .block-container { padding-top: 1rem !important; }
    </style>
""", unsafe_allow_html=True)

# --- İÇERİK ---
st.markdown(f"<div class='top-alert'>{T[dil]['alert']}</div>", unsafe_allow_html=True)

c_logo, c_menu1, c_menu2, c_menu3, c_lang, c_login = st.columns([3, 1, 1, 1, 0.8, 1.2])
with c_logo:
    # ☰ BUTONU BURADA!
    st.markdown(
        """<div style="display: flex; align-items: center;"><label for="menu-toggle" class="hamburger-trigger">☰</label><h3 style="margin: 0; padding-bottom: 4px; color: #111;">🚄 HTBS</h3></div>""",
        unsafe_allow_html=True)
with c_menu1:
    if st.button(T[dil]["btn_ist"], use_container_width=True): st.switch_page("pages/istasyonlar.py")
with c_menu2:
    if st.button(T[dil]["btn_yar"], use_container_width=True): st.switch_page("pages/yardim.py")
with c_menu3:
    if st.button(T[dil]["btn_ilet"], use_container_width=True): st.switch_page("pages/iletisim.py")
with c_lang:
    st.selectbox("Dil", ["TR", "EN"], key="lang", label_visibility="collapsed")
with c_login:
    buton_metni = T[dil]["btn_login"]
    if st.session_state.get("logged_in", False):
        kullanici_adi = st.session_state.current_user.get("ad", "Yolcumuz")
        buton_metni = f"👤 {kullanici_adi}"
    if st.button(buton_metni, type="primary", use_container_width=True):
        st.switch_page("pages/biletlerim.py") if st.session_state.get("logged_in", False) else st.switch_page(
            "pages/giris.py")

st.markdown(
    f"""<div class="hero-box"><h1 style="font-size: 46px; margin-bottom: 5px;">{T[dil]['hero_h1']}</h1><p style="font-size: 18px; color: #f0f0f0;">{T[dil]['hero_p']}</p><div style="height: 40px;"></div></div>""",
    unsafe_allow_html=True)

# ==========================================
# 🚂 VERİTABANI ENTEGRASYONU: ŞEHİRLER
# ==========================================
df_seferler_sehir = get_data("SELECT DISTINCT kalkis FROM seferler")
cities = df_seferler_sehir["kalkis"].tolist() if not df_seferler_sehir.empty else []

with st.container(border=True):
    top1, top2 = st.columns([1, 1])
    with top1:
        is_gidis_donus = st.session_state.get("yolculuk_tipi", T[dil]["rad_yon"][0])
        yolculuk_tipi = st.radio("Yolculuk", T[dil]["rad_yon"], horizontal=True, label_visibility="collapsed",
                                 key="home_tip_secim")
    with top2:
        ht1, ht2, ht_empty = st.columns([1.5, 1.5, 6])
        with ht1: st.button(T[dil]["btn_bugun"], on_click=tarih_sec, args=(0,), use_container_width=True)
        with ht2: st.button(T[dil]["btn_yarin"], on_click=tarih_sec, args=(1,), use_container_width=True)

    if yolculuk_tipi == T[dil]["rad_yon"][1]:
        col_nereden, col_swap, col_nereye, col_tarih, col_donus, col_yolcu, col_btn = st.columns(
            [2, 0.4, 2, 1.2, 1.2, 0.8, 2.2])
    else:
        col_nereden, col_swap, col_nereye, col_tarih, col_yolcu, col_btn = st.columns([2.5, 0.5, 2.5, 1.5, 1, 2.5])

    idx_nereden = cities.index(st.session_state.nereden) if st.session_state.nereden in cities else 0
    idx_nereye = cities.index(st.session_state.nereye) if st.session_state.nereye in cities else (
        1 if len(cities) > 1 else 0)

    with col_nereden:
        st.selectbox(T[dil]["lbl_nereden"], ["Seçiniz..."] + cities,
                     index=(idx_nereden + 1 if st.session_state.nereden != "Seçiniz..." else 0), key="home_nereden")
    with col_swap:
        st.markdown('<div class="swap-btn">', unsafe_allow_html=True)
        st.button("⇄", on_click=sehirleri_degistir)
        st.markdown('</div>', unsafe_allow_html=True)
    with col_nereye:
        st.selectbox(T[dil]["lbl_nereye"], ["Seçiniz..."] + cities,
                     index=(idx_nereye + 1 if st.session_state.nereye != "Seçiniz..." else 0), key="home_nereye")
    with col_tarih:
        st.date_input(T[dil]["lbl_tarih"], value=st.session_state.gidis_tarihi, min_value=date.today(),
                      key="home_tarih")

    if yolculuk_tipi == T[dil]["rad_yon"][1]:
        with col_donus:
            min_donus = st.session_state.get("home_tarih", date.today())
            st.date_input(T[dil]["lbl_donus"], value=max(st.session_state.donus_tarihi, min_donus), min_value=min_donus,
                          key="home_donus")

    with col_yolcu:
        st.number_input(T[dil]["lbl_yolcu"], min_value=1, max_value=10, value=st.session_state.yolcu_sayisi,
                        key="home_yolcu")

    with col_btn:
        st.markdown("<div style='margin-top: 28px;'></div>", unsafe_allow_html=True)
        if st.button(T[dil]["btn_ara"], type="primary", use_container_width=True):

            if not st.session_state.get("logged_in", False):
                st.error("⚠️ Bilet aramak ve satın almak için lütfen önce sağ üstten Üye Girişi yapınız.")
            elif st.session_state.home_nereden == "Seçiniz..." or st.session_state.home_nereye == "Seçiniz...":
                st.error(T[dil]["err_secim"])
            else:
                st.session_state.nereden = st.session_state.home_nereden
                st.session_state.nereye = st.session_state.home_nereye
                st.session_state.gidis_tarihi = st.session_state.home_tarih
                st.session_state.yolcu_sayisi = st.session_state.home_yolcu
                st.session_state.yolculuk_tipi = "Gidiş - Dönüş" if yolculuk_tipi == T[dil]["rad_yon"][1] else "Tek Yön"

                if yolculuk_tipi == T[dil]["rad_yon"][1]:
                    st.session_state.donus_tarihi = st.session_state.home_donus

                st.session_state.secilen_sefer = None
                st.session_state.yeni_arama = True

                with st.spinner("Seferler aranıyor..."):
                    time.sleep(0.5)
                st.switch_page("pages/seferSecim.py")

# ==========================================
# 📊 VERİTABANI ENTEGRASYONU: İSTATİSTİKLER
# ==========================================
sefer_sayisi_df = get_data("SELECT COUNT(*) as count FROM seferler")
sefer_sayisi = sefer_sayisi_df.iloc[0]["count"] if not sefer_sayisi_df.empty else 0

st.markdown(
    f"""<div class="stats-bar"><div>🟢 <span>{sefer_sayisi}</span> {T[dil]['stat_1']}</div><div>👥 <span>%85</span> {T[dil]['stat_2']}</div><div>⏱️ <span>%99</span> {T[dil]['stat_3']}</div><div>🛡️ <span>1.2M+</span> {T[dil]['stat_4']}</div></div>""",
    unsafe_allow_html=True)

col_rotalar, col_kampanyalar = st.columns([5.5, 4.5], gap="large")
with col_rotalar:
    st.markdown(f"<h3 style='color:#111;'>{T[dil]['pop_rot']}</h3>", unsafe_allow_html=True)
    r1, r2 = st.columns(2)
    with r1:
        st.button("Ankara ➔ İstanbul", on_click=rota_sec, args=("Ankara", "İstanbul"), use_container_width=True)
        st.button("İstanbul ➔ Eskişehir", on_click=rota_sec, args=("İstanbul", "Eskişehir"), use_container_width=True)
    with r2:
        st.button("Konya ➔ Ankara", on_click=rota_sec, args=("Konya", "Ankara"), use_container_width=True)
        st.button("Ankara ➔ Sivas", on_click=rota_sec, args=("Ankara", "Sivas"), use_container_width=True)

# ==========================================
# 🎁 VERİTABANI ENTEGRASYONU: KAMPANYALAR
# ==========================================
with col_kampanyalar:
    st.markdown(f"<h3 style='color:#111;'>{T[dil]['kam_bas']}</h3>", unsafe_allow_html=True)

    df_kampanyalar = get_data("SELECT * FROM kampanyalar WHERE durum = 'Aktif' LIMIT 2")

    if not df_kampanyalar.empty:
        kampanya_isimleri = df_kampanyalar["ad"].tolist()
        tabs = st.tabs(kampanya_isimleri)
        for i, tab in enumerate(tabs):
            with tab:
                row = df_kampanyalar.iloc[i]
                sembol = "%" if row["tip"] == "Yüzde (%)" else "₺"
                st.info(
                    f"**{row['ad']}** kampanyası ile {int(row['deger'])}{sembol} indirim kazanın! Kupon Kodu: `{row['kod']}`")
    else:
        st.write("Şu an aktif bir kampanya bulunmamaktadır.")

st.markdown(
    "<br><hr style='border-color: #ddd;'><div style='text-align: center; color: #888; margin-top: 20px;'>© 2026 TCDD - Hızlı Tren Biletleme Sistemi (HTBS).</div>",
    unsafe_allow_html=True)