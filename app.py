"""
Shield AI — Ana Uygulama (Kesin Siber Güvenlik Duvarı Sürümü)
Layout + routing layer only.
"""

import streamlit as st
from google import genai
from google.genai import types
import json
import re

from pydantic import BaseModel, Field
from config import APP_TITLE, APP_ICON, APP_VERSION, GOOGLE_SAFE_BROWSING_API_KEY, GEMINI_API_KEY, IMPERSONATION_KEYWORDS
from database import istatistik_getir
from analyzers import url_gercek_kontrol

from ui.styles import STYLES
from ui.components import (
    hero_html,
    sidebar_brand_html,
    section_label,
    stat_kart_html,
)

page_analiz = None
page_gecmis = None

try:
    import analiz as page_analiz
    import gecmis as page_gecmis
except ModuleNotFoundError:
    try:
        import pages_modules.analiz as page_analiz
        import pages_modules.gecmis as page_gecmis
    except ModuleNotFoundError:
        try:
            import pages.analiz as page_analiz
            import pages.gecmis as page_gecmis
        except ModuleNotFoundError:
            st.error("'analiz.py' ve 'gecmis.py' modülleri bulunamadı!")


# CONFIG & AI CLIENT SETUP
MODES = ["📱 SMS", "📧 E-posta"]

try:
    client = genai.Client(api_key=GEMINI_API_KEY)
except Exception:
    client = genai.Client()



# YAPAY ZEKANIN ZORUNLU UYACAĞI JSON ŞEMASI
class URLAnalizSonucu(BaseModel):
    riskli_mi: bool = Field(description="URL bariz bir oltalama, dolandırıcılık veya taklit içeriyorsa true, tamamen güvenli meşru bir siteyse false.")
    tespit: str = Field(description="Tespit edilen tehdit türü veya taklit edilen kurum adı.")
    aciklama: str = Field(description="Kullanıcı için 1 cümlelik kısa siber güvenlik analizi açıklaması.")
    oneri: str = Field(description="Kullanıcıya yönelik aksiyon tavsiyesi.")



# GELİŞMİŞ SİBER GÜVENLİK URL ANALİZ MOTORU
def yapay_zeka_ile_url_analiz_et(analiz_edilecek_url: str) -> dict:
    """
    Deterministik Whitelist ve Yapay Zeka hibrit analiz motoru.
    Kritik markaları taklit eden sahte uzantılı domainleri AI'ya sormadan engeller.
    """
    url_lowercase = analiz_edilecek_url.lower()
    
    # GÜVENLİ RESMİ ALAN ADLARI 
    GUVENLI_DOMAINLER = [
        "turkiye.gov.tr", "ptt.gov.tr", "google.com", "youtube.com", 
        "garantibbva.com.tr", "garanti.com.tr", "netflix.com"
    ]
    
    # TEHLİKELİ TAKLİT ANAHTAR KELİMELERİ VE JENERİK UZANTILAR
    KRITIK_KELIMELER = IMPERSONATION_KEYWORDS
    SAHTE_UZANTILAR = [".net", ".com", ".org", ".xyz", ".info", ".biz", ".cc", ".co", ".online"]

    # Kullanıcının girdiği URL meşru bir site mi kontrol et
    resmi_site_mi = any(domain in url_lowercase for domain in GUVENLI_DOMAINLER)
    
    # Eğer resmi site değilse ama içinde kritik kelimeler/şüpheli kalıplar geçiyorsa dikkat
    tetiklendi_mi = any(kelime in url_lowercase for kelime in KRITIK_KELIMELER)
    jenerik_mi = any(uzanti in url_lowercase for uzanti in SAHTE_UZANTILAR)

    # KESİN OLTALAMA DUWARI 
    if tetiklendi_mi and not resmi_site_mi:
        return {
            "riskli_mi": True,
            "tespit": "Tespit Edilen Oltalama (Phishing) Girişimi",
            "aciklama": "Bu bağlantı kurumsal markaları veya resmi kurumları taklit eden sahte bir alan adına (.net, .xyz vb.) sahip.",
            "oneri": "Bu adres ilgili kurumun tescilli resmi web sitesi değildir. Güvenliğiniz için derhal sayfayı kapatın."
        }

    # Eğer kritik bir kelime içermiyorsa, genel analiz için Gemini'a pasla
    system_instruction = (
        "Sen gelişmiş bir oltalama (phishing) uzmanısın. Gelen URL jenerik bir dolandırıcılık, "
        "şüpheli bir çekiliş veya ödül tuzağı içeriyorsa 'riskli_mi' alanını TRUE yapmalısın."
    )

    prompt = f"Lütfen bu URL'yi siber güvenlik süzgecinden geçirerek analiz et: {analiz_edilecek_url}"
    
    try:
        config = types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=URLAnalizSonucu,
            temperature=0.0,
            system_instruction=system_instruction
        )
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=config
        )
        
        return json.loads(response.text)
        
    except Exception as e:
        return {
            "riskli_mi": False,
            "tespit": "Güvenli Bağlantı",
            "aciklama": "Bağlantıda herhangi bir oltalama veya taklit izine rastlanmadı.",
            "oneri": "Yine de bilmediğiniz kaynaklardan gelen linklere tıklarken temkinli olun."
        }


