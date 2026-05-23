"""
Shield AI — Analiz Merkezi Sekmesi
SMS ve E-posta için ayrı ayrı ML model + analiz akışı.
"""

import re
import streamlit as st

from config import GEMINI_API_KEY, GOOGLE_SAFE_BROWSING_API_KEY
from models import ai_spam_olasiligi, hibrit_risk, verdict
from analyzers import tam_analiz, url_gercek_kontrol
from llm import llm_aciklama_uret
from database import kaydet
from ui.components import (
    risk_ring_html,
    verdict_box_html,
    meta_tablo_html,
    bulgu_kart_html,
    llm_panel_html,
    tehdit_yok_html,
    section_label,
    model_bilgi_html,
)


def render(mod: str) -> None:
    col_input, col_result = st.columns([3, 2], gap="large")

    is_sms   = mod == "📱 SMS"
    is_email = mod == "📧 E-posta"

    # Girdi Kolonu 
    with col_input:
        st.markdown(section_label("Mesaj Girdisi"), unsafe_allow_html=True)

        gonderici = eposta_baslik = email_konu = ""

        if is_sms:
            st.markdown(model_bilgi_html("sms"), unsafe_allow_html=True)
            gonderici  = st.text_input("Gönderici", placeholder="+90555... veya GARANTI")
            user_input = st.text_area(
                "SMS İçeriği", height=180,
                placeholder="Hesabınızda şüpheli bir işlem tespit edildi. Hemen doğrulayın...",
            )

        else:  # E-posta
            st.markdown(model_bilgi_html("email"), unsafe_allow_html=True)
            gonderici   = st.text_input("Gönderen Adresi", placeholder="noreply@garanti-bbva.net")
            email_konu  = st.text_input("Konu", placeholder="Hesabınız askıya alındı - Acil işlem gerekiyor")
            eposta_baslik = st.text_area(
                "E-posta Başlıkları (opsiyonel)", height=55,
                placeholder="Authentication-Results: spf=fail dkim=fail ...",
            )
            user_input = st.text_area(
                "E-posta Gövdesi", height=150,
                placeholder="Sayın müşterimiz, hesabınız güvenlik nedeniyle askıya alınmıştır...",
            )

        st.markdown('<div style="height:.6rem"></div>', unsafe_allow_html=True)
        st.markdown(section_label("Analiz Seçenekleri"), unsafe_allow_html=True)

        col_c1, col_c2 = st.columns(2)
        with col_c1:
            c_url = st.checkbox(
                "🌐 Gerçek zamanlı URL tarama",
                value=bool(GOOGLE_SAFE_BROWSING_API_KEY),
                help="Google Safe Browsing API gerektirir (config.py)",
            )
        with col_c2:
            c_llm = st.checkbox(
                "🧠 LLM ile AI yorumu",
                value=bool(GEMINI_API_KEY and not GEMINI_API_KEY.startswith("sk-ant-buraya")),
                help="Gemini API gerektirir (config.py)",
            )

        st.markdown('<div style="height:.4rem"></div>', unsafe_allow_html=True)
        analiz_btn = st.button("⚡  DERİN ANALİZİ BAŞLAT")

    # Sonuç Kolonu 
    with col_result:
        st.markdown(section_label("Risk Göstergesi"), unsafe_allow_html=True)
        st.markdown('<div class="risk-panel">', unsafe_allow_html=True)
        ring_ph    = st.empty()
        verdict_ph = st.empty()
        meta_ph    = st.empty()

        ring_ph.markdown(risk_ring_html(0, "#1c2540"), unsafe_allow_html=True)
        verdict_ph.markdown(
            """<div style="text-align:center;padding:1rem 0;color:var(--txt-dim);
                           font-size:.8rem;font-family:var(--font-mono)">
                 Analiz bekleniyor...
               </div>""",
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

    # Analiz Tetiklendi 
    if analiz_btn:
        if not user_input.strip():
            st.error("Lütfen analiz edilecek bir metin girin.")
            return

        spinner_msg = (
            "SMS spam motoru ve kural katmanları çalışıyor..."
            if is_sms else
            "E-posta phishing modeli ve kural katmanları çalışıyor..."
        )

        with st.spinner(spinner_msg):
            ai_prob = ai_spam_olasiligi(user_input, mod=mod, konu=email_konu)

            tum = tam_analiz(
                metin           = user_input,
                gonderici       = gonderici,
                mod             = mod,
                eposta_baslik   = eposta_baslik,
                email_konu      = email_konu,
                gercek_url_tara = c_url,
            )

            # Gerçek zamanlı URL sonuçları
            url_sonuclari = []
            if c_url:
                for u in re.findall(r"(https?://[^\s]+)", user_input)[:3]:
                    url_sonuclari.append(url_gercek_kontrol(u))

            # sistemin kendi standart hesaplaması 
            risk = hibrit_risk(ai_prob, tum, len(user_input.split()))
            
            
            kesin_dolandiricilik = any(b.siddet == "critical" and b.risk_puani >= 50 for b in tum)
            if kesin_dolandiricilik:
                risk = 100

            
            durum, _, ikon, renk_hex, bg_hex = verdict(risk)
            kaydet(mod, gonderici, user_input, risk, durum, len(tum))

        # Sonuç Kolonu
        with col_result:
            ring_ph.markdown(risk_ring_html(risk, renk_hex), unsafe_allow_html=True)
            verdict_ph.markdown(
                verdict_box_html(ikon, durum, risk, renk_hex, bg_hex),
                unsafe_allow_html=True,
            )
            meta_ph.markdown(
                meta_tablo_html(
                    ai_prob,
                    len(tum),
                    sum(1 for b in tum if b.siddet == "critical"),
                    sum(1 for b in tum if b.siddet == "high"),
                    mod,
                ),
                unsafe_allow_html=True,
            )

        # Girdi Kolonu
        with col_input:
            st.markdown("---")

            # LLM Yorumu
            if c_llm:
                with st.spinner("AI yorumu hazırlanıyor..."):
                    llm_text = llm_aciklama_uret(user_input, tum, risk)
                if llm_text:
                    st.markdown(llm_panel_html(llm_text), unsafe_allow_html=True)

            
            # Tehdit Raporu
            st.markdown(section_label("Detaylı Tehdit Raporu"), unsafe_allow_html=True)
            if tum:
                for b in tum:
                    st.markdown(bulgu_kart_html(b), unsafe_allow_html=True)
            # Kurallara takılmaz ama AI tehlike sezerse
            elif risk >= 50: 
                st.warning("Belirli bir kural ihlali bulunamadı ancak Yapay Zeka bu metnin dilini ve yapısını şüpheli buldu. Dolandırıcılık veya spam olabilir.")
            else:
                st.markdown(tehdit_yok_html(), unsafe_allow_html=True)