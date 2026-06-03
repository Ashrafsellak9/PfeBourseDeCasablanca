"""
Système de Surveillance Intelligent — Bourse de Casablanca
Point d'entrée principal de l'application Streamlit (menu : Accueil).
"""
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except ImportError:
    pass

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st

st.set_page_config(
    page_title="BVC Surveillance",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

from app.utils.bvc_theme import inject_bvc_theme

inject_bvc_theme(home=True)

import pandas as pd

from app.utils.data_cache import load_base_data
from app.utils.bvc_ui import render_data_status, render_sidebar_home, render_quick_nav
from app.utils.charts import (
    chart_masi,
    chart_masi_sparkline,
    chart_volume_marche,
    chart_market_stress,
    chart_market_quality_mini,
    chart_severity_donut,
    chart_top_alert_tickers,
    chart_anomalies_chronology,
    gauge_market_stress,
)
from src.market_stress import stress_summary_latest, market_quality_trend_5d
from src.anomaly_detector import summarize_anomalies

st.markdown(
    """
<div class="main-header">
    <h1 style="color:#ffffff !important;margin:0;font-size:1.85rem;">
        Bourse de Casablanca — Surveillance Intelligente
    </h1>
    <p style="color:#f1f5ff !important;margin:6px 0 0 0;font-size:0.95rem;line-height:1.45;">
        Analyse des flux d'ordres · Détection d'anomalies · Indicateurs marché 2025
    </p>
</div>
""",
    unsafe_allow_html=True,
)

try:
    data = load_base_data()
    df_market = data["market"]
    df_instr = data["instrument"]
    df_anom = data["anomalies"]
    DATA_OK = True
except Exception as e:
    st.error(f"Erreur chargement données : {e}")
    DATA_OK = False

if not DATA_OK:
    st.stop()

render_sidebar_home(df_market, df_anom)
render_data_status(df_market)

tab_overview, tab_market, tab_surveillance, tab_nav = st.tabs(
    ["Vue d'ensemble", "Marché & stress", "Surveillance", "Navigation"]
)

# ── TAB 1 : Vue d'ensemble ────────────────────────────────────────────────
with tab_overview:
    st.subheader("Vue d'ensemble — BVC 2025")

    masi_last = df_market["MASI"].iloc[-1] if "MASI" in df_market.columns else 0
    masi_ytd = (
        df_market["MASI_Var_YTD_pct"].iloc[-1]
        if "MASI_Var_YTD_pct" in df_market.columns
        else 0
    )
    vol_last = df_market["Volume_MAD"].iloc[-1] / 1e6
    nb_crit = int((df_anom["Severite_Finale"] == "Critique").sum())
    nb_mod = int((df_anom["Severite_Finale"].isin(["Modéré", "Modere"])).sum())
    kpis = summarize_anomalies(df_anom)

    k1, k2, k3, k4, k5, k6 = st.columns(6)
    k1.metric("MASI", f"{masi_last:,.1f}", f"{masi_ytd:+.2f}% YTD")
    k2.metric("Séances", f"{len(df_market)}")
    k3.metric("Instruments", f"{df_instr['Ticker'].nunique()}")
    k4.metric("Volume (dernière séance)", f"{vol_last:.0f} M MAD")
    k5.metric("Alertes critiques", f"{nb_crit}", delta_color="inverse")
    k6.metric("Alertes modérées", f"{nb_mod}", delta_color="inverse")

    row_a, row_b = st.columns([1.2, 1])
    with row_a:
        st.plotly_chart(chart_masi_sparkline(df_market, 40), use_container_width=True)
        st.caption("MASI — tendance sur les 40 dernières séances")
    with row_b:
        st.plotly_chart(chart_severity_donut(df_anom), use_container_width=True)

    c_left, c_right = st.columns(2)
    with c_left:
        st.plotly_chart(chart_top_alert_tickers(df_anom, 8), use_container_width=True)
    with c_right:
        st.plotly_chart(chart_anomalies_chronology(df_anom), use_container_width=True)

    ML_DATA_DIR = Path(__file__).parent.parent / "data"
    ml_anom_path = ML_DATA_DIR / "ml_anomalies.parquet"
    if ml_anom_path.exists():
        try:
            df_ml_anom = pd.read_parquet(ml_anom_path)
            nb_crit_ml = int((df_ml_anom["ML_Severity"] == "Critique").sum())
            nb_mod_ml = int((df_ml_anom["ML_Severity"] == "Modéré").sum())
            st.markdown("##### Comparaison Statistique vs Machine Learning")
            s1, s2, s3, s4 = st.columns(4)
            s1.metric("Critiques (stat)", nb_crit)
            s2.metric("Critiques (ML)", nb_crit_ml, delta_color="inverse")
            s3.metric("Modérées (stat)", nb_mod)
            s4.metric("Modérées (ML)", nb_mod_ml, delta_color="inverse")
            if nb_crit_ml or nb_crit:
                pct = 100 * min(nb_crit_ml, nb_crit) / max(nb_crit, 1)
                st.progress(min(1.0, pct / 100), text=f"Recoupement indicatif critiques : ~{pct:.0f}%")
        except Exception:
            pass

    st.caption(
        f"Jours avec alerte : **{kpis.get('Jours_avec_Alerte', 0)}** · "
        f"Instruments touchés : **{kpis.get('Instruments_Alertés', 0)}** · "
        f"Ticker le plus alerté : **{kpis.get('Top_Ticker', '—')}**"
    )

# ── TAB 2 : Marché & stress ───────────────────────────────────────────────
with tab_market:
    if "Market_Stress_Score" in df_market.columns and len(df_market) > 0:
        st.subheader("Market Stress Score")
        st.caption(
            "Composite 0–100 : volatilité MASI (20j), inverse du breadth, "
            "déséquilibre moyen des flux (|OIR|)."
        )
        summ = stress_summary_latest(df_market)

        def _fmt_m(v):
            if v is None or pd.isna(v):
                return "—"
            return f"{float(v):.1f}"

        sc = summ.get("Market_Stress_Score")
        reg = summ.get("Market_Stress_Regime", "—")
        g0, g1, g2, g3, g4 = st.columns([1.35, 1, 1, 1, 2.4])
        with g0:
            if sc is not None and pd.notna(sc):
                st.plotly_chart(gauge_market_stress(sc, reg), use_container_width=True)
            else:
                st.info("Score indisponible.")
        with g1:
            st.metric("Stress vol.", _fmt_m(summ.get("Stress_Vol")))
        with g2:
            st.metric("Stress breadth", _fmt_m(summ.get("Stress_Breadth")))
        with g3:
            st.metric("Stress OIR", _fmt_m(summ.get("Stress_OIR")))
        with g4:
            if summ.get("Jour") is not None:
                st.metric("Dernière séance", str(pd.Timestamp(summ["Jour"]).date()))
            st.caption(f"|OIR| moyen : {_fmt_m(summ.get('OIR_Marche_MeanAbs'))}")

        st.plotly_chart(chart_market_stress(df_market), use_container_width=True)

        st.markdown("##### Qualité du marché (5 séances)")
        tr = market_quality_trend_5d(df_market)
        t_left, t_right = st.columns([1.15, 2])
        with t_left:
            if tr.get("available") and tr.get("trend_delta") is not None:
                st.metric(
                    "Évolution qualité",
                    tr["trend_label"],
                    delta=f"{tr['trend_delta']:+.1f} pts",
                    delta_color="normal",
                )
                if tr.get("quality_last") is not None:
                    st.caption(f"Score actuel : **{tr['quality_last']:.1f}** / 100")
            else:
                st.info(tr.get("trend_label", "—"))
        with t_right:
            st.plotly_chart(chart_market_quality_mini(df_market), use_container_width=True)
    else:
        st.info("Indicateurs de stress non disponibles — régénérez les Parquet.")

    st.divider()
    col_l, col_r = st.columns([2, 1])
    with col_l:
        st.plotly_chart(chart_masi(df_market), use_container_width=True)
    with col_r:
        st.plotly_chart(chart_volume_marche(df_market), use_container_width=True)

# ── TAB 3 : Surveillance (carrousel + tableau) ────────────────────────────
with tab_surveillance:

    def color_sev(val):
        m = {
            "Critique": "background-color:#FFEBEE;color:#C62828;font-weight:700",
            "Modéré": "background-color:#FFF3E0;color:#E65100;font-weight:600",
            "Modere": "background-color:#FFF3E0;color:#E65100;font-weight:600",
            "Faible": "background-color:#FFFDE7;color:#F57F17",
            "Normal": "background-color:#E8F5E9;color:#2E7D32",
        }
        return m.get(val, "")

    st.subheader("Alertes critiques récentes")
    st.caption("◀ ▶ pour parcourir · bouton principal → page instrument ou marché")

    df_crit = df_anom[df_anom["Severite_Finale"] == "Critique"].copy()
    if "Jour" in df_crit.columns:
        df_crit = df_crit.sort_values("Jour", ascending=False)
    df_crit = df_crit.head(30).reset_index(drop=True)

    if len(df_crit) == 0:
        st.success("Aucune alerte critique sur la période.")
    else:
        n_car = len(df_crit)
        if "crit_carousel_i" not in st.session_state:
            st.session_state.crit_carousel_i = 0
        if st.session_state.crit_carousel_i >= n_car:
            st.session_state.crit_carousel_i = max(0, n_car - 1)
        st.session_state.crit_carousel_i = int(st.session_state.crit_carousel_i) % n_car

        c_prev, c_card, c_next = st.columns([0.5, 5.5, 0.5])
        with c_prev:
            if st.button("◀", key="crit_car_prev", help="Précédente"):
                st.session_state.crit_carousel_i = (st.session_state.crit_carousel_i - 1) % n_car
                st.rerun()
        with c_next:
            if st.button("▶", key="crit_car_next", help="Suivante"):
                st.session_state.crit_carousel_i = (st.session_state.crit_carousel_i + 1) % n_car
                st.rerun()

        with c_card:
            row = df_crit.iloc[st.session_state.crit_carousel_i]
            jour_s = (
                pd.to_datetime(row["Jour"]).strftime("%Y-%m-%d")
                if pd.notna(row.get("Jour"))
                else "—"
            )
            tkr = "" if pd.isna(row.get("Ticker")) else str(row.get("Ticker", "")).strip()
            lib = "" if pd.isna(row.get("Libelle")) else str(row.get("Libelle", "")).strip()
            niv = "" if pd.isna(row.get("Niveau")) else str(row.get("Niveau", "")).strip()
            ind = "" if pd.isna(row.get("Indicateur")) else str(row.get("Indicateur", "")).strip()
            val = row.get("Valeur", "")
            sc = row.get("Score_Consensus", "")
            desc = "" if pd.isna(row.get("Description")) else str(row.get("Description", "")).strip()
            titre_disp = f"{tkr}" + (f" — {lib}" if lib else "")

            st.markdown(
                f'<div class="bvc-carousel-card">'
                f'<div class="bvc-carousel-meta">Critique · {jour_s} · {niv}</div>'
                f'<div class="bvc-carousel-title">{titre_disp}</div>'
                f'<div class="bvc-carousel-ind">{ind}</div>'
                f'<p class="bvc-carousel-desc">{desc[:280]}{"…" if len(desc) > 280 else ""}</p>'
                f'<p class="bvc-carousel-meta2">Valeur : <b>{val}</b> · Consensus : <b>{sc}</b></p>'
                f"</div>",
                unsafe_allow_html=True,
            )
            st.caption(f"Carte {st.session_state.crit_carousel_i + 1} / {n_car}")

            link_cols = st.columns([1, 1, 1])
            t_up = tkr.upper() if tkr else ""
            car_key = st.session_state.crit_carousel_i
            with link_cols[0]:
                if t_up and t_up not in ("MARCHE", "MARCHÉ", "MARKET"):
                    if st.button(f"Ouvrir {tkr}", key=f"nav_instr_{car_key}_{t_up}", type="primary"):
                        st.session_state["_nav_ticker"] = tkr
                        st.switch_page("pages/2_Instruments.py")
                elif t_up in ("MARCHE", "MARCHÉ", "MARKET") or (niv and "march" in niv.lower()):
                    if st.button("Vue marché", key=f"nav_marche_{car_key}", type="primary"):
                        if jour_s != "—":
                            st.session_state["_nav_jour"] = jour_s
                        st.switch_page("pages/1_Marche_BVC.py")
                else:
                    if st.button("Centre d'alertes", key=f"nav_alert_{car_key}", type="primary"):
                        st.switch_page("pages/3_Alertes.py")
            with link_cols[1]:
                if st.button("Toutes les alertes", key=f"nav_all_alert_{car_key}"):
                    st.switch_page("pages/3_Alertes.py")
            with link_cols[2]:
                if st.button("Liste instruments", key=f"nav_instr_list_{car_key}"):
                    st.switch_page("pages/2_Instruments.py")

    st.divider()
    st.subheader("Top 10 anomalies (critique / modéré)")
    top_anom = (
        df_anom[df_anom["Severite_Finale"].isin(["Critique", "Modéré", "Modere"])]
        .sort_values("Score_Consensus", ascending=False)
        .head(10)
    )
    if len(top_anom) > 0:
        cols_show = [
            c
            for c in [
                "Jour",
                "Ticker",
                "Libelle",
                "Niveau",
                "Indicateur",
                "Description",
                "Valeur",
                "Severite_Finale",
                "Score_Consensus",
            ]
            if c in top_anom.columns
        ]
        st.dataframe(
            top_anom[cols_show].style.map(color_sev, subset=["Severite_Finale"]),
            use_container_width=True,
            height=340,
        )
    else:
        st.success("Aucune anomalie critique ou modérée dans le top 10.")

# ── TAB 4 : Navigation ────────────────────────────────────────────────────
with tab_nav:
    render_quick_nav()
    st.divider()
    st.info(
        "Astuce : utilisez le menu latéral gauche pour changer de page. "
        "Le bouton **Recharger les données** met à jour les Parquet en cache."
    )