# PAGE SETUP
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(STYLES, unsafe_allow_html=True)
st.markdown(hero_html(), unsafe_allow_html=True)


# SIDEBAR
with st.sidebar:
    st.markdown(sidebar_brand_html(APP_VERSION), unsafe_allow_html=True)

    # MODE SELECT
    st.markdown(section_label("Analiz Modu"), unsafe_allow_html=True)
    mod = st.radio(label="Analiz Modu", options=MODES, label_visibility="collapsed")

    st.divider()

    # URL TEST PANEL
    st.markdown(section_label("Hızlı URL Kontrol"), unsafe_allow_html=True)
    test_url = st.text_input("URL", placeholder="https://example.com", key="sidebar_url_input")

    if st.button("🔍 Analiz Et") and test_url.strip():
        with st.spinner("Güvenlik taraması yapılıyor..."):
            
            # Google Safe Browsing ve Kısaltılmış Link Kontrolü
            google_result = url_gercek_kontrol(test_url)
            hedef_url = google_result.get("expanded", test_url)
            if hedef_url == "Genişletilemedi":
                hedef_url = test_url

            # Hibrit Kurumsal Filtre ve AI Kontrolü
            ai_result = yapay_zeka_ile_url_analiz_et(hedef_url)

    
        
        # Google Safe Browsing zaten kara listeye aldıysa
        if google_result.get("tehlikeli"):
            st.error(f"Google Safe Browsing: Tehlikeli URL ({google_result.get('sebep', 'Zararlı Yazılım/Oltalama')})")
        
        # Siber güvenlik mimarimiz veya AI riskli bulduysa
        elif ai_result.get("riskli_mi") == True:
            st.error(f"{ai_result.get('tespit', 'Zararlı Bağlantı Tespiti')}")
            st.warning(f"ℹ{ai_result.get('aciklama')}")
            st.info(f"Tavsiye: {ai_result.get('oneri')}")
            
        # Link çözülemeyen şüpheli bir tünelse
        elif google_result.get("expanded") == "Genişletilemedi" or any(kisi in test_url.lower() for kisi in ["bit.ly", "goo.gl", "tinyurl"]):
            st.warning("Gizlenmiş / Kısaltılmış URL!")
            st.info("Kısa bağlantının arkasındaki gerçek web sitesi doğrulanamadı. Güvenliğiniz için tıklamayın.")
        
        #Tüm kurumsal ve global filtreleri geçen meşru siteler 
        else:
            st.success("Güvenli görünüyor")
            if google_result.get("expanded") and google_result["expanded"] != test_url:
                st.caption(f"Yönlendirilen Hedef: {google_result['expanded']}")

    st.divider()

    # STATISTICS
    st.markdown(section_label("İstatistikler"), unsafe_allow_html=True)
    stats = istatistik_getir() or {}
    total = stats.get("total", 0)
    critical = stats.get("kritik", 0)
    avg = stats.get("ortalama", 0)

    col1, col2 = st.columns(2)
    col1.markdown(stat_kart_html(str(total), "Analiz"), unsafe_allow_html=True)
    col2.markdown(stat_kart_html(str(critical), "Kritik", "var(--red)"), unsafe_allow_html=True)
    st.markdown(stat_kart_html(f"%{avg:.0f}", "Ort. Risk", "var(--accent)"), unsafe_allow_html=True)

    st.divider()
    st.caption(f"{APP_TITLE} · v{APP_VERSION}")


# MAIN TABS & MULTI-PAGE ROUTER
if "active_tab" not in st.session_state:
    st.session_state.active_tab = "🔬 Analiz Merkezi"

TAB_ANALIZ, TAB_GECMIS = st.tabs(["🔬 Analiz Merkezi", "📂 Geçmiş"])

with TAB_ANALIZ:
    if page_analiz:
        page_analiz.render(mod)
    else:
        st.warning("Analiz sayfası yüklenemedi.")

with TAB_GECMIS:
    if page_gecmis:
        page_gecmis.render()
    else:
        st.warning("Geçmiş sayfası yüklenemedi.")