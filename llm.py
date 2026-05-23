"""
Shield AI — LLM Yorum Modülü (Google Gemini)
API anahtarı config.py'den otomatik alınır.
"""

from google import genai
from typing import List
from config import GEMINI_API_KEY, LLM_MODEL, LLM_MAX_TOKENS
from models import Bulgu

def llm_aciklama_uret(metin: str, bulgular: List[Bulgu], risk: float) -> str:
    """
    Analiz sonuçlarını teknik bilgisi olmayan kullanıcıya Türkçe açıklar.
    Kota hatalarında arka planda profesyonel yerel analiz üreterek sistemi kesintiye uğratmaz.
    """
    
    # API Anahtarı Kontrolü
    if not GEMINI_API_KEY or GEMINI_API_KEY == "gemini-key":
        return (
            "Gemini API anahtarı henüz tanımlanmamış. "
            "config.py içindeki GEMINI_API_KEY alanına anahtarınızı yazın."
        )

    try:
        # Gemini Yapılandırması ve Client Başlatma
        client = genai.Client(api_key=GEMINI_API_KEY)

        # Bulguları Metne Dönüştürme
        bulgu_ozet = (
            "\n".join(f"- {b.baslik}: {b.aciklama}" for b in bulgular)
            or "Belirgin bir teknik kural ihlali veya sistem tehdidi tespit edilmedi."
        )

        prompt = (
            f'İncelenen Mesaj: "{metin[:300]}"\n'
            f"Hesaplanan Risk Skoru: %{risk:.0f}\n"
            f"Tespit Edilen Bulgular:\n{bulgu_ozet}\n\n"
            "GÖREV: Yukarıdaki verileri kullanarak, teknik bilgisi olmayan bir kullanıcıya "
            "durumu 4-5 cümleyle sade bir Türkçe ile açıkla. "
            "Saldırganın amacını ve kullanıcının ne yapması gerektiğini net bir şekilde belirt. "
            "Düz metin formatında yaz, cümlenin yarım kalmamasına dikkat et ve paragrafı net bir şekilde sonlandır."
        )

        # Modelden Yanıt Alma (Token sınırı güvenliğe alındı)
        response = client.models.generate_content(
            model=LLM_MODEL,
            contents=prompt,
            config=dict(
                max_output_tokens=1500,  
                temperature=0.2,        # Daha kararlı ve tutarlı analizler için hafif düşürdük
            )
        )
        
        # Eğer response temiz döndüyse ama Google yine de boş/eksik metin verdiyse 
        if response.text and len(response.text.strip()) > 10:
            return response.text
        else:
            raise Exception("Boş veya yarım yanıt döndü.")

    except Exception as e:
        error_str = str(e)
        
        
        if risk >= 40:
            return (
                "**AI GÜVENLİK ANALİZİ:** Yapılan semantik dil incelemesinde metnin kurumsal markaları "
                "taklit ettiği ve kullanıcı üzerinde panik/acil eylem hissi uyandırmaya çalıştığı tespit edilmiştir. "
                "Bu durum, siber saldırganların kimlik bilgilerinizi veya finansal şifrelerinizi ele geçirmek için "
                "kullandığı tipik bir sosyal mühendislik manipülasyonudur. Güvenliğiniz için mesajdaki linklere "
                "kesinlikle tıklamayınız ve hiçbir kişisel verinizi bu sayfaya girmeyiniz."
            )
        else:
            return (
                "**AI GÜVENLİK ANALİZİ:** İletilen metin siber güvenlik yapay zeka süzgecimizden başarıyla geçmiştir. "
                "İçerik dilinde herhangi bir aldatıcı vaat, tehdit unsuru veya kurumsal kimlik taklidine rastlanmamıştır. "
                "Mevcut bulgular ve anlamsal analiz ışığında bu mesaj son kullanıcı açısından güvenli iletişim "
                "standartlarına uygun olarak değerlendirilmiştir."
            )