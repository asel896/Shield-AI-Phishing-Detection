"""
Shield AI — Analiz Katmanları
URL · Karakter · Sosyal Mühendislik · Gönderici · E-posta Başlık + Konu
"""


from typing import List
from models import Bulgu
import requests
import re
from urllib.parse import urlparse
from config import (
    URL_SHORTENERS,
    FREE_EMAIL_PROVIDERS,
    IMPERSONATION_KEYWORDS,
    GOOGLE_SAFE_BROWSING_API_KEY,
)
from models import Bulgu, metin_temizle


# URL Analizi 
def url_analizi(metin: str) -> List[Bulgu]:
    bulgular: List[Bulgu] = []
    urls = re.findall(r"(https?://[^\s]+|www\.[^\s]+)", metin, re.IGNORECASE)
    if not urls:
        return bulgular

    tehlikeli = [u for u in urls if any(s in u.lower() for s in URL_SHORTENERS)]
    if tehlikeli:
        bulgular.append(
            Bulgu(
                "🔗 Kısaltılmış URL / Gizli Hedef",
                "Kısaltılmış URL'ler gerçek hedefi gizler; phishing ve zararlı site riski son derece yüksektir.",
                f"Tespit: {tehlikeli[0]}",
                "Bu linklere KESİNLİKLE tıklamayın.",
                "critical",
                40,
            )
        )

    http_urls = [u for u in urls if u.startswith("http://")]
    if http_urls:
        bulgular.append(
            Bulgu(
                "⚠️ Şifresiz HTTP Bağlantısı",
                "http:// protokolü veri şifrelemesi yapmaz; trafiğiniz dinlenebilir.",
                http_urls[0],
                "Kişisel bilgilerinizi HTTP sitelerine girmeyin.",
                "high",
                25,
            )
        )

    if urls and not tehlikeli and not http_urls:
        bulgular.append(
            Bulgu(
                "🔗 Dış Bağlantı Tespit Edildi",
                "Mesajda URL var; alan adını dikkatlice kontrol edin.",
                urls[0],
                "Tıklamadan önce URL'nin gerçek kuruma ait olduğunu doğrulayın.",
                "medium",
                15,
            )
        )

    return bulgular


# Karakter Analizi 
def karakter_analizi(metin: str) -> List[Bulgu]:
    bulgular: List[Bulgu] = []

    supheli = [c for c in metin if ord(c) > 127 and c not in "ğüşıöçĞÜŞİÖÇ"]
    if supheli:
        bulgular.append(
            Bulgu(
                "🔡 Unicode Karakter Sahteciliği",
                "Standart dışı karakterler spam filtrelerini kandırmak ve meşru görünmek için kullanılır.",
                f"Şüpheli karakterler: {''.join(set(supheli[:6]))}",
                "Bu tür mesajlar resmi kurumlardan gelmez.",
                "critical",
                30,
            )
        )

    buyuk = sum(1 for c in metin if c.isupper())
    if len(metin) > 20 and buyuk / max(len(metin), 1) > 0.4:
        oran = int(buyuk / len(metin) * 100)
        bulgular.append(
            Bulgu(
                "Aşırı Büyük Harf Kullanımı",
                f"Metnin %{oran}'i büyük harf — yapay aciliyet ve panik yaratma tekniği.",
                f"Büyük harf oranı: %{oran}",
                "Paniklemeden duraksayın; resmi kanalı arayın.",
                "medium",
                15,
            )
        )

    return bulgular


