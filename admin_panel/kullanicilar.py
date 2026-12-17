from html import escape
import streamlit as st
import time
from guvenlik import hashle
from database import get_data, execute_query


# --- TÜRKÇE KARAKTER TEMİZLEYİCİ ---
def tr_to_en(metin):
    if not isinstance(metin, str):
        return metin
    harfler = str.maketrans("ıİğĞüÜşŞöÖçÇ", "iIgGuUsSoOcC")
    return metin.translate(harfler)


def goster():
    # --- MODERN GÖRÜNÜM VE SİYAH YAZI CSS'İ ---
    st.markdown("""
    <style>
    [data-testid="stAlert"] { border-radius: 12px !important; padding: 16px !important; box-shadow: 0 10px 25px rgba(0,0,0,0.1) !important; border: none !important; font-weight: 500 !important; }
    .stTextInput label, .stSelectbox label { color: #000000 !important; font-weight: 600 !important; }
    .stTextInput input { color: #000000 !important; font-weight: 500 !important; }
    .secili-kisi-kart { background-color: #ffffff; padding: 20px; border-radius: 15px; border-left: 5px solid #4776E6; box-shadow: 0 4px 15px rgba(0,0,0,0.05); margin-top: 15px; margin-bottom: 15px;}
    </style>
    """, unsafe_allow_html=True)

    st.markdown("### 👤 Kullanıcı Yönetimi & CRM\n<hr>", unsafe_allow_html=True)

    df = get_data("SELECT * FROM kullanicilar")
    t1, t2, t3 = st.tabs(["📋 Kullanıcı Listesi", "➕ Yeni Kullanıcı Ekle", "⚙️ Düzenle / Banla / Sil"])

    # --- 1. SEKME: KULLANICI LİSTESİ ---
    with t1:
        if df.empty:
            st.warning("Sistemde henüz kayıtlı kullanıcı yok.")
        else:
            c_ara, c_sirala = st.columns([3, 1])
            with c_ara:
                arama_metni = st.text_input("🔍 İsim, TC veya E-Posta ile ara...", key="liste_arama")
            with c_sirala:
                siralama = st.selectbox("Sıralama Ölçütü",
                                        ["Kayıt Tarihi (En Yeni)", "Kayıt Tarihi (En Eski)", "İsim (A-Z)",
                                         "İsim (Z-A)"])

            filtreli_df = df.copy()
            if arama_metni:
                mask = (filtreli_df['ad_soyad'].str.contains(arama_metni, case=False, na=False) |
                        filtreli_df['tc_kimlik'].str.contains(arama_metni, case=False, na=False) |
                        filtreli_df['email'].str.contains(arama_metni, case=False, na=False))
                filtreli_df = filtreli_df[mask]

            if siralama == "İsim (A-Z)":
                filtreli_df = filtreli_df.sort_values(by="ad_soyad", ascending=True)
            elif siralama == "İsim (Z-A)":
                filtreli_df = filtreli_df.sort_values(by="ad_soyad", ascending=False)
            elif siralama == "Kayıt Tarihi (En Eski)":
                filtreli_df = filtreli_df.sort_values(by="kayit_tarihi", ascending=True)
            else:
                filtreli_df = filtreli_df.sort_values(by="kayit_tarihi", ascending=False)

            gosterim_df = filtreli_df.drop(columns=["sifre", "id"], errors='ignore')
            gosterim_df.columns = ["Ad Soyad", "TC Kimlik", "E-Posta", "Rol", "Durum", "Kayıt Tarihi"]
            st.dataframe(gosterim_df, use_container_width=True, hide_index=True)

    # --- 2. SEKME: YENİ KULLANICI EKLE (TEMİZLEME ÖZELLİKLİ) ---
    with t2:
        # Formun sıfırlanması için session_state kontrolü
        if "kayit_form_key" not in st.session_state:
            st.session_state.kayit_form_key = 0

        with st.form(key=f"yeni_kullanici_formu_{st.session_state.kayit_form_key}"):
            st.markdown("#### Yeni Hesap Oluştur")
            c1, c2 = st.columns(2)
            with c1:
                yeni_tc = st.text_input("TC Kimlik No (11 Hane)", max_chars=11)
                yeni_ad = st.text_input("Ad Soyad")
                yeni_rol = st.selectbox("Rolü", ["Kullanici", "Admin"])
            with c2:
                yeni_email = st.text_input("E-Posta Adresi")
                yeni_sifre = st.text_input("Geçici Şifre", type="password")
                yeni_durum = st.selectbox("Hesap Durumu", ["Aktif", "Banli"])

            if st.form_submit_button("➕ Kullanıcıyı Kaydet", type="primary"):
                if len(yeni_tc) == 11 and yeni_ad and yeni_email and yeni_sifre:
                    try:
                        ad_temiz = tr_to_en(yeni_ad)
                        email_temiz = tr_to_en(yeni_email)
                        sorgu = ("INSERT INTO kullanicilar (tc_kimlik, ad_soyad, email, sifre, rol, durum) "
                                 "VALUES (:tc, :ad, :email, :sifre, :rol, :durum)")
                        execute_query(sorgu, {"tc": yeni_tc, "ad": ad_temiz, "email": email_temiz,
                                              "sifre": hashle(yeni_sifre), "rol": yeni_rol, "durum": yeni_durum})

                        st.balloons()
                        st.toast(f"Başarılı! {ad_temiz} eklendi.", icon="🎉")
                        st.success(f"✅ BAŞARILI: {ad_temiz} adlı kullanıcı kaydedildi!")

                        # Formu sıfırlamak için key'i değiştiriyoruz
                        st.session_state.kayit_form_key += 1
                        time.sleep(1.5)
                        st.rerun()
                    except Exception as e:
                        st.error("⚠️ HATA: Bu TC veya E-Posta zaten kayıtlı!")
                else:
                    st.warning("⚠️ Lütfen tüm alanları (11 hane TC dahil) doldurun.")

    # --- 3. SEKME: İNTERAKTİF DÜZENLEME ---
    with t3:
        if not df.empty:
            st.markdown("#### 🔍 Düzenlenecek Kişiyi Tablodan Seçin")
            arama_edit = st.text_input("Aramak için yazın...", key="edit_arama")

            edit_df = df.copy()
            if arama_edit:
                mask2 = (edit_df['ad_soyad'].str.contains(arama_edit, case=False, na=False) |
                         edit_df['tc_kimlik'].str.contains(arama_edit, case=False, na=False) |
                         edit_df['email'].str.contains(arama_edit, case=False, na=False))
                edit_df = edit_df[mask2]
            else:
                edit_df = edit_df.sort_values(by="kayit_tarihi", ascending=False).head(5)

            goster_edit_df = edit_df.drop(columns=["sifre", "id", "kayit_tarihi"], errors='ignore')

            # İnteraktif Tablo
            secim_olayi = st.dataframe(
                goster_edit_df,
                use_container_width=True,
                hide_index=True,
                on_select="rerun",
                selection_mode="single-row"
            )

            if len(secim_olayi.selection.rows) > 0:
                gercek_indeks = secim_olayi.selection.rows[0]
                u_data = edit_df.iloc[gercek_indeks]
                secilen_tc = u_data["tc_kimlik"]

                st.markdown(
                    f"<div class='secili-kisi-kart'><b>Seçilen:</b> {escape(str(u_data['ad_soyad']))} | <b>Durum:</b> {escape(str(u_data['durum']))}</div>",
                    unsafe_allow_html=True)

                if secilen_tc == "00000000000":
                    st.error("👑 Süper Admin düzenlenemez.")
                else:
                    with st.expander("📝 Bilgileri Güncelle", expanded=True):
                        with st.form(f"edit_form_{secilen_tc}"):
                            d_ad = st.text_input("Ad Soyad", value=u_data["ad_soyad"])
                            d_email = st.text_input("E-Posta", value=u_data["email"])
                            d_sifre = st.text_input("Yeni Şifre (değişmeyecekse boş bırakın)", type="password")
                            d_rol = st.selectbox("Rol", ["Kullanici", "Admin"],
                                                 index=0 if u_data["rol"] == "Kullanici" else 1)

                            if st.form_submit_button("💾 Kaydet"):
                                execute_query(
                                    "UPDATE kullanicilar SET ad_soyad=:ad, email=:email, sifre=COALESCE(:sifre, sifre), rol=:rol WHERE tc_kimlik=:tc",
                                    {"ad": tr_to_en(d_ad), "email": tr_to_en(d_email), "sifre": hashle(d_sifre) if d_sifre else None,
                                     "rol": d_rol, "tc": str(secilen_tc)})
                                st.toast("Güncellendi!", icon="💾")
                                time.sleep(1)
                                st.rerun()

                    c_ban, c_sil = st.columns(2)
                    with c_ban:
                        btn_label = "🟢 Aktif Et" if u_data["durum"] == "Banli" else "🚫 Banla"
                        if st.button(btn_label, use_container_width=True):
                            yeni_durum = "Aktif" if u_data["durum"] == "Banli" else "Banli"
                            execute_query(
                                "UPDATE kullanicilar SET durum=:durum WHERE tc_kimlik=:tc",
                                {"durum": yeni_durum, "tc": str(secilen_tc)})
                            st.rerun()
                    with c_sil:
                        if st.button("🗑️ Tamamen Sil", type="primary", use_container_width=True):
                            try:
                                execute_query("DELETE FROM kullanicilar WHERE tc_kimlik=:tc", {"tc": str(secilen_tc)})
                                st.success("Silindi!")
                                time.sleep(1)
                                st.rerun()
                            except:
                                st.error("Bu kullanıcının biletleri var, silinemez!")
            else:
                st.info("👆 Düzenlemek için tablodan satıra tıklayın.")