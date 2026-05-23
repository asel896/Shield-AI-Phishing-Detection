import pandas as pd
import os

dosya_adi = 'TurkishPhishingEmail.csv'

if not os.path.exists(dosya_adi):
    df = pd.DataFrame(columns=['Konu', 'İçerik', 'Kategori'])
else:
    df = pd.read_csv(dosya_adi)

veriler = [
    {"K": "Hesabiniz Askıya Alindi!", "I": "Sayin uyemiz, odeme yonteminizdeki hata nedeniyle hizmetiniz durdurulmustur. Bilgi guncelle: https://guvenli-merkez.com", "Cat": "Oltalama"},
    {"K": "Acil: Sifre Degisikligi", "I": "Hesabiniza farkli bir konumdan giris yapildi. Siz degilseniz hemen dondurun: https://hesap-guvenlik.net", "Cat": "Oltalama"},
    {"K": "IK - Maas Guncellemesi", "I": "Yeni yil maas duzenlemeleri ve prim listesi ekteki dosyada sunulmustur. Sifre: 1234", "Cat": "Oltalama"},
    {"K": "Kargo Teslimat Bilgisi", "I": "Paketiniz adres nedeniyle teslim edilemedi. Adresi dogrulamak icin tiklayin: https://kargo-sube.xyz", "Cat": "Oltalama"},
    {"K": "Haftalik Rapor", "I": "Gecen haftaya ait satis ve performans raporlari ekte yer almaktadir. Iyi calismalar.", "Cat": "Güvenilir"},
    {"K": "Toplanti Hatirlatmasi", "I": "Yarin saat 14:00'te konferans salonunda toplaniyoruz. Katiliminiz onemlidir.", "Cat": "Güvenilir"},
    {"K": "Soru Hakkinda", "I": "Selamlar, projenin son asamasi hakkinda bir sorum olacakti. Musait olunca doner misin?", "Cat": "Güvenilir"},
    {"K": "Fatura Bilgilendirmesi", "I": "Sayin abonemiz, Mart 2024 donemi faturaniz olusturulmustur. Son odeme tarihi: 15.04.2024", "Cat": "Güvenilir"}
]

yeni_veriler = []
for i in range(20):
    for veri in veriler:
        yeni_veriler.append({
            'Konu': veri["K"],
            'İçerik': veri["I"],
            'Kategori': veri["Cat"]
        })

yeni_df = pd.DataFrame(yeni_veriler)
df_son = pd.concat([df, yeni_df], ignore_index=True)
df_son.to_csv(dosya_adi, index=False)

print(f"Toplam {len(yeni_veriler)} adet e-posta verisi eklendi.")