from html import escape
import streamlit as st
import time
import random
import string
from database import get_data, execute_query


# --- PNR ÜRETİCİ ---
def generate_pnr():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=7))


def goster():
    # --- MODERN SİYAH YAZI VE HİZALAMA CSS'İ ---
    st.markdown("""
    <style>
    /* Tüm Form Etiketlerini ve Input Yazılarını Siyah Yap */
    .stTextInput label, .stSelectbox label, .stNumberInput label { color: #000000 !important; font-weight: 600 !important; }
    .stTextInput input, .stSelectbox div, .stNumberInput input { color: #000000 !important; font-weight: 500 !important; }

    .stAlert { border-radius: 12px; }
    .status-card { 
        background-color: #ffffff; padding: 15px; border-radius: 10px; 
        border-left: 5px solid #8E54E9; box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        margin-bottom: 20px; color: #000000;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("### 🎫 Gelişmiş Bilet Yönetimi & Gişe İşlemleri\n<hr>", unsafe_allow_html=True)

    # VERİLERİ ÇEK
    df_biletler = get_data("SELECT * FROM biletler")
    df_seferler = get_data("SELECT * FROM seferler")
    df_kullanicilar = get_data("SELECT tc_kimlik, ad_soyad FROM kullanicilar")

    t1, t2, t3 = st.tabs(["📋 Bilet Ara / Listele", "🎟️ Manuel Bilet Kes", "⚙️ Düzenle / İptal / Sil"])

    # --- 1. SEKME: ARAMA VE SIRALAMA ---
    with t1:
        c_ara, c_sirala = st.columns([2, 1])
        with c_ara:
            arama = st.text_input("🔍 PNR, TC veya Sefer ID ile bilet ara...", key="bilet_arama_input")
        with c_sirala:
            siralama = st.selectbox("Sıralama Ölçütü",
                                    ["Tarih (En Yeni)", "Tarih (En Eski)", "PNR (A-Z)", "Fiyat (Artan)",
                                     "Fiyat (Azalan)"])

        filtrelenmis = df_biletler.copy()

        # Arama Filtresi
        if arama:
            mask = (filtrelenmis['pnr'].str.contains(arama, case=False, na=False) |
                    filtrelenmis['kullanici_tc'].str.contains(arama, case=False, na=False) |
                    filtrelenmis['sefer_id'].str.contains(arama, case=False, na=False))
            filtrelenmis = filtrelenmis[mask]

        # Sıralama Mantığı
        if siralama == "Tarih (En Yeni)":
            filtrelenmis = filtrelenmis.sort_values(by="islem_tarihi", ascending=False)
        elif siralama == "Tarih (En Eski)":
            filtrelenmis = filtrelenmis.sort_values(by="islem_tarihi", ascending=True)
        elif siralama == "PNR (A-Z)":
            filtrelenmis = filtrelenmis.sort_values(by="pnr", ascending=True)
        elif siralama == "Fiyat (Artan)":
            filtrelenmis = filtrelenmis.sort_values(by="fiyat", ascending=True)
        elif siralama == "Fiyat (Azalan)":
            filtrelenmis = filtrelenmis.sort_values(by="fiyat", ascending=False)

        st.dataframe(filtrelenmis, use_container_width=True, hide_index=True)

    # --- 2. SEKME: MANUEL BİLET KES ---
    with t2:
        if df_seferler.empty: st.error("Sefer bulunamadı."); st.stop()

        with st.form("admin_satis_form"):
            c1, c2 = st.columns(2)
            with c1:
                s_id = st.selectbox("Sefer Seç", df_seferler["sefer_id"].tolist())
                k_list = df_kullanicilar["tc_kimlik"].tolist()
                k_format = lambda \
                    tc: f"{df_kullanicilar[df_kullanicilar['tc_kimlik'] == tc]['ad_soyad'].iloc[0]} ({tc})"
                yolcu = st.selectbox("Yolcu", k_list, format_func=k_format)

            with c2:
                dolu_olanlar = df_biletler[df_biletler["sefer_id"] == s_id]["koltuk_no"].tolist()
                tum_koltuklar = [f"{i}{h}" for i in range(1, 11) for h in ['A', 'B', 'C', 'D']]
                bos_koltuklar = [k for k in tum_koltuklar if k not in dolu_olanlar]

                secilen_k = st.selectbox("Boş Koltuk Seçiniz", bos_koltuklar)
                fiyat = st.number_input("Fiyat (₺)",
                                        value=float(df_seferler[df_seferler["sefer_id"] == s_id]["fiyat"].iloc[0]))

            if st.form_submit_button("🎟️ Bileti Oluştur", type="primary"):
                y_pnr = generate_pnr()
                execute_query(
                    "INSERT INTO biletler (pnr, kullanici_tc, sefer_id, koltuk_no, fiyat, odeme_durumu, bilet_durumu) "
                    "VALUES (:pnr, :tc, :sid, :koltuk, :fiyat, 'Gise Nakit', 'Aktif')",
                    {"pnr": y_pnr, "tc": str(yolcu), "sid": str(s_id), "koltuk": str(secilen_k), "fiyat": float(fiyat)})
                execute_query("UPDATE seferler SET satilan = satilan + 1 WHERE sefer_id = :sid", {"sid": str(s_id)})
                st.balloons();
                st.success(f"Bilet Hazır! PNR: {y_pnr}");
                time.sleep(1);
                st.rerun()

    # --- 3. SEKME: DÜZENLE / İPTAL ---
    with t3:
        st.markdown("#### 🔍 İşlem Yapılacak Bileti Seçin")
        secim_df = st.dataframe(df_biletler, use_container_width=True, hide_index=True, on_select="rerun",
                                selection_mode="single-row")

        if len(secim_df.selection.rows) > 0:
            bilet_verisi = df_biletler.iloc[secim_df.selection.rows[0]]
            pnr_kod = bilet_verisi["pnr"]
            mevcut_sefer = bilet_verisi["sefer_id"]

            st.markdown(
                f"<div class='status-card'>📎 <b>Seçili Bilet:</b> {escape(str(pnr_kod))} | <b>Mevcut Koltuk:</b> {escape(str(bilet_verisi['koltuk_no']))}</div>",
                unsafe_allow_html=True)

            panel_col1, panel_col2, panel_col3 = st.columns([1.2, 1, 1], gap="medium")

            with panel_col1:
                st.write("🔄 **Koltuk Değiştir**")
                dolu_k = df_biletler[df_biletler["sefer_id"] == mevcut_sefer]["koltuk_no"].tolist()
                tum_k = [f"{i}{h}" for i in range(1, 11) for h in ['A', 'B', 'C', 'D']]
                bos_k = [k for k in tum_k if k not in dolu_k]
                bos_k.insert(0, bilet_verisi["koltuk_no"])

                yeni_k = st.selectbox("Mevcut Boş Koltuklar", bos_k, key="edit_seat_select")
                if st.button("💾 Koltuğu Güncelle", use_container_width=True, type="primary"):
                    execute_query("UPDATE biletler SET koltuk_no = :koltuk WHERE pnr = :pnr",
                                  {"koltuk": str(yeni_k), "pnr": str(pnr_kod)})
                    st.toast("Koltuk Güncellendi!");
                    time.sleep(1);
                    st.rerun()

            with panel_col2:
                st.write("🚫 **Durum Yönetimi**")
                if bilet_verisi["bilet_durumu"] == "Aktif":
                    if st.button("🛑 Bileti İptal Et", use_container_width=True):
                        execute_query("UPDATE biletler SET bilet_durumu = 'Iptal Edildi' WHERE pnr = :pnr", {"pnr": str(pnr_kod)})
                        execute_query("UPDATE seferler SET satilan = satilan - 1 WHERE sefer_id = :sid", {"sid": str(mevcut_sefer)})
                        st.rerun()
                else:
                    st.warning("Bilet Zaten İptal.")

            with panel_col3:
                st.write("🗑️ **Veri Yönetimi**")
                if st.button("🗑️ Kaydı Tamamen Sil", use_container_width=True):
                    if bilet_verisi["bilet_durumu"] == "Aktif":
                        execute_query("UPDATE seferler SET satilan = satilan - 1 WHERE sefer_id = :sid", {"sid": str(mevcut_sefer)})
                    execute_query("DELETE FROM biletler WHERE pnr = :pnr", {"pnr": str(pnr_kod)})
                    st.toast("Kayıt Silindi!");
                    time.sleep(1);
                    st.rerun()
        else:
            st.info("👆 Düzenleme yapmak için listeden bir biletin üzerine tıklayın.")