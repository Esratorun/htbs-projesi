from html import escape
import streamlit as st
import pandas as pd
import time
from datetime import datetime, timedelta

from components import menu_olustur
from database import get_data, execute_query

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="HTBS | Biletlerim", page_icon="🎫", layout="wide", initial_sidebar_state="collapsed")

menu_olustur()
st.markdown("""<div style="margin-bottom: 15px;"><label for="menu-toggle" style="font-size: 26px; cursor: pointer; color: #111;">☰ Menü</label></div>""", unsafe_allow_html=True)

# --- CSS: MODERN TASARIM ---
st.markdown("""
<style>
[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"] { display: none !important; }
.stApp { background-color: #f4f6f9; }
.ticket-card {
    background-color: white; border-radius: 12px; padding: 20px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.06); margin-bottom: 20px;
    border-left: 6px solid #1a237e; transition: transform 0.2s ease;
}
.ticket-card.cancelled {
    border-left: 6px solid #d32f2f;
    opacity: 0.75;
}
.ticket-header { font-size: 20px; font-weight: 900; color: #111; margin-bottom: 12px; border-bottom: 1px solid #eee; padding-bottom: 10px; display: flex; justify-content: space-between;}
.ticket-detail { color: #444; font-size: 15px; line-height: 1.8; }
.badge { background-color: #e8eaf6; color: #1a237e; padding: 5px 12px; border-radius: 6px; font-weight: bold; font-size: 14px; }
.status-active { color: #2e7d32; font-weight: bold; }
.status-cancelled { color: #d32f2f; font-weight: bold; }
.pnr-text { color: #d32f2f; font-weight: 900; letter-spacing: 1px; }
</style>
""", unsafe_allow_html=True)

# --- ÜST BAR ---
st.markdown("<br>", unsafe_allow_html=True)

st.markdown("### 🎫 Biletlerim ve İptal/İade İşlemleri")

# ==========================================
# 1. GİRİŞ KONTROLÜ (ÇİFT TEYİTLİ GARANTİLİ YÖNTEM)
# ==========================================
kullanici_giris_yapti_mi = st.session_state.get("logged_in", False) or "current_user" in st.session_state

if not kullanici_giris_yapti_mi:
    st.warning("⚠️ Biletlerinizi görüntülemek veya iptal etmek için lütfen önce üye girişi yapınız.")
    st.page_link("pages/giris.py", label="Giriş Yap / Kayıt Ol", icon="🔑")
    st.stop()

# 2. KULLANICI BİLGİSİNİ AL (Güvenli Çekim)
user = st.session_state.get("current_user", {})

# Kullanıcı sözlük (dict) formatındaysa verileri güvenle al
if isinstance(user, dict):
    tc_no = user.get("tc_kimlik", "")
    ad_soyad = user.get("ad_soyad", user.get("ad", "Yolcumuz"))
else:
    # Farklı bir formatta kaydedildiyse yedeğe düş
    tc_no = getattr(user, "tc_kimlik", "")
    ad_soyad = getattr(user, "ad_soyad", "Yolcumuz")

if not tc_no:
    st.error("Kullanıcı kimliğiniz okunamadı. Lütfen sayfayı yenileyin veya tekrar giriş yapın.")
    st.stop()

st.success(f"Hoş geldin {ad_soyad}, sistemde kayıtlı seyahat geçmişiniz aşağıdadır:")

# ==========================================
# 3. VERİTABANINDAN BİLETLERİ ÇEK
# ==========================================
query = """
        SELECT b.pnr, \
               b.koltuk_no, \
               b.ad_soyad, \
               b.cinsiyet, \
               b.bilet_durumu, \
               b.fiyat,
               s.kalkis, \
               s.varis, \
               s.tarih, \
               s.saat, \
               s.tren_tipi, \
               s.sefer_id
        FROM biletler b
                 JOIN seferler s ON b.sefer_id = s.sefer_id
        WHERE b.tc_kimlik = :tc
        ORDER BY s.tarih DESC, s.saat DESC \
        """

