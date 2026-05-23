# 🛡️ Shield-AI-Phishing-Detection
Yapay Zeka Destekli ve Hibrit Kural Motorlu SMS/E-posta Phishing Tespit Sistemi
SMS ve e-posta tehditlerini gerçek zamanlı analiz eden, Gemini AI destekli güvenlik uygulaması.

## 📁 Proje Yapısı

```text
shield_ai/
├── data/                      → Veritabanı yedek dizini
│   └── analizler.db           → Analiz geçmişi veri tabanı yedeği
├── pages_modules/             → Çok sayfalı (Multi-page) Streamlit panelleri
│   ├── analiz.py              → Canlı Metin & Tehdit Analiz Ekranı
│   └── gecmis.py              → SQLite Veritabanı Analiz Geçmişi Ekranı
├── ui/                        → Arayüz Tasarım ve Stil Kataloğu
│   ├── components.py          → Özel HTML/CSS arayüz bileşenleri
│   └── styles.py              → CSS tema ve tasarım şablonları
├── analizler.db               → Ana SQLite veritabanı dosyası
├── analyzers.py               → Hibrit Analiz Motoru (URL, Karakter, Sosyal Mühendislik)
├── app.py                     → Ana Streamlit uygulaması (Giriş Noktası)
├── BAŞLAT.bat                 → Windows için tek tıkla uygulamayı başlatma scripti
├── config.py                  → Model parametreleri ve API konfigürasyonları
├── database.py                → SQLite veritabanı yönetim katmanı
├── email_model.pkl            → Eğitilmiş E-posta Makine Öğrenmesi Modeli
├── email_vectorizer.pkl       → E-posta TF-IDF Vektörleştirici dosyası
├── email_veri_ekle.py         → E-posta veri seti yönetim ve genişletme betiği
├── EmailDataset.csv           → E-posta temel eğitim veri seti
├── llm.py                     → Google Gemini GenAI SDK entegrasyon modülü
├── models.py                  → Sistem veri sınıfları ve nesne modelleri (Bulgu Sınıfı)
├── requirements.txt           → Python kütüphane bağımlılık listesi
├── sms_model.pkl              → Eğitilmiş SMS Makine Öğrenmesi Modeli
├── sms_veri_ekle.py           → SMS veri seti yönetim ve genişletme betiği
├── TurkishPhishingEmail.csv   → Türkçe Oltalama (Phishing) e-posta veri seti
├── TurkishSMSCollection.csv   → Türkçe SMS siber tehdit veri seti
├── ui_components.py           → Yardımcı UI render bileşenleri
├── vectorizer.pkl             → SMS TF-IDF Vektörleştirici dosyası
└── README.md                  → Proje dökümantasyon dosyası
```

## 🚀 Kurulum

```bash
# Bağımlılıkları kur
pip install -r requirements.txt

# Uygulamayı başlat
streamlit run app.py
```

## 🔑 API Anahtarları

Sidebar üzerinden ya da ortam değişkeni olarak girin:

| Değişken | Kullanım |
|---|---|
| `GEMINI_API_KEY` | Gemini 2.5 Flash AI yorumu |
| `GOOGLE_SAFE_BROWSING_API_KEY` | Gerçek zamanlı URL tehlike kontrolü |

```bash
export GEMINI_API_KEY="your-key-here"
export GOOGLE_SAFE_BROWSING_API_KEY="your-key-here"
```

## 📊 Özellikler

- **AI + Kural Motoru**: TF-IDF + Random Forest ile ML tabanlı spam tespiti
- **Çok Katmanlı Analiz**: URL, karakter, sosyal mühendislik, gönderici doğrulama
- **Gemini AI Yorumu**: Teknik bilgisi olmayan kullanıcılara sade Türkçe açıklama
- **Hızlı URL Kontrol**: Ana sayfada tek kutuda URL güvenlik taraması
- **Gerçek Zamanlı URL Tarama**: Google Safe Browsing API entegrasyonu
- **Analiz Geçmişi**: SQLite ile tüm analizler kaydedilir

## 🗂️ Veri Setleri

Projede hem SMS hem de e-posta tabanlı tehditleri yüksek doğrulukla tespit edebilmek için şu veri setlerinden yararlanılmıştır:

### 1. Türkçe SMS Veri Seti (`TurkishSMSCollection.csv`)
* **`Message`**: Analiz edilen SMS içeriği (Metin).
* **`GroupText`**: Sınıflandırma etiketi (Örn. `Spam` veya `Normal`).
* *Kolon Ayracı:* `;` (Noktalı virgül)

### 2. E-Posta Tehdit Veri Setleri (`EmailDataset.csv` & `TurkishPhishingEmail.csv`)
* **`Text` / `Body`**: Oltalama veya normal e-posta içerikleri.
* **`Label`**: Mesajın güvenli (`Ham` / `Normal`) mi yoksa siber tehdit (`Phishing` / `Spam`) mi olduğunu belirten etiket alanı.

---

## 🧠 Eğitilmiş Makine Öğrenmesi Modelleri

Veri setleri üzerinde **TF-IDF (Term Frequency-Inverse Document Frequency)** öznitelik çıkarımı uygulanmış ve **Random Forest (Rastgele Orman)** algoritması ile modeller eğitilmiştir. Çalışma zamanında (runtime) hızlı tahmin üretebilmek adına şu model çıktıları sisteme entegre edilmiştir:

* `sms_model.pkl` & `vectorizer.pkl`: SMS tehditlerini ve spam kalıplarını algılayan ana motor.
* `email_model.pkl` & `email_vectorizer.pkl`: E-posta oltalama (phishing) senaryolarını ve kurumsal kimlik taklitlerini çözen ana motor.
