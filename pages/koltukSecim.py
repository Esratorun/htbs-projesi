import streamlit as st
import time
import uuid
from datetime import datetime, timedelta

from components import menu_olustur
from database import get_data, execute_query

st.set_page_config(page_title="HTBS | Koltuk Seçimi", page_icon="💺", layout="wide", initial_sidebar_state="collapsed")

menu_olustur()
st.markdown("""<div style="margin-bottom: 15px;"><label for="menu-toggle" style="font-size: 26px; cursor: pointer; color: #111;">☰ Menü</label></div>""", unsafe_allow_html=True)

try:
    execute_query(
        "CREATE TABLE IF NOT EXISTS koltuk_kilitleri (sefer_id VARCHAR(20), koltuk_no VARCHAR(10), kilit_bitis TIMESTAMP, session_id VARCHAR(100), PRIMARY KEY(sefer_id, koltuk_no));")
except Exception as e:
    pass

st.markdown("""
    <style>
    .stApp { background-color: #f8f9fa; }
    [data-testid="stSidebar"] { display: none !important; }
    .wagon-box { background-color: white; padding: 20px 30px; border-radius: 30px; border: 4px solid #cfd8dc; box-shadow: 0 10px 20px rgba(0,0,0,0.05); margin-top: 10px; }
    .summary-box { background-color: #1a237e; color: white; padding: 20px; border-radius: 12px; margin-top: 10px; }
    .stButton>button { height: 3.2em !important; font-weight: bold !important; border-radius: 8px !important; }
    button:disabled { background-color: #ffebee !important; color: #c62828 !important; border-color: #ef9a9a !important; opacity: 1 !important;}
    .stTabs [data-baseweb="tab-list"] { gap: 10px; justify-content: center; }
    .stTabs [data-baseweb="tab"] { font-weight: bold; font-size: 16px; padding: 10px 20px; }
    </style>
    """, unsafe_allow_html=True)

if "session_id" not in st.session_state: st.session_state.session_id = str(uuid.uuid4())
if "secilen_sefer_gidis" not in st.session_state or not st.session_state.secilen_sefer_gidis:
    st.warning("⚠️ Lütfen önce bir sefer seçiniz!")
    st.stop()

is_gidis_donus = st.session_state.get("yolculuk_tipi") == "Gidiş - Dönüş"
yolcu_sayisi = st.session_state.get('yolcu_sayisi', 1)

if 'secilen_koltuklar_gidis' not in st.session_state: st.session_state.secilen_koltuklar_gidis = []
if 'secilen_koltuklar_donus' not in st.session_state: st.session_state.secilen_koltuklar_donus = []

if "yolcu_ad_soyad" not in st.session_state:
    user = st.session_state.get('current_user', {})
    st.session_state.yolcu_ad_soyad = f"{user.get('ad_soyad', '')}".strip()
    st.session_state.yolcu_tc = user.get('tc_kimlik', '')
    st.session_state.yolcu_cinsiyet = "Erkek"


def koltuk_islem(k_no, yon, s_id):
    hedef_liste = st.session_state.secilen_koltuklar_gidis if yon == "Gidiş" else st.session_state.secilen_koltuklar_donus
    if k_no in hedef_liste:
        hedef_liste.remove(k_no)
        execute_query("DELETE FROM koltuk_kilitleri WHERE sefer_id = :sid AND koltuk_no = :kno AND session_id = :sess",
                      {"sid": s_id, "kno": k_no, "sess": st.session_state.session_id})
    else:
        if len(hedef_liste) < yolcu_sayisi:
            bitis = datetime.now() + timedelta(minutes=5)
            try:
                execute_query(
                    "INSERT INTO koltuk_kilitleri (sefer_id, koltuk_no, kilit_bitis, session_id) VALUES (:sid, :kno, :bitis, :sess) ON CONFLICT (sefer_id, koltuk_no) DO UPDATE SET kilit_bitis = :bitis, session_id = :sess",
                    {"sid": s_id, "kno": k_no, "bitis": bitis, "sess": st.session_state.session_id})
                hedef_liste.append(k_no)
            except Exception as e:
                hedef_liste.append(k_no)


st.markdown("### 🚄 HTBS - Vagon ve Koltuk Seçimi")

col_left, col_right = st.columns([1, 2.5], gap="large")

