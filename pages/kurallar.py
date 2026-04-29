import streamlit as st
import time

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="HTBS | Yolcu Kuralları", page_icon="📜", layout="wide", initial_sidebar_state="collapsed")

# --- CSS: SIFIR MENÜ, TEMİZ TASARIM ---
st.markdown("""
<style>
[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"] { display: none !important; }
.stApp { background-color: #f4f6f9; color: #333333; }

/* Geri Dön Butonu */
div[data-testid="stPageLink-NavLink"] { background-color: transparent !important; color: #555 !important; font-weight: bold; text-decoration: none; font-size: 16px; padding: 0; }
div[data-testid="stPageLink-NavLink"]:hover { color: #0d47a1 !important; }

/* Hızlı Özet Kartları */
.summary-card { background: white; border-left: 5px solid #0d47a1; padding: 15px 20px; border-radius: 8px; box-shadow: 0 4px 10px rgba(0,0,0,0.04); margin-bottom: 20px; display: flex; align-items: center;}
.summary-icon { font-size: 32px; margin-right: 15px; }
.summary-text { font-size: 15px; font-weight: bold; color: #333; margin: 0; }
.summary-sub { font-size: 13px; color: #777; margin: 0; }

/* Accordion (Expander) Özelleştirme */
.streamlit-expanderHeader { font-size: 18px !important; font-weight: bold !important; color: #111 !important; }
</style>
""", unsafe_allow_html=True)

# --- ÜST BAR (Geri Dön) ---
st.markdown("<br>", unsafe_allow_html=True)
st.page_link("anaSayfa.py", label="Ana Sayfaya Dön", icon="⬅️")

# --- 1. GİRİŞ METNİ VE BAŞLIK ---
st.markdown("<h2 style='color: #0d47a1; margin-bottom: 5px;'>📜 Yolcu Taşıma Kuralları</h2>", unsafe_allow_html=True)
st.markdown("<p style='color: #555; font-size: 16px; margin-top: -10px;'>Sizlerin ve diğer yolcularımızın güvenli, huzurlu ve konforlu bir seyahat geçirmesi için aşağıdaki kurallara uyulması zorunludur.</p><br>", unsafe_allow_html=True)

# --- HIZLI ÖZET KARTLARI (Görsel Zenginlik) ---
c_k1, c_k2, c_k3 = st.columns(3)
with c_k1:
    st.markdown("""
    <div class="summary-card">
        <div class="summary-icon">🪪</div>
        <div><p class="summary-text">Kimlik İbrazı Şarttır</p><p class="summary-sub">Binişlerde T.C. Kimlik kontrolü yapılır.</p></div>
    </div>
    """, unsafe_allow_html=True)
with c_k2:
    st.markdown("""
    <div class="summary-card" style="border-left-color: #ff9800;">
        <div class="summary-icon">⏰</div>
        <div><p class="summary-text">15 Dakika Kuralı</p><p class="summary-sub">Kalkıştan 15 dk önce peronda olunmalıdır.</p></div>
    </div>
    """, unsafe_allow_html=True)
with c_k3:
    st.markdown("""
    <div class="summary-card" style="border-left-color: #d32f2f;">
        <div class="summary-icon">🚭</div>
        <div><p class="summary-text">Dumansız Hava Sahası</p><p class="summary-sub">Trenlerde sigara ve e-sigara yasaktır.</p></div>
    </div>
    """, unsafe_allow_html=True)

# --- 2. ACCORDION YAPISI (Madde Madde Kurallar) ---
st.markdown("### 📋 Kural Detayları")

with st.expander("📌 1. Genel Biniş ve Seyahat Kuralları", expanded=True):
    st.markdown("""
    * **🎫 Biletsiz Seyahat:** Geçerli bir bileti olmayan yolcular trene kabul edilmez.
    * **🪪 Kimlik Kontrolü:** İndirimli bilet (Genç, Öğretmen, 65+ vb.) kullanan yolcuların durumlarını belgelemeleri zorunludur.
    * **💺 Koltuk Düzeni:** Biletinizde belirtilen vagon ve koltuk numarasına oturmanız gerekmektedir.
    """)