# Sosyal Mühendislik Analizi 
def sosyal_muhendislik_analizi(metin: str) -> List[Bulgu]:
    bulgular: List[Bulgu] = []
    ml = metin_temizle(metin)

    ACILIYET = {
    "son gun": ("critical", 30),
    "son gün": ("critical", 30),

    "hemen tikla": ("critical", 35),
    "hemen giriş yap": ("critical", 35),
    "hemen doğrula": ("critical", 35),

    "simdi basvur": ("high", 25),
    "şimdi başvur": ("high", 25),

    "suresi doluyor": ("high", 30),
    "süresi doluyor": ("high", 30),

    "derhal": ("high", 25),
    "acil": ("high", 20),

    
    "24 saat içinde": ("critical", 35),
    "bugün içinde": ("high", 25),
    "hemen işlem yapın": ("critical", 35),
    "işlem yapılmazsa": ("critical", 35),
    "hesabınız kapanacak": ("critical", 40),
    "hesabınız askıya alınacak": ("critical", 40),

    
    "urgent action required": ("critical", 35),
    "your account will be closed": ("critical", 40),
    "immediate verification": ("critical", 35),
}
    for k, (s, p) in ACILIYET.items():
        if k in ml:
            bulgular.append(
                Bulgu(
                    "Yapay Aciliyet / Zaman Baskısı",
                    f"'{k.upper()}' ifadesi kullanıcıyı düşünmeden hareket ettirmeye zorlar.",
                    f"Tespit: '{k}'",
                    "Kurumun resmi hattını arayın.",
                    s, p,
                )
            )
            break

    ODUL = {
    "kazandiniz": ("critical", 35),
    "kazandın": ("critical", 35),
    "tebrikler": ("critical", 30),
    "seçildiniz": ("critical", 35),
    "sectiniz": ("critical", 35),

    
    "hediye": ("high", 25),
    "odul": ("high", 25),
    "ucretsiz": ("high", 25),
    "cekilis": ("high", 30),
    "kampanya": ("high", 20),

    
    "hemen alin": ("critical", 35),
    "sadece bugun": ("high", 25),
    "süre doluyor": ("high", 25),
    "talep edin": ("high", 25),

    
    "claim": ("critical", 30),
    "win": ("critical", 30),
    "reward": ("high", 25),
}
    for k, (s, p) in ODUL.items():
        if k in ml:
            bulgular.append(
                Bulgu(
                    "Sahte Ödül / Kazanç Tuzağı",
                    f"'{k.upper()}' — dolandırıcılar sahte ödül haberleriyle kişisel bilgi toplar.",
                    f"Tetikleyici kelime: '{k}'",
                    "Katılmadığınız çekilişten ödül kazanamazsınız. Silin.",
                    s, p,
                )
            )
            break

    FINANS = {
    # KRİTİK BANKA TAKLİDİ
    "hesabiniz bloke": ("critical", 40),
    "hesabınız bloke": ("critical", 40),
    "hesabınız kilitlendi": ("critical", 45),
    "hesabiniz askıya alindi": ("critical", 45),
    "hesabınız askıya": ("critical", 40),
    "hesabiniz kapatilacak": ("critical", 40),
    "hesabınıza erişim": ("critical", 35),

    # ŞİFRE / OTP SALDIRISI
    "sifrenizi girin": ("critical", 50),
    "şifrenizi girin": ("critical", 50),
    "doğrulama kodu": ("critical", 45),
    "otp": ("critical", 45),
    "sms kodu": ("critical", 40),
    "güvenlik kodu": ("critical", 40),

    # SUSPICIOUS BANK ACTIONS
    "şüpheli işlem": ("critical", 40),
    "şüpheli giriş": ("critical", 40),
    "hesabınıza giriş": ("high", 30),
    "güvenlik nedeniyle": ("high", 30),
    "hesabınız korunuyor": ("high", 30),

    # FINANSAL BASKI
    "ödeme yapmadiniz": ("high", 30),
    "borcunuz var": ("high", 25),
    "icra": ("critical", 35),
    "kartiniz iptal": ("critical", 40),
    "kartınız durduruldu": ("critical", 40),

    # MODERN PHISHING KELİMELERİ
    "security alert": ("critical", 35),
    "verification required": ("critical", 35),
    "account suspended": ("critical", 45),
}
    for k, (s, p) in FINANS.items():
        if k in ml:
            bulgular.append(
                Bulgu(
                    "🏦 Finansal Tehdit / Kimlik Avı",
                    f"'{k.upper()}' — bankalar SMS/e-posta ile şifre veya OTP ASLA talep etmez.",
                    f"Tespit edilen kalıp: '{k}'",
                    "Bankanızı doğrudan arayın.",
                    s, p,
                )
            )
            break

    return bulgular

