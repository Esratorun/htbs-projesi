import streamlit as st
import time
from components import menu_olustur
from database import execute_query, init_db

# 🚀 ÇÖZÜM: Streamlit kuralları gereği sayfa ayarı her şeyden ÖNCE yapılmalıdır!
st.set_page_config(page_title="HTBS | Engelsiz Ulaşım", page_icon="♿", layout="wide", initial_sidebar_state="collapsed")

# Sayfa ayarlandıktan hemen sonra tabloların varlığından emin oluyoruz
init_db()

menu_olustur()
st.markdown(
    """<div style="margin-bottom: 15px;"><label for="menu-toggle" style="font-size: 26px; cursor: pointer; color: #111;">☰ Menü</label></div>""",
    unsafe_allow_html=True)

# --- CSS: SIFIR MENÜ, MODERN TASARIM ---
st.markdown("""
<style>
[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"] { display: none !important; }
.stApp { background-color: #f4f6f9; color: #333333; }

div[data-testid="stPageLink-NavLink"] { background-color: transparent !important; color: #555 !important; font-weight: bold; text-decoration: none; font-size: 16px; padding: 0; }
div[data-testid="stPageLink-NavLink"]:hover { color: #d32f2f !important; }

/* Hizmet Kartları */
.service-card { background-color: white; border: 1px solid #e0e0e0; padding: 20px; border-radius: 12px; margin-bottom: 15px; box-shadow: 0 4px 10px rgba(0,0,0,0.03); transition: 0.3s; text-align: center; border-bottom: 4px solid #0d47a1; height: 100%;}
.service-card:hover { transform: translateY(-5px); box-shadow: 0 8px 20px rgba(13,71,161,0.1); }
.service-icon { font-size: 40px; margin-bottom: 10px; }
.service-title { font-size: 16px; font-weight: bold; color: #111; margin-bottom: 5px; }
.service-desc { font-size: 13px; color: #666; line-height: 1.4; }

/* Adım Adım Rehber */
.step-box { background: white; border-radius: 10px; padding: 15px; text-align: center; border: 1px dashed #ccc; position: relative; }
.step-number { background-color: #0d47a1; color: white; width: 30px; height: 30px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; position: absolute; top: -15px; left: 50%; transform: translateX(-50%); font-size: 14px;}

/* Destek Kartı */
.support-card { background: linear-gradient(135deg, #1b5e20 0%, #2e7d32 100%); color: white; padding: 20px; border-radius: 12px; display: flex; align-items: center; justify-content: space-between; margin-top: 20px; box-shadow: 0 5px 15px rgba(46,125,50,0.2);}
.support-text { font-size: 18px; font-weight: bold; margin: 0; }
.support-sub { font-size: 14px; color: #c8e6c9; margin: 0; }
</style>
""", unsafe_allow_html=True)

st.markdown("<h2 style='color: #0d47a1; margin-bottom: 5px;'>♿ Engelsiz Ulaşım</h2>", unsafe_allow_html=True)
st.markdown(
    "<p style='color: #666; font-size: 16px; margin-top: -10px;'>Engelli bireylerimizin ve hareket kısıtlılığı bulunan yolcularımızın rahat, güvenli ve bağımsız seyahat edebilmesi için tüm istasyon ve trenlerimizde gerekli hizmetleri sunuyoruz.</p><br>",
    unsafe_allow_html=True)

# --- 7. ADIM ADIM DESTEK REHBERİ ---
st.markdown("#### 🧭 Nasıl Yardım Alabilirsiniz?")
st.markdown("<br>", unsafe_allow_html=True)
col_s1, col_s2, col_s3 = st.columns(3)

with col_s1:
    st.markdown("""
    <div class="step-box">
        <div class="step-number">1</div>
        <div style="margin-top: 10px;"><b>Biletinizi Alın</b><br><span style="font-size:13px; color:#666;">Engelli indiriminden faydalanarak biletinizi oluşturun.</span></div>
    </div>
    """, unsafe_allow_html=True)