try:
    biletler_df = get_data(query, {"tc": tc_no})

    if biletler_df.empty:
        st.info("📌 Henüz alınmış bir biletiniz bulunmamaktadır.")
        st.page_link("anaSayfa.py", label="Yeni Bilet Almak İçin Tıklayın", icon="🚄")
    else:
        # Biletleri ekrana basıyoruz
        for index, row in biletler_df.iterrows():

            is_aktif = row.get('bilet_durumu', 'Aktif') == 'Aktif'
            durum_html = '<span class="status-active">✓ AKTİF / ONAYLANDI</span>' if is_aktif else '<span class="status-cancelled">❌ İPTAL EDİLDİ (İADE BEKLİYOR)</span>'
            card_class = "ticket-card" if is_aktif else "ticket-card cancelled"

            st.markdown(f"""
            <div class="{card_class}">
                <div class="ticket-header">
                    <span>📍 {escape(str(row['kalkis']))} ➔ {escape(str(row['varis']))}</span>
                    {durum_html}
                </div>
                <div class="ticket-detail">
                    <b>🎫 PNR Kodu:</b> <span class="pnr-text">{escape(str(row['pnr']))}</span><br>
                    <b>📅 Tarih:</b> {escape(str(row['tarih']))} | <b>🕒 Saat:</b> {escape(str(row['saat']))}<br>
                    <b>🚄 Tren Bilgisi:</b> {escape(str(row['tren_tipi']))} (Sefer No: #{escape(str(row['sefer_id']))})<br>
                    <b>👤 Yolcu:</b> {escape(str(row['ad_soyad']))} ({escape(str(row['cinsiyet']))}) | <b>💰 Tutar:</b> {escape(str(row.get('fiyat', '---')))} TL<br>
                    <br>
                    <b>💺 Koltuk Numaranız:</b> <span class="badge">{escape(str(row['koltuk_no']))}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # EĞER BİLET AKTİFSE İPTAL BUTONUNU GÖSTER
            if is_aktif:
                c1, c2 = st.columns([4, 1])
                with c2:
                    if st.button("❌ Bileti İptal Et", key=f"iptal_{row['pnr']}", type="secondary",
                                 use_container_width=True):

                        # Zaman Kontrolü (15 dk kuralı)
                        try:
                            tarih_str = str(row['tarih']).split()[0]
                            saat_str = str(row['saat']).strip()
                            sefer_zamani = datetime.strptime(f"{tarih_str} {saat_str}", "%Y-%m-%d %H:%M")
                            zaman_farki = sefer_zamani - datetime.now()
                            iptal_edilebilir = zaman_farki > timedelta(minutes=15)
                        except Exception:
                            iptal_edilebilir = True

                        if not iptal_edilebilir:
                            st.error("⚠️ Seferin kalkmasına 15 dakikadan az kaldığı için bu bilet iptal edilemez.")
                        else:
                            with st.spinner("İptal işleminiz gerçekleştiriliyor..."):
                                try:
                                    # Veritabanında bileti iptal et ve koltuğu boşa çıkar
                                    execute_query("UPDATE biletler SET bilet_durumu = 'İptal Edildi' WHERE pnr = :pnr",
                                                  {"pnr": row['pnr']})
                                    execute_query(
                                        "UPDATE seferler SET satilan = satilan - 1 WHERE sefer_id = :sid AND satilan > 0",
                                        {"sid": row['sefer_id']})

                                    st.success(f"✅ Başarılı! {row['pnr']} kodlu biletiniz iptal edildi.")
                                    time.sleep(1.5)
                                    st.rerun()
                                except Exception as err:
                                    st.error(f"İşlem sırasında hata oluştu: {err}")

                st.markdown("<hr style='border-color:#f0f0f0;'>", unsafe_allow_html=True)

except Exception as e:
    st.error("Veritabanı bağlantısında veya sorgusunda bir sorun oluştu.")
    print(f"Hata Detayı: {e}")