# IBAN ve Doğrudan Para Talep Analizi
def finansal_dolandiricilik_analizi(metin: str) -> List[Bulgu]:
    """
    Mesaj içerisinde IBAN numarası ve para koparmaya yönelik (avans dolandırıcılığı)
    kelimeleri arar. Yakalarsa acımaz, en yüksek ceza puanını keser.
    """
    bulgular: List[Bulgu] = []
    
    # IBAN formatı yakalama (Boşluklu veya boşluksuz TR ile başlayan 26 hane)
    iban_match = re.search(r"TR\d{2}\s?(?:\d{4}\s?){5}\d{2}|TR\d{24}", metin, re.IGNORECASE)
    
    if iban_match:
        iban_no = iban_match.group(0)
        # IBAN ile birlikte para isteme veya vaat kelimeleri var mi
        tehlike_kelimeleri = [
            "gönderin", "gonderin", "yatırın", "yatirin", "havale", "eft", 
            "ödül", "odul", "iade", "katı", "kati", "kazandınız", "kazandiniz"
        ]
        
        ml = metin.lower()
        if any(k in ml for k in tehlike_kelimeleri):
            bulgular.append(
                Bulgu(
                    "Kesin Dolandırıcılık (Avans/Ödül Tuzağı)",
                    "IBAN numarası verilerek önden para veya komisyon gönderilmesi talep ediliyor.",
                    f"Tespit Edilen IBAN: {iban_no}",
                    "KESİNLİKLE para göndermeyin. Bu doğrudan bir dolandırıcılık (Scam) girişimidir.",
                    "critical",
                    60  
                )
            )
        else:
            # Sadece IBAN varsa bile (borç vs. bahanesiyle) şüphelidir
            bulgular.append(
                Bulgu(
                    "Şüpheli IBAN Paylaşımı",
                    "Mesaj içerisinde bir banka IBAN numarası bulunuyor.",
                    f"Tespit: {iban_no}",
                    "Tanımadığınız kişi veya kurumlara para transferi yapmayın.",
                    "high",
                    30
                )
            )
            
    return bulgular

# E-posta Konu Analizi 
def email_konu_analizi(konu: str) -> List[Bulgu]:
    """E-posta konu satırını ayrıca analiz eder — phishing konu kalıpları."""
    bulgular: List[Bulgu] = []
    if not konu.strip():
        return bulgular

    mk = metin_temizle(konu)

    KONU_KRITIK = {
        "hesabiniz askiya":   "Hesap askıya alma tehdidi konu satırında.",
        "acil islem":         "Acil işlem baskısı konu satırında tespit edildi.",
        "guvenlik uyarisi":   "Sahte güvenlik uyarısı — gerçek bankalar bu başlığı kullanmaz.",
        "sifreniz suresi":    "Şifre süresi dolumu tehdidi — phishing klasik kalıbı.",
        "hesabiniz tehlikede":"Panik yaratmaya yönelik konu başlığı.",
        "kimlik dogrulama":   "Kimlik doğrulama talebi — kimlik avı girişimi olabilir.",
        "odulunuzu talep":    "Sahte ödül/çekiliş — bu tür e-postalar dolandırıcılıktır.",
        "faturaniz odenmedi": "Ödenmemiş fatura tehdidi — baskı taktiği.",
        "hesabiniz kapatilacak": "Hesap kapatma tehdidi ile aciliyet yaratılıyor.",
    }

    for k, aciklama in KONU_KRITIK.items():
        if k in mk:
            bulgular.append(
                Bulgu(
                    "Şüpheli Konu Başlığı",
                    aciklama,
                    f"Konu: '{konu[:80]}'",
                    "Bu tür konu satırlı e-postalardaki linklere tıklamayın.",
                    "critical",
                    30,
                )
            )
            break

    # Konu çok kısa ama tehdit içeriyorsa
    buyuk_oran = sum(1 for c in konu if c.isupper()) / max(len(konu), 1)
    if buyuk_oran > 0.5 and len(konu) > 5:
        bulgular.append(
            Bulgu(
                "Konu Satırında Aşırı Büyük Harf",
                "Konu satırının büyük bölümü büyük harf — aciliyet ve panik yaratma tekniği.",
                f"Konu: '{konu[:80]}'",
                "Meşru kurumlar konu satırında tamamı büyük harf kullanmaz.",
                "medium",
                15,
            )
        )

    return bulgular


# Gönderici Analizi 
def gonderici_analizi(gonderici: str, mod: str) -> List[Bulgu]:
    bulgular: List[Bulgu] = []
    if not gonderici:
        return bulgular

    if mod == "📱 SMS":
        if re.search(r"^\+(?!90)", gonderici):
            bulgular.append(
                Bulgu(
                    "Yurt Dışı Numara",
                    "Türk kurumları yurt dışı numaradan SMS göndermez.",
                    f"Numara: {gonderici}",
                    "Yurt dışı numaralı tanımadığınız SMS'lere itibar etmeyin.",
                    "high",
                    20,
                )
            )

    elif mod == "📧 E-posta":
        dm = re.search(r"@([\w\.-]+)", gonderici)
        if dm:
            domain = dm.group(1).lower()
            if any(domain == u for u in FREE_EMAIL_PROVIDERS):
                bulgular.append(
                    Bulgu(
                        "Ücretsiz Servis ile Resmi Kimlik Taklidi",
                        f"'{domain}' ücretsiz servis. Kurumlar kurumsal domain kullanır.",
                        f"Gönderen: {gonderici}",
                        "Bu e-postanın göndericisine kesinlikle güvenmeyin.",
                        "critical",
                        40,
                    )
                )
            for k in IMPERSONATION_KEYWORDS:
                if k in domain and not (
                    domain.endswith(".com.tr") or domain.endswith(".gov.tr")
                ):
                    bulgular.append(
                        Bulgu(
                            "Domain Sahteciliği (Typosquatting)",
                            f"'{domain}' bilinen kurumu taklit ediyor ama resmi uzantıya sahip değil.",
                            f"Şüpheli domain: {domain}",
                            "Kurumun resmi sitesini tarayıcıya elle yazın.",
                            "critical",
                            45,
                        )
                    )
                    break

    return bulgular


