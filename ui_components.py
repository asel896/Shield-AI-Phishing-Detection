from models import Bulgu

# 1. TASARIM DİLİ VE CSS (app.py'nin beklediği ana değişken)
PAGE_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&family=Fira+Code:wght@400;500&display=swap');

    :root {
        --bg: #0b0f19;
        --card: rgba(23, 32, 53, 0.7);
        --accent: #38bdf8;
        --red: #ff4757;
        --red-soft: rgba(255, 71, 87, 0.1);
        --amber: #ffa502;
        --amber-soft: rgba(255, 165, 2, 0.1);
        --green: #2ed573;
        --green-soft: rgba(46, 213, 115, 0.1);
        --txt: #f8fafc;
        --txt-dim: #94a3b8;
        --font-mono: 'Fira Code', monospace;
    }

    /* Bento Card Stilleri */
    .bulgu-card {
        background: var(--card);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 16px;
        padding: 1.2rem;
        margin-bottom: 1rem;
        position: relative;
        backdrop-filter: blur(12px);
    }
    .bc-critical { border-left: 4px solid var(--red); }
    .bc-high { border-left: 4px solid var(--amber); }
    .bc-medium { border-left: 4px solid #ffdd59; }
    .bc-low { border-left: 4px solid var(--accent); }

    .bulgu-score {
        position: absolute; top: 1rem; right: 1rem;
        font-family: var(--font-mono); font-size: 0.7rem; color: var(--accent);
    }
    .bulgu-title { font-weight: 800; color: var(--txt); margin-bottom: 0.4rem; }
    .bulgu-badge { font-size: 0.65rem; padding: 2px 8px; border-radius: 4px; display: inline-block; font-weight: bold; }
    .badge-critical { background: var(--red-soft); color: var(--red); }
    .bulgu-desc { color: var(--txt-dim); font-size: 0.85rem; margin: 0.8rem 0; }
    .bulgu-evidence { background: rgba(0,0,0,0.2); padding: 8px; border-radius: 6px; font-size: 0.75rem; color: var(--accent); margin-bottom: 5px; }
    .bulgu-tip { font-size: 0.75rem; color: var(--green); font-style: italic; }

    /* Hero & Sidebar */
    .hero { text-align: center; padding: 2.5rem 0; }
    .hero h1 span { color: var(--accent); }
    .hero-badge { background: var(--red-soft); color: var(--red); display: inline-block; padding: 2px 12px; border-radius: 20px; font-size: 0.7rem; font-weight: bold; }
    .pill { background: rgba(255,255,255,0.05); padding: 4px 12px; border-radius: 20px; font-size: 0.75rem; color: var(--txt-dim); margin: 0 4px; border: 1px solid rgba(255,255,255,0.1); }
    
    .sidebar-brand { display: flex; align-items: center; gap: 12px; padding: 10px; }
    .sidebar-brand-icon { font-size: 2rem; }
    .sidebar-brand-name { font-weight: 800; color: white; }
    .sidebar-brand-ver { font-size: 0.65rem; color: var(--accent); font-family: var(--font-mono); }

    .meta-row { display: flex; justify-content: space-between; font-size: 0.8rem; padding: 6px 0; border-bottom: 1px solid rgba(255,255,255,0.05); }
    .meta-key { color: var(--txt-dim); }
    .meta-val { font-weight: bold; color: var(--txt); }
    
    .risk-pct { font-size: 2rem; font-weight: 800; line-height: 1; }
    .risk-label { font-size: 0.7rem; opacity: 0.6; text-transform: uppercase; }
</style>
"""

# ─── SENİN PAYLAŞTIĞIN FONKSİYONLAR ───

def verdict(risk: float):
    if risk > 85:
        return "KRİTİK TEHLİKE", "critical", "🚨", "var(--red)", "var(--red-soft)"
    elif risk > 55:
        return "ŞÜPHELİ İÇERİK", "warning", "⚠️", "var(--amber)", "var(--amber-soft)"
    elif risk > 30:
        return "DÜŞÜK RİSKLİ", "caution", "⚡", "#ffdd59", "rgba(255,221,89,.08)"
    else:
        return "GÜVENLİ", "safe", "✅", "var(--green)", "var(--green-soft)"

def siddet_badge(s: str) -> str:
    labels = {"critical": "KRİTİK", "high": "YÜKSEK", "medium": "ORTA", "low": "DÜŞÜK"}
    return labels.get(s, s.upper())

def bulgu_html(b: Bulgu) -> str:
    css_cls = {"critical": "bc-critical", "high": "bc-high", "medium": "bc-medium", "low": "bc-low"}.get(b.siddet, "bc-low")
    badge_cls = f"badge-{b.siddet}"
    return f"""
    <div class="bulgu-card {css_cls}">
      <div class="bulgu-score">+{b.risk_puani} puan</div>
      <div class="bulgu-header" style="display:flex; justify-content:space-between; align-items:center;">
        <div class="bulgu-title">{b.baslik}</div>
        <div class="bulgu-badge {badge_cls}">{siddet_badge(b.siddet)}</div>
      </div>
      <div class="bulgu-desc">{b.aciklama}</div>
      <div class="bulgu-evidence">📌 {b.ornek}</div>
      <div class="bulgu-tip">💡 {b.oneri}</div>
    </div>
    """

def risk_ring_html(risk: float, renk_hex: str, _bg_hex: str) -> str:
    pct = min(int(risk), 100)
    r = 54
    circ = 2 * 3.14159 * r
    dash = circ * pct / 100
    return f"""
    <div style="text-align:center;margin:1rem 0;">
      <div style="position:relative;display:inline-block;width:130px;height:130px;">
        <svg width="130" height="130" style="transform:rotate(-90deg)">
          <circle cx="65" cy="65" r="{r}" fill="none" stroke="rgba(255,255,255,.06)" stroke-width="10"/>
          <circle cx="65" cy="65" r="{r}" fill="none" stroke="{renk_hex}" stroke-width="10"
                  stroke-dasharray="{dash:.1f} {circ:.1f}" stroke-linecap="round"
                  style="transition:stroke-dasharray .6s cubic-bezier(.4,0,.2,1)"/>
        </svg>
        <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;">
          <div class="risk-pct" style="color:{renk_hex}">{pct}</div>
          <div class="risk-label">Risk %</div>
        </div>
      </div>
    </div>
    """

def hero_html() -> str:
    return """
    <div class="hero">
      <div class="hero-badge">Canlı</div>
      <h1>Shield <span>AI</span></h1>
      <p>// Gerçek zamanlı SMS · E-posta · URL tehdit analizi</p>
      <div class="hero-pills" style="margin-top:1rem;">
        <span class="pill">AI + Kural Motoru</span>
        
        <span class="pill">Gemini LLM Yorum</span>
        <span class="pill">Geçmiş & İstatistik</span>
      </div>
    </div>
    """

def sidebar_brand_html() -> str:
    return """
    <div class="sidebar-brand">
      <div class="sidebar-brand-icon">🛡️</div>
      <div>
        <div class="sidebar-brand-name">Shield AI</div>
        <div class="sidebar-brand-ver">v4.0 · Gemini Edition</div>
      </div>
    </div>
    """

def verdict_box_html(ikon: str, durum: str, renk_hex: str, bg_hex: str, risk: float) -> str:
    return f"""
    <div style="background:{bg_hex};border:1px solid {renk_hex};border-radius:12px;
                padding:1rem 1.2rem;margin:.6rem 0;text-align:center;">
      <div style="font-size:1.5rem">{ikon}</div>
      <div style="font-weight:800;font-size:.95rem;color:{renk_hex};margin:.3rem 0">{durum}</div>
      <div style="font-family:var(--font-mono);font-size:.72rem;color:var(--txt-dim)">Risk Skoru: %{risk:.1f}</div>
    </div>
    """

def meta_html(ai_prob: float, bulgu_sayisi: int, kritik: int, yuksek: int, mod: str) -> str:
    return f"""
    <div style="margin-top:.8rem">
      <div class="meta-row">
        <span class="meta-key">AI Spam Olasılığı</span>
        <span class="meta-val" style="color:var(--accent)">%{ai_prob:.1f}</span>
      </div>
      <div class="meta-row">
        <span class="meta-key">Toplam Bulgu</span>
        <span class="meta-val">{bulgu_sayisi}</span>
      </div>
      <div class="meta-row">
        <span class="meta-key">Kritik Uyarı</span>
        <span class="meta-val" style="color:var(--red)">{kritik}</span>
      </div>
      <div class="meta-row">
        <span class="meta-key">Yüksek Uyarı</span>
        <span class="meta-val" style="color:var(--amber)">{yuksek}</span>
      </div>
      <div class="meta-row">
        <span class="meta-key">Analiz Modu</span>
        <span class="meta-val" style="font-size:.7rem">{mod}</span>
      </div>
    </div>
    """

def url_checker_box_html() -> str:
    return """<div class="url-checker-title" style="font-weight:800; color:var(--accent); margin-bottom:10px;">🌐 Hızlı URL Güvenlik Kontrolü</div>"""

def no_threat_html() -> str:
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
def url_sonuc_html(url, durum, sebep=""):
    # Bu fonksiyonu analiz.py çağırdığı için burada tanımlı olmalı
    # Eğer ekranda bir şey görünmesin istiyorsan boş string dönebilirsin
    return ""

def empty_history_html() -> str:
    return """
    <div style="text-align:center;padding:3rem 1rem;color:var(--txt-dim);">
      <div style="font-size:2.5rem;margin-bottom:.8rem">📂</div>
      <div style="font-weight:700;margin-bottom:.4rem">Geçmiş Boş</div>
      <div style="font-size:.8rem;font-family:var(--font-mono)">İlk analizinizi yapın.</div>
    </div>
    """