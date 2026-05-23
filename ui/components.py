"""
Shield AI — Yeniden Kullanılabilir HTML Bileşenleri
"""

import math
from models import Bulgu


# Yardımcılar 
def siddet_badge_etiketi(s: str) -> str:
    return {"critical": "KRİTİK", "high": "YÜKSEK", "medium": "ORTA", "low": "DÜŞÜK"}.get(
        s, s.upper()
    )


# Hero Başlığı 
def hero_html() -> str:
    return """
    <div class="hero">
      <div class="hero-badge">Canlı</div>
      <h1>Shield <span>AI</span></h1>
      <p>// Gerçek zamanlı SMS · E-posta · URL tehdit analizi</p>
      <div class="hero-pills">
        <span class="pill">SMS Model</span>
        <span class="pill">E-posta Model</span>
        <span class="pill">URL Tarama</span>
        <span class="pill">LLM Yorum</span>
        <span class="pill">Geçmiş & İstatistik</span>
      </div>
    </div>
    """


# Sidebar Marka 
def sidebar_brand_html(version: str = "v3.2") -> str:
    return f"""
    <div class="sidebar-brand">
      <div class="sidebar-brand-icon">🛡️</div>
      <div>
        <div class="sidebar-brand-name">Shield AI</div>
        <div class="sidebar-brand-ver">{version} · Dual Model</div>
      </div>
    </div>
    """


# Bölüm Etiketi 
def section_label(text: str) -> str:
    return f'<div class="section-label">{text}</div>'


# Model Bilgi Bandı 
def model_bilgi_html(tip: str) -> str:
    """SMS veya e-posta modeli hakkında küçük bilgi bandı gösterir."""
    if tip == "sms":
        return """
        <div class="model-badge model-badge-sms">
          <span class="model-badge-icon">📱</span>
          <span>
            <strong>SMS Spam Modeli</strong> aktif —
            TurkishSMSCollection üzerinde eğitilmiş TF-IDF + Random Forest
          </span>
        </div>
        """
    else:
        return """
        <div class="model-badge model-badge-email">
          <span class="model-badge-icon">📧</span>
          <span>
            <strong>E-posta Phishing Modeli</strong> aktif —
            Turkish Phishing Email Dataset üzerinde eğitilmiş TF-IDF + Random Forest
          </span>
        </div>
        """


# Risk Halkası(SVG) 
def risk_ring_html(risk: float, renk_hex: str, _bg_hex: str = "") -> str:
    pct   = min(int(risk), 100)
    r     = 54
    circ  = 2 * math.pi * r
    dash  = circ * pct / 100
    return f"""
    <div style="text-align:center;margin:1rem 0">
      <div style="position:relative;display:inline-block;width:130px;height:130px;">
        <svg width="130" height="130" style="transform:rotate(-90deg)">
          <circle cx="65" cy="65" r="{r}" fill="none"
                  stroke="rgba(255,255,255,.06)" stroke-width="10"/>
          <circle cx="65" cy="65" r="{r}" fill="none"
                  stroke="{renk_hex}" stroke-width="10"
                  stroke-dasharray="{dash:.1f} {circ:.1f}"
                  stroke-linecap="round"
                  style="transition:stroke-dasharray .6s cubic-bezier(.4,0,.2,1)"/>
        </svg>
        <div style="position:absolute;inset:0;display:flex;flex-direction:column;
                    align-items:center;justify-content:center;">
          <div style="font-family:var(--font-head);font-size:2rem;font-weight:800;
                      line-height:1;color:{renk_hex}">{pct}</div>
          <div style="font-size:.65rem;font-weight:600;letter-spacing:.08em;
                      text-transform:uppercase;color:var(--txt-dim);margin-top:.15rem">Risk %</div>
        </div>
      </div>
    </div>
    """


# Verdict Kutusu 
def verdict_box_html(ikon: str, durum: str, risk: float, renk_hex: str, bg_hex: str) -> str:
    return f"""
    <div style="background:{bg_hex};border:1px solid {renk_hex};border-radius:12px;
                padding:1rem 1.2rem;margin:.6rem 0;text-align:center;">
      <div style="font-size:1.5rem">{ikon}</div>
      <div style="font-weight:800;font-size:.95rem;color:{renk_hex};margin:.3rem 0">{durum}</div>
      <div style="font-family:var(--font-mono);font-size:.72rem;color:var(--txt-dim)">
        Risk Skoru: %{risk:.1f}
      </div>
    </div>
    """