# E-posta Başlık Analizi 
def eposta_baslik_analizi(basliklar: str) -> List[Bulgu]:
    bulgular: List[Bulgu] = []
    for p in ["spf=fail", "dkim=fail", "dmarc=fail"]:
        if p in basliklar.lower():
            bulgular.append(
                Bulgu(
                    f"{p.upper()} Doğrulama Başarısız",
                    "E-postanın iddia edilen sunucudan GELMEDİĞİNİ gösterir — gönderici sahte olabilir.",
                    f"Header: '{p}'",
                    "Bu e-posta doğrulanamamıştır. İşlem yapmayın.",
                    "critical",
                    50,
                )
            )
    return bulgular


# Gerçek Zamanlı URL Kontrolü (Google Safe Browsing) 
def url_gercek_kontrol(url: str) -> dict:
    sonuc = {"url": url, "expanded": url, "tehlikeli": False, "sebep": ""}

    if any(s in url for s in URL_SHORTENERS):
        try:
            r = requests.head(url, allow_redirects=True, timeout=5)
            sonuc["expanded"] = r.url
        except Exception:
            sonuc["expanded"] = "Genişletilemedi"

    gsb_key = GOOGLE_SAFE_BROWSING_API_KEY
    if gsb_key:
        try:
            payload = {
                "client": {"clientId": "shieldai", "clientVersion": "3.2"},
                "threatInfo": {
                    "threatTypes": ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE"],
                    "platformTypes": ["ANY_PLATFORM"],
                    "threatEntryTypes": ["URL"],
                    "threatEntries": [{"url": sonuc["expanded"]}]
                }
            }
            resp = requests.post(
                f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={gsb_key}",
                json=payload, timeout=5
            )
            data = resp.json()
            if data.get("matches"):
                sonuc["tehlikeli"] = True
                sonuc["sebep"] = data["matches"][0].get("threatType", "Bilinmeyen")
        except Exception:
            pass

    return sonuc



def gelismis_domain_ve_marka_analizi(metin: str) -> List[Bulgu]:
    bulgular = []
    
    metin_lowercase = metin.lower().strip()
    url_pattern = r"(?:https?://|www\.)[^\s]+|[a-zA-Z0-9.-]+\.(?:xyz|pw|top|site|online|link|support|net|com|org|info)"
    urls = re.findall(url_pattern, metin_lowercase, re.IGNORECASE)
    
    if not urls and "." in metin_lowercase:
        urls = [metin_lowercase]

    MESRU_DOMAINLER = {"garantibbva.com.tr", "garantibbva.com", "turkiye.gov.tr", "akbank.com"}
    TEHLIKELI_UZANTILAR = [".xyz", ".pw", ".top", ".site", ".online", ".link", ".support"]
    YAKALANACAK_MARKALAR = ["garanti", "bbva", "akbank", "ziraat", "isbank", "vakifbank"]

    for url in urls:
        check_url = url if url.startswith(("http://", "https://")) else f"http://{url}"
        
        try:
            parsed = urlparse(check_url)
            domain = parsed.netloc.lower() if parsed.netloc else parsed.path.split('/')[0].lower()
            if domain.startswith("www."):
                domain = domain[4:]

            # Uzantı analizi
            if any(domain.endswith(ext) for ext in TEHLIKELI_UZANTILAR):
                bulgular.append(Bulgu(
                    "Tehlikeli Alan Adı Uzantısı",
                    f"'{domain}' adresi bankacılık için güvenli olmayan bir uzantı kullanıyor.",
                    url,
                    "Resmi bankalar .xyz, .site gibi uzantılar asla kullanmaz.",
                    "critical", 45
                ))

            # Marka Taklidi
            if any(marka in domain for marka in IMPERSONATION_KEYWORDS):
                # Ama bu resmi domain listemizde degilse
                if not any(mesru in domain for mesru in MESRU_DOMAINLER):
                    bulgular.append(Bulgu(
                        "Marka Taklidi Tespit Edildi",
                        f"URL içinde kurum adı geçiyor ancak resmi domain ile eşleşmiyor.",
                        domain,
                        "Bu adres SAHTEDİR. Bankanızın resmi adresini tarayıcıya kendiniz yazın.",
                        "critical", 50
                    ))
        except:
            continue
    
    return bulgular