with col_s2:
    st.markdown("""
    <div class="step-box">
        <div class="step-number">2</div>
        <div style="margin-top: 10px;"><b>Talebinizi İletin</b><br><span style="font-size:13px; color:#666;">Aşağıdaki formdan seyahatiniz için asistan talep edin.</span></div>
    </div>
    """, unsafe_allow_html=True)
with col_s3:
    st.markdown("""
    <div class="step-box">
        <div class="step-number">3</div>
        <div style="margin-top: 10px;"><b>İstasyonda Destek</b><br><span style="font-size:13px; color:#666;">Ekiplerimiz sizi istasyon girişinde karşılasın.</span></div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br><hr style='border-color: #eee;'><br>", unsafe_allow_html=True)

# --- ANA İÇERİK BÖLÜMÜ (Hizmetler ve Talep) ---
col_hizmetler, col_talep = st.columns([1.5, 1], gap="large")

# --- 2. HİZMET KARTLARI ---
with col_hizmetler:
    st.markdown("#### ✨ Sunulan Hizmetler")

    h1, h2, h3 = st.columns(3)
    with h1:
        st.markdown("""
        <div class="service-card">
            <div class="service-icon">🧑‍🦽</div>
            <div class="service-title">Tekerlekli Sandalye</div>
            <div class="service-desc">Tüm istasyonlarımızda ücretsiz tekerlekli sandalye temini.</div>
        </div>
        """, unsafe_allow_html=True)
    with h2:
        st.markdown("""
        <div class="service-card">
            <div class="service-icon">🛗</div>
            <div class="service-title">Asansör & Rampa</div>
            <div class="service-desc">Peronlara kolay erişim için tam donanımlı asansörler.</div>
        </div>
        """, unsafe_allow_html=True)
    with h3:
        st.markdown("""
        <div class="service-card">
            <div class="service-icon">💺</div>
            <div class="service-title">Özel Koltuklar</div>
            <div class="service-desc">Trenlerimizde tekerlekli sandalye sabitleme alanları.</div>
        </div>
        """, unsafe_allow_html=True)

    h4, h5, h6 = st.columns(3)
    with h4:
        st.markdown("""
        <div class="service-card">
            <div class="service-icon">🧑‍✈️</div>
            <div class="service-title">Asistan Desteği</div>
            <div class="service-desc">İstasyon girişinden koltuğunuza kadar refakat hizmeti.</div>
        </div>
        """, unsafe_allow_html=True)
    with h5:
        st.markdown("""
        <div class="service-card">
            <div class="service-icon">🔊</div>
            <div class="service-title">Sesli Yönlendirme</div>
            <div class="service-desc">Görme engelli yolcularımız için sesli anons ve yönlendirmeler.</div>
        </div>
        """, unsafe_allow_html=True)
    with h6:
        st.markdown("""
        <div class="service-card">
            <div class="service-icon">🐕‍🦺</div>
            <div class="service-title">Rehber Köpekler</div>
            <div class="service-desc">Sertifikalı rehber köpeklerinizle ücretsiz seyahat imkanı.</div>
        </div>
        """, unsafe_allow_html=True)

# --- 3. YARDIM TALEP FORMU ---
with col_talep:
    st.markdown("#### 📝 Yardım Talep Et")
    st.markdown(
        "<p style='font-size:13px; color:#666;'>Seyahatinizden en az 24 saat önce form doldurarak istasyon asistanı talep edebilirsiniz.</p>",
        unsafe_allow_html=True)

    with st.container(border=True):
        with st.form("engelli_talep_formu"):
            pnr = st.text_input("Bilet PNR Numaranız *", placeholder="Örn: P84729A")
            istasyon = st.selectbox("Yardım İstenen İstasyon *",
                                    ["Ankara YHT Garı", "İstanbul Söğütlüçeşme", "İstanbul Halkalı", "Eskişehir Garı",
                                     "Konya YHT Garı", "Sivas YHT Garı"])
            ihtiyac_tipi = st.multiselect("İhtiyaç Duyulan Destekler *",
                                          ["Tekerlekli Sandalye Temini", "Görme Engelli Asistanı",
                                           "Bagaj Taşıma Desteği", "Tren İçi Yerleşme Desteği"])
            notlar = st.text_area("Eklemek İstedikleriniz",
                                  placeholder="Ekiplerimize iletmek istediğiniz özel bir durum var mı?", height=68)

            submit_talep = st.form_submit_button("♿ Talebi Gönder", type="primary", use_container_width=True)

            if submit_talep:
                if not pnr or not ihtiyac_tipi:
                    st.error("⚠️ Lütfen PNR numaranızı ve en az bir destek tipi seçiniz.")
                else:
                    with st.spinner("Talebiniz iletiliyor..."):
                        time.sleep(1.5)

                        # Seçilen destekleri virgüllü stringe çevir
                        destek_str = ", ".join(ihtiyac_tipi)

                        # Veritabanına kaydet
                        try:
                            execute_query("""
                                          INSERT INTO yardim_talepleri (pnr, istasyon, destek_tipleri, ek_not)
                                          VALUES (:pnr, :ist, :destek, :not)
                                          """,
                                          {"pnr": pnr.upper(), "ist": istasyon, "destek": destek_str, "not": notlar})

                            st.success(
                                "✅ Talebiniz başarıyla alındı! İstasyona ulaştığınızda ekiplerimiz sizi bekliyor olacak.")
                            st.balloons()
                        except Exception as e:
                            st.error(f"❌ Kayıt sırasında bir hata oluştu: {e}")

# --- 5. İSTASYON ERİŞİM SORGULAMA ---
st.markdown("<br><hr style='border-color: #eee;'><br>", unsafe_allow_html=True)
st.markdown("#### 🚉 İstasyon Erişilebilirlik Durumu")
st.markdown(
    "<p style='color: #666; font-size: 14px;'>Gideceğiniz istasyonun engelli erişimine ne kadar uygun olduğunu önceden kontrol edin.</p>",
    unsafe_allow_html=True)

c_sorgu1, c_sorgu2 = st.columns([1, 2])

with c_sorgu1:
    secilen_istasyon = st.selectbox("İstasyon Seçiniz", ["Ankara YHT Garı", "İstanbul Söğütlüçeşme", "Eskişehir Garı"],
                                    label_visibility="collapsed")

    # Destek İletişim Kartı
    st.markdown("""
    <div class="support-card">
        <div>
            <p class="support-text">📞 Engelli Destek Hattı</p>
            <p class="support-sub">7/24 Öncelikli Hizmet</p>
        </div>
        <h2 style="margin:0; color:white;">0850 222 8 222</h2>
    </div>
    """, unsafe_allow_html=True)

with c_sorgu2:
    if secilen_istasyon == "Ankara YHT Garı":
        st.success("✅ **Bu istasyon tam erişilebilirdir.**")
        st.markdown(
            "- ✔️ Tekerlekli Sandalye Rampası\n- ✔️ Engelli Asansörü\n- ✔️ Hissedilebilir Zemin\n- ✔️ Engelli Otoparkı\n- ✔️ Engelli WC")
    elif secilen_istasyon == "İstanbul Söğütlüçeşme":
        st.success("✅ **Bu istasyon tam erişilebilirdir.**")
        st.markdown(
            "- ✔️ Tekerlekli Sandalye Rampası\n- ✔️ Engelli Asansörü\n- ✔️ Hissedilebilir Zemin\n- ✔️ Engelli WC")
    elif secilen_istasyon == "Eskişehir Garı":
        st.warning("⚠️ **Bu istasyon kısmi erişilebilirdir.**")
        st.markdown(
            "- ✔️ Tekerlekli Sandalye Rampası\n- ✔️ Hissedilebilir Zemin\n- ❌ Engelli Asansörü (Bakımda)\n- ✔️ Engelli WC")