with col_left:
    st.markdown("#### 👤 Yolcu Bilgileri")
    st.text_input("Ad Soyad", key="yolcu_ad_soyad")
    st.text_input("T.C. Kimlik No", max_chars=11, key="yolcu_tc")
    st.radio("Cinsiyet", ["Erkek", "Kadın"], horizontal=True, key="yolcu_cinsiyet")

    st.markdown("<div class='summary-box'>", unsafe_allow_html=True)
    st.write("🛒 **Sepet Özeti**")

    g_koltuk = st.session_state.secilen_koltuklar_gidis
    d_koltuk = st.session_state.secilen_koltuklar_donus

    st.success(f"**Gidiş:** {', '.join(g_koltuk) if g_koltuk else 'Seçilmedi'}")
    if is_gidis_donus:
        st.info(f"**Dönüş:** {', '.join(d_koltuk) if d_koltuk else 'Seçilmedi'}")

    toplam_tutar = st.session_state.get("final_sefer_fiyati", 0)
    st.markdown(f"#### Toplam: {toplam_tutar:,.2f} ₺")

    gidis_tamam = len(g_koltuk) == yolcu_sayisi
    donus_tamam = len(d_koltuk) == yolcu_sayisi if is_gidis_donus else True

    if gidis_tamam and donus_tamam:
        if st.button("💳 ÖDEMEYE GEÇ ➔", type="primary", use_container_width=True):
            st.session_state.bilet_alici = {"ad_soyad": st.session_state.yolcu_ad_soyad,
                                            "tc": st.session_state.yolcu_tc,
                                            "cinsiyet": st.session_state.yolcu_cinsiyet}
            st.switch_page("pages/odeme.py")
    else:
        st.warning(f"Lütfen eksik koltuk seçimlerinizi tamamlayın.")
    st.markdown("</div>", unsafe_allow_html=True)

with col_right:
    l1, l2, l3, l4 = st.columns(4)
    with l1:
        st.success("🟩 Boş")
    with l2:
        st.error("🟥 Dolu")
    with l3:
        st.button("🔒 İşlemde", disabled=True)
    with l4:
        st.warning("🟧 Seçiminiz")

    yon_sekmeleri = st.tabs(["➡️ Gidiş Treni", "⬅️ Dönüş Treni"]) if is_gidis_donus else st.tabs(["➡️ Gidiş Treni"])

    for idx, t_sekme in enumerate(yon_sekmeleri):
        with t_sekme:
            aktif_yon = "Gidiş" if idx == 0 else "Dönüş"
            a_sefer = st.session_state.secilen_sefer_gidis if aktif_yon == "Gidiş" else st.session_state.secilen_sefer_donus
            a_sid = str(a_sefer['sefer_id']).strip()

            st.info(f"📍 **{a_sefer['kalkis']} ➔ {a_sefer['varis']}** | 🕒 Saati: {a_sefer['saat']}")

            dolu_df = get_data("SELECT koltuk_no, cinsiyet FROM biletler WHERE sefer_id = :sid", {"sid": a_sid})
            dolu_dict = {str(r['koltuk_no']).strip(): str(r['cinsiyet']).strip() for _, r in
                         dolu_df.iterrows()} if not dolu_df.empty else {}

            kilitli_df = get_data(
                "SELECT koltuk_no FROM koltuk_kilitleri WHERE sefer_id = :sid AND kilit_bitis > :simdi AND session_id != :sess",
                {"sid": a_sid, "simdi": datetime.now(), "sess": st.session_state.session_id})
            baskasi_kilitledi = [str(k).strip() for k in
                                 kilitli_df['koltuk_no'].tolist()] if not kilitli_df.empty else []

            hedef_liste = st.session_state.secilen_koltuklar_gidis if aktif_yon == "Gidiş" else st.session_state.secilen_koltuklar_donus
            sira_per_vagon = max(1, (a_sefer.get('kapasite', 200) // 5) // 4)

            vagon_sekmeleri = st.tabs([f"Vagon {i}" for i in range(1, 6)])
            for vagon_idx, v_sekme in enumerate(vagon_sekmeleri, start=1):
                with v_sekme:
                    with st.container():
                        st.markdown("<div class='wagon-box'>", unsafe_allow_html=True)
                        for sira in range(1, sira_per_vagon + 1):
                            kolonlar = st.columns([2, 2, 1, 2, 2])
                            for i, harf in enumerate(['A', 'B', 'Koridor', 'C', 'D']):
                                if harf == 'Koridor':
                                    with kolonlar[i]: st.markdown(
                                        "<div style='text-align:center; color:#e0e0e0; margin-top:10px;'>|</div>",
                                        unsafe_allow_html=True)
                                    continue

                                k_no = f"V{vagon_idx}-{sira}{harf}"
                                with kolonlar[i]:
                                    if k_no in dolu_dict:
                                        ikon = "👩" if dolu_dict[k_no].lower() == "kadın" else "👨"
                                        st.button(f"{ikon} {k_no}", key=f"d_{aktif_yon}_{k_no}", disabled=True)
                                    elif k_no in baskasi_kilitledi:
                                        st.button(f"🔒 {k_no}", key=f"k_{aktif_yon}_{k_no}", disabled=True)
                                    elif k_no in hedef_liste:
                                        st.button(f"🟧 {k_no}", key=f"s_{aktif_yon}_{k_no}", on_click=koltuk_islem,
                                                  args=(k_no, aktif_yon, a_sid))
                                    else:
                                        st.button(f"🟩 {k_no}", key=f"b_{aktif_yon}_{k_no}", on_click=koltuk_islem,
                                                  args=(k_no, aktif_yon, a_sid))
                        st.markdown("</div>", unsafe_allow_html=True)