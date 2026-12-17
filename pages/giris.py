import streamlit as st
import time
import pandas as pd
from datetime import date
from guvenlik import dogrula, hashle, ozet_mi
from database import get_data, execute_query

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="HTBS | Üye Girişi", page_icon="🔐", layout="wide", initial_sidebar_state="collapsed")

# --- SESSION STATE (OTURUM YÖNETİMİ) ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "current_user" not in st.session_state:
    st.session_state.current_user = None

# --- CSS: MODERN EKRAN TASARIMI ---
st.markdown("""
<style>
[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"] { display: none !important; }
.stApp { background-color: #f4f6f9; }

/* Ana Kart Yerleşimi */
div[data-testid="stVerticalBlockBorderWrapper"]:nth-of-type(1) {
    background-color: #ffffff !important; border-radius: 16px !important; padding: 10px !important;
    box-shadow: 0 10px 40px rgba(0,0,0,0.08) !important; border: 1px solid #eaeaea !important; 
    max-width: 900px !important; margin: 0 auto !important;
}

.info-panel { 
    background: linear-gradient(135deg, #1a237e 0%, #0d47a1 100%); 
    border-radius: 12px; padding: 30px 20px; color: white; height: 100%; 
    display: flex; flex-direction: column; justify-content: center; 
}

.stButton>button[kind="primary"] { 
    background-color: #d32f2f !important; color: white !important; 
    font-size: 16px !important; font-weight: bold !important; 
    border-radius: 8px !important; height: 45px !important; width: 100%; 
}

.stTextInput label { color: #333 !important; font-weight: 600 !important; }
</style>
""", unsafe_allow_html=True)

# --- ÜST BAR ---
st.markdown("<br>", unsafe_allow_html=True)
st.page_link("anaSayfa.py", label="Ana Sayfaya Dön", icon="⬅️")