# Meta Tablosu 
def meta_tablo_html(
    ai_prob: float,
    bulgu_sayisi: int,
    kritik_sayisi: int,
    yuksek_sayisi: int,
    mod: str,
) -> str:
    ai_label = "Phishing Olasılığı" if mod == "📧 E-posta" else "Spam Olasılığı"
    return f"""
    <div style="margin-top:.8rem">
      <div class="meta-row">
        <span class="meta-key">AI {ai_label}</span>
        <span class="meta-val" style="color:var(--accent)">%{ai_prob:.1f}</span>
      </div>
      <div class="meta-row">
        <span class="meta-key">Toplam Bulgu</span>
        <span class="meta-val">{bulgu_sayisi}</span>
      </div>
      <div class="meta-row">
        <span class="meta-key">Kritik Uyarı</span>
        <span class="meta-val" style="color:var(--red)">{kritik_sayisi}</span>
      </div>
      <div class="meta-row">
        <span class="meta-key">Yüksek Uyarı</span>
        <span class="meta-val" style="color:var(--amber)">{yuksek_sayisi}</span>
      </div>
      <div class="meta-row">
        <span class="meta-key">Analiz Modu</span>
        <span class="meta-val" style="font-size:.7rem">{mod}</span>
      </div>
    </div>
    """


# Bulgu Kartı 
def bulgu_kart_html(b: Bulgu) -> str:
    css_cls  = {"critical": "bc-critical", "high": "bc-high",
                "medium": "bc-medium", "low": "bc-low"}.get(b.siddet, "bc-low")
    badge_cls = f"badge-{b.siddet}"
    
    oneri_temiz = b.oneri.replace("Bankanızın", "İlgili kurumun/firmanın")
    
    return f"""
    <div class="bulgu-card {css_cls}" style="position: relative; padding-top: 1.5rem;">
      <div class="bulgu-score" style="position: absolute; top: 10px; left: 1.2rem; font-size: 0.75rem; font-weight: bold; opacity: 0.85;">
        +{b.risk_puani} puan
      </div>
      
      <div class="bulgu-header" style="display: flex; justify-content: space-between; align-items: flex-start; margin-top: 0.5rem; gap: 15px;">
        <div class="bulgu-title" style="flex: 1; min-width: 0; word-break: break-word;">{b.baslik}</div>
        <div class="bulgu-badge {badge_cls}" style="white-space: nowrap; flex-shrink: 0;">{siddet_badge_etiketi(b.siddet)}</div>
      </div>
      
      <div class="bulgu-desc" style="margin-top: 0.6rem;">{b.aciklama}</div>
      <div class="bulgu-evidence" style="margin-top: 0.5rem;">📌 {b.ornek}</div>
      <div class="bulgu-tip" style="margin-top: 0.5rem;">💡 {oneri_temiz}</div>
    </div>
    """


# LLM Paneli 
def llm_panel_html(metin: str) -> str:
    return f"""
    <div class="llm-panel" style="height: auto; min-height: 100px; overflow: visible;">
      <div class="llm-label">🧠 AI Analiz Yorumu</div>
      <div class="llm-text" style="white-space: normal; word-wrap: break-word; line-height: 1.5;">{metin}</div>
    </div>
    """


# Tehdit Yok Kutusu 
def tehdit_yok_html() -> str:
    return """
    <div style="background:var(--green-soft);border:1px solid rgba(46,213,115,.2);
                border-radius:12px;padding:1.2rem 1.5rem;text-align:center;">
      <div style="font-size:1.4rem;margin-bottom:.4rem">✅</div>
      <div style="font-weight:700;color:var(--green)">Tehdit Tespit Edilmedi</div>
      <div style="font-size:.78rem;color:var(--txt-dim);margin-top:.3rem">
        Hiçbir tehdit göstergesi bulunamadı. Yine de dikkatli olun.
      </div>
    </div>
    """


# Geçmiş Satırı 
def gecmis_satir_html(tarih: str, mod: str, risk: float, metin: str) -> str:
    renk = (
        "var(--red)"   if risk > 85 else
        "var(--amber)" if risk > 55 else
        "var(--green)"
    )
    ikon = "🚨" if risk > 85 else ("⚠️" if risk > 55 else "✅")
    return f"""
    <div class="hist-item">
      <span class="hist-date">{tarih}</span>
      <span class="hist-mod">{mod.replace('📱 ','').replace('📧 ','')}</span>
      <span class="hist-risk" style="color:{renk}">{ikon} %{risk:.0f}</span>
      <span class="hist-text">{metin}</span>
    </div>
    """


# Stat Kartı 
def stat_kart_html(deger: str, etiket: str, renk: str = "var(--txt)") -> str:
    return f"""
    <div class="stat-card">
      <div class="stat-num" style="color:{renk}">{deger}</div>
      <div class="stat-lbl">{etiket}</div>
    </div>
    """


# Bot Durum Rozeti 
def bot_durum_html(aktif: bool, token_var: bool) -> str:
    if not token_var:
        return '<div class="bot-status bot-status-off">⚫ Token tanımlı değil (config.py)</div>'
    if aktif:
        return '<div class="bot-status">🟢 Telegram botu çalışıyor</div>'
    return '<div class="bot-status bot-status-off">Bot başlatılmadı</div>'


# Boş Geçmiş 
def gecmis_bos_html() -> str:
    return """
    <div style="text-align:center;padding:3rem 1rem;color:var(--txt-dim);">
      <div style="font-size:2.5rem;margin-bottom:.8rem">📂</div>
      <div style="font-weight:700;margin-bottom:.4rem">Geçmiş Boş</div>
      <div style="font-size:.8rem;font-family:var(--font-mono)">İlk analizinizi yapın.</div>
    </div>
    """