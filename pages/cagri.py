import streamlit as st
import time

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="HTBS | Çağrı Merkezi", page_icon="🎧", layout="wide", initial_sidebar_state="collapsed")

# --- CSS: MODERN TASARIM VE ANİMASYONLAR ---
st.markdown("""
<style>
[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"] { display: none !important; }
.stApp { background-color: #f4f6f9; color: #333333; }

/* Geri Dön Butonu */
div[data-testid="stPageLink-NavLink"] { background-color: transparent !important; color: #555 !important; font-weight: bold; text-decoration: none; font-size: 16px; padding: 0; }
div[data-testid="stPageLink-NavLink"]:hover { color: #d32f2f !important; }

/* Merkezi Arama Kutusu (Hero) */
.call-box { background: linear-gradient(135deg, #1a237e 0%, #0d47a1 100%); color: white; padding: 40px; border-radius: 16px; text-align: center; box-shadow: 0 10px 30px rgba(13,71,161,0.2); margin-bottom: 30px; position: relative; overflow: hidden;}
.phone-number { font-size: 72px; font-weight: 900; margin: 10px 0; letter-spacing: 3px; text-shadow: 2px 2px 10px rgba(0,0,0,0.3); }
.call-btn { background-color: #4caf50; color: white; padding: 15px 40px; border-radius: 30px; font-size: 24px; font-weight: bold; text-decoration: none; display: inline-block; transition: 0.3s; box-shadow: 0 5px 15px rgba(76,175,80,0.4); margin-top: 15px; border: 2px solid #4caf50;}
.call-btn:hover { background-color: transparent; color: #4caf50; transform: scale(1.05); }

/* Yoğunluk Göstergesi (Yanıp Sönen Nokta) */
.density-badge { background-color: rgba(255,255,255,0.15); padding: 8px 20px; border-radius: 20px; font-size: 15px; display: inline-block; margin-bottom: 10px; font-weight: bold; border: 1px solid rgba(255,255,255,0.3);}
.dot { height: 12px; width: 12px; background-color: #4caf50; border-radius: 50%; display: inline-block; margin-right: 8px; animation: blink 1.5s infinite; vertical-align: middle;}
@keyframes blink { 0% { opacity: 1; } 50% { opacity: 0.4; } 100% { opacity: 1; } }

/* Destek Konuları Kartları */
.topic-card { background: white; border: 1px solid #e0e0e0; padding: 25px 20px; border-radius: 12px; text-align: center; box-shadow: 0 4px 10px rgba(0,0,0,0.03); transition: 0.3s; border-bottom: 4px solid #0d47a1; height: 100%;}
.topic-card:hover { transform: translateY(-5px); box-shadow: 0 8px 20px rgba(13,71,161,0.1); border-bottom-color: #d32f2f;}
.topic-icon { font-size: 45px; margin-bottom: 15px; }
.topic-title { font-size: 18px; font-weight: 900; color: #111; margin-bottom: 10px; }
.topic-desc { font-size: 14px; color: #666; line-height: 1.4; }

/* Uyarı ve Alternatif İletişim */
.info-box { background-color: #fff3e0; border-left: 5px solid #ff9800; padding: 15px 20px; border-radius: 8px; margin-top: 30px; color: #555; font-size: 15px; display: flex; align-items: center;}
.info-icon { font-size: 24px; margin-right: 15px; }
</style>
""", unsafe_allow_html=True)

# --- ÜST BAR (Geri Dön) ---
st.markdown("<br>", unsafe_allow_html=True)
c_back, c_empty = st.columns([1, 5])
with c_back:
    st.page_link("anaSayfa.py", label="Ana Sayfaya Dön", icon="⬅️")

# --- BAŞLIK ---
st.markdown("<h2 style='color: #0d47a1; margin-bottom: 5px; text-align: center;'>🎧 Çağrı Merkezi</h2>", unsafe_allow_html=True)
st.markdown("<p style='color: #666; font-size: 16px; margin-top: -10px; text-align: center;'>Uzman ekibimiz 7/24 kesintisiz destek sağlamak için bir telefon uzağınızda.</p><br>", unsafe_allow_html=True)

# --- 2, 3, 4, 6. MERKEZİ ARAMA KUTUSU (HERO) ---
# Tıklanınca telefonda arama ekranını açan özel tel: linki kullanıldı
st.markdown("""
<div class="call-box">
<div class="density-badge"><span class="dot"></span> Hat Yoğunluğu: Düşük (Bekleme süresi ~1 dk)</div>
<div style="font-size: 18px; font-weight: bold; color: #bbdefb; margin-top: 10px;">TÜRKİYE'NİN HER YERİNDEN</div>
<div class="phone-number">444 82 33</div>
<div style="font-size: 16px; color: #e0e0e0; margin-bottom: 10px;">🕐 Çalışma Saatleri: 7 Gün 24 Saat Kesintisiz Hizmet</div>
<a href="tel:4448233" class="call-btn">📲 HEMEN ARA</a>
</div>
""", unsafe_allow_html=True)

# --- 5. DESTEK KONULARI (KARTLAR) ---
st.markdown("### 📌 Hangi Konularda Destek Alabilirsiniz?")
c_k1, c_k2, c_k3, c_k4 = st.columns(4)

with c_k1:
    st.markdown("""
    <div class="topic-card">
    <div class="topic-icon">🎫</div>
    <div class="topic-title">Bilet İşlemleri</div>
    <div class="topic-desc">Yeni bilet alımı, rezervasyon yapma ve açığa alma işlemleri.</div>
    </div>
    """, unsafe_allow_html=True)

with c_k2:
    st.markdown("""
    <div class="topic-card">
    <div class="topic-icon">❌</div>
    <div class="topic-title">İptal & İade</div>
    <div class="topic-desc">Bilet iptali, güzergah değişikliği ve iade süreci sorgulama.</div>
    </div>
    """, unsafe_allow_html=True)

with c_k3:
    st.markdown("""
    <div class="topic-card">
    <div class="topic-icon">💳</div>
    <div class="topic-title">Ödeme Sorunları</div>
    <div class="topic-desc">Askıda kalan işlemler, fatura talepleri ve kart problemleri.</div>
    </div>
    """, unsafe_allow_html=True)

with c_k4:
    st.markdown("""
    <div class="topic-card">
    <div class="topic-icon">🔍</div>
    <div class="topic-title">Sefer Bilgileri</div>
    <div class="topic-desc">Anlık tren konumu, rötarlar ve istasyon detayları hakkında bilgi.</div>
    </div>
    """, unsafe_allow_html=True)

# --- 8. KISA NOT VE 7. ALTERNATİF DESTEK ---
st.markdown("""
<div class="info-box">
<div class="info-icon">⚠️</div>
<div><b>Önemli Not:</b> Güvenliğiniz için çağrı sırasında müşteri temsilcimiz tarafından kimlik (T.C. No) ve PNR bilgileriniz teyit amaçlı istenebilir. Lütfen aramadan önce biletinizi hazır bulundurunuz.</div>
</div>
""", unsafe_allow_html=True)

st.markdown("<br><hr style='border-color: #ddd;'>", unsafe_allow_html=True)
col_alt1, col_alt2 = st.columns(2)
with col_alt1:
    st.markdown("**Yazılı destek mi tercih edersiniz?**")
    if st.button("💬 WhatsApp Hattına Git", use_container_width=True):
        st.switch_page("pages/whatsapp.py")
with col_alt2:
    st.markdown("**Detaylı talepleriniz için:**")
    if st.button("✉️ İletişim Formunu Doldur", use_container_width=True):
        st.switch_page("pages/iletisim.py")