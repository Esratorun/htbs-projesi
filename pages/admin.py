import streamlit as st
import pandas as pd
import time
from guvenlik import dogrula
from database import get_data, execute_query

st.set_page_config(page_title="HTBS | Admin Paneli", page_icon="🔐", layout="wide", initial_sidebar_state="expanded")

# --- PROFESYONEL KURUMSAL BUTON VE MENÜ CSS ---
st.markdown("""
<style>
    [data-testid="stSidebarNav"] { display: none !important; }
    [data-testid="collapsedControl"] { display: none !important; }
    [data-testid="stSidebar"] { background-color: #ffffff !important; border-right: 1px solid #f0f0f0; }
    .stButton { margin-bottom: -12px !important; }
    .stButton > button { width: 100% !important; background-color: transparent !important; color: #444444 !important; border: none !important; padding: 8px 12px !important; text-align: left !important; font-size: 15px !important; font-weight: 500 !important; border-radius: 6px !important; transition: all 0.2s ease !important; display: flex !important; align-items: center !important; }
    .stButton > button:hover { background-color: #f1f3f5 !important; color: #1a237e !important; }
    .active-btn > div > button { background-color: #e8efff !important; color: #1a237e !important; font-weight: 700 !important; border-left: 4px solid #1a237e !important; border-radius: 4px 6px 6px 4px !important; }
    .sidebar-logo { padding: 10px 0px 20px 12px; margin-bottom: 10px; }
    .stApp { background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%); background-attachment: fixed; }
    .login-card { background: rgba(255, 255, 255, 0.05); backdrop-filter: blur(15px); padding: 3.5rem; border-radius: 24px; text-align: center; margin-top: 15vh; border: 1px solid rgba(255,255,255,0.1); box-shadow: 0 10px 30px rgba(0,0,0,0.5); }
    .login-header { color: #ffffff; font-weight: 800; font-size: 34px; }
    .stTextInput label { color: white !important; }
</style>
""", unsafe_allow_html=True)

# Panelleri İçeri Aktar
try:
    from admin_panel import dashboard, seferler, biletYonetimi, ayarlar, kullanicilar, kampanyalar, mesajlar
except ImportError as e:
    st.error(f"🚨 MODÜL HATASI: {e} - İlgili dosya admin_panel klasöründe bulunamadı.")
    st.stop()

# Durum Yönetimi
if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False
if "admin_page" not in st.session_state:
    st.session_state.admin_page = "Ana Sayfa"

# --- GİRİŞ KONTROLÜ ---
if not st.session_state.admin_logged_in:
    st.markdown("<style>[data-testid='stSidebar'] { display: none !important; }</style>", unsafe_allow_html=True)
    col_left, col_mid, col_right = st.columns([1, 1.2, 1])
    with col_mid:
        st.markdown(
            '<div class="login-card"><div style="font-size: 60px;">👑</div><div class="login-header">HTBS Yönetim</div></div>',
            unsafe_allow_html=True)
        with st.form("admin_login"):
            user_email = st.text_input("E-Posta Adresi", placeholder="admin@htbs.com")
            pw = st.text_input("Şifre", type="password", placeholder="••••••••")
            if st.form_submit_button("Sisteme Giriş Yap ➔"):
                query = "SELECT * FROM kullanicilar WHERE email = :email AND rol = 'Admin'"
                admin_check = get_data(query, {"email": user_email})
                admin_check = admin_check[admin_check["sifre"].map(lambda s: dogrula(pw, s))] if not admin_check.empty else admin_check
                if not admin_check.empty and "durum" in admin_check:
                    admin_check = admin_check[admin_check["durum"] != "Banli"]
                if not admin_check.empty:
                    st.session_state.admin_logged_in = True
                    st.rerun()
                else:
                    st.error("❌ Bilgiler Hatalı!")
    st.stop()

# --- GİRİŞ YAPILDIKTAN SONRAKİ MENÜ ---
st.markdown(
    "<style>.stApp { background-color: #fdfdfd !important; background-image: none !important; } [data-testid='stSidebar'] { display: block !important; }</style>",
    unsafe_allow_html=True)

