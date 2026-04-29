import streamlit as st
import time


def goster():
    # --- ÜST BAŞLIK VE MENÜ İKONU ---
    c_logo, c_space = st.columns([9, 1])
    with c_logo:
        st.markdown("""
            <div style="display: flex; align-items: center;">
                <label for="admin-menu-toggle" class="admin-hamburger">☰</label>
                <h3 style="margin: 0; color: #111;">⚙️ Sistem Ayarları</h3>
            </div>
        """, unsafe_allow_html=True)

    st.markdown(
        "<p style='color:#666; margin-top:5px;'>Platformun iletişim, güvenlik ve operasyonel limitlerini buradan yönetebilirsiniz.</p>",
        unsafe_allow_html=True)
    st.markdown("<hr style='margin-top: 0px; margin-bottom: 20px;'>", unsafe_allow_html=True)

    # --- AYARLARI SAKLAMA (Session State) ---
    # Not: Gerçek bir projede bunlar veritabanında durur, biz burada session'da tutuyoruz.
    if "settings" not in st.session_state:
        st.session_state.settings = {
            "sistem_adi": "HTBS - Hızlı Tren Biletleme",
            "cagri_no": "444 82 33",
            "wp_no": "905000000000",
            "destek_mail": "destek@htbs.com",
            "iptal_saat": 2,
            "iade_orani": 85,
            "admin_user": "admin",
            "admin_pass": "1234"
        }

    # --- TASARIM: SEKMELİ YAPI ---
    tab_genel, tab_iletisim, tab_bilet, tab_guvenlik, tab_duyuru = st.tabs([
        "🌐 Genel & Sefer",
        "📞 İletişim",
        "🎫 Bilet & İptal",
        "🔐 Admin Güvenlik",
        "📢 Duyuru & Bildirim"
    ])

    # ---------------------------------------------------------
    # 1. SEKME: GENEL SİSTEM AYARLARI
    # ---------------------------------------------------------
    with tab_genel:
        st.markdown("##### 🏢 Kurumsal Kimlik")
        s_adi = st.text_input("Sistem Adı", value=st.session_state.settings["sistem_adi"])

        c1, c2 = st.columns(2)
        with c1:
            st.selectbox("Varsayılan Dil", ["Türkçe (TR)", "English (EN)"])
            st.number_input("Varsayılan Sefer Kapasitesi", value=400, step=10)
        with c2:
            st.selectbox("Panel Teması", ["Açık (Light)", "Koyu (Dark)"])
            st.number_input("Maksimum Bilet Alım Limiti (Tek Sefer)", value=10, max_value=20)

    # ---------------------------------------------------------
    # 2. SEKME: İLETİŞİM AYARLARI (DİNAMİK)
    # ---------------------------------------------------------
    with tab_iletisim:
        st.markdown("##### 📞 İletişim Kanalları")
        st.info("Burada yaptığınız değişiklikler 'WhatsApp' ve 'Çağrı Merkezi' sayfalarında anında güncellenir.")

        c_no = st.text_input("Çağrı Merkezi Numarası", value=st.session_state.settings["cagri_no"])
        w_no = st.text_input("WhatsApp Destek Hattı (Ülke koduyla)", value=st.session_state.settings["wp_no"])
        e_mail = st.text_input("Destek E-Posta Adresi", value=st.session_state.settings["destek_mail"])

    # ---------------------------------------------------------
    # 3. SEKME: BİLET & İPTAL AYARLARI
    # ---------------------------------------------------------
    with tab_bilet:
        st.markdown("##### ❌ İptal ve İade Kuralları")
        c1, c2 = st.columns(2)
        with c1:
            i_saat = st.slider("İptal Edilebilirlik Süresi (Saat Kala)", 1, 48, st.session_state.settings["iptal_saat"])
        with c2:
            i_oran = st.slider("İade Oranı (%)", 50, 100, st.session_state.settings["iade_orani"])

        st.markdown("##### 🎫 PNR ve Rezervasyon")
        st.checkbox("PNR numarasında harf ve rakam karışık kullan", value=True)
        st.number_input("Rezervasyon Geçerlilik Süresi (Dakika)", value=30)

    # ---------------------------------------------------------
    # 4. SEKME: ADMİN GÜVENLİK
    # ---------------------------------------------------------
    with tab_guvenlik:
        st.markdown("##### 🔐 Admin Giriş Bilgilerini Güncelle")
        old_user = st.text_input("Admin Kullanıcı Adı", value=st.session_state.settings["admin_user"])

        c1, c2 = st.columns(2)
        with c1:
            new_pass = st.text_input("Yeni Şifre", type="password")
        with c2:
            confirm_pass = st.text_input("Yeni Şifre (Tekrar)", type="password")

        st.markdown("##### 🛡️ Ek Güvenlik")
        st.toggle("İki Faktörlü Doğrulama (2FA) Aktif Et", value=False)
        st.toggle("Hatalı Girişlerde IP Blokla", value=True)

    # ---------------------------------------------------------
    # 5. SEKME: DUYURU AYARLARI
    # ---------------------------------------------------------
    with tab_duyuru:
        st.markdown("##### 📢 Kullanıcı Panel Duyuruları")
        st.text_area("Ana Sayfa Kırmızı Duyuru Metni",
                     value="⚠️ Bayram yoğunluğu nedeniyle biletlerinizi erkenden almanız önerilir!")
        st.text_input("Aktif Kampanya Mesajı", value="%20 Genç İndirimi Başladı!")

        st.markdown("##### 🔔 Bildirim Tercihleri")
        st.checkbox("Bilet alımında SMS gönder", value=True)
        st.checkbox("Bilet alımında E-Posta gönder", value=True)

    # --- KAYDET BUTONU (FİNAL) ---
    st.markdown("<br><hr style='border-color:#eee;'>", unsafe_allow_html=True)

    col_btn, col_empty = st.columns([1.5, 4])
    with col_btn:
        if st.button("💾 Tüm Ayarları Kaydet", type="primary", use_container_width=True):
            # Ayarları Session State'e kaydediyoruz
            st.session_state.settings["sistem_adi"] = s_adi
            st.session_state.settings["cagri_no"] = c_no
            st.session_state.settings["wp_no"] = w_no
            st.session_state.settings["destek_mail"] = e_mail
            st.session_state.settings["iptal_saat"] = i_saat
            st.session_state.settings["iade_orani"] = i_oran
            st.session_state.settings["admin_user"] = old_user

            if new_pass and new_pass == confirm_pass:
                st.session_state.settings["admin_pass"] = new_pass

            with st.spinner("Ayarlar güncelleniyor..."):
                time.sleep(1.5)
            st.success("✅ Ayarlar başarıyla kaydedildi ve tüm sistem güncellendi!")