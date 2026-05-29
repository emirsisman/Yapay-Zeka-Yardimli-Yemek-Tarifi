# 👨‍🍳 Yapay Zeka Şef: Multimodal Yemek Tarifi Asistanı

Bu proje, Üretici Yapay Zeka dersi final projesi kapsamında geliştirilmiş, Gemini 2.5 Flash modeli kullanan multimodal (metin ve görüntü işleyebilen) bir yemek tarifi asistanıdır.

## 🚀 Özellikler

- **Multimodal Girdi:** Kullanıcıdan metin veya fotoğraf üzerinden malzeme tespiti yapar.
- **Seçenekli Sunum:** Eldeki malzemelerle yapılabilecek alternatif tarifler sunar.
- **Akıllı Eksik Malzeme Tespiti:** Yemeği tamamlamak için gereken temel malzemeleri ayrıca listeler.
- **Favori Sistemi:** Beğenilen tarifler yan menüye kaydedilebilir.
- **Clean Architecture:** API servisleri ve arayüz katmanı birbirinden ayrılmıştır.

## 🛠️ Kurulum ve Çalıştırma

Projenin bilgisayarınızda çalışabilmesi için aşağıdaki adımları izleyebilirsiniz:

**1. Repoyu Klonlayın:**

```bash
git clone [https://github.com/emirsisman/Yapay-Zeka-Yardimli-Yemek-Tarifi.git](https://github.com/emirsisman/Yapay-Zeka-Yardimli-Yemek-Tarifi.git)
cd Yapay-Zeka-Yardimli-Yemek-Tarifi
```

**2. Gerekli Kütüphaneleri Kurun:**
"pip install -r requirements.txt"

**3. API anahtarınızı oluşturun:**

```Proje ana dizininde .streamlit adında bir klasör oluşturup içine secrets.toml dosyası açın. İçerisine kendi Gemini API anahtarınızı şu formatta ekleyin:
GEMINI_API_KEY = "Sizin_Api_Anahtariniz"
```

**4. Uygulamayı çalıştırın:**
"streamlit run app.py"
