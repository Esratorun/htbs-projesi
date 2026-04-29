import streamlit as st
import time

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="HTBS | WhatsApp Destek", page_icon="💬", layout="wide", initial_sidebar_state="collapsed")

# --- CSS: TASARIM ---
st.markdown("""
<style>
[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"] { display: none !important; }
.stApp { background-color: #f0f2f5; color: #333; }

div[data-testid="stPageLink-NavLink"] { background-color: transparent !important; color: #555 !important; font-weight: bold; text-decoration: none; font-size: 16px; padding: 0; }
div[data-testid="stPageLink-NavLink"]:hover { color: #25d366 !important; }

.wa-card { background: white; border-radius: 20px; padding: 40px; text-align: center; box-shadow: 0 10px 25px rgba(0,0,0,0.05); max-width: 700px; margin: 0 auto; border-top: 8px solid #25d366; }
.wa-logo { font-size: 80px; margin-bottom: 20px; }
.wa-title { font-size: 32px; font-weight: 900; color: #075e54; margin-bottom: 10px; }
.wa-desc { font-size: 18px; color: #555; margin-bottom: 30px; }

.msg-box { background: #e7fce3; border: 1px solid #25d366; color: #075e54; padding: 15px; border-radius: 12px; margin-bottom: 12px; cursor: pointer; transition: 0.3s; text-align: left; display: flex; align-items: center; text-decoration: none; font-weight: 600;}
.msg-box:hover { background: #25d366 !important; color: white !important; transform: translateX(10px); }

.work-hours { background: #f8f9fa; border-radius: 12px; padding: 15px; margin-top: 30px; border: 1px dashed #ccc; display: inline-block; }
</style>
""", unsafe_allow_html=True)

# --- ÜST BAR ---
st.markdown("<br>", unsafe_allow_html=True)
c_back, c_empty = st.columns([1, 5])
with c_back:
    st.page_link("anaSayfa.py", label="Ana Sayfaya Dön", icon="⬅️")

# --- ANA İÇERİK ---
st.markdown("<br><br>", unsafe_allow_html=True)

destek_numarasi = "905000000000"
msg1 = "Merhaba, bilet iptali hakkında bilgi almak istiyorum."
msg2 = "İyi günler, sefer saatlerini öğrenmek istiyorum."
msg3 = "Destek ekibine bağlanmak istiyorum, ödeme sorunum var."

link1 = f"https://wa.me/{destek_numarasi}?text={msg1.replace(' ', '%20')}"
link2 = f"https://wa.me/{destek_numarasi}?text={msg2.replace(' ', '%20')}"
link3 = f"https://wa.me/{destek_numarasi}?text={msg3.replace(' ', '%20')}"

# DÜZELTME: Markdown kod bloğu hatası almamak için tüm HTML etiketleri en sola dayandı.
st.markdown(f"""
<div class="wa-card">
<div class="wa-logo">💬</div>
<div class="wa-title">WhatsApp Destek Hattı</div>
<div class="wa-desc">Müşteri temsilcilerimizle anında mesajlaşmaya başlayın. Sorularınıza en kısa sürede dönüş yapıyoruz.</div>
<div style="text-align: left; margin-bottom: 15px; font-weight: bold; color: #666;">Konu Seçerek Başlatın:</div>
<a href="{link1}" target="_blank" class="msg-box">🎫 {msg1}</a>
<a href="{link2}" target="_blank" class="msg-box">🔍 {msg2}</a>
<a href="{link3}" target="_blank" class="msg-box">💳 {msg3}</a>
<div class="work-hours">
<span style="color: #075e54; font-weight: bold;">🕐 Çalışma Saatleri:</span><br>
Hafta içi ve Cumartesi: 09:00 - 18:00
</div>
<p style="font-size: 13px; color: #888; margin-top: 20px;">* Mesajlarınıza yoğunluğa bağlı olarak 5-10 dakika içinde cevap verilir.</p>
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
if st.button("🚀 Doğrudan WhatsApp Uygulamasını Aç", type="primary"):
    st.success("Yönlendiriliyorsunuz...")
    time.sleep(1)
    st.markdown(f'<meta http-equiv="refresh" content="0;URL=\'https://wa.me/{destek_numarasi}\'">', unsafe_allow_html=True)