import random
from datetime import datetime, timedelta
from database import execute_query, get_data


def veritabani_yenile():
    print("🔍 1. ADIM: Sistemdeki mevcut seferler kontrol ediliyor...")

    # Mevcut seferleri çekiyoruz (Aynı biletleri iki kez eklememek için)
    try:
        mevcut_df = get_data("SELECT kalkis, varis, tarih, saat FROM seferler")
        mevcut_kombinasyonlar = set()
        if not mevcut_df.empty:
            for _, row in mevcut_df.iterrows():
                mevcut_kombinasyonlar.add((row['kalkis'], row['varis'], str(row['tarih']), row['saat']))
    except Exception as e:
        print(f"Hata: {e}")
        mevcut_kombinasyonlar = set()

    print("⏳ 2. ADIM: Her şehirden diğer tüm şehirlere DEV ÇAPRAZ AĞ kuruluyor. Bu işlem 15-20 saniye sürebilir...")

    # ==========================================================
    # SİSTEMDEKİ AKTİF ŞEHİRLER (Buraya istediğin şehri ekleyebilirsin)
    # ==========================================================
    sehirler = [
        "Ankara", "İstanbul", "İzmir", "Eskişehir", "Konya",
        "Sivas", "Kayseri", "Kars", "Diyarbakır", "Isparta",
        "Adana", "Antalya", "Bursa", "Trabzon", "Erzurum", "Samsun"
    ]

    # Tren tipleri ve saat havuzu
    tren_tipleri = ["Ekspres", "Mavi Tren", "Turistik Ekspres"]
    saat_havuzu = ["08:00", "12:00", "16:00", "20:00"]

    bugun = datetime.now()
    eklenen_sefer_sayisi = 0

    # 30 GÜNLÜK BİLET AÇIYORUZ
    ILERI_GUN_SAYISI = 30

    for gun_ekle in range(ILERI_GUN_SAYISI):
        tarih = (bugun + timedelta(days=gun_ekle)).strftime("%Y-%m-%d")

        # PYTHON DÖNGÜSÜ: "nereden" -> "nereye" eşleşmesi yapıyor
        for nereden in sehirler:
            for nereye in sehirler:

                # Bir insan Antalya'dan Antalya'ya bilet alamaz, o yüzden atlıyoruz
                if nereden == nereye:
                    continue

                    # YHT (Hızlı Tren) sadece altyapısı olan şehirler arasında çalışır (Gerçekçilik için)
                yht_sehirleri = ["Ankara", "İstanbul", "Eskişehir", "Konya", "Sivas"]
                if nereden in yht_sehirleri and nereye in yht_sehirleri:
                    tip = "YHT"
                else:
                    tip = random.choice(tren_tipleri)

                # Rastgele fiyat ve kapasite (Mesafe algoritması yerine dinamik atama)
                fiyat = random.randint(350, 950)
                kapasite = random.choice([200, 300, 400])

                # Her iki şehir arasına günde rastgele 3 farklı saatte sefer koyuyoruz
                secilen_saatler = random.sample(saat_havuzu, 3)

                for saat in secilen_saatler:

                    # 🛡️ EĞER BU SEFER ZATEN VARSA, ATLA (Veritabanı şişmesin)
                    if (nereden, nereye, tarih, saat) in mevcut_kombinasyonlar:
                        continue

                    kod_baslangici = "YHT" if tip == "YHT" else "EXP"
                    sefer_id = f"{kod_baslangici}-{random.randint(10000, 99999)}"

                    query = """
                            INSERT INTO seferler (sefer_id, kalkis, varis, tarih, saat, fiyat, kapasite, satilan, \
                                                  tren_tipi)
                            VALUES (:sid, :kalkis, :varis, :tarih, :saat, :fiyat, :kapasite, 0, :tip) \
                            """
                    params = {
                        "sid": sefer_id, "kalkis": nereden, "varis": nereye,
                        "tarih": tarih, "saat": saat, "fiyat": fiyat, "kapasite": kapasite, "tip": tip
                    }

                    try:
                        execute_query(query, params)
                        eklenen_sefer_sayisi += 1
                    except Exception as e:
                        pass  # Ufak tefek çakışmaları yoksay

    if eklenen_sefer_sayisi > 0:
        print(f"\n🚀 MUHTEŞEM! Şehirler arası tam çapraz ağ kuruldu.")
        print(f"Toplam {eklenen_sefer_sayisi} adet YENİ sefer eklendi.")
        print("Artık hangi şehirden nereyi aratırsan arat, karşına sefer çıkacak!")
    else:
        print("\n👍 Her şey güncel! Önümüzdeki 30 günün tüm çapraz seferleri zaten sistemde eksiksiz olarak kayıtlı.")


if __name__ == "__main__":
    veritabani_yenile()