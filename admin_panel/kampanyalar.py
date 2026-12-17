from html import escape
import streamlit as st
import time
import pandas as pd
from database import get_data, execute_query


# --- TÜRKÇE KARAKTER TEMİZLEYİCİ ---
def tr_to_en(metin):
    if not isinstance(metin, str): return metin
    harfler = str.maketrans("ıİğĞüÜşŞöÖçÇ", "iIgGuUsSoOcC")
    return metin.translate(harfler)


def goster():
    # --- MODERN TASARIM VE SİYAH YAZI CSS ---
    st.markdown("""
    <style>
    /* Tüm Form Etiketlerini ve Input Yazılarını Siyah Yap */
    .stTextInput label, .stSelectbox label, .stNumberInput label, .stDateInput label { 
        color: #000000 !important; font-weight: 600 !important; 
    }
    .stTextInput input, .stSelectbox div, .stNumberInput input { 
        color: #000000 !important; font-weight: 500 !important; 
    }
    /* Kampanya Kart Tasarımı */
    .kampanya-kart { 
        background-color: #ffffff; padding: 18px; border-radius: 12px; 
        border-left: 5px solid #FF4B4B; box-shadow: 0 4px 15px rgba(0,0,0,0.08); 
        margin-bottom: 20px; color: #000000;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("### 🎁 Kampanya & İndirim Kuponu Yönetimi\n<hr>", unsafe_allow_html=True)

    # 1. VERİLERİ ÇEK
    df = get_data("SELECT * FROM kampanyalar")

    t1, t2, t3 = st.tabs(["📋 Kampanya Listesi", "➕ Yeni Kampanya / Kupon", "⚙️ Düzenle / Kaldır"])

    # --- 1. SEKME: LİSTELEME VE ARAMA ---
    with t1:
        if df.empty:
            st.info("Sistemde henüz tanımlı bir kampanya bulunmuyor.")
        else:
            c_ara, c_filtre = st.columns([3, 1])
            with c_ara:
                arama = st.text_input("🔍 Kampanya adı veya koduna göre ara...", key="k_ara")

            f_df = df.copy()
            if arama:
                f_df = f_df[f_df['ad'].str.contains(arama, case=False, na=False) |
                            f_df['kod'].str.contains(arama, case=False, na=False)]

            st.dataframe(f_df, use_container_width=True, hide_index=True)

    # --- 2. SEKME: YENİ KAMPANYA EKLE (SÖZLÜK YAPILI GÜVENLİ YÖNTEM) ---
    with t2:
        if "k_form_key" not in st.session_state: st.session_state.k_form_key = 0

        with st.form(key=f"k_ekle_form_{st.session_state.k_form_key}"):
            st.markdown("#### Kampanya Detaylarını Girin")
            c1, c2 = st.columns(2)
            with c1:
                y_ad = st.text_input("Kampanya Adı", placeholder="Örn: Bahar İndirimi")
                y_kod = st.text_input("Kupon Kodu (Opsiyonel)", placeholder="Örn: BAHAR20")
                y_tip = st.selectbox("İndirim Tipi", ["Yüzde (%)", "Sabit Tutar (₺)"])
            with c2:
                y_deger = st.number_input("İndirim Miktarı", min_value=0.0, step=1.0)
                y_bas = st.date_input("Başlangıç Tarihi")
                y_bit = st.date_input("Bitiş Tarihi")

            if st.form_submit_button("🚀 Kampanyayı Oluştur", type="primary"):
                if y_ad and y_deger > 0:
                    try:
                        # Sözlük (Dictionary) tabanlı parametreli sorgu
                        sorgu = """
                                INSERT INTO kampanyalar (ad, kod, tip, deger, baslangic, bitis, durum)
                                VALUES (:ad, :kod, :tip, :deger, :bas, :bit, :durum) \
                                """
                        parametreler = {
                            "ad": y_ad,
                            "kod": y_kod.upper(),
                            "tip": y_tip,
                            "deger": y_deger,
                            "bas": y_bas,
                            "bit": y_bit,
                            "durum": 'Aktif'
                        }

                        execute_query(sorgu, parametreler)

                        st.session_state.k_form_key += 1
                        st.balloons()
                        st.success(f"✅ {y_ad} başarıyla tanımlandı!")
                        time.sleep(1.2)
                        st.rerun()
                    except Exception as e:
                        st.error(f"Hata oluştu: {e}")
                else:
                    st.warning("Lütfen kampanya adını ve indirim miktarını girin.")

    # --- 3. SEKME: DÜZENLE / SİL (İNTERAKTİF) ---
    with t3:
        if df.empty:
            st.info("İşlem yapılacak kampanya bulunmuyor.")
        else:
            st.markdown("#### İşlem Yapılacak Kampanyayı Tablodan Seçin")
            secim_olayi = st.dataframe(
                df[["ad", "kod", "tip", "deger", "durum"]],
                use_container_width=True, hide_index=True,
                on_select="rerun", selection_mode="single-row"
            )

            if len(secim_olayi.selection.rows) > 0:
                s_indeks = secim_olayi.selection.rows[0]
                k_data = df.iloc[s_indeks]
                k_id = int(k_data["id"])

                st.markdown(f"""<div class='kampanya-kart'>🔥 <b>Seçili:</b> {escape(str(k_data['ad']))} <br> 
                            <b>Kupon:</b> {escape(str(k_data['kod']))} | <b>Durum:</b> {escape(str(k_data['durum']))}</div>""",
                            unsafe_allow_html=True)

                with st.expander("📝 Kampanya Bilgilerini Güncelle", expanded=True):
                    with st.form(f"k_edit_{k_id}"):
                        e_ad = st.text_input("Kampanya Adı", value=k_data["ad"])
                        e_kod = st.text_input("Kupon Kodu", value=k_data["kod"])
                        e_deger = st.number_input("Değer", value=float(k_data["deger"]))
                        e_durum = st.selectbox("Durum", ["Aktif", "Pasif"],
                                               index=0 if k_data["durum"] == "Aktif" else 1)

                        if st.form_submit_button("💾 Değişiklikleri Kaydet"):
                            u_sorgu = "UPDATE kampanyalar SET ad=:ad, kod=:kod, deger=:deger, durum=:durum WHERE id=:id"
                            u_params = {
                                "ad": e_ad,
                                "kod": e_kod.upper(),
                                "deger": e_deger,
                                "durum": e_durum,
                                "id": k_id
                            }
                            execute_query(u_sorgu, u_params)
                            st.toast("Güncellendi!")
                            time.sleep(1)
                            st.rerun()

                if st.button("🗑️ Kampanyayı Tamamen Sil", type="primary", use_container_width=True):
                    execute_query("DELETE FROM kampanyalar WHERE id=:id", {"id": k_id})
                    st.success("Kampanya silindi!")
                    time.sleep(1)
                    st.rerun()
            else:
                st.info("👆 Düzenlemek veya silmek için listeden bir satıra tıklayın.")