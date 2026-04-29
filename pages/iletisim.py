import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import time
from database import execute_query, get_data
from components import menu_olustur

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="HTBS | İletişim ve Destek", page_icon="📞", layout="wide",
                   initial_sidebar_state="collapsed")


menu_olustur()
st.markdown("""<div style="margin-bottom: 15px;"><label for="menu-toggle" style="font-size: 26px; cursor: pointer; color: #111;">☰ Menü</label></div>""", unsafe_allow_html=True)# --- SWEETALERT (Açılır Pencere Uyarıları) ---

def show_sweet_alert(title, text, icon="success"):
    js_code = f"""
    <script>
    const parentDoc = window.parent.document;
    if (!parentDoc.getElementById('sweetalert-script')) {{
        const script = parentDoc.createElement('script');
        script.id = 'sweetalert-script';
        script.src = 'https://cdn.jsdelivr.net/npm/sweetalert2@11';
        parentDoc.head.appendChild(script);
        script.onload = function() {{ window.parent.Swal.fire('{title}', '{text}', '{icon}'); }};
    }} else {{ window.parent.Swal.fire('{title}', '{text}', '{icon}'); }}
    </script>
    """
    components.html(js_code, height=0, width=0)


# 🚀 Hafızada bekleyen bir SweetAlert uyarısı varsa onu göster ve hafızadan sil.
if "swal_uyari" in st.session_state:
    swal = st.session_state.swal_uyari
    show_sweet_alert(swal["title"], swal["text"], swal["icon"])
    del st.session_state.swal_uyari

# 🚀 HATA ÇÖZÜMÜ: Mesaj kutusunu güvenle temizlemek için Dinamik Anahtar (Key) sayacı oluşturuyoruz.
if "msg_key" not in st.session_state:
    st.session_state.msg_key = 0

# --- CSS ---
st.markdown("""
<style>
[data-testid="stSidebar"] { background-color: #ffffff; border-right: 1px solid #ddd; }
[data-testid="stSidebarNav"] { display: none; }
.stApp { background-color: #f4f6f9; color: #333333; }

.contact-card { background-color: white; border: 1px solid #eee; padding: 30px; border-radius: 12px; text-align: center; box-shadow: 0 4px 15px rgba(0,0,0,0.05); margin-bottom: 20px;}
.contact-icon { font-size: 40px; margin-bottom: 10px; }
</style>
""", unsafe_allow_html=True)

# --- GÜVENLİ YAN MENÜ VE KULLANICI KONTROLÜ ---
user = st.session_state.get("current_user")
kullanici_giris_yapti_mi = st.session_state.get("logged_in", False) and (user is not None)

with st.sidebar:
    st.markdown("### 🚄 HTBS Menü")
    if kullanici_giris_yapti_mi:
        ad = user.get("ad_soyad", user.get("ad", "Yolcumuz")) if isinstance(user, dict) else getattr(user, "ad_soyad",
                                                                                                     "Yolcumuz")
        st.success(f"👤 Hoş geldin,\n{ad}")
        st.page_link("pages/biletlerim.py", label="🧾 Biletlerim / Profil", icon="🎫")
    else:
        st.page_link("pages/giris.py", label="👤 Üye Girişi", icon="🔑")

    st.markdown("---")
    st.page_link("anaSayfa.py", label="🎫 Yeni Bilet Al", icon="🚄")
    st.page_link("pages/istasyonlar.py", label="🚉 İstasyonlar", icon="📍")
    st.page_link("pages/turistik.py", label="🚞 Turistik Trenler", icon="🏔️")
    st.page_link("pages/yardim.py", label="🎧 Çözüm Merkezi", icon="💡")

# --- ÜST KISIM ---
st.markdown("<br>", unsafe_allow_html=True)
st.markdown("## 📞 İletişim ve Destek Merkezi")
st.markdown("<p style='color:#666;'>Görüş, öneri ve talepleriniz için bize ulaşabilirsiniz.</p>",
            unsafe_allow_html=True)

