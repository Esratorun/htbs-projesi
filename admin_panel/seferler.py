from html import escape
import streamlit as st
import pandas as pd
from datetime import date
import time
from database import get_data, execute_query


# --- TÜRKÇE KARAKTER TEMİZLEYİCİ ---
def tr_to_en(metin):
    if not isinstance(metin, str):
        return metin
    harfler = str.maketrans("ıİğĞüÜşŞöÖçÇ", "iIgGuUsSoOcC")
    return metin.translate(harfler)


def goster():
    # --- MODERN SİYAH YAZI VE KART CSS'İ ---
    st.markdown("""
    <style>
    /* Tüm Form Etiketlerini ve Input Yazılarını Siyah Yap */
    .stTextInput label, .stSelectbox label, .stNumberInput label, .stDateInput label, .stTimeInput label { 
        color: #000000 !important; font-weight: 600 !important; 
    }
    .stTextInput input, .stSelectbox div, .stNumberInput input { 
        color: #000000 !important; font-weight: 500 !important; 
    }
    .secili-sefer-kart { 
        background-color: #ffffff; padding: 20px; border-radius: 15px; 
        border-left: 5px solid #00c6ff; box-shadow: 0 4px 15px rgba(0,0,0,0.05); 
        margin-top: 15px; margin-bottom: 15px; color: #000000;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("### 🚆 Sefer Yönetimi & Rota Kontrolü\n<hr>", unsafe_allow_html=True)

    # 1. VERİTABANINDAN SEFERLERİ ÇEK
    df = get_data("SELECT * FROM seferler")

    t1, t2, t3 = st.tabs(["📋 Sefer Listesi", "➕ Yeni Sefer Ekle", "🛠️ Düzenle / Sil"])

    # --- 1. SEKME: LİSTELEME VE SIRALAMA ---
    with t1:
        if df.empty:
            st.warning("Veritabanında henüz hiç sefer yok.")
        else:
            c_ara, c_sirala = st.columns([3, 1])
            with c_ara:
                arama = st.text_input("🔍 Kalkış veya Varış noktası ara...", key="sefer_arama_ana")
            with c_sirala:
                siralama = st.selectbox("Sıralama Ölçütü",
                                        ["Tarih (En Yakın)", "Tarih (En Uzak)", "Fiyat (Artan)", "Kapasite (Azalan)"])

            filtrelenmis = df.copy()
            if arama:
                mask = (filtrelenmis['kalkis'].str.contains(arama, case=False, na=False) |
                        filtrelenmis['varis'].str.contains(arama, case=False, na=False) |
                        filtrelenmis['sefer_id'].str.contains(arama, case=False, na=False))
                filtrelenmis = filtrelenmis[mask]

            # Sıralama Mantığı
            if siralama == "Tarih (En Yakın)":
                filtrelenmis = filtrelenmis.sort_values(by=["tarih", "saat"], ascending=True)
            elif siralama == "Tarih (En Uzak)":
                filtrelenmis = filtrelenmis.sort_values(by=["tarih", "saat"], ascending=False)
            elif siralama == "Fiyat (Artan)":
                filtrelenmis = filtrelenmis.sort_values(by="fiyat", ascending=True)
            elif siralama == "Kapasite (Azalan)":
                filtrelenmis = filtrelenmis.sort_values(by="kapasite", ascending=False)

            # Doluluk durumlarını ekleyelim
            if not filtrelenmis.empty:
                filtrelenmis["Durum"] = filtrelenmis.apply(
                    lambda r: "🔴 Dolu" if r["satilan"] >= r["kapasite"] else "🟢 Aktif", axis=1)

            gosterim_df = filtrelenmis[
                ["sefer_id", "kalkis", "varis", "tarih", "saat", "fiyat", "kapasite", "satilan", "tren_tipi", "Durum"]]
            gosterim_df.columns = ["Sefer ID", "Kalkış", "Varış", "Tarih", "Saat", "Fiyat(₺)", "Kapasite", "Satılan",
                                   "Tip", "Durum"]
            st.dataframe(gosterim_df, use_container_width=True, hide_index=True)

    # --- 2. SEKME: YENİ SEFER EKLE (DEĞİŞTİRİLMEDİ) ---
    with t2:
        with st.form("yeni_sefer_formu"):
            st.markdown("#### Yeni Sefer Bilgileri")
            c1, c2 = st.columns(2)
            with c1:
                y_id = st.text_input("Sefer ID (Örn: YHT-101)")
                y_kalkis = st.selectbox("Kalkış", ["Ankara", "İstanbul", "İzmir", "Eskişehir", "Konya"])
                y_varis = st.selectbox("Varış", ["İstanbul", "Ankara", "İzmir", "Eskişehir", "Konya"])
                y_tip = st.selectbox("Tren Tipi", ["YHT Ekspres", "Standart YHT", "Ana Hat"])
            with c2:
                y_tarih = st.date_input("Tarih")
                y_saat = st.time_input("Saat")
                y_fiyat = st.number_input("Bilet Fiyatı (₺)", min_value=100, value=450, step=10)
                y_kapasite = st.number_input("Vagon Kapasitesi", min_value=50, value=400, step=10)

            if st.form_submit_button("➕ Veritabanına Ekle", type="primary"):
                if y_id and y_kalkis != y_varis:
                    try:
                        id_temiz = tr_to_en(y_id)
                        kalkis_temiz = tr_to_en(y_kalkis)
                        varis_temiz = tr_to_en(y_varis)
                        tip_temiz = tr_to_en(y_tip)

                        sorgu = """
                            INSERT INTO seferler (sefer_id, kalkis, varis, tarih, saat, fiyat, kapasite, satilan, tren_tipi)
                            VALUES (:sid, :kalkis, :varis, :tarih, :saat, :fiyat, :kapasite, 0, :tip)
                        """
                        execute_query(sorgu, {"sid": id_temiz, "kalkis": kalkis_temiz, "varis": varis_temiz,
                                              "tarih": str(y_tarih), "saat": y_saat.strftime('%H:%M'),
                                              "fiyat": float(y_fiyat), "kapasite": int(y_kapasite), "tip": tip_temiz})
                        st.balloons()
                        st.success(f"✅ {id_temiz} kodlu sefer veritabanına eklendi!")
                        time.sleep(1)
                        st.rerun()
                    except Exception as e:
                        st.error(f"Ekleme hatası: {e}")
                else:
                    st.error("⚠️ Lütfen geçerli bir Sefer ID girin ve farklı şehirler seçin.")

    # --- 3. SEKME: İNTERAKTİF DÜZENLEME VE SİLME ---
    with t3:
        if df.empty:
            st.info("Düzenlenecek sefer bulunmuyor.")
        else:
            st.markdown("#### 🔍 İşlem Yapılacak Seferi Tablodan Seçin")
            # İnteraktif tablo
            secim_olayi = st.dataframe(
                df[["sefer_id", "kalkis", "varis", "tarih", "saat"]],
                use_container_width=True,
                hide_index=True,
                on_select="rerun",
                selection_mode="single-row"
            )

            if len(secim_olayi.selection.rows) > 0:
                s_indeks = secim_olayi.selection.rows[0]
                s_verisi = df.iloc[s_indeks]
                secili_id = s_verisi["sefer_id"]

                st.markdown(
                    f"<div class='secili-sefer-kart'>📍 <b>Seçili Sefer:</b> {secili_id} | {escape(str(s_verisi['kalkis']))} ➔ {escape(str(s_verisi['varis']))}</div>",
                    unsafe_allow_html=True)

                # --- DÜZENLEME FORMU ---
                with st.expander("📝 Sefer Bilgilerini Güncelle", expanded=True):
                    with st.form(f"edit_form_{secili_id}"):
                        ec1, ec2 = st.columns(2)
                        with ec1:
                            e_kalkis = st.text_input("Kalkış", value=s_verisi["kalkis"])
                            e_varis = st.text_input("Varış", value=s_verisi["varis"])
                            e_fiyat = st.number_input("Fiyat (₺)", value=float(s_verisi["fiyat"]))
                        with ec2:
                            e_tarih = st.date_input("Tarih", value=pd.to_datetime(s_verisi["tarih"]))
                            e_saat = st.time_input("Saat", value=pd.to_datetime(str(s_verisi["saat"])).time())
                            e_kapasite = st.number_input("Kapasite", value=int(s_verisi["kapasite"]))

                        if st.form_submit_button("💾 Değişiklikleri Kaydet"):
                            execute_query("""
                                UPDATE seferler SET 
                                kalkis=:kalkis, varis=:varis, 
                                fiyat=:fiyat, tarih=:tarih, saat=:saat, kapasite=:kapasite
                                WHERE sefer_id=:sid
                            """, {"kalkis": tr_to_en(e_kalkis), "varis": tr_to_en(e_varis), "fiyat": float(e_fiyat),
                                  "tarih": str(e_tarih), "saat": str(e_saat), "kapasite": int(e_kapasite),
                                  "sid": str(secili_id)})
                            st.toast("Sefer Güncellendi!", icon="✅")
                            time.sleep(1)
                            st.rerun()

                # --- SİLME BUTONU ---
                if st.button("🗑️ Seferi Veritabanından Tamamen Sil", type="primary", use_container_width=True):
                    if s_verisi["satilan"] > 0:
                        st.error(
                            f"⚠️ Bu seferde satılmış {s_verisi['satilan']} bilet var! Önce biletleri silmelisiniz.")
                    else:
                        execute_query("DELETE FROM seferler WHERE sefer_id = :sid", {"sid": str(secili_id)})
                        st.success(f"✅ {secili_id} seferi silindi!")
                        time.sleep(1)
                        st.rerun()
            else:
                st.info("👆 Düzenlemek veya silmek istediğiniz seferin üzerine tıklayın.")