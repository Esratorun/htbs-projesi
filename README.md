<img width="1267" height="942" alt="image" src="https://github.com/user-attachments/assets/fbd47a74-e89a-46c1-8d7c-1ee4dfa527f2" /># 🚂 Tren Bileti Otomasyonu (HTBS)

Bu proje, modern web teknolojileri ve Python ekosistemi kullanılarak geliştirilmiş, uçtan uca bir Hızlı Tren Biletleme Sistemidir. Kullanıcıların sefer araması yapmasına, interaktif vagon planı üzerinden dinamik olarak koltuk seçmesine ve güvenli bir şekilde bilet almasına olanak tanır.

## 🚀 Öne Çıkan Özellikler

* **Reaktif ve Hızlı Arayüz:** Streamlit çerçevesi ile geliştirilmiş, sayfa yenilenmesine gerek kalmadan çalışan etkileşimli kullanıcı deneyimi.
* **Dinamik Koltuk Kilitleme (Concurrency Control):** Eşzamanlı bilet alımlarında aynı koltuğun iki kişiye satılmasını önleyen, SQLAlchemy tabanlı işlem bütünlüğü (Transaction) mimarisi.
* **Rol Bazlı Erişim (RBAC):** "Yolcu" ve "Sistem Yöneticisi" için tamamen izole edilmiş özel paneller ve yetkilendirme altyapısı.
* **Üst Düzey Veri Güvenliği:** Bcrypt algoritması ile şifrelenmiş parola yönetimi, SQL Enjeksiyon koruması ve güvenli Streamlit oturum (Session State) kontrolü.
* **Esnek Veri Tabanı Mimarisi:** PostgreSQL ve SQLAlchemy ORM kullanılarak inşa edilmiş, Alembic ile sürüm kontrolü sağlanan ilişkisel veri tabanı tasarımı.

## 🛠️ Teknoloji Yığını (Tech Stack)

* **Çekirdek Dil:** Python 3.11+
* **Kullanıcı Arayüzü (Frontend):** Streamlit, HTML5, CSS3
* **Kalıcılık Katmanı (Veri Tabanı):** PostgreSQL 15.x
* **ORM ve Şema Yönetimi:** SQLAlchemy & Alembic
* **Güvenlik Kriptografisi:** passlib (Bcrypt)

## 📦 Kurulum ve Çalıştırma Rehberi

Projeyi kendi yerel ortamınızda çalıştırmak için aşağıdaki adımları izleyin:

### 1. Depoyu Klonlayın
```bash
git clone https://github.com/Esratorun/htbs-projesi.git
cd htbs-projesi
