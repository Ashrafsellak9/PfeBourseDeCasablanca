"""Composants UI réutilisables pour le dashboard Streamlit BVC."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"

PAGES = [
    ("pages/1_Marche_BVC.py", "Marché global", "MASI, volumes, breadth, VaR", "📈"),
    ("pages/2_Instruments.py", "Instruments", "Profil par titre, OIR, volatilité", "🔍"),
    ("pages/3_Alertes.py", "Centre d'alertes", "Filtres, heatmaps, export", "🚨"),
    ("pages/5_Detection_ML.py", "Détection ML", "Isolation Forest & Autoencoder", "🤖"),
    ("pages/4_Import_donnees.py", "Import données", "Excel → pipeline automatique", "📤"),
]


def render_page_header(title: str, subtitle: str, *, icon: str = "") -> None:
    """Bandeau de page cohérent avec l'accueil."""
    prefix = f"{icon} " if icon else ""
    st.markdown(
        f"""
        <div class="bvc-page-header">
            <h1>{prefix}{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _parquet_mtime(name: str) -> datetime | None:
    p = DATA_DIR / name
    if not p.exists():
        return None
    return datetime.fromtimestamp(p.stat().st_mtime)


def render_data_status(df_market: pd.DataFrame) -> None:
    """Badge période + fraîcheur des Parquet."""
    if df_market is None or df_market.empty or "Jour" not in df_market.columns:
        st.caption("Données marché indisponibles.")
        return

    j = pd.to_datetime(df_market["Jour"])
    d0, d1 = j.min().date(), j.max().date()
    n_sess = int(j.nunique())
    mt = _parquet_mtime("market_indicators.parquet")
    mt_s = mt.strftime("%d/%m/%Y %H:%M") if mt else "—"

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(
        f'<span class="bvc-pill bvc-pill-blue">Période</span> '
        f'<span class="bvc-pill-value">{d0} → {d1}</span>',
        unsafe_allow_html=True,
    )
    c2.markdown(
        f'<span class="bvc-pill bvc-pill-gold">Séances</span> '
        f'<span class="bvc-pill-value">{n_sess}</span>',
        unsafe_allow_html=True,
    )
    c3.markdown(
        f'<span class="bvc-pill bvc-pill-green">Cache</span> '
        f'<span class="bvc-pill-value">{mt_s}</span>',
        unsafe_allow_html=True,
    )
    if "Market_Stress_Regime" in df_market.columns:
        reg = str(df_market.sort_values("Jour").iloc[-1].get("Market_Stress_Regime", "—"))
        reg_cls = {
            "Calme": "bvc-pill-green",
            "Surveillance": "bvc-pill-gold",
            "Tension": "bvc-pill-orange",
            "Stress": "bvc-pill-red",
        }.get(reg, "bvc-pill-blue")
        c4.markdown(
            f'<span class="bvc-pill {reg_cls}">Régime stress</span> '
            f'<span class="bvc-pill-value">{reg}</span>',
            unsafe_allow_html=True,
        )
    else:
        c4.markdown(
            '<span class="bvc-pill bvc-pill-blue">Source</span> '
            '<span class="bvc-pill-value">DATASET-2025</span>',
            unsafe_allow_html=True,
        )


def render_sidebar_home(df_market: pd.DataFrame, df_anom: pd.DataFrame) -> None:
    """Panneau latéral accueil : rafraîchissement + raccourcis."""
    with st.sidebar:
        st.markdown("### BVC Surveillance")
        if not df_market.empty and "Jour" in df_market.columns:
            last = pd.to_datetime(df_market["Jour"]).max()
            st.caption(f"Dernière séance : **{last.date()}**")
        kpis = {}
        if not df_anom.empty and "Severite_Finale" in df_anom.columns:
            kpis["crit"] = int((df_anom["Severite_Finale"] == "Critique").sum())
            kpis["mod"] = int(
                (df_anom["Severite_Finale"].isin(["Modéré", "Modere"])).sum()
            )
            st.metric("Alertes critiques", kpis.get("crit", 0))
            st.metric("Alertes modérées", kpis.get("mod", 0))
        st.divider()
        if st.button("↻ Recharger les données", use_container_width=True, key="home_reload"):
            st.cache_data.clear()
            st.rerun()
        st.caption("Vide le cache Streamlit et relit les Parquet.")
        st.divider()
        st.markdown("**Accès rapide**")
        for path, label, _, icon in PAGES[:4]:
            try:
                st.page_link(path, label=f"{icon} {label}")
            except Exception:
                st.caption(f"{icon} {label}")


def render_quick_nav() -> None:
    """Grille de liens vers les pages multipages."""
    st.markdown("##### Explorer l'application")
    cols = st.columns(len(PAGES))
    for i, (path, label, desc, icon) in enumerate(PAGES):
        with cols[i]:
            st.markdown(
                f'<div class="bvc-nav-card">'
                f'<div class="bvc-nav-icon">{icon}</div>'
                f'<div class="bvc-nav-title">{label}</div>'
                f'<div class="bvc-nav-desc">{desc}</div>'
                f"</div>",
                unsafe_allow_html=True,
            )
            try:
                st.page_link(path, label="Ouvrir →", use_container_width=True)
            except Exception:
                st.caption(path)
