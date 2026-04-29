import streamlit as st
import streamlit.components.v1 as components


def menu_olustur():
    # 🚀 DİNAMİK KONTROL: Kullanıcı giriş yapmış mı?
    is_logged_in = st.session_state.get("logged_in", False)

    if is_logged_in:
        # Giriş yapılmışsa kullanıcının adını al (yoksa Yolcumuz yaz) ve Biletlerim'e yönlendir
        if "current_user" in st.session_state and "ad" in st.session_state.current_user:
            kullanici_adi = st.session_state.current_user["ad"]
        else:
            kullanici_adi = "Yolcumuz"

        ust_buton = f'<a href="biletlerim" class="login-btn htbs-link">👤 {kullanici_adi}</a>'

        # 🚀 Giriş yapılmışsa normal Biletlerim sayfasını göster
        biletlerim_linki = '<li><a href="biletlerim" class="htbs-link">🧾 Biletlerim</a></li>'

        # 🚩 GİRİŞ YAPILMIŞSA ÇIKIŞ BUTONUNU EKLE
        cikis_linki = '<li><a href="cikis" class="htbs-link" style="color: #d32f2f; margin-top: 10px; border-top: 1px solid #eee; padding-top: 15px;">🚪 Güvenli Çıkış</a></li>'

    else:
        # Giriş yapılmamışsa klasik Üye Girişi butonu
        ust_buton = '<a href="giris" class="login-btn htbs-link">👤 ÜYE GİRİŞİ</a>'

        # 🚀 Giriş yapılmamışsa Biletlerim butonu "Üye Girişi Yap" yazsın ve giriş sayfasına atsın
        biletlerim_linki = '<li><a href="giris" style="color: #d32f2f;" class="htbs-link">🧾 Biletlerim (Üye Girişi Yap)</a></li>'

        # Giriş yapılmamışsa çıkış butonu görünmesin
        cikis_linki = ''

    # Metin birleştirme (HTML ve Python değişkenlerini hatasız birleştirmek için)
    custom_menu_html = f'''
    <style>
    [data-testid="stSidebar"] {{ display: none !important; }}
    [data-testid="collapsedControl"] {{ display: none !important; }}
    #menu-toggle {{ display: none; }}
    .htbs-overlay {{ position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; background-color: rgba(0, 0, 0, 0.4); opacity: 0; pointer-events: none; transition: opacity 0.3s ease-in-out; z-index: 9998; backdrop-filter: blur(2px); }}
    #menu-toggle:checked ~ .htbs-overlay {{ opacity: 1; pointer-events: all; }}

    /* 🚀 ÇÖZÜM BURADA: overflow-y: auto eklendi */
    .htbs-sidebar {{ position: fixed; top: 0; left: -350px; width: 320px; height: 100vh; background-color: #ffffff; box-shadow: 4px 0 15px rgba(0,0,0,0.1); z-index: 9999; transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1); display: flex; flex-direction: column; padding: 20px; color: #333333; overflow-y: auto; overflow-x: hidden; }}

    @media (max-width: 600px) {{ .htbs-sidebar {{ width: 85vw; }} }}
    #menu-toggle:checked ~ .htbs-sidebar {{ transform: translateX(350px); }}

    /* 🚀 ŞIK KAYDIRMA ÇUBUĞU (Scrollbar) TASARIMI */
    .htbs-sidebar::-webkit-scrollbar {{ width: 6px; }}
    .htbs-sidebar::-webkit-scrollbar-track {{ background: transparent; }}
    .htbs-sidebar::-webkit-scrollbar-thumb {{ background: #d1d1d1; border-radius: 10px; }}
    .htbs-sidebar::-webkit-scrollbar-thumb:hover {{ background: #a8a8a8; }}

    .sidebar-header {{ display: flex; justify-content: flex-end; margin-bottom: 10px; }}
    .close-btn {{ color: #555; font-size: 32px; cursor: pointer; transition: 0.2s; line-height: 1; display: inline-block; }}
    .close-btn:hover {{ color: #d32f2f; transform: scale(1.1); }}
    .login-btn {{ background-color: #1a237e; color: white; width: 100%; border: none; padding: 14px; border-radius: 8px; font-weight: bold; font-size: 16px; cursor: pointer; margin-bottom: 25px; transition: 0.3s; text-decoration: none; display: block; text-align: center; flex-shrink: 0; }}
    .login-btn:hover {{ background-color: #0d47a1; color: white; }}
    .menu-links {{ list-style: none; padding: 0; margin: 0; flex-grow: 1; }}
    .menu-links li {{ margin-bottom: 12px; }}
    .menu-links a {{ color: #444; text-decoration: none; font-size: 17px; font-weight: 600; transition: 0.2s; display: block; padding: 10px 10px; border-radius: 6px; }}
    .menu-links a:hover {{ background-color: #f4f6f9; color: #0d47a1; padding-left: 15px; }}
    .sub-title {{ font-weight: bold; font-size: 18px; color: #222; padding: 15px 10px 5px 10px; margin-top: 10px; border-top: 1px solid #eee;}}
    .sub-link {{ font-size: 15px !important; color: #666 !important; padding-left: 10px !important; font-weight: 500 !important;}}
    .action-btns {{ margin-top: 20px; display: flex; flex-direction: column; gap: 12px; flex-shrink: 0; padding-bottom: 10px; }}
    .wp-btn {{ background-color: #ffffff; color: #4caf50; border: 2px solid #4caf50; border-radius: 8px; padding: 12px; font-weight: bold; font-size: 15px; cursor: pointer; transition: 0.3s; width: 100%; text-align: center;}}
    .wp-btn:hover {{ background-color: #e8f5e9; }}
    .call-btn {{ background-color: #66bb6a; color: white; border: none; border-radius: 8px; padding: 12px; font-weight: bold; font-size: 15px; cursor: pointer; transition: 0.3s; width: 100%; text-align: center;}}
    .call-btn:hover {{ background-color: #4caf50; }}
    .hamburger-trigger {{ font-size: 26px; color: #333; cursor: pointer; padding: 5px; margin-right: 15px; display: inline-block; transition: 0.2s; }}
    .hamburger-trigger:hover {{ color: #d32f2f; }}

    /* Yönlendirme butonlarını gizlemek için */
    .gizli-buton-alani {{ position: absolute; width: 0; height: 0; opacity: 0; overflow: hidden; pointer-events: none; }}
    </style>

    <input type="checkbox" id="menu-toggle">
    <label for="menu-toggle" class="htbs-overlay"></label>
    <nav class="htbs-sidebar">
    <div class="sidebar-header"><label for="menu-toggle" class="close-btn">&times;</label></div>

    {ust_buton}

    <ul class="menu-links">
    <li><a href="anaSayfa" class="htbs-link">🎫 Bilet Al</a></li>
    {biletlerim_linki}
    <li><a href="istasyonlar" class="htbs-link">🚉 İstasyon - Tren Danışma</a></li>
    <li><a href="yardim" class="htbs-link">🎧 Çözüm Merkezi</a></li>
    <li><a href="engelsiz" class="htbs-link">♿ Engelsiz Ulaşım</a></li>
    <li><a href="turistik" class="htbs-link">🚞 Turistik Trenler</a></li>
    <li><a href="iletisim" class="htbs-link">📞 İletişim</a></li>
    <div class="sub-title">Yolcu Hakları</div>
    <li><a href="kurallar" class="htbs-link sub-link">Yolcu Taşıma Kuralları</a></li>
    {cikis_linki}
    </ul>
    <div class="action-btns">
    <a href="whatsapp" style="text-decoration: none;"><button class="wp-btn">💬 WhatsApp Hattı</button></a>
    <a href="cagri" style="text-decoration: none;"><button class="call-btn">🎧 Çağrı Merkezi</button></a>
    </div>
    </nav>
    '''

    st.markdown(custom_menu_html, unsafe_allow_html=True)

    # ---------------------------------------------------------
    # STREAMLIT HAFIZA KORUYUCU: GİZLİ YÖNLENDİRME BUTONLARI
    # ---------------------------------------------------------
    with st.sidebar:
        if st.button("go_anaSayfa"): st.switch_page("anaSayfa.py")
        if st.button("go_giris"): st.switch_page("pages/giris.py")
        if st.button("go_biletlerim"): st.switch_page("pages/biletlerim.py")
        if st.button("go_istasyonlar"): st.switch_page("pages/istasyonlar.py")
        if st.button("go_yardim"): st.switch_page("pages/yardim.py")
        if st.button("go_engelsiz"): st.switch_page("pages/engelsiz.py")
        if st.button("go_turistik"): st.switch_page("pages/turistik.py")
        if st.button("go_iletisim"): st.switch_page("pages/iletisim.py")
        if st.button("go_kurallar"): st.switch_page("pages/kurallar.py")

        # 🚀 ÇIKIŞ MANTIĞI BURADA
        if st.button("go_cikis"):
            st.session_state.logged_in = False
            st.session_state.current_user = None
            st.switch_page("anaSayfa.py")

    # ---------------------------------------------------------
    # SİHİRLİ JAVASCRIPT: TIKLAMALARI YAKALA VE F5'İ DURDUR
    # ---------------------------------------------------------
    js = """
    <script>
    setInterval(function() {
        const parent = window.parent.document;
        const links = parent.querySelectorAll('.htbs-link');

        links.forEach(link => {
            if (!link.hasAttribute('data-listener-attached')) {
                link.setAttribute('data-listener-attached', 'true');

                link.addEventListener('click', function(e) {
                    e.preventDefault(); // SAYFA YENİLENMESİNİ DURDURUR! (Oturumun Silinmesini Engeller)

                    const targetPage = this.getAttribute('href'); // Örn: 'biletlerim'

                    // Menüyü kapat
                    const toggle = parent.getElementById('menu-toggle');
                    if(toggle) toggle.checked = false;

                    // Hafızayı silmeyen gizli Streamlit butonuna tıkla
                    const buttonName = "go_" + targetPage;
                    const buttons = parent.querySelectorAll('button');
                    for (let btn of buttons) {
                        if (btn.innerText.includes(buttonName)) {
                            btn.click();
                            break;
                        }
                    }
                });
            }
        });
    }, 500);
    </script>
    """
    components.html(js, height=0, width=0)