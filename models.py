import os
import re
import unicodedata
import joblib
import pandas as pd
import streamlit as st

from dataclasses import dataclass
from typing import List, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier


# CONFIG SAFE FALLBACK
try:
    from config import (
        SMS_MODEL_PATH, SMS_VECTORIZER_PATH, SMS_CSV_PATH,
        EMAIL_MODEL_PATH, EMAIL_VECTORIZER_PATH, EMAIL_CSV_PATH,
    )
except ImportError:
    SMS_MODEL_PATH, SMS_VECTORIZER_PATH = "models/sms_model.pkl", "models/sms_vec.pkl"
    EMAIL_MODEL_PATH, EMAIL_VECTORIZER_PATH = "models/email_model.pkl", "models/email_vec.pkl"
    SMS_CSV_PATH, EMAIL_CSV_PATH = "data/sms.csv", "data/email.csv"



# DATA STRUCTURE

@dataclass
class Bulgu:
    baslik: str
    aciklama: str
    ornek: str
    oneri: str
    siddet: str   # critical, high, medium, low
    risk_puani: int



# TEXT CLEANING
def metin_temizle(metin: str) -> str:
    if not isinstance(metin, str):
        return ""

    metin = metin.lower()

    char_map = str.maketrans("ığüşöç", "igusoc")
    metin = metin.translate(char_map)

    metin = unicodedata.normalize("NFKD", metin)
    metin = metin.encode("ascii", "ignore").decode("utf-8")

    return re.sub(r"[^\w\s]", " ", metin).strip()



# UTILS
def klasor_kontrol(path: str):
    folder = os.path.dirname(path)
    if folder and not os.path.exists(folder):
        os.makedirs(folder, exist_ok=True)


# SMS
@st.cache_resource
def sms_model_yukle():
    klasor_kontrol(SMS_MODEL_PATH)

    if os.path.exists(SMS_MODEL_PATH) and os.path.exists(SMS_VECTORIZER_PATH):
        vec = joblib.load(SMS_VECTORIZER_PATH)
        clf = joblib.load(SMS_MODEL_PATH)
        return vec, clf

    if not os.path.exists(SMS_CSV_PATH):
        st.error("SMS dataset bulunamadı")
        return None, None

    df = pd.read_csv(SMS_CSV_PATH, sep=";").dropna()

    vec = TfidfVectorizer(ngram_range=(1, 2), max_features=8000)
    X = vec.fit_transform(df["Message"].apply(metin_temizle))

    clf = RandomForestClassifier(
        n_estimators=200,
        class_weight="balanced",
        random_state=42
    )

    clf.fit(X, df["GroupText"])

    joblib.dump(vec, SMS_VECTORIZER_PATH)
    joblib.dump(clf, SMS_MODEL_PATH)

    return vec, clf


# EMAIL

@st.cache_resource
def email_model_yukle():
    klasor_kontrol(EMAIL_MODEL_PATH)

    if os.path.exists(EMAIL_MODEL_PATH) and os.path.exists(EMAIL_VECTORIZER_PATH):
        vec = joblib.load(EMAIL_VECTORIZER_PATH)
        clf = joblib.load(EMAIL_MODEL_PATH)
        return vec, clf

    if not os.path.exists(EMAIL_CSV_PATH):
        return sms_model_yukle()

    df = pd.read_csv(EMAIL_CSV_PATH)

    df = df.rename(columns={
        "İçerik": "body",
        "Konu": "subject",
        "Kategori": "label"
    }).dropna(subset=["body", "label"])

    df["label"] = df["label"].replace({
        "Oltalama": "Phishing",
        "Güvenilir": "Safe"
    })

    df["text"] = df["subject"].fillna("") + " " + df["body"].fillna("")

    vec = TfidfVectorizer(ngram_range=(1, 2), max_features=12000)
    X = vec.fit_transform(df["text"].apply(metin_temizle))

    clf = RandomForestClassifier(
        n_estimators=250,
        class_weight="balanced",
        random_state=42
    )

    clf.fit(X, df["label"])

    joblib.dump(vec, EMAIL_VECTORIZER_PATH)
    joblib.dump(clf, EMAIL_MODEL_PATH)

    return vec, clf



# AI SCORE
def ai_spam_olasiligi(metin: str, mod="📱 SMS", konu="") -> float:
    try:
        if mod == "📧 E-posta":
            vec, clf = email_model_yukle()
            text = konu + " " + metin
            target = "Phishing"
        else:
            vec, clf = sms_model_yukle()
            text = metin
            target = "Spam"

        if vec is None or clf is None:
            return 50.0

        X = vec.transform([metin_temizle(text)])

        probs = clf.predict_proba(X)[0]
        classes = list(clf.classes_)

        if target in classes:
            return float(probs[classes.index(target)] * 100)

        return float(max(probs) * 100)

    except Exception:
        return 50.0



# HYBRID RISK ENGINE 
def hibrit_risk(ai_prob: float, bulgular: List[Bulgu], kelime_sayisi: int) -> float:
    teknik = sum(b.risk_puani for b in bulgular)

    # normalize teknik skor 
    teknik = min(100, teknik)

    ai_agirlik = 0.7 if kelime_sayisi > 5 else 0.5

    risk = (ai_prob * ai_agirlik) + (teknik * (1 - ai_agirlik))

    return round(min(100.0, risk), 2)


# VERDICT ENGINE
def verdict(risk: float) -> Tuple[str, str, str, str, str]:
    if risk >= 85:
        return "KRİTİK TEHLİKE", "critical", "🚨", "#ff4b4b", "rgba(255,75,75,0.12)"
    elif risk >= 55:
        return "ŞÜPHELİ İÇERİK", "warning", "⚠️", "#ff9800", "rgba(255,152,0,0.12)"
    elif risk >= 30:
        return "DÜŞÜK RİSK", "medium", "⚡", "#fdd835", "rgba(253,216,53,0.12)"
    else:
        return "GÜVENLİ", "safe", "✅", "#2ecc71", "rgba(46,204,113,0.12)"