"""
Shield AI — Veritabanı Katmanı (SQLite)
"""

import sqlite3
from datetime import datetime
from typing import List, Tuple, Optional

from config import DB_PATH


# Bağlantı & Şema 
def baglanti() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS analizler (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            tarih        TEXT,
            mod          TEXT,
            gonderici    TEXT,
            metin        TEXT,
            risk_skoru   REAL,
            durum        TEXT,
            bulgu_sayisi INTEGER
        )
    """)
    conn.commit()
    return conn


# Kayıt 
def kaydet(
    mod: str,
    gonderici: str,
    metin: str,
    risk: float,
    durum: str,
    bulgu_sayisi: int,
) -> None:
    try:
        conn = baglanti()
        conn.execute(
            "INSERT INTO analizler VALUES (NULL,?,?,?,?,?,?,?)",
            (
                datetime.now().strftime("%Y-%m-%d %H:%M"),
                mod,
                gonderici,
                metin[:120],
                risk,
                durum,
                bulgu_sayisi,
            ),
        )
        conn.commit()
        conn.close()
    except Exception:
        pass


# Geçmiş Getir 
def gecmis_getir(limit: int = 30) -> List[Tuple]:
    try:
        conn = baglanti()
        rows = conn.execute(
            "SELECT tarih, mod, risk_skoru, durum, metin "
            "FROM analizler ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        conn.close()
        return rows
    except Exception:
        return []


# İstatistikler 
def istatistik_getir() -> Optional[dict]:
    rows = gecmis_getir(200)
    if not rows:
        return None
    total  = len(rows)
    kritik = sum(1 for r in rows if r[2] > 85)
    ort    = sum(r[2] for r in rows) / total
    return {"total": total, "kritik": kritik, "ortalama": ort}


# Geçmişi Temizle 
def gecmisi_temizle() -> bool:
    try:
        conn = baglanti()
        conn.execute("DELETE FROM analizler")
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False