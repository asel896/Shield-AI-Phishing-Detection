"""
Shield AI — Analiz Geçmişi Sekmesi
"""

import streamlit as st

from database import gecmis_getir, gecmisi_temizle
from ui.components import gecmis_satir_html, gecmis_bos_html, section_label


def render() -> None:
    st.markdown(section_label("Analiz Geçmişi"), unsafe_allow_html=True)

    rows = gecmis_getir(30)

    if not rows:
        st.markdown(gecmis_bos_html(), unsafe_allow_html=True)
        return

    # baslik
    st.markdown(
        """
        <div class="hist-item"
             style="border-bottom:2px solid var(--border);padding-bottom:.5rem;margin-bottom:.3rem">
          <span style="font-size:.67rem;font-weight:700;letter-spacing:.08em;
                       text-transform:uppercase;color:var(--txt-dim)">Tarih</span>
          <span style="font-size:.67rem;font-weight:700;letter-spacing:.08em;
                       text-transform:uppercase;color:var(--txt-dim)">Mod</span>
          <span style="font-size:.67rem;font-weight:700;letter-spacing:.08em;
                       text-transform:uppercase;color:var(--txt-dim)">Risk</span>
          <span style="font-size:.67rem;font-weight:700;letter-spacing:.08em;
                       text-transform:uppercase;color:var(--txt-dim)">Önizleme</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for tarih, mod, risk, _durum, metin in rows:
        st.markdown(gecmis_satir_html(tarih, mod, risk, metin), unsafe_allow_html=True)

    st.markdown("---")

    if st.button("🗑️ Geçmişi Temizle"):
        if gecmisi_temizle():
            st.success("Geçmiş başarıyla temizlendi.")
            st.rerun()
        else:
            st.error("Temizleme başarısız.")