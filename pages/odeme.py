from html import escape
import streamlit as st
import time
import random
import string
import re
from datetime import date

from components import menu_olustur
from database import execute_query, get_data

st.set_page_config(page_title="HTBS | Güvenli Ödeme", page_icon="💳", layout="wide", initial_sidebar_state="collapsed")

menu_olustur()
st.markdown("""<div style="margin-bottom: 15px;"><label for="menu-toggle" style="font-size: 26px; cursor: pointer; color: #111;">☰ Menü</label></div>""", unsafe_allow_html=True)

st.markdown("""
<style>
[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"] { display: none !important; }
.stApp { background-color: #f4f6f9; }
.stepper { display: flex; justify-content: center; margin-bottom: 30px; gap: 15px; margin-top: 20px;}
.step { padding: 10px 25px; background: #e0e0e0; color: #666; border-radius: 25px; font-weight: bold; font-size: 14px; display: flex; align-items: center; gap: 8px;}
.step.active { background: #0d47a1; color: white; box-shadow: 0 4px 10px rgba(13, 71, 161, 0.3); }
.step.completed { background: #4caf50; color: white; }
.section-card { background: white; padding: 25px; border-radius: 16px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); margin-bottom: 20px; border-top: 4px solid #0d47a1;}
.summary-card { background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); color: white; padding: 25px; border-radius: 16px; box-shadow: 0 10px 20px rgba(30,60,114,0.2); }
.summary-title { font-size: 22px; font-weight: 900; border-bottom: 1px solid rgba(255,255,255,0.2); padding-bottom: 10px; margin-bottom: 15px;}
.summary-row { display: flex; justify-content: space-between; margin-bottom: 10px; font-size: 15px; border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 5px; }
.summary-row span { color: #bbdefb; font-weight: 500; } 
.summary-row b { color: #ffffff; font-weight: bold; }   
.total-price-box { font-size: 30px; font-weight: 900; color: #000000 !important; background-color: #ffffff; border-radius: 8px; text-align: center; margin: 15px 0; padding: 10px; }
.old-price { font-size: 16px; text-decoration: line-through; color: #ff5252; margin-right: 10px; }
.ssl-badge { text-align: center; color: #2e7d32; font-weight: bold; font-size: 13px; margin-top: 10px; }
.kupon-label { color: white !important; font-weight: bold; margin-bottom: 5px; font-size: 14px; display: block; }
</style>
""", unsafe_allow_html=True)

if not st.session_state.get("secilen_koltuklar_gidis"):
    st.warning("⚠️ Lütfen önce bir koltuk seçimi yapınız!")
    st.stop()

if "indirim_tutari" not in st.session_state: st.session_state.indirim_tutari = 0
if "uygulanan_kupon" not in st.session_state: st.session_state.uygulanan_kupon = ""

# --- KART NUMARASI FORMATLAMA FONKSİYONU ---
if "kart_no_input" not in st.session_state:
    st.session_state.kart_no_input = ""


def format_kart():
    # Sadece rakamları al
    val = re.sub(r'\D', '', st.session_state.kart_no_input)
    # 4 hanede bir boşluk ekle ve 19 karaktere sınırla
    formatted = ' '.join(val[i:i + 4] for i in range(0, len(val), 4))[:19]
    st.session_state.kart_no_input = formatted


st.page_link("pages/koltukSecim.py", label="⬅️ Koltuk Seçimine Geri Dön", icon="🔙")

st.markdown("""
<div class="stepper">
    <div class="step completed">✔️ 1. Sefer Seçimi</div>
    <div class="step completed">✔️ 2. Koltuk Seçimi</div>
    <div class="step active">💳 3. Ödeme ve Onay</div>
</div>
""", unsafe_allow_html=True)

col_form, col_space, col_fatura = st.columns([3, 0.2, 2])


def generate_pnr():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=7))


