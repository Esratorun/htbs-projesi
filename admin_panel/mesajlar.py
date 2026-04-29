import streamlit as st
import pandas as pd
import time
from database import get_data, execute_query


def goster():
    st.markdown("## ✉️ Gelen Mesajlar ve Destek Talepleri")
    st.markdown("Kullanıcılardan gelen mesajları buradan arayabilir, e-posta ile yanıtlayabilir veya silebilirsiniz.")

    # 1. Veritabanından destek taleplerini çek
    try:
        talepler = get_data("SELECT * FROM destek_talepleri ORDER BY olusturma_tarihi DESC")
    except Exception as e:
        st.error("Veritabanından mesajlar çekilemedi. Bağlantınızı kontrol edin.")
        return

    if talepler.empty:
        st.info("Sistemde kayıtlı herhangi bir mesaj bulunmuyor.")
        return

    # ==========================================
    # 🔍 2. AKILLI ARAMA MOTORU
    # ==========================================
    arama_sorgusu = st.text_input("🔍 Mesajlarda Ara...",
                                  placeholder="İsim, E-posta, T.C., Konu veya Mesaj içeriği girin...")

    if arama_sorgusu:
        arama = arama_sorgusu.lower()
        # Tüm sütunlarda eşleşme arıyoruz
        mask = (
                talepler['ad_soyad'].astype(str).str.lower().str.contains(arama) |
                talepler['email'].astype(str).str.lower().str.contains(arama) |
                talepler['konu'].astype(str).str.lower().str.contains(arama) |
                talepler['mesaj'].astype(str).str.lower().str.contains(arama) |
                talepler['tc_kimlik'].astype(str).str.lower().str.contains(arama)
        )
        talepler = talepler[mask]

        if talepler.empty:
            st.warning(f"'{arama_sorgusu}' aramasına uygun hiçbir mesaj bulunamadı.")
            return

    # Ortak Silme Fonksiyonu
    def mesaj_sil(talep_id):
        try:
            execute_query("DELETE FROM destek_talepleri WHERE talep_id = :tid", {"tid": talep_id})
            st.success("🗑️ Mesaj kalıcı olarak silindi!")
            time.sleep(1)
            st.rerun()
        except Exception as e:
            st.error(f"Silme işlemi başarısız oldu: {e}")

    # ==========================================
    # 3. SEKMELER (Bekleyenler ve Yanıtlananlar)
    # ==========================================
    tab1, tab2 = st.tabs(["⏳ Bekleyen Mesajlar", "✅ Yanıtlananlar"])

    # --- 1. SEKME: BEKLEYEN (YENİ) MESAJLAR ---
    with tab1:
        bekleyenler = talepler[talepler['durum'] == 'Bekliyor']
        if bekleyenler.empty:
            st.success("Harika! Bekleyen hiçbir mesajınız yok.")
        else:
            for index, row in bekleyenler.iterrows():
                with st.expander(f"🔴 Konu: {row['konu']} | Gönderen: {row['ad_soyad']}"):

                    c_info, c_btn = st.columns([4, 1])
                    with c_info:
                        st.write(f"**Tarih:** {row['olusturma_tarihi']}")
                        st.write(f"**E-Posta:** {row['email']} | **T.C. No:** {row.get('tc_kimlik', 'Belirtilmemiş')}")
                    with c_btn:
                        # SİLME BUTONU
                        if st.button("🗑️ Mesajı Sil", key=f"del_bekleyen_{row['talep_id']}", type="secondary",
                                     use_container_width=True):
                            mesaj_sil(row['talep_id'])

                    st.info(f"**Gelen Mesaj:**\n\n{row['mesaj']}")
                    st.markdown("---")

                    # E-POSTA YANITLAMA FORMU
                    with st.form(key=f"yanit_formu_{row['talep_id']}"):
                        cevap_metni = st.text_area("Kullanıcıya E-posta Yanıtınız:",
                                                   placeholder="Sayın kullanıcımız...")

                        if st.form_submit_button("E-posta Gönder ve Kapat", type="primary"):
                            if cevap_metni.strip():
                                try:
                                    execute_query(
                                        "UPDATE destek_talepleri SET cevap = :cevap, durum = 'Cevaplandı' WHERE talep_id = :tid",
                                        {"cevap": cevap_metni, "tid": row['talep_id']}
                                    )
                                    st.success(f"Yanıtınız '{row['email']}' adresine e-posta olarak gönderildi!")
                                    time.sleep(1.5)
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Veritabanı hatası: {e}")
                            else:
                                st.error("Lütfen göndermeden önce bir yanıt metni yazın.")

    # --- 2. SEKME: YANITLANAN (GEÇMİŞ) MESAJLAR ---
    with tab2:
        cevaplananlar = talepler[talepler['durum'] == 'Cevaplandı']
        if cevaplananlar.empty:
            st.info("Henüz yanıtlanmış bir mesaj bulunmuyor.")
        else:
            for index, row in cevaplananlar.iterrows():
                with st.expander(f"🟢 Konu: {row['konu']} | Gönderen: {row['ad_soyad']}"):

                    c_info, c_btn = st.columns([4, 1])
                    with c_info:
                        st.write(f"**Tarih:** {row['olusturma_tarihi']} | **E-Posta:** {row['email']}")
                    with c_btn:
                        # SİLME BUTONU (Yanıtlananları da silebilirsin)
                        if st.button("🗑️ Sil", key=f"del_cevaplanan_{row['talep_id']}", type="secondary",
                                     use_container_width=True):
                            mesaj_sil(row['talep_id'])

                    st.write(f"**Kullanıcının Mesajı:** {row['mesaj']}")
                    st.success(f"**Gönderdiğiniz E-posta Yanıtı:**\n\n{row['cevap']}")