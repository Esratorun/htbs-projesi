from html import escape
import streamlit as st
import time

from components import menu_olustur
from database import get_data
from datetime import date, datetime

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="HTBS | Sefer Seçimi", page_icon="🎫", layout="wide", initial_sidebar_state="collapsed")

# --- CSS ---
st.markdown("""
<style>
[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"] { display: none !important; }
.stApp { background-color: #f4f6f9; color: #333333; }
div[data-testid="stPageLink-NavLink"] { background-color: transparent !important; color: #555 !important; font-weight: bold; text-decoration: none; font-size: 16px; padding: 0; }
div[data-testid="stPageLink-NavLink"]:hover { color: #d32f2f !important; }
.search-panel { background-color: white; padding: 15px 25px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); margin-bottom: 20px; border: 1px solid #eaeaea; }
.train-card { background-color: white; border: 1px solid #e0e0e0; border-radius: 12px; padding: 20px; margin-bottom: 15px; transition: 0.3s; display: flex; flex-direction: column; justify-content: center; box-shadow: 0 2px 8px rgba(0,0,0,0.02);}
.train-card:hover { border-color: #0d47a1; box-shadow: 0 6px 15px rgba(13,71,161,0.1); transform: translateY(-2px); }
.time-text { font-size: 26px; font-weight: 900; color: #111; }
.city-text { font-size: 14px; color: #666; font-weight: bold; }
.duration-box { text-align: center; color: #888; font-size: 13px; border-bottom: 2px dotted #ccc; margin: 10px 0; padding-bottom: 5px; }
.price-text { font-size: 28px; font-weight: 900; color: #d32f2f; text-align: right; }
.badge-type { background-color: #e3f2fd; color: #0d47a1; padding: 4px 10px; border-radius: 6px; font-size: 12px; font-weight: bold; }
.badge-occupancy { font-size: 12px; font-weight: bold; padding: 4px 10px; border-radius: 6px; margin-left: 10px; }
.occ-high { background-color: #ffebee; color: #c62828; } 
.occ-low { background-color: #e8f5e9; color: #2e7d32; } 

/* 🚀 ÖZET KUTUSU: METİNLERİ SİYAH YAPILDI */
.summary-box { 
    background-color: #e8f5e9; 
    color: #111111; 
    padding: 20px; 
    border-radius: 12px; 
    box-shadow: 0 4px 12px rgba(0,0,0,0.08); 
    margin-bottom: 25px; 
    border: 2px solid #a5d6a7; 
}
</style>
""", unsafe_allow_html=True)

# --- SESSION STATE ---
if "nereden" not in st.session_state: st.session_state.nereden = "Ankara"
if "nereye" not in st.session_state: st.session_state.nereye = "İstanbul"
if "gidis_tarihi" not in st.session_state: st.session_state.gidis_tarihi = date.today()
if "donus_tarihi" not in st.session_state: st.session_state.donus_tarihi = date.today()
if "yolcu_sayisi" not in st.session_state: st.session_state.yolcu_sayisi = 1
if "yolculuk_tipi" not in st.session_state: st.session_state.yolculuk_tipi = "Tek Yön"

# 🚀 ÇİFT YÖN SEFER HAFIZALARI
if "secilen_sefer_gidis" not in st.session_state: st.session_state.secilen_sefer_gidis = None
if "secilen_sefer_donus" not in st.session_state: st.session_state.secilen_sefer_donus = None

if st.session_state.get("yeni_arama", False):
    st.session_state.secilen_sefer_gidis = None
    st.session_state.secilen_sefer_donus = None
    st.session_state.yeni_arama = False


menu_olustur()
st.markdown("""<div style="margin-bottom: 15px;"><label for="menu-toggle" style="font-size: 26px; cursor: pointer; color: #111;">☰ Menü</label></div>""", unsafe_allow_html=True)
# --- SEÇİM ÖZETİ VE İLERLEME KONTROLÜ ---
is_gidis_donus = st.session_state.yolculuk_tipi == "Gidiş - Dönüş"

gidis_sefer = st.session_state.secilen_sefer_gidis
donus_sefer = st.session_state.secilen_sefer_donus

gidis_hazir = gidis_sefer is not None
donus_hazir = donus_sefer is not None if is_gidis_donus else True
ikisi_de_hazir = gidis_hazir and donus_hazir

