import pandas as pd
import os

dosya_adi = 'TurkishSMSCollection.csv'

if not os.path.exists(dosya_adi):
    df = pd.DataFrame(columns=['Message', 'GroupText'])
else:
    df = pd.read_csv(dosya_adi, sep=';')

veriler = [
    {"M": "Sn. Vatandas, uzlasma dosyaniz son gunudur. Bilgi icin: https://uzlasma-portal.com", "L": "spam"},
    {"M": "Tebrikler! 2500 TL degerinde hediye cekiniz tanimlandi. Almak icin: http://bit.ly/hediye-2024", "L": "spam"},
    {"M": "Kargonuz adres yetersizligi nedeniyle iade edilmistir. Guncelle: https://kargo-takip-merkezi.com", "L": "spam"},
    {"M": "Sayin musterimiz, hesabinizda supheli islem tespit edildi. Kilidi ac: https://guvenli-online.net", "L": "spam"},
    {"M": "E-devlet kapisi: Hakkinda acilmis icra takibi bulunmaktadir. Detaylar: https://turkiye-gov-tr.co", "L": "spam"},
    {"M": "Netflix uyeliginiz odeme sorunu nedeniyle askiya alindi. Bilgi guncelle: https://netflix-destek.com", "L": "spam"},
    {"M": "Papara hesabiniz gecici olarak dondurulmustur. Aktivasyon icin: https://papara-dogrulama.xyz", "L": "spam"},
    {"M": "Banka kartinizin kullanim suresi dolmustur. Yeni kart talebi icin tiklayin: https://banka-onay.com", "L": "spam"},
    {"M": "Iphone 15 Pro kazandiniz! Cekilissiz kurasiz sahip olmak icin hemen tikla: http://sansli-kullanici.org", "L": "spam"},
    {"M": "Vergi borcunuzdan dolayi banka hesaplariniza bloke konulacaktir. Odeme icin: https://gib-odeme.net", "L": "spam"},
    {"M": "Canim selam, aksam kacta bulusuyoruz?", "L": "ham"},
    {"M": "Anne marketten bir sey lazim mi? Eve geciyorum.", "L": "ham"},
    {"M": "Yarinki hali saha maci saat 22:00'de, unutma.", "L": "ham"},
    {"M": "Kanka odevin fotografini atabilir misin?", "L": "ham"},
    {"M": "Otobus duragindayim, 5 dakikaya oradayim.", "L": "ham"},
    {"M": "Tamamdir, haberlesiriz. Iyi calismalar.", "L": "ham"},
    {"M": "Dogum gunun kutlu olsun, nice mutlu senelere!", "L": "ham"},
    {"M": "Gelirken ekmek almayi unutma lutfen.", "L": "ham"},
    {"M": "Bugunku toplanti iptal edildi, bilgin olsun.", "L": "ham"},
    {"M": "Seni seviyorum, aksam gorusuruz.", "L": "ham"},
    {"M": "Sinav sonuclari aciklanmis, kontrol ettin mi?", "L": "ham"},
    {"M": "Haftaya tatile gidiyoruz, hazirliklari tamamladin mi?", "L": "ham"},
    {"M": "Yemekte ne var? Cok aciktim.", "L": "ham"},
    {"M": "Kargom gelmis, eve gecerken alir misin?", "L": "ham"},
    {"M": "Spor salonuna gidecek misin bugün?", "L": "ham"},
    {"M": "Faturayi odemeyi unutma, son gun bugunmus.", "L": "ham"},
    {"M": "Hafta sonu icin planin var mi?", "L": "ham"},
    {"M": "Okulun onunde bekliyorum, kacta cikarsin?", "L": "ham"},
    {"M": "Yeni aldigim kitap cok guzel, bitince sana vereyim.", "L": "ham"},
    {"M": "Musait olunca beni arar misin?", "L": "ham"}
]

yeni_veriler = []
for i in range(40):
    for veri in veriler:
        yeni_veriler.append({
            'Message': veri["M"],
            'GroupText': veri["L"]
        })

yeni_df = pd.DataFrame(yeni_veriler)
df_son = pd.concat([df, yeni_df], ignore_index=True)
df_son.to_csv(dosya_adi, index=False, sep=';')

print(f"Toplam {len(yeni_veriler)} adet veri basariyla eklendi.")