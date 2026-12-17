import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text

from guvenlik import hashle, ozet_mi

# --- BAĞLANTIYI OLUŞTUR ---
@st.cache_resource
def get_engine():
    db_info = st.secrets["connections"]["postgresql"]

    # 🚀 ÇÖZÜM: Türkçe karakter (ASCII) hatasını önlemek için URL sonuna '?client_encoding=utf8' eklendi!
    db_url = f"postgresql://{db_info['username']}:{db_info['password']}@{db_info['host']}:{db_info['port']}/{db_info['database']}?client_encoding=utf8"

    engine = create_engine(db_url)
    return engine


# --- TABLOLARI OTOMATİK OLUŞTUR ---
def init_db():
    engine = get_engine()
    with engine.connect() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS kullanicilar (
                id SERIAL PRIMARY KEY,
                ad_soyad VARCHAR(100) NOT NULL,
                tc_kimlik VARCHAR(11) UNIQUE NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                sifre VARCHAR(255) NOT NULL,
                rol VARCHAR(20) DEFAULT 'Kullanici',
                durum VARCHAR(20) DEFAULT 'Aktif',
                kayit_tarihi DATE DEFAULT CURRENT_DATE
            );
        """))

        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS seferler (
                sefer_id VARCHAR(20) PRIMARY KEY,
                kalkis VARCHAR(50) NOT NULL,
                varis VARCHAR(50) NOT NULL,
                tarih DATE NOT NULL,
                saat VARCHAR(10) NOT NULL,
                fiyat INTEGER NOT NULL,
                kapasite INTEGER NOT NULL,
                satilan INTEGER DEFAULT 0,
                tren_tipi VARCHAR(50) DEFAULT 'YHT'
            );
        """))

        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS biletler (
                pnr VARCHAR(20) PRIMARY KEY,
                tc_kimlik VARCHAR(11) REFERENCES kullanicilar(tc_kimlik),
                sefer_id VARCHAR(20) REFERENCES seferler(sefer_id),
                ad_soyad VARCHAR(100),
                cinsiyet VARCHAR(10),
                koltuk_no VARCHAR(10) NOT NULL,
                fiyat INTEGER NOT NULL,
                odeme_durumu VARCHAR(50) DEFAULT 'Kredi Karti',
                bilet_durumu VARCHAR(50) DEFAULT 'Aktif',
                islem_tarihi TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """))

        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS destek_talepleri (
                talep_id SERIAL PRIMARY KEY,
                tc_kimlik VARCHAR(11),
                ad_soyad VARCHAR(100),
                email VARCHAR(100),
                konu VARCHAR(100),
                mesaj TEXT NOT NULL,
                cevap TEXT,
                durum VARCHAR(20) DEFAULT 'Bekliyor',
                olusturma_tarihi TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """))

        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS kampanyalar (
                id SERIAL PRIMARY KEY,
                kod VARCHAR(20) UNIQUE NOT NULL,
                ad VARCHAR(100) NOT NULL,
                tip VARCHAR(20) NOT NULL,
                deger INTEGER NOT NULL,
                durum VARCHAR(20) DEFAULT 'Aktif'
            );
        """))

        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS koltuk_kilitleri (
                sefer_id VARCHAR(20),
                koltuk_no VARCHAR(10),
                kilit_bitis TIMESTAMP,
                session_id VARCHAR(100),
                PRIMARY KEY (sefer_id, koltuk_no)
            );
        """))

        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS yardim_talepleri (
                id SERIAL PRIMARY KEY,
                pnr VARCHAR(20),
                istasyon VARCHAR(100),
                destek_tipleri TEXT,
                ek_not TEXT,
                durum VARCHAR(50) DEFAULT 'Bekliyor ⏳',
                tarih TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """))

        # İlk yönetici yalnızca secrets.toml içinde admin_sifre tanımlıysa oluşturulur.
        admin_check = conn.execute(text("SELECT COUNT(*) FROM kullanicilar WHERE tc_kimlik = '00000000000'")).scalar()
        ilk_sifre = st.secrets.get("admin_sifre")
        if admin_check == 0 and ilk_sifre:
            conn.execute(text("""
                INSERT INTO kullanicilar (ad_soyad, tc_kimlik, email, sifre, rol)
                VALUES ('Super Admin', '00000000000', 'admin@htbs.com', :sifre, 'Admin');
            """), {"sifre": hashle(str(ilk_sifre))})

        # Eski düz metin şifreleri özete çevir
        for tc, sifre in conn.execute(text("SELECT tc_kimlik, sifre FROM kullanicilar")).fetchall():
            if sifre and not ozet_mi(sifre):
                conn.execute(text("UPDATE kullanicilar SET sifre = :s WHERE tc_kimlik = :tc"),
                             {"s": hashle(sifre), "tc": tc})

        conn.commit()


# --- VERI ÇEKME VE İŞLEME FONKSIYONLARI ---
engine = get_engine()


def get_data(query, params=None):
    try:
        with engine.connect() as conn:
            df = pd.read_sql_query(text(query), conn, params=params)
            # Metin verilerini utf-8 ile güvenli bir şekilde encode/decode et
            for col in df.select_dtypes(include=['object']).columns:
                df[col] = df[col].apply(lambda x: x.encode('utf-8').decode('utf-8') if isinstance(x, str) else x)
            return df
    except Exception as e:
        print(f"Veri çekme hatası: {e}")
        return pd.DataFrame()


def execute_query(query, params=None):
    try:
        with engine.begin() as conn:
            conn.execute(text(query), params or {})
    except Exception as e:
        print(f"Veritabanı Hatası: {e}")
        raise e