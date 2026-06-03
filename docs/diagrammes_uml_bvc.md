# Diagrammes UML et architecture -- Systeme de surveillance BVC

Ce fichier contient les diagrammes finalises du projet PFE :

1. Diagramme de classes logique
2. Diagramme de cas d'utilisation
3. Diagramme de sequence du pipeline
4. Diagramme d'architecture applicative

Les diagrammes sont ecrits en Mermaid. Ils peuvent etre rendus directement dans GitHub, GitLab, Obsidian, VS Code avec extension Mermaid, ou exportes via https://mermaid.live.

---

## 1. Diagramme de classes

Ce diagramme represente les principaux modules du projet comme des classes logiques. Il ne decrit pas toutes les fonctions internes, mais les responsabilites principales et les dependances entre modules.

```mermaid
classDiagram
    direction TB

    class StreamlitApp {
        +Accueil.py
        +1_Marche_BVC.py
        +2_Instruments.py
        +3_Alertes.py
        +4_Import_donnees.py
        +5_Detection_ML.py
    }

    class DataCache {
        +load_base_data()
        +process_uploaded_file(file_bytes, filename)
    }

    class DataLoader {
        +load_excel(filepath)
        +validate_format(data)
        +save_to_cache(data)
        +load_from_cache()
        +get_summary(data)
    }

    class Indicators {
        +compute_market_indicators()
        +compute_instrument_indicators()
        +compute_orderflow_indicators()
        +compute_alert_scores()
        +compute_advance_decline_line()
        +daily_top5_volume_concentration()
    }

    class AnomalyDetector {
        +detect_zscore()
        +detect_rolling_zscore()
        +detect_iqr()
        +detect_bollinger()
        +detect_cusum()
        +detect_multi_method()
        +consolidate_all_anomalies()
    }

    class MLModels {
        +IsolationForestDetector
        +AutoencoderDetector
        +train_all_models()
        +apply_ml_detection()
        +get_ml_anomalies()
        +compare_methods()
    }

    class MarketStress {
        +enrich_market_stress_score()
        +market_quality_trend_5d()
        +stress_summary_latest()
    }

    class InstrumentSegment {
        +assign_instrument_segment()
        +assign_instrument_secteur()
        +daily_volume_by_segment()
        +enrich_market_with_segment_volumes()
    }

    class VolumeForecast {
        +VolumeForecastResult
        +fit_volume_forecast()
    }

    class Charts {
        +chart_masi()
        +chart_instrument_profile()
        +chart_anomalies_chronology()
        +chart_heatmap_alerts()
        +chart_market_stress()
        +gauge_market_stress()
    }

    class CriticalAlertNotifier {
        +collect_critical_rows_last_session()
        +build_notification_lines()
        +notify_new_critical_alerts()
        +notification_status_summary()
    }

    class Notifications {
        +NotificationSettings
        +send_email_smtp()
        +send_slack_webhook()
        +format_multipart_message()
    }

    class DataStore {
        +DATASET-2025.xlsx
        +fichiers_parquet
        +fichiers_csv
        +modeles_pkl
        +modeles_keras
    }

    StreamlitApp --> DataCache : charge donnees
    StreamlitApp --> Charts : affiche figures
    StreamlitApp --> VolumeForecast : prevision volume
    StreamlitApp --> CriticalAlertNotifier : notifications
    StreamlitApp --> MLModels : detection ML

    DataCache --> DataLoader : import Excel
    DataCache --> Indicators : calcul KPIs
    DataCache --> AnomalyDetector : detection statistique
    DataCache --> MarketStress : score stress
    DataCache --> InstrumentSegment : segments
    DataCache --> DataStore : lecture/ecriture

    Indicators --> DataStore : export indicateurs
    AnomalyDetector --> DataStore : export anomalies
    MLModels --> DataStore : modeles et scores
    CriticalAlertNotifier --> Notifications : envoi email/slack
```

---

## 2. Diagramme de cas d'utilisation

Ce diagramme montre les interactions entre les acteurs et les fonctionnalites majeures de l'application.

```mermaid
flowchart LR
    Analyste["Analyste marche"]
    Risque["Analyste risque / instrument"]
    Admin["Responsable donnees / IT"]
    Direction["Direction / encadrement"]
    Slack["E-mail / Slack"]
    Excel["Fichier Excel BVC"]

    subgraph SYS["Systeme de surveillance BVC"]
        UC1(("Consulter synthese marche"))
        UC2(("Analyser MASI, volumes, stress"))
        UC3(("Analyser un instrument"))
        UC4(("Explorer flux OIR, OAR, VWAP"))
        UC5(("Filtrer anomalies et alertes"))
        UC6(("Exporter resultats CSV/Excel"))
        UC7(("Consulter detection ML"))
        UC8(("Importer nouveau fichier Excel"))
        UC9(("Executer pipeline batch"))
        UC10(("Notifier alertes critiques"))
        UC11(("Visualiser prevision volume"))
        UC12(("Consulter rapports et KPIs"))
    end

    Analyste --> UC1
    Analyste --> UC2
    Analyste --> UC5
    Analyste --> UC7
    Analyste --> UC11

    Risque --> UC3
    Risque --> UC4
    Risque --> UC5
    Risque --> UC6

    Admin --> UC8
    Admin --> UC9
    Excel --> UC8
    UC8 --> UC9
    UC9 --> UC1
    UC9 --> UC5
    UC9 --> UC7

    UC10 --> Slack
    UC5 --> UC10

    Direction --> UC12
    Direction --> UC6
```