with st.sidebar:
    st.markdown(
        '<div class="sidebar-logo"><h2 style="color: #1a237e; margin:0; font-size: 22px;">🚄 HTBS PANEL</h2></div>',
        unsafe_allow_html=True)


    def nav_item(label, icon, page_key):
        is_active = st.session_state.admin_page == page_key
        mode = "active-btn" if is_active else ""
        st.markdown(f'<div class="{mode}">', unsafe_allow_html=True)
        if st.button(f"{icon} &nbsp;&nbsp; {label}", key=f"btn_{page_key}"):
            st.session_state.admin_page = page_key
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)


    nav_item("Ana Sayfa", "🏠", "Ana Sayfa")
    nav_item("Sefer Yönetimi", "🚆", "Sefer Yönetimi")
    nav_item("Bilet Yönetimi", "🎫", "Bilet Yönetimi")
    nav_item("Kampanyalar", "🎁", "Kampanyalar")
    nav_item("Mesajlar", "✉️", "Mesajlar")
    nav_item("Engelsiz Talepler", "♿", "Engelsiz Talepler")
    nav_item("Kullanıcılar", "👤", "Kullanıcılar")
    nav_item("Ayarlar", "⚙️", "Ayarlar")

    st.markdown("<br><br><br>", unsafe_allow_html=True)
    if st.button("🚪 Güvenli Çıkış", use_container_width=True):
        st.session_state.admin_logged_in = False
        st.session_state.admin_page = "Ana Sayfa"
        st.rerun()

# --- YENİ SAYFA: ENGELSİZ TALEPLER ---
if st.session_state.admin_page == "Engelsiz Talepler":
    st.subheader("♿ Engelsiz Ulaşım Talepleri Yönetimi")
    st.markdown("İstasyon desteği ve refakat isteyen yolcuların taleplerini buradan yönetin.")

    talepler_df = get_data("SELECT * FROM yardim_talepleri ORDER BY id DESC")

    if talepler_df.empty:
        st.info("🎉 Şu an bekleyen bir yardım talebi bulunmamaktadır.")
    else:
        for index, row in talepler_df.iterrows():
            durum = str(row['durum'])
            emoji = "⏳" if "Bekliyor" in durum else "✅" if "Tamamlandı" in durum else "⚙️" if "Hazırlık" in durum else "❌"

            with st.expander(f"{emoji} Talep ID: #{row['id']} | PNR: {row['pnr']} | İstasyon: {row['istasyon']}"):
                c1, c2 = st.columns([2, 1])

                with c1:
                    st.write(f"**Talep Edilen Destek(ler):** {row['destek_tipleri']}")
                    st.write(f"**Yolcu Ek Notu:** {row['ek_not'] if row['ek_not'] else 'Belirtilmedi.'}")

                    # 🚀 ÇÖZÜM BURADA: str() fonksiyonu eklendi!
                    st.write(f"**Oluşturulma:** {str(row['tarih'])[:16]}")

                    st.markdown(f"**Mevcut Durum:** `{durum}`")

                with c2:
                    yeni_durum = st.selectbox(
                        "Durumu Güncelle",
                        ["Bekliyor ⏳", "Hazırlık Yapıldı ⚙️", "Tamamlandı ✅", "İptal Edildi ❌"],
                        index=["Bekliyor", "Hazırlık", "Tamamlandı", "İptal"].index(durum.split()[0]) if durum.split()[
                                                                                                             0] in [
                                                                                                             "Bekliyor",
                                                                                                             "Hazırlık",
                                                                                                             "Tamamlandı",
                                                                                                             "İptal"] else 0,
                        key=f"durum_sec_{row['id']}"
                    )

                    if st.button("Kaydet", key=f"btn_kaydet_{row['id']}", type="primary", use_container_width=True):
                        execute_query("UPDATE yardim_talepleri SET durum = :durum WHERE id = :id",
                                      {"durum": yeni_durum, "id": int(row['id'])})
                        st.success("Durum Güncellendi!")
                        time.sleep(1)
                        st.rerun()

# Diğer Sayfaların Yönlendirmesi
elif st.session_state.admin_page == "Ana Sayfa":
    dashboard.goster()
elif st.session_state.admin_page == "Sefer Yönetimi":
    seferler.goster()
elif st.session_state.admin_page == "Bilet Yönetimi":
    biletYonetimi.goster()
elif st.session_state.admin_page == "Kampanyalar":
    kampanyalar.goster()
elif st.session_state.admin_page == "Mesajlar":
    mesajlar.goster()
elif st.session_state.admin_page == "Kullanıcılar":
    kullanicilar.goster()
elif st.session_state.admin_page == "Ayarlar":
    ayarlar.goster()