# ==========================================
# İLETİŞİM KARTLARI VE MESAJ GÖNDERME FORMU
# ==========================================
c1, c2, c3 = st.columns(3)
with c1: st.markdown(
    "<div class='contact-card'><div class='contact-icon'>🎧</div><h4>Çağrı Merkezi</h4><h3 style='color:#0d47a1;'>444 0 444</h3></div>",
    unsafe_allow_html=True)
with c2: st.markdown(
    "<div class='contact-card'><div class='contact-icon'>💬</div><h4>WhatsApp</h4><h3 style='color:#25D366;'>0532 123 45 67</h3></div>",
    unsafe_allow_html=True)
with c3: st.markdown(
    "<div class='contact-card'><div class='contact-icon'>📍</div><h4>Genel Müdürlük</h4><h4 style='color:#d32f2f;'>Ankara / Merkez</h4></div>",
    unsafe_allow_html=True)

st.markdown("#### ✉️ Bize Yazın")
with st.form("iletisim_formu"):
    # Eğer giriş yapılmışsa bilgileri otomatik dolduruyoruz ama değiştirilebilir bırakıyoruz
    varsayilan_ad = ""
    varsayilan_email = ""
    varsayilan_tc = ""
    if kullanici_giris_yapti_mi:
        varsayilan_ad = user.get("ad_soyad", "") if isinstance(user, dict) else getattr(user, "ad_soyad", "")
        varsayilan_email = user.get("email", "") if isinstance(user, dict) else getattr(user, "email", "")
        varsayilan_tc = user.get("tc_kimlik", "") if isinstance(user, dict) else getattr(user, "tc_kimlik", "")

    c_f1, c_f2 = st.columns(2)
    with c_f1:
        form_ad = st.text_input("Adınız Soyadınız", value=varsayilan_ad)
        form_tc = st.text_input("T.C. Kimlik No (İsteğe Bağlı)", value=varsayilan_tc, max_chars=11)
    with c_f2:
        form_email = st.text_input("E-Posta Adresiniz", value=varsayilan_email)
        form_konu = st.selectbox("Konu",
                                 ["Bilet İptal / İade Sorunu", "Şikayet", "Öneri / Teşekkür", "Kayıp Eşya", "Diğer"])

    # 🚀 Dinamik Key ataması: Mesaj gönderilince msg_key artacak ve bu kutu sıfırlanacak!
    form_mesaj = st.text_area("Mesajınız", height=150, key=f"msg_box_{st.session_state.msg_key}")

    if st.form_submit_button("Mesajı Gönder", type="primary", use_container_width=True):
        if not form_ad.strip() or not form_email.strip() or not form_mesaj.strip():
            st.session_state.swal_uyari = {"title": "Eksik Bilgi",
                                           "text": "Lütfen Ad, E-posta ve Mesaj alanlarını eksiksiz doldurunuz.",
                                           "icon": "warning"}
            st.rerun()
        else:
            query = """
                    INSERT INTO destek_talepleri (tc_kimlik, ad_soyad, email, konu, mesaj)
                    VALUES (:tc, :ad, :email, :konu, :mesaj) \
                    """
            params = {"tc": form_tc, "ad": form_ad, "email": form_email, "konu": form_konu, "mesaj": form_mesaj}
            try:
                execute_query(query, params)
                st.session_state.swal_uyari = {"title": "Başarılı!",
                                               "text": "Mesajınız alındı. Temsilcilerimiz en kısa sürede e-posta üzerinden dönüş yapacaktır.",
                                               "icon": "success"}

                # 🚀 KUTUYU TEMİZLE: Key'i 1 artırıyoruz, form yeni bir formmuş gibi sıfırlanıyor
                st.session_state.msg_key += 1
                st.rerun()
            except Exception as e:
                st.session_state.swal_uyari = {"title": "Hata!", "text": f"Sistemsel bir hata oluştu: {e}",
                                               "icon": "error"}
                st.rerun()