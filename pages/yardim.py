import streamlit as st
import time

from components import menu_olustur

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="HTBS | Çözüm Merkezi", page_icon="🎧", layout="wide", initial_sidebar_state="collapsed")

menu_olustur()
st.markdown("""<div style="margin-bottom: 15px;"><label for="menu-toggle" style="font-size: 26px; cursor: pointer; color: #111;">☰ Menü</label></div>""", unsafe_allow_html=True)
# --- CSS GÜNCELLEMESİ (HTML MENÜ KALDIRILDI) ---
st.markdown("""
<style>
.stApp { background-color: #f4f6f9; color: #333333; }

/* Streamlit Yan Menüsünü (Sidebar) Güzelleştirme */
[data-testid="stSidebar"] { background-color: #ffffff; border-right: 1px solid #ddd; }
[data-testid="stSidebarNav"] { display: none; } /* Orijinal kötü menüyü gizle */

.help-hero { background-color: #0d47a1; color: white; padding: 40px 20px; border-radius: 12px; text-align: center; margin-bottom: 20px; }
.help-title { font-size: 32px; font-weight: bold; margin-bottom: 10px; }
.contact-card { background-color: white; border: 1px solid #eee; padding: 20px; border-radius: 12px; text-align: center; box-shadow: 0 2px 8px rgba(0,0,0,0.05); height: 100%;}
.status-bar { background-color: #e8f5e9; color: #2e7d32; padding: 10px; border-radius: 8px; font-weight: bold; text-align: center; margin-bottom: 20px; border: 1px solid #c8e6c9; }

/* Kategori Radyo Butonu Tasarımı */
div[role="radiogroup"] > label { padding: 10px; border-bottom: 1px solid #f0f0f0; cursor: pointer; }
div[role="radiogroup"] > label:hover { background-color: #f8f9fa; color: #0d47a1; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 🛡️ GÜVENLİ YAN MENÜ VE GİRİŞ KONTROLÜ
# ==========================================
user = st.session_state.get("current_user")
kullanici_giris_yapti_mi = st.session_state.get("logged_in", False) and (user is not None)

with st.sidebar:
    st.markdown("### 🚄 HTBS Menü")

    # Kullanıcı gerçekten giriş yapmışsa ve verisi varsa:
    if kullanici_giris_yapti_mi:
        ad = "Yolcumuz"
        if isinstance(user, dict):
            ad = user.get("ad_soyad", user.get("ad", "Yolcumuz"))
        elif hasattr(user, "ad_soyad"):
            ad = getattr(user, "ad_soyad")

        st.success(f"👤 Hoş geldin,\n{ad}")
        st.page_link("pages/biletlerim.py", label="🧾 Biletlerim / Profil", icon="🎫")
    else:
        st.page_link("pages/giris.py", label="👤 Üye Girişi", icon="🔑")

    st.markdown("---")
    st.page_link("anaSayfa.py", label="🎫 Yeni Bilet Al", icon="🚄")
    st.page_link("pages/istasyonlar.py", label="🚉 İstasyonlar", icon="📍")
    st.page_link("pages/iletisim.py", label="📞 İletişim", icon="✉️")



# --- 1. HERO VE AKILLI ARAMA ALANI ---
st.markdown("""
<div class="help-hero">
    <div class="help-title">Size nasıl yardımcı olabiliriz?</div>
    <p style="font-size: 16px; color: #bbdefb;">Bilet işlemleri, iptal/iade veya hesabınızla ilgili aradığınız her şey burada.</p>
</div>
""", unsafe_allow_html=True)

arama_sorgusu = st.text_input("🔍 Sorununuzu buraya yazın...",
                              placeholder="Örn: Bilet iptali, şifre unuttum, bagaj hakkı...",
                              label_visibility="collapsed")
st.markdown("<br>", unsafe_allow_html=True)

# --- SSS VERİTABANI ---
sss_verileri = [
    {"kategori": "Bilet İşlemleri", "soru": "Biletimi nasıl iptal edebilirim?",
     "cevap": "Biletlerinizi sefer saatinden 15 dakika öncesine kadar 'Biletlerim' menüsünden iptal edebilirsiniz."},
    {"kategori": "Bilet İşlemleri", "soru": "Sefer saatini değiştirebilir miyim?",
     "cevap": "Evet, sefer saatine 30 dakika kalana kadar ücretsiz değişiklik yapabilirsiniz."},
    {"kategori": "Hesap İşlemleri", "soru": "Şifremi unuttum, ne yapmalıyım?",
     "cevap": "'Şifremi Unuttum' butonuna tıklayarak şifrenizi sıfırlayabilirsiniz."},
    {"kategori": "Ödeme & İade", "soru": "Ödeme yaparken hata alıyorum.",
     "cevap": "Kredi kartınızın internet alışverişlerine açık olduğundan emin olun."},
    {"kategori": "Sefer Bilgileri", "soru": "Trenlerde bagaj hakkı ne kadar?",
     "cevap": "1 adet el bagajı ve 1 adet orta boy valiz ücretsizdir."},
    {"kategori": "Sefer Bilgileri", "soru": "Evcil hayvanımla seyahat edebilir miyim?",
     "cevap": "Aşı karnesi şartıyla küçük evcil hayvanlarınızla seyahat edebilirsiniz."}
]

# --- 2. KATEGORİLER VE SORULAR ---
col_kategori, col_sorular = st.columns([1, 2.5], gap="large")

with col_kategori:
    st.markdown("#### 📂 Kategoriler")
    kategori_secenekleri = ["🔥 Tüm Sorular", "🎫 Bilet İşlemleri", "👤 Hesap İşlemleri", "💳 Ödeme & İade",
                            "🚆 Sefer Bilgileri"]

    with st.container(border=True):
        secilen_menu = st.radio("Kategori Seçin", kategori_secenekleri, label_visibility="collapsed")

        aktif_kategori = "Tümü"
        if "Bilet" in secilen_menu:
            aktif_kategori = "Bilet İşlemleri"
        elif "Hesap" in secilen_menu:
            aktif_kategori = "Hesap İşlemleri"
        elif "Ödeme" in secilen_menu:
            aktif_kategori = "Ödeme & İade"
        elif "Sefer" in secilen_menu:
            aktif_kategori = "Sefer Bilgileri"

with col_sorular:
    st.markdown("#### 💡 Sık Sorulan Sorular")
    gosterilecek_sorular = []

    for sss in sss_verileri:
        kategori_uygun = (aktif_kategori == "Tümü") or (sss["kategori"] == aktif_kategori)
        arama_uygun = (arama_sorgusu.lower() in sss["soru"].lower() or arama_sorgusu.lower() in sss["cevap"].lower())

        if kategori_uygun and (arama_uygun if arama_sorgusu else True):
            gosterilecek_sorular.append(sss)

    if not gosterilecek_sorular:
        st.warning("Aramanıza ve seçtiğiniz kategoriye uygun bir sonuç bulunamadı.")
    else:
        for sss in gosterilecek_sorular:
            with st.expander(f"**{sss['soru']}**"):
                st.caption(f"Kategori: {sss['kategori']}")
                st.write(sss['cevap'])

st.markdown("<br><hr style='border-color: #eee;'>", unsafe_allow_html=True)

# --- 3. İLETİŞİM / CANLI DESTEK ---
st.markdown("#### 📞 Bize Ulaşın")
c_iletisim1, c_iletisim2, c_iletisim3 = st.columns(3)

with c_iletisim1:
    st.markdown(
        "<div class='contact-card'><h1 style='margin:0;'>🎧</h1><h4>Çağrı Merkezi</h4><h3 style='color:#0d47a1;'>444 0 444</h3></div>",
        unsafe_allow_html=True)
with c_iletisim2:
    st.markdown(
        "<div class='contact-card'><h1 style='margin:0;'>💬</h1><h4>WhatsApp Destek</h4><h3 style='color:#25D366;'>0532 123 45 67</h3></div>",
        unsafe_allow_html=True)
with c_iletisim3:
    st.markdown(
        "<div class='contact-card'><h1 style='margin:0;'>📧</h1><h4>Bize Yazın</h4><h3 style='color:#d32f2f;'>İletişim Formu</h3></div>",
        unsafe_allow_html=True)

    # Form yerine iletişim sayfasına yönlendiren şık buton eklendi
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("✉️ İletişim Sayfasına Git", type="primary", use_container_width=True):
        st.switch_page("pages/iletisim.py")