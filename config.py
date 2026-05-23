"""
Shield AI — Merkezi Yapılandırma
API key'leri .env dosyasından güvenli bir şekilde okunur.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# API Anahtarları 
GEMINI_API_KEY: str = os.environ.get("GEMINI_API_KEY")

GOOGLE_SAFE_BROWSING_API_KEY: str = os.environ.get("GOOGLE_SAFE_BROWSING_API_KEY")

# Model / Dosya Yolları 
# SMS modeli
SMS_MODEL_PATH      = "sms_model.pkl"
SMS_VECTORIZER_PATH = "vectorizer.pkl"
SMS_CSV_PATH        = "TurkishSMSCollection.csv"

# E-posta modeli
EMAIL_MODEL_PATH      = "email_model.pkl"
EMAIL_VECTORIZER_PATH = "email_vectorizer.pkl"
EMAIL_CSV_PATH        = "TurkishPhishingEmail.csv"

# Legacy compat
MODEL_PATH      = SMS_MODEL_PATH
VECTORIZER_PATH = SMS_VECTORIZER_PATH
CSV_PATH        = SMS_CSV_PATH

DB_PATH = "analizler.db"

# Uygulama Sabitleri 
APP_TITLE   = "Shield AI — Tehdit Analizi"
APP_VERSION = "v3.2"
APP_ICON    = "🛡️"

# LLM
LLM_MODEL      = "gemini-2.5-flash"
LLM_MAX_TOKENS = 1000

# Risk eşikleri
RISK_CRITICAL = 85
RISK_HIGH     = 55
RISK_LOW      = 30

# URL kısaltıcı listesi
URL_SHORTENERS = [
    "bit.ly", "tinyurl", "t.co", "goo.gl", "ow.ly",
    "rebrand.ly", "short.io", "tiny.cc", "is.gd",
    "buff.ly", "cutt.ly",
]

# Ücretsiz e-posta servisleri
FREE_EMAIL_PROVIDERS = [
    "gmail.com", "yahoo.com", "hotmail.com",
    "outlook.com", "yandex.com",
]

# Taklit edilebilecek kurumsal anahtar kelimeler
IMPERSONATION_KEYWORDS = [
    "garantibbva", "isbank", "ziraat", "akbank",
    "vakifbank", "btk","garanti", "turkiye", 
    "devlet", "ptt", "netflix", "hediye", "kazandiniz", ""
    "dogrula", "giris"
]