with col_form:
    st.markdown('<div class="section-card">#### 📱 İletişim Bilgileri</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    # Telefon Numarası Sınırlandırması (10 Hane - Başında 0 olmadan)
    with c1: telefon = st.text_input("Cep Telefonu", placeholder="5XX XXX XX XX", max_chars=10)
    with c2: email = st.text_input("E-Posta Adresi", placeholder="ornek@mail.com")

    st.markdown('<div class="section-card" style="border-top-color: #2e7d32;">#### 💳 Kredi Kartı Bilgileri</div>',
                unsafe_allow_html=True)
    kart_isim = st.text_input("Kart Üzerindeki İsim", placeholder="AHMET YILMAZ")

    # Kart Numarası Otomatik Formatlama
    kart_no = st.text_input("Kart Numarası", placeholder="XXXX XXXX XXXX XXXX", key="kart_no_input",
                            on_change=format_kart, max_chars=19)

    c3, c4, c5 = st.columns(3)
    with c3: ay = st.selectbox("Ay", [f"{i:02d}" for i in range(1, 13)])

    # Yıl Seçimi Bugünden Başlar ve 10 Yıl Sonrasına Kadar Gider
    mevcut_yil = date.today().year
    with c4: yil = st.selectbox("Yıl", [str(i) for i in range(mevcut_yil, mevcut_yil + 11)])

    with c5: cvv = st.text_input("CVV", type="password", max_chars=3, placeholder="***")
    st.markdown('<div class="ssl-badge">🔒 256-bit SSL ile Şifrelenmiş Güvenli Bağlantı</div>', unsafe_allow_html=True)

with col_fatura:
    g_sefer = st.session_state.get("secilen_sefer_gidis", {})
    d_sefer = st.session_state.get("secilen_sefer_donus", {})
    yolculuk_tipi = st.session_state.get("yolculuk_tipi", "Tek Yön")
    is_gidis_donus = yolculuk_tipi == "Gidiş - Dönüş"

    g_koltuklar = st.session_state.get("secilen_koltuklar_gidis", [])
    d_koltuklar = st.session_state.get("secilen_koltuklar_donus", [])
    bilet_adeti = st.session_state.get("yolcu_sayisi", 1)

    ilk_toplam_tutar = st.session_state.get("final_sefer_fiyati", 0)

    st.markdown(f"""
    <div class="summary-card">
        <div class="summary-title">🧾 Bilet Özeti</div>
        <div class="summary-row"><span>Gidiş Yönü:</span> <b>{escape(str(g_sefer.get('kalkis')))} ➔ {escape(str(g_sefer.get('varis')))}</b></div>
        <div class="summary-row"><span>Gidiş Koltuk:</span> <b>{escape(str(', '.join(g_koltuklar)))}</b></div>
    """, unsafe_allow_html=True)

    if is_gidis_donus:
        st.markdown(f"""
        <div class="summary-row"><span>Dönüş Yönü:</span> <b>{escape(str(d_sefer.get('kalkis')))} ➔ {escape(str(d_sefer.get('varis')))}</b></div>
        <div class="summary-row"><span>Dönüş Koltuk:</span> <b>{escape(str(', '.join(d_koltuklar)))}</b></div>
        """, unsafe_allow_html=True)

    st.markdown(
        f"<div class='summary-row'><span>Tür:</span> <b style='color: #ffeb3b;'>{yolculuk_tipi}</b></div></div>",
        unsafe_allow_html=True)

    st.markdown("<span class='kupon-label'>🎁 İndirim Kodu</span>", unsafe_allow_html=True)
    k1, k2 = st.columns([2.5, 1])
    with k1:
        girilen_kod = st.text_input("Kupon", label_visibility="collapsed", placeholder="Kodu girin")
    with k2:
        if st.button("Uygula", use_container_width=True):
            if girilen_kod:
                query = "SELECT * FROM kampanyalar WHERE kod = :kod AND durum = 'Aktif'"
                kupon_df = get_data(query, {"kod": girilen_kod.upper()})
                if not kupon_df.empty:
                    kupon_detay = kupon_df.iloc[0]
                    indirim = (ilk_toplam_tutar * kupon_detay['deger'] / 100) if kupon_detay['tip'] == 'Yüzde (%)' else \
                    kupon_detay['deger']
                    st.session_state.indirim_tutari = min(indirim, ilk_toplam_tutar)
                    st.session_state.uygulanan_kupon = girilen_kod.upper()
                    st.rerun()
                else:
                    st.error("Kod Geçersiz!")
                    st.session_state.indirim_tutari = 0
                    st.session_state.uygulanan_kupon = ""

    son_tutar = ilk_toplam_tutar - st.session_state.indirim_tutari

    if st.session_state.indirim_tutari > 0:
        st.markdown(
            f"<div class='summary-row' style='color:#ffeb3b;'><span>İndirim ({escape(str(st.session_state.uygulanan_kupon))}):</span> <b>-{st.session_state.indirim_tutari:,.2f} ₺</b></div>",
            unsafe_allow_html=True)
        st.markdown(
            f"<div class='total-price-box'><span class='old-price'>{ilk_toplam_tutar:,.2f} ₺</span>{son_tutar:,.2f} ₺</div>",
            unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='total-price-box'>{son_tutar:,.2f} ₺</div>", unsafe_allow_html=True)

    st.markdown('<br>', unsafe_allow_html=True)

    # --- SÖZLEŞME VE ONAY KISMI ---
    sozlesme_metni = b"Mesafeli Satis Sozlesmesi: Bilet kurallari TCDD yonetmeliklerine tabidir."

    st.download_button(
        label="📄 Mesafeli Satış Sözleşmesi'ni İndir ve Oku",
        data=sozlesme_metni,
        file_name="mesafeli_satis_sozlesmesi.txt",
        mime="text/plain"
    )

    onay = st.checkbox("Bilet Kurallarını ve Sözleşmeyi okudum, onaylıyorum.", value=False)

    if st.button("✅ GÜVENLİ ÖDEME YAP", type="primary", use_container_width=True, disabled=not onay):

        # Basit Form Kontrolleri
        if len(telefon) < 10 or not telefon.isdigit():
            st.error("⚠️ Lütfen geçerli bir 10 haneli cep telefonu numarası giriniz (Örn: 5551234567).")
        elif len(kart_no.replace(" ", "")) < 16:
            st.error("⚠️ Kredi kartı numarası 16 haneli olmalıdır.")
        elif not kart_isim:
            st.error("⚠️ Lütfen kart üzerindeki ismi giriniz.")
        elif len(cvv) < 3 or not cvv.isdigit():
            st.error("⚠️ Lütfen 3 haneli CVV kodunu giriniz.")
        else:
            with st.spinner("Ödeme işlemi gerçekleştiriliyor..."):
                time.sleep(1.5)
                pnr_ana = generate_pnr()
                alici = st.session_state.get('bilet_alici', {})

                bolen = bilet_adeti * (2 if is_gidis_donus else 1)
                tek_bilet_fiyat = float(son_tutar / bolen) if bolen > 0 else float(son_tutar)

                try:
                    for i, koltuk in enumerate(g_koltuklar):
                        b_pnr = f"{pnr_ana}G-{i + 1}" if is_gidis_donus else f"{pnr_ana}-{i + 1}"
                        execute_query(
                            "INSERT INTO biletler (pnr, sefer_id, tc_kimlik, ad_soyad, koltuk_no, cinsiyet, fiyat) VALUES (:p, :s, :tc, :ad, :k, :c, :f)",
                            {"p": b_pnr, "s": g_sefer['sefer_id'], "tc": alici.get('tc'), "ad": alici.get('ad_soyad'),
                             "k": koltuk, "c": alici.get('cinsiyet'), "f": tek_bilet_fiyat})
                    execute_query("UPDATE seferler SET satilan = satilan + :adet WHERE sefer_id = :sid",
                                  {"adet": len(g_koltuklar), "sid": g_sefer['sefer_id']})

                    if is_gidis_donus:
                        for i, koltuk in enumerate(d_koltuklar):
                            b_pnr = f"{pnr_ana}D-{i + 1}"
                            execute_query(
                                "INSERT INTO biletler (pnr, sefer_id, tc_kimlik, ad_soyad, koltuk_no, cinsiyet, fiyat) VALUES (:p, :s, :tc, :ad, :k, :c, :f)",
                                {"p": b_pnr, "s": d_sefer['sefer_id'], "tc": alici.get('tc'),
                                 "ad": alici.get('ad_soyad'), "k": koltuk, "c": alici.get('cinsiyet'),
                                 "f": tek_bilet_fiyat})
                        execute_query("UPDATE seferler SET satilan = satilan + :adet WHERE sefer_id = :sid",
                                      {"adet": len(d_koltuklar), "sid": d_sefer['sefer_id']})

                    st.balloons()
                    st.success("✅ ÖDEME BAŞARILI!")

                    st.session_state.secilen_koltuklar_gidis = []
                    st.session_state.secilen_koltuklar_donus = []
                    st.session_state.secilen_sefer_gidis = None
                    st.session_state.secilen_sefer_donus = None
                    st.session_state.indirim_tutari = 0
                    st.session_state.uygulanan_kupon = ""

                    time.sleep(2.5)
                    st.switch_page("pages/biletlerim.py")

                except Exception as e:
                    st.error(f"❌ Veritabanı kayıt hatası: {e}")