with st.expander("🧳 2. Bagaj ve Eşya Taşıma Kuralları"):
    st.markdown("""
    * **🎒 Ağırlık Sınırı:** Her yolcunun en fazla 1 parça (maksimum 20 kg) el bagajı taşıma hakkı ücretsizdir.
    * **🚫 Yasaklı Maddeler:** Yanıcı, patlayıcı, zehirli ve kötü koku yayan maddelerin tren içerisine sokulması kesinlikle yasaktır.
    * **🚲 Büyük Eşyalar:** Katlanabilir bisikletler kılıfında olmak şartıyla ücretsiz taşınabilir.
    """)

with st.expander("❌ 3. İptal, İade ve Değişiklik Hakları"):
    st.markdown("""
    * **💰 İade Şartları:** Seferin kalkışına 12 saat kalana kadar biletinizi kesintisiz iade edebilirsiniz.
    * **⏳ Son Dakika İptali:** Kalkışa 12 saatten az kalan sürelerde yapılan iptallerde %20 kesinti uygulanır.
    * **⏱️ Gecikme Durumu:** HTBS kaynaklı 60 dakikayı aşan gecikmelerde yolcuya bilet bedelinin belirli bir oranı iade edilir.
    """)

with st.expander("⚠️ 4. Yasaklı Davranışlar ve Sorumluluklar"):
    st.markdown("""
    * **🚭 Sigara Yasağı:** Tuvaletler dahil trenin hiçbir alanında sigara veya elektronik sigara içilemez. (Aksi durumda cezai işlem uygulanır).
    * **🔊 Gürültü:** Telefonla yüksek sesle konuşmak veya kulaklıksız müzik dinlemek yasaktır.
    * **⚖️ Sorumluluk:** Diğer yolcuları rahatsız eden, görevlilere zorluk çıkaran kişilerin seyahati sonlandırılır.
    """)

with st.expander("🐾 5. Evcil Hayvan Taşıma Şartları (Bonus)"):
    st.markdown("""
    * **Kafes Zorunluluğu:** Küçük evcil hayvanlar (kedi, küçük ırk köpek, kuş vb.) özel taşıma çantalarında olmak şartıyla trene kabul edilir.
    * **Aşı Karnesi:** Hayvanın aşı karnesi mutlaka yolcunun yanında bulunmalıdır.
    * Yalnızca ana hat ve YHT seferlerinde evcil hayvan biletine (yarı fiyatına) tabidir.
    """)

with st.expander("♿ 6. Engelli ve Özel Gereksinimli Yolcular"):
    st.markdown("""
    * **🧑‍🦽 Destek:** İstasyonlarda ve tren iniş/binişlerinde görevlilerimiz tarafından asistan desteği sağlanmaktadır.
    * **🧑‍🍼 Öncelik:** Hamile, bebekli ve yaşlı yolcularımıza geçişlerde ve oturma alanlarında öncelik tanınması zorunludur.
    """)

# --- HOCAYI ETKİLEYEN KISIM (Onay Checkbox'ı) ---
st.markdown("<br><hr style='border-color: #ddd;'><br>", unsafe_allow_html=True)

st.markdown("#### ✍️ Kural Onayı")
kabul_edildi = st.checkbox("Yukarıda belirtilen tüm Yolcu Taşıma Kurallarını okudum, anladım ve seyahatim süresince bu kurallara uyacağımı kabul ediyorum.")

if kabul_edildi:
    st.success("✅ Teşekkür ederiz! Kuralları onayladınız. Güvenli ve keyifli bir yolculuk dileriz.")
    col_bos, col_btn = st.columns([4, 1])
    with col_btn:
        if st.button("🎫 Bilet Almaya Git", type="primary", use_container_width=True):
            st.switch_page("pages/seferSecim.py")