---

## 3. Diagramme de sequence

Ce diagramme presente le scenario principal : import d'un fichier Excel, calcul des indicateurs, detection, sauvegarde et affichage dans Streamlit.

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant ST as Streamlit
    participant DC as data_cache.py
    participant DL as data_loader.py
    participant IND as indicators.py
    participant ANO as anomaly_detector.py
    participant MS as market_stress.py
    participant ML as ml_models.py
    participant DS as DataStore Parquet
    participant NT as notifications.py

    U->>ST: Ouvrir application
    ST->>DC: load_base_data()
    DC->>DS: read_parquet(market, instrument, orderflow, alerts)
    DS-->>DC: DataFrames enrichis
    DC->>MS: enrich_market_stress_score()
    MS-->>DC: market + score stress
    DC-->>ST: donnees chargees
    ST-->>U: Dashboard Accueil / Marche / Alertes

    U->>ST: Importer DATASET Excel
    ST->>DC: process_uploaded_file(file_bytes, filename)
    DC->>DL: load_excel(file_obj)
    DL-->>DC: feuilles indicateurs, indices, cours, intraday
    DC->>DL: validate_format(raw)
    DL-->>DC: erreurs ou OK

    alt Format invalide
        DC-->>ST: message erreur format
        ST-->>U: afficher erreurs de validation
    else Format valide
        DC->>IND: compute_market_indicators()
        IND-->>DC: market_indicators
        DC->>IND: compute_instrument_indicators()
        IND-->>DC: instrument_indicators
        DC->>IND: compute_orderflow_indicators()
        IND-->>DC: orderflow_indicators
        DC->>IND: compute_alert_scores()
        IND-->>DC: alert_scores
        DC->>ANO: detect_market/instrument/orderflow()
        ANO-->>DC: anomalies par niveau
        DC->>ANO: consolidate_all_anomalies()
        ANO-->>DC: all_anomalies
        DC->>MS: enrich_market_stress_score()
        MS-->>DC: score stress
        DC->>ML: apply_ml_detection()
        ML-->>DC: anomalies ML
        DC->>DS: sauvegarde Parquet/CSV
        DC-->>ST: resultats pipeline
        ST-->>U: dashboard mis a jour
        ST->>NT: notify_new_critical_alerts()
        NT-->>U: email/slack si alerte critique
    end
```

---

## 4. Diagramme d'architecture

Ce diagramme montre l'architecture globale du projet : presentation Streamlit, orchestration cache, domaine metier, modeles et persistance.

```mermaid
flowchart TB
    subgraph USER["Utilisateurs"]
        U1["Analyste marche"]
        U2["Analyste risque"]
        U3["Admin donnees"]
    end

    subgraph APP["Couche presentation : app/ Streamlit"]
        HOME["Accueil.py"]
        P1["1_Marche_BVC.py"]
        P2["2_Instruments.py"]
        P3["3_Alertes.py"]
        P4["4_Import_donnees.py"]
        P5["5_Detection_ML.py"]
        THEME["utils/bvc_theme.py"]
        CHARTS["utils/charts.py"]
    end

    subgraph ORCH["Couche orchestration : app/utils"]
        CACHE["data_cache.py"]
        NAV["streamlit_nav.py"]
    end

    subgraph DOMAIN["Couche domaine metier : src/"]
        DL["data_loader.py"]
        IND["indicators.py"]
        ANO["anomaly_detector.py"]
        MS["market_stress.py"]
        SEG["instrument_segment.py"]
        VF["volume_forecast.py"]
        ML["ml_models.py"]
        CRIT["critical_alert_notifier.py"]
        NOTIF["notifications.py"]
    end

    subgraph DATA["Couche donnees : data/"]
        XLS[("DATASET-2025.xlsx")]
        PARQ[("Parquet enrichis")]
        CSV[("CSV seuils/ref")]
        REF[("ref/ secteur, segment, macro")]
        RUNTIME[("runtime/ notifications")]
    end

    subgraph MODELS["Couche modeles : models/"]
        IFMODEL[("isolation_forest.pkl")]
        AEMODEL[("autoencoder .keras")]
        META[("meta.pkl")]
    end

    subgraph EXT["Services externes optionnels"]
        SMTP["Serveur SMTP"]
        SLACK["Slack Webhook"]
    end

    U1 --> HOME
    U1 --> P1
    U1 --> P3
    U2 --> P2
    U2 --> P5
    U3 --> P4

    HOME --> CACHE
    P1 --> CACHE
    P2 --> CACHE
    P3 --> CACHE
    P4 --> CACHE
    P5 --> CACHE
    HOME --> CHARTS
    P1 --> CHARTS
    P2 --> CHARTS
    P3 --> CHARTS
    P5 --> CHARTS
    HOME --> THEME
    P1 --> NAV

    CACHE --> DL
    CACHE --> IND
    CACHE --> ANO
    CACHE --> MS
    CACHE --> SEG
    CACHE --> ML

    DL --> XLS
    DL --> PARQ
    IND --> PARQ
    ANO --> PARQ
    MS --> PARQ
    SEG --> REF
    ML --> MODELS
    ML --> PARQ
    VF --> PARQ
    CRIT --> RUNTIME
    CRIT --> NOTIF
    NOTIF --> SMTP
    NOTIF --> SLACK
    P3 --> CRIT
```