if gidis_hazir or donus_hazir:
    st.markdown("<div class='summary-box'>", unsafe_allow_html=True)

    toplam_fiyat = 0
    if gidis_hazir:
        toplam_fiyat += gidis_sefer['fiyat']
        # color: #111 (Siyah) yapıldı
        st.markdown(
            f"<h4 style='margin:0; color:#111;'>🔵 Gidiş: {escape(str(gidis_sefer['kalkis']))} - {escape(str(gidis_sefer['varis']))} ({escape(str(gidis_sefer['saat']))})</h4>",
            unsafe_allow_html=True)

    if is_gidis_donus and donus_hazir:
        toplam_fiyat += donus_sefer['fiyat']
        # color: #111 (Siyah) yapıldı
        st.markdown(
            f"<h4 style='margin-top:10px; color:#111;'>🔴 Dönüş: {escape(str(donus_sefer['kalkis']))} - {escape(str(donus_sefer['varis']))} ({escape(str(donus_sefer['saat']))})</h4>",
            unsafe_allow_html=True)

    toplam_fiyat = toplam_fiyat * st.session_state.yolcu_sayisi

    indirimli_fiyat = toplam_fiyat
    indirim_metni = ""
    if is_gidis_donus and ikisi_de_hazir:
        indirimli_fiyat = int(toplam_fiyat * 0.85)
        indirim_metni = "<span style='color:#2e7d32; font-weight:bold;'>(%15 Gidiş-Dönüş İndirimi)</span>"

    # Ödenecek tutar yazısı siyah, fiyat vurgusu kırmızı yapıldı
    st.markdown(
        f"<p style='margin:10px 0 0 0; font-size:18px; color:#111;'>👤 {st.session_state.yolcu_sayisi} Yolcu | 💰 Ödenecek Tutar: <b style='color:#d32f2f; font-size:20px;'>{indirimli_fiyat} TL</b> {indirim_metni}</p>",
        unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    c_bos, c_btn = st.columns([3, 1])
    with c_btn:
        if st.button("💺 KOLTUK SEÇİMİNE GEÇ ➔", type="primary", use_container_width=True, disabled=not ikisi_de_hazir):
            st.session_state.final_sefer_fiyati = indirimli_fiyat
            st.switch_page("pages/koltukSecim.py")

    if is_gidis_donus and not ikisi_de_hazir:
        st.warning("⚠️ Lütfen devam etmek için hem Gidiş hem de Dönüş seferini seçiniz.")

    st.markdown("<hr style='border-color: #ddd;'>", unsafe_allow_html=True)

# ==========================================
# 🚀 YÖN SEÇİMİ (GİDİŞ Mİ DÖNÜŞ MÜ LİSTELENECEK?)
# ==========================================
aktif_yon = "Gidiş"
if is_gidis_donus:
    yon_secimi = st.radio("Listelenecek Sefer Yönü", ["➡️ Gidiş Seferleri", "⬅️ Dönüş Seferleri"], horizontal=True)
    if "Dönüş" in yon_secimi:
        aktif_yon = "Dönüş"

# Sorgu Değişkenleri
if aktif_yon == "Gidiş":
    kalkis_param = st.session_state.nereden
    varis_param = st.session_state.nereye
    tarih_param = st.session_state.gidis_tarihi.strftime('%Y-%m-%d')
else:
    kalkis_param = st.session_state.nereye
    varis_param = st.session_state.nereden
    tarih_param = st.session_state.donus_tarihi.strftime('%Y-%m-%d')

sorgu = "SELECT * FROM seferler WHERE kalkis ILIKE :k AND varis ILIKE :v AND tarih = :t ORDER BY saat ASC"
seferler_db_df = get_data(sorgu, {"k": kalkis_param, "v": varis_param, "t": tarih_param})
seferler_db = seferler_db_df.to_dict('records') if not seferler_db_df.empty else []

# --- EKRAN BÖLÜMÜ ---
col_filtre, col_liste = st.columns([1, 3], gap="large")

with col_filtre:
    st.markdown("#### ⚙️ Filtreler")
    st.markdown("**🕐 Kalkış Saati**")
    f_sabah = st.checkbox("🌅 Sabah (06:00 - 12:00)", value=True, key=f"f1_{aktif_yon}")
    f_ogle = st.checkbox("☀️ Öğle (12:00 - 18:00)", value=True, key=f"f2_{aktif_yon}")
    f_aksam = st.checkbox("🌙 Akşam & Gece", value=True, key=f"f3_{aktif_yon}")

    st.markdown("<br>**🚆 Tren Tipi**", unsafe_allow_html=True)
    f_ekspres = st.checkbox("YHT Ekspres", value=True, key=f"f_ekspres_{aktif_yon}")
    f_standart = st.checkbox("Standart / Bölgesel", value=True, key=f"f_standart_{aktif_yon}")

    st.markdown("<br>**💰 Maksimum Fiyat**", unsafe_allow_html=True)
    f_fiyat = st.slider("Fiyat (TL)", min_value=100, max_value=1500, value=1500, step=50, key=f"f4_{aktif_yon}",
                        label_visibility="collapsed")

with col_liste:
    st.markdown(f"#### 🚄 {kalkis_param} ➔ {varis_param} Seferleri ({aktif_yon})")

    gosterilen_sefer_sayisi = 0

    for sefer in seferler_db:
        if sefer["fiyat"] > f_fiyat: continue

        tren_tipi_goster = False
        tip_str = str(sefer.get("tren_tipi", "")).lower()

        if f_ekspres and "ekspres" in tip_str:
            tren_tipi_goster = True
        if f_standart and ("standart" in tip_str or "mavi" in tip_str or "bölgesel" in tip_str or "turistik" in tip_str):
            tren_tipi_goster = True

        if not tren_tipi_goster and (f_ekspres or f_standart):
            continue

        saat_str = str(sefer.get("saat", "12:00"))
        try:
            saat_int = int(saat_str.split(":")[0])
        except:
            saat_int = 12

        saat_uygun = False
        if f_sabah and (6 <= saat_int < 12): saat_uygun = True
        if f_ogle and (12 <= saat_int < 18): saat_uygun = True
        if f_aksam and (saat_int >= 18 or saat_int < 6): saat_uygun = True

        if not saat_uygun and (f_sabah or f_ogle or f_aksam): continue

        gosterilen_sefer_sayisi += 1

        kapasite = sefer.get("kapasite", 400)
        satilan = sefer.get("satilan", 0)
        kalan_koltuk = max(0, kapasite - satilan)
        doluluk_yuzde = int((satilan / kapasite) * 100) if kapasite > 0 else 0
        occ_class = "occ-high" if doluluk_yuzde > 80 else "occ-low"
        occ_text = "🔥 Neredeyse Dolu" if doluluk_yuzde > 80 else "🟢 Müsait"

        with st.container():
            st.markdown("<div class='train-card'>", unsafe_allow_html=True)
            c_saat, c_sure, c_detay, c_fiyat = st.columns([1.5, 2, 2, 1.5], vertical_alignment="center")

            with c_saat:
                st.markdown(f"<div class='time-text'>{escape(str(sefer['saat']))}</div>", unsafe_allow_html=True)
                st.markdown(f"<div class='city-text'>{escape(str(sefer['kalkis']))}</div>", unsafe_allow_html=True)
            with c_sure:
                st.markdown(f"<div class='duration-box'>🚆 Sefer No: <b>#{escape(str(sefer['sefer_id']))}</b></div>",
                            unsafe_allow_html=True)
            with c_detay:
                st.markdown(
                    f"<span class='badge-type'>🚆 {escape(str(sefer['tren_tipi']))}</span> <span class='badge-occupancy {occ_class}'>{occ_text} (%{doluluk_yuzde})</span>",
                    unsafe_allow_html=True)
                st.caption(f"💺 Kalan Koltuk: **{kalan_koltuk}**")
            with c_fiyat:
                st.markdown(f"<div class='price-text'>{escape(str(sefer['fiyat']))} ₺</div>", unsafe_allow_html=True)

                if aktif_yon == "Gidiş":
                    is_selected = st.session_state.secilen_sefer_gidis and st.session_state.secilen_sefer_gidis['sefer_id'] == sefer['sefer_id']
                else:
                    is_selected = st.session_state.secilen_sefer_donus and st.session_state.secilen_sefer_donus['sefer_id'] == sefer['sefer_id']

                btn_text = "✅ SEÇİLDİ" if is_selected else "BİLETİ SEÇ"
                btn_type = "secondary" if is_selected else "primary"

                if st.button(btn_text, key=f"sec_{aktif_yon}_{sefer['sefer_id']}", type=btn_type, use_container_width=True):
                    if aktif_yon == "Gidiş":
                        st.session_state.secilen_sefer_gidis = sefer
                    else:
                        st.session_state.secilen_sefer_donus = sefer
                    st.rerun()

            st.markdown("</div>", unsafe_allow_html=True)

    if gosterilen_sefer_sayisi == 0:
        st.warning("⚠️ Aradığınız kriterlerde sefer bulunamadı.")