# --- ANA GİRİŞ KARTI ---
with st.container(border=True):
    col_info, col_form = st.columns([0.35, 0.65], gap="large")

    with col_info:
        st.markdown("""
        <div class="info-panel">
            <h1 style="font-size: 32px; margin: 0;">🚄</h1>
            <h3 style="margin-top: 10px; color: white;">HTBS'ye Hoş Geldiniz</h3>
            <p style="color: #e0e0e0; font-size: 14px; line-height: 1.4;">Hızlı tren biletinizi almanın en güvenli ve kolay yolu.</p>
            <ul style="list-style-type: none; padding: 0; color: #f4f6f9; line-height: 1.8; font-size: 13px;">
                <li>✅ <b>Kayıtlı Profil:</b> Hızlı biletleme.</li>
                <li>✅ <b>Biletlerim:</b> Kolay yönetim.</li>
                <li>✅ <b>Kampanyalar:</b> Özel indirimler.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with col_form:
        st.markdown("<h3 style='color: #111; margin-bottom: 10px;'>Hesabınıza Erişin</h3>", unsafe_allow_html=True)
        tab_giris, tab_kayit = st.tabs(["🔑 Giriş Yap", "📝 Ücretsiz Kayıt Ol"])

        # ==========================================
        # 🔑 GİRİŞ YAP SEKİMESİ
        # ==========================================
        with tab_giris:
            # T.C. Sınırlaması eklendi
            tc_giris = st.text_input("T.C. Kimlik No", max_chars=11, placeholder="11 Haneli T.C. Numaranız",
                                     key="login_tc")
            sifre_giris = st.text_input("Şifreniz", type="password", placeholder="••••••••", key="login_pass")

            if st.button("GİRİŞ YAP", type="primary"):
                if not tc_giris.isdigit() or len(tc_giris) != 11:
                    st.error("⚠️ Lütfen geçerli bir 11 haneli T.C. Kimlik numarası giriniz.")
                elif not sifre_giris:
                    st.error("⚠️ Lütfen şifrenizi giriniz.")
                else:
                    # Veritabanı sorgusu
                    query = "SELECT * FROM kullanicilar WHERE tc_kimlik = :tc"
                    user_data = get_data(query, {"tc": tc_giris})

                    if not user_data.empty and dogrula(sifre_giris, user_data.iloc[0]["sifre"]):
                        if str(user_data.iloc[0].get("durum")) == "Banli":
                            st.error("❌ Hesabınız engellenmiştir.")
                            st.stop()
                        user_info = user_data.iloc[0].to_dict()
                        eski = user_info.pop('sifre', None)
                        if eski and not ozet_mi(eski):
                            execute_query("UPDATE kullanicilar SET sifre = :s WHERE tc_kimlik = :tc",
                                          {"s": hashle(sifre_giris), "tc": tc_giris})

                        # KeyError: 'ad' hatasına karşı güvenli çekim
                        isim = user_info.get('ad') or user_info.get('ad_soyad') or "Kullanıcı"

                        st.success(f"✅ Hoş geldin, {isim}!")
                        st.session_state.logged_in = True
                        st.session_state.current_user = user_info
                        time.sleep(1)

                        # Admin / Kullanıcı Yönlendirmesi
                        if str(user_info.get('rol')).lower() == 'admin':
                            st.switch_page("pages/admin.py")
                        else:
                            st.switch_page("anaSayfa.py")
                    else:
                        st.error("❌ T.C. Kimlik No veya şifre hatalı!")

        # ==========================================
        # 📝 KAYIT OL SEKİMESİ
        # ==========================================
        with tab_kayit:
            k_col1, k_col2 = st.columns(2)
            with k_col1:
                yeni_ad = st.text_input("Adınız", placeholder="Ad")
            with k_col2:
                yeni_soyad = st.text_input("Soyadınız", placeholder="Soyad")

            yeni_tc = st.text_input("T.C. Kimlik No (11 Hane)", max_chars=11, key="reg_tc")
            yeni_mail = st.text_input("E-posta Adresi", key="reg_mail")

            s_col1, s_col2 = st.columns(2)
            with s_col1:
                yeni_sifre = st.text_input("Şifre", type="password", key="reg_p1")
            with s_col2:
                yeni_sifre_tekrar = st.text_input("Şifre Tekrar", type="password", key="reg_p2")

            kabul = st.checkbox("Üyelik sözleşmesini ve KVKK metnini onaylıyorum.")

            if st.button("HESAP OLUŞTUR", type="primary"):
                if not yeni_ad or not yeni_soyad or len(yeni_tc) != 11 or not yeni_tc.isdigit():
                    st.warning("⚠️ Lütfen bilgileri eksiksiz ve 11 haneli T.C. olacak şekilde giriniz.")
                elif len(yeni_sifre) < 8:
                    st.error("❌ Şifre en az 8 karakter olmalıdır.")
                elif yeni_sifre != yeni_sifre_tekrar:
                    st.error("❌ Şifreler birbiriyle eşleşmiyor.")
                elif not kabul:
                    st.error("⚠️ Devam etmek için sözleşmeyi onaylamalısınız.")
                else:
                    # Mevcut kayıt kontrolü
                    exists = get_data("SELECT tc_kimlik FROM kullanicilar WHERE tc_kimlik = :tc", {"tc": yeni_tc})

                    if not exists.empty:
                        st.error("⚠️ Bu T.C. Kimlik numarası zaten sisteme kayıtlı!")
                    else:
                        try:
                            # Kayıt sorgusu
                            execute_query("""
                                          INSERT INTO kullanicilar (tc_kimlik, ad, soyad, email, sifre, rol)
                                          VALUES (:tc, :ad, :soyad, :mail, :pw, 'Kullanıcı')
                                          """, {
                                              "tc": yeni_tc, "ad": yeni_ad, "soyad": yeni_soyad,
                                              "mail": yeni_mail, "pw": hashle(yeni_sifre)
                                          })
                            st.success("🎉 Kayıt başarılı! Giriş sekmesine geçebilirsiniz.")
                            time.sleep(1.5)
                            st.rerun()
                        except Exception as e:
                            st.error(f"Kayıt sırasında bir hata oluştu: {e}")

st.markdown(
    "<div style='text-align: center; color: #888; margin-top: 30px; font-size: 13px;'>© 2026 HTBS Güvenli Giriş Altyapısı</div>",
    unsafe_allow_html=True)