from urllib.parse import urlparse

PHISHING_BRANDS = [
    "garanti", "akbank", "ziraat", "isbank", "vakifbank",
    "paypal", "apple", "google", "microsoft"
]

SUSPICIOUS_TLDS = [
    ".xyz", ".top", ".site", ".online", ".click", ".loan",
    ".support", ".gq", ".cf", ".tk", ".pw"
]

def phishing_rule_engine(metin: str) -> List[Bulgu]:
    bulgular = []

    urls = re.findall(r"(https?://[^\s]+|www\.[^\s]+)", metin.lower())

    for url in urls:
        parsed = urlparse(url if url.startswith("http") else "http://" + url)
        domain = parsed.netloc

        # Fake login / phishing keyword detection
        if any(k in domain for k in PHISHING_BRANDS):
            if any(x in domain for x in ["login", "giris", "secure", "verify", "update", "auth"]):
                bulgular.append(
                    Bulgu(
                        "BANKA / PLATFORM SAHTE GİRİŞ SAYFASI",
                        "Domain içinde marka + login/verify kelimesi tespit edildi. Bu klasik phishing pattern’idir.",
                        url,
                        "BU SİTE SAHTEDİR. Hiçbir bilgi girmeyin.",
                        "critical",
                        60,
                    )
                )

        # Tehlikeli TLD kontrolü
        if any(domain.endswith(tld) for tld in SUSPICIOUS_TLDS):
            bulgular.append(
                Bulgu(
                    "TEHLİKELİ DOMAIN UZANTISI",
                    f"'{domain}' bankacılık için güvenli olmayan bir uzantı kullanıyor.",
                    url,
                    "Resmi kurumlar bu uzantıları kullanmaz.",
                    "critical",
                    50,
                )
            )

        # Brand impersonation 
        for brand in PHISHING_BRANDS:
            if brand in domain:
                if not (
                    domain.endswith(".com") or
                    domain.endswith(".com.tr") or
                    domain.endswith(".gov.tr")
                ):
                    bulgular.append(
                        Bulgu(
                            "MARKA TAKLİDİ (PHISHING)",
                            f"'{brand}' markası domain içinde geçiyor ama resmi alan adı değil.",
                            url,
                            "Bu büyük ihtimalle kimlik avı sitesidir.",
                            "critical",
                            70,
                        )
                    )

    return bulgular


# Tüm Analizleri Bir Arada Çalıştır 
def tam_analiz(
    metin: str,
    gonderici: str,
    mod: str,
    eposta_baslik: str = "",
    email_konu: str = "",
    gercek_url_tara: bool = False,
) -> List[Bulgu]:
    bulgular: List[Bulgu] = []

    # URL analizi
    bulgular += url_analizi(metin)

    # GELİŞMİŞ DOMAIN / MARKA TAKLİDİ ANALİZİ
    bulgular += gelismis_domain_ve_marka_analizi(metin)

    # Karakter sahteciliği
    bulgular += karakter_analizi(metin)

    # Sosyal mühendislik
    bulgular += sosyal_muhendislik_analizi(metin)

    # Gönderici analizi
    bulgular += gonderici_analizi(gonderici, mod)

    # IBAN ve Para Tuzağı Analizi
    bulgular += finansal_dolandiricilik_analizi(metin)

    bulgular += phishing_rule_engine(metin)

    # E-posta özel analizleri
    if mod == "📧 E-posta":
        if email_konu:
            bulgular += email_konu_analizi(email_konu)
        if eposta_baslik:
            bulgular += eposta_baslik_analizi(eposta_baslik)

    # Gerçek URL taraması (Google Safe Browsing)
    if gercek_url_tara:
        for u in re.findall(r"(https?://[^\s]+)", metin)[:3]:
            res = url_gercek_kontrol(u)
            if res["tehlikeli"]:
                bulgular.append(
                    Bulgu(
                        "Google Safe Browsing: Tehlikeli URL",
                        f"Tehdit türü: {res['sebep']}",
                        res["url"],
                        "Bu bağlantı KESİNLİKLE açılmamalı.",
                        "critical",
                        50,
                    )
                )

    # Risk sıralama
    bulgular.sort(
        key=lambda b: {"critical": 0, "high": 1, "medium": 2, "low": 3}.get(b.siddet, 4)
    )

    return bulgular