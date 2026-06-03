from pathlib import Path

from PIL import Image
import win32com.client as win32


ROOT = Path(r"C:\Users\sella\Desktop\BourseDeCasablancaPFE")
WORKSPACE = ROOT / "outputs" / "manual-20260516-bvc-pfe" / "presentations" / "soutenance-bvc-template"
TEMPLATE = WORKSPACE / "sources" / "template_original.pptx"
OUTPUT = WORKSPACE / "output" / "soutenance_pfe_bvc_achraf_sellak.pptx"
PREVIEW_DIR = WORKSPACE / "output" / "preview"

ASSETS = ROOT / "rapport" / "assets"
LOGO_BVC = ASSETS / "logo_bvc.png"
LOGO_EHTP = ASSETS / "logo_ehtp.png"
SCREEN_ACCUEIL = ASSETS / "screen_accueil.jpeg"
SCREEN_ALERTES = ASSETS / "screen_alertes_heatmap.jpeg"
SCREEN_ML = ASSETS / "screen_ml_global.jpeg"
SCREEN_INSTRUMENT = ASSETS / "screen_instrument.jpeg"
SCREEN_IMPORT = ASSETS / "screen_import.jpeg"


PP_LAYOUT_BLANK = 12
MSO_FALSE = 0
MSO_TRUE = -1
MSO_TEXT_HORIZONTAL = 1
MSO_SHAPE_RECT = 1
MSO_SHAPE_ROUND_RECT = 5
MSO_SHAPE_OVAL = 9
PP_ALIGN_LEFT = 1
PP_ALIGN_CENTER = 2
PP_ALIGN_RIGHT = 3


def rgb(r: int, g: int, b: int) -> int:
    return r + g * 256 + b * 65536


NAVY = rgb(0, 32, 96)
BVC_BLUE = rgb(0, 82, 155)
TEAL = rgb(16, 82, 115)
LIGHT_BLUE = rgb(224, 238, 249)
MID_BLUE = rgb(62, 153, 214)
GOLD = rgb(196, 158, 56)
GREY = rgb(242, 244, 247)
DARK = rgb(38, 45, 56)
RED = rgb(180, 44, 44)
GREEN = rgb(35, 130, 90)
ORANGE = rgb(235, 150, 45)
WHITE = rgb(255, 255, 255)


def clear_slide(slide):
    for idx in range(slide.Shapes.Count, 0, -1):
        slide.Shapes.Item(idx).Delete()


def text_box(slide, text, x, y, w, h, size=18, bold=False, color=DARK,
             align=PP_ALIGN_LEFT, font="Aptos", margin=3):
    shape = slide.Shapes.AddTextbox(MSO_TEXT_HORIZONTAL, x, y, w, h)
    try:
        shape.Fill.Visible = MSO_FALSE
        shape.Line.Visible = MSO_FALSE
    except Exception:
        pass
    tf = shape.TextFrame
    tf.MarginLeft = margin
    tf.MarginRight = margin
    tf.MarginTop = margin
    tf.MarginBottom = margin
    tf.WordWrap = MSO_TRUE
    tf.TextRange.Text = text
    tr = tf.TextRange
    tr.Font.Name = font
    tr.Font.Size = size
    tr.Font.Bold = MSO_TRUE if bold else MSO_FALSE
    tr.Font.Color.RGB = color
    tr.ParagraphFormat.Alignment = align
    return shape


def rect(slide, x, y, w, h, fill=GREY, line=None, radius=False):
    kind = MSO_SHAPE_ROUND_RECT if radius else MSO_SHAPE_RECT
    shape = slide.Shapes.AddShape(kind, x, y, w, h)
    shape.Fill.Visible = MSO_TRUE
    shape.Fill.ForeColor.RGB = fill
    if line is None:
        shape.Line.Visible = MSO_FALSE
    else:
        shape.Line.Visible = MSO_TRUE
        shape.Line.ForeColor.RGB = line
        shape.Line.Weight = 1
    return shape


def line(slide, x1, y1, x2, y2, color=NAVY, weight=1.5):
    shp = slide.Shapes.AddLine(x1, y1, x2, y2)
    shp.Line.ForeColor.RGB = color
    shp.Line.Weight = weight
    return shp


def fit_image(slide, path, x, y, w, h):
    path = str(path)
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(w / iw, h / ih)
    nw, nh = iw * scale, ih * scale
    left = x + (w - nw) / 2
    top = y + (h - nh) / 2
    return slide.Shapes.AddPicture(path, MSO_FALSE, MSO_TRUE, left, top, nw, nh)


def add_footer(slide, idx, total, label="PFE 2025-2026"):
    rect(slide, 0, 524, 960, 16, NAVY)
    text_box(slide, label, 18, 525, 180, 12, size=6.5, color=WHITE)
    text_box(slide, f"{idx}", 470, 525, 20, 12, size=6.5, color=WHITE, align=PP_ALIGN_CENTER)
    text_box(slide, "Achraf Sellak - Bourse de Casablanca", 740, 525, 205, 12,
             size=6.5, color=WHITE, align=PP_ALIGN_RIGHT)


def add_header(slide, idx, total, part, title):
    text_box(slide, part, 37, 23, 18, 16, size=8, bold=True, color=WHITE, align=PP_ALIGN_CENTER)
    rect(slide, 34, 21, 23, 17, NAVY)
    text_box(slide, title, 72, 20, 430, 22, size=9.5, bold=True, color=NAVY)
    line(slide, 70, 43, 302, 43, color=rgb(180, 180, 180), weight=1)
    roman = ["I", "II", "III", "IV", "V", "VI"]
    start = 745
    for i, r in enumerate(roman, 1):
        fill = NAVY if i <= int(part) else rgb(225, 230, 238)
        col = WHITE if i <= int(part) else NAVY
        rect(slide, start + 29 * (i - 1), 19, 23, 18, fill)
        text_box(slide, r, start + 29 * (i - 1), 20.5, 23, 13, size=6.5,
                 bold=True, color=col, align=PP_ALIGN_CENTER)
    add_footer(slide, idx, total)


def card(slide, title, body, x, y, w, h, accent=BVC_BLUE, icon=None):
    rect(slide, x, y, w, h, fill=GREY, line=rgb(215, 222, 232), radius=True)
    rect(slide, x, y, 5, h, fill=accent)
    if icon:
        text_box(slide, icon, x + 10, y + 8, 24, 20, size=17, bold=True, color=accent, align=PP_ALIGN_CENTER)
        tx = x + 38
        tw = w - 48
    else:
        tx = x + 13
        tw = w - 24
    text_box(slide, title, tx, y + 9, tw, 20, size=12, bold=True, color=NAVY)
    text_box(slide, body, tx, y + 34, tw, h - 42, size=8.7, color=DARK)


def section_badge(slide, n, label, x, y, active=True):
    fill = NAVY if active else rgb(236, 238, 242)
    col = WHITE if active else rgb(125, 130, 140)
    rect(slide, x, y, 26, 24, fill)
    text_box(slide, str(n), x, y + 4, 26, 13, size=7, bold=True, color=col, align=PP_ALIGN_CENTER)
    rect(slide, x + 32, y, 342, 24, rgb(242, 243, 246))
    text_box(slide, label, x + 43, y + 4, 310, 14, size=9.2, bold=True, color=(Navy if False else DARK))


def add_title(slide, text, subtitle=None):
    text_box(slide, text, 58, 64, 844, 45, size=21, bold=True, color=NAVY, align=PP_ALIGN_CENTER)
    if subtitle:
        text_box(slide, subtitle, 135, 106, 690, 24, size=10, color=TEAL, align=PP_ALIGN_CENTER)


def add_metric(slide, label, value, note, x, y, color=NAVY):
    rect(slide, x, y, 145, 82, fill=GREY, line=rgb(215, 222, 232), radius=True)
    text_box(slide, label, x + 8, y + 8, 129, 15, size=7.5, bold=True, color=BVC_BLUE, align=PP_ALIGN_CENTER)
    text_box(slide, value, x + 8, y + 28, 129, 24, size=18, bold=True, color=color, align=PP_ALIGN_CENTER)
    text_box(slide, note, x + 8, y + 58, 129, 15, size=6.8, color=DARK, align=PP_ALIGN_CENTER)


def build_deck():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

    ppt = win32.Dispatch("PowerPoint.Application")
    pres = ppt.Presentations.Open(str(TEMPLATE), MSO_FALSE, MSO_FALSE, MSO_FALSE)
    pres.PageSetup.SlideWidth = 960
    pres.PageSetup.SlideHeight = 540

    pres.Slides.Add(1, PP_LAYOUT_BLANK)
    for i in range(pres.Slides.Count, 1, -1):
        pres.Slides.Item(i).Delete()

    total = 14

    def slide_at(n):
        if n == 1:
            slide = pres.Slides.Item(1)
        else:
            slide = pres.Slides.Add(n, PP_LAYOUT_BLANK)
        clear_slide(slide)
        return slide

    # 1. Cover
    s = slide_at(1)
    fit_image(s, LOGO_BVC, 28, 20, 170, 58)
    fit_image(s, LOGO_EHTP, 745, 15, 185, 70)
    text_box(s, "ECOLE HASSANIA DES TRAVAUX PUBLICS", 285, 28, 390, 17, size=8.5, bold=True, color=DARK, align=PP_ALIGN_CENTER)
    text_box(s, "Filiere Sciences de l'Information Geographique", 305, 47, 350, 14, size=7.5, color=DARK, align=PP_ALIGN_CENTER)
    line(s, 170, 91, 790, 91, NAVY, 1.8)
    rect(s, 155, 136, 650, 122, TEAL)
    text_box(
        s,
        "Conception et implementation d'un systeme de surveillance du marche\nbase sur les donnees de microstructure",
        178, 158, 604, 65, size=22, bold=True, color=WHITE, align=PP_ALIGN_CENTER
    )
    text_box(s, "Projet de Fin d'Etudes - Bourse de Casablanca", 225, 273, 510, 21, size=12, color=NAVY, bold=True, align=PP_ALIGN_CENTER)
    line(s, 60, 347, 275, 347, NAVY, 1.2)
    line(s, 685, 347, 900, 347, NAVY, 1.2)
    text_box(s, "Realise par :\nAchraf Sellak", 85, 356, 220, 52, size=11, bold=True, color=DARK, align=PP_ALIGN_CENTER)
    text_box(s, "Encadrant pedagogique : Pr. Hatim Lechguar\nEncadrant professionnel : Mme. Fatima Zahra Raoui", 345, 356, 270, 52, size=9, color=DARK, align=PP_ALIGN_CENTER)
    text_box(s, "Annee academique : 2025-2026", 710, 356, 170, 28, size=10, bold=True, color=DARK, align=PP_ALIGN_CENTER)
    add_footer(s, 1, total, "Soutenance PFE")

    # 2. Plan
    s = slide_at(2)
    add_title(s, "PLAN")
    parts = [
        "Contexte et problematique",
        "Architecture et donnees",
        "Indicateurs et detection statistique",
        "Modeles ML non supervises",
        "Resultats et demonstration",
        "Conclusion et perspectives",
    ]
    y = 140
    for i, label in enumerate(parts, 1):
        rect(s, 258, y + 42 * (i - 1), 36, 27, NAVY)
        text_box(s, str(i), 258, y + 47 + 42 * (i - 1), 36, 12, size=8, bold=True, color=WHITE, align=PP_ALIGN_CENTER)
        rect(s, 303, y + 42 * (i - 1), 410, 27, rgb(239, 240, 244))
        text_box(s, label, 320, y + 46 + 42 * (i - 1), 370, 12, size=10, bold=True, color=DARK)
    add_footer(s, 2, total)

    # 3. Context
    s = slide_at(3)
    add_header(s, 3, total, "1", "Contexte et problematique")
    add_title(s, "La Bourse de Casablanca : surveillance et microstructure")
    add_metric(s, "Seances 2025", "247", "jours analyses", 70, 150, NAVY)
    add_metric(s, "Instruments", "~80", "actions et valeurs suivies", 235, 150, BVC_BLUE)
    add_metric(s, "Donnees", "4", "feuilles Excel exploitees", 400, 150, TEAL)
    add_metric(s, "Objectif", "Auto", "detecter les atypies", 565, 150, GREEN)
    card(s, "Enjeu metier", "Garantir l'integrite du marche, reduire les controles manuels et fournir aux analystes des alertes tracables.", 90, 270, 360, 120, BVC_BLUE)
    card(s, "Problematique", "Comment detecter automatiquement les comportements atypiques a partir des donnees disponibles de cours, indices, indicateurs et intraday ?", 510, 270, 360, 120, RED)

    # 4. Data
    s = slide_at(4)
    add_header(s, 4, total, "2", "Architecture et donnees")
    add_title(s, "Jeu de donnees et stack technique")
    data_cards = [
        ("Cours", "Cours de cloture, reference, plus haut/bas, volume, capitalisation"),
        ("Indices", "MASI, MSI 20, variations journalieres et YTD"),
        ("Indicateurs", "Volumes agreges, quantites echangees, contrats"),
        ("Intraday", "Transactions detaillees pour OIR, OAR et VWAP"),
    ]
    for i, (t, b) in enumerate(data_cards):
        card(s, t, b, 60 + 220 * i, 140, 195, 105, [BVC_BLUE, TEAL, GOLD, GREEN][i])
    rect(s, 112, 305, 736, 105, fill=rgb(248, 249, 252), line=rgb(215, 222, 232), radius=True)
    headers = ["Langage", "Data", "ML", "Dashboard", "Export"]
    values = ["Python 3.11+", "pandas / Parquet", "sklearn + TensorFlow", "Streamlit + Plotly", "CSV / Excel / Slack"]
    for i, (h, v) in enumerate(zip(headers, values)):
        x = 132 + i * 145
        text_box(s, h, x, 323, 120, 14, size=8.2, bold=True, color=BVC_BLUE, align=PP_ALIGN_CENTER)
        line(s, x, 342, x + 118, 342, rgb(210, 218, 228), 1)
        text_box(s, v, x, 355, 120, 28, size=8.1, color=DARK, align=PP_ALIGN_CENTER)

    # 5. Architecture
    s = slide_at(5)
    add_header(s, 5, total, "2", "Architecture batch du systeme")
    add_title(s, "Pipeline Excel -> src/ -> Parquet -> Streamlit")
    boxes = [
        ("DATASET-2025.xlsx", "Cours | Indices | Indicateurs | Intraday", 72, 190, GOLD),
        ("src/", "data_loader, indicators, anomaly_detector, ml_models", 304, 190, BVC_BLUE),
        ("data/*.parquet", "cache enrichi, alertes, scores et seuils", 536, 190, TEAL),
        ("Streamlit", "Accueil, Marche, Instruments, Alertes, ML", 768, 190, GREEN),
    ]
    for title, body, x, y, color in boxes:
        rect(s, x, y, 135, 92, fill=rgb(246, 248, 251), line=color, radius=True)
        text_box(s, title, x + 8, y + 12, 119, 18, size=10.5, bold=True, color=color, align=PP_ALIGN_CENTER)
        text_box(s, body, x + 9, y + 39, 117, 36, size=7.4, color=DARK, align=PP_ALIGN_CENTER)
    for x in [218, 450, 682]:
        line(s, x, 235, x + 65, 235, BVC_BLUE, 2.3)
        text_box(s, ">", x + 54, 224, 25, 20, size=18, bold=True, color=BVC_BLUE, align=PP_ALIGN_CENTER)
    card(s, "Choix d'architecture", "Mode batch retenu pour garantir la reproductibilite, la tracabilite des calculs et la simplicite de deploiement dans un contexte prototype.", 185, 330, 590, 82, NAVY)

    # 6. Indicators
    s = slide_at(6)
    add_header(s, 6, total, "3", "Indicateurs calcules")
    add_title(s, "Indicateurs de marche, d'instruments et de flux")
    colx = [70, 355, 640]
    titles = ["Marche", "Instrument", "Flux d'ordres"]
    bodies = [
        "Breadth, HHI, VaR historique, score de stress, volumes agreges",
        "Rendement, volatilite glissante, volume relatif, turnover, RSI",
        "OIR, OAR, VWAP, deviation VWAP, volatilite intraday",
    ]
    for x, t, b, c in zip(colx, titles, bodies, [BVC_BLUE, TEAL, GREEN]):
        card(s, t, b, x, 135, 250, 105, c)
    rect(s, 90, 288, 780, 90, fill=rgb(249, 250, 252), line=rgb(215, 222, 232), radius=True)
    formulas = [
        "OIR = (Vbuy - Vsell) / (Vbuy + Vsell)",
        "VWAP = somme(Pi x Vi) / somme(Vi)",
        "VaR_alpha = - Quantile(1-alpha)(rt)",
    ]
    for i, f in enumerate(formulas):
        text_box(s, f, 130, 307 + 23 * i, 700, 16, size=12, bold=True, color=NAVY, align=PP_ALIGN_CENTER)

    # 7. Stress score
    s = slide_at(7)
    add_header(s, 7, total, "3", "Score de stress de marche")
    add_title(s, "Un score composite pour prioriser les journees sensibles")
    components = [
        ("Volatilite", "rang percentile de la volatilite MASI 20j", BVC_BLUE),
        ("Breadth", "100 - proportion des instruments en hausse", GOLD),
        ("OIR", "rang percentile de la moyenne des |OIR|", GREEN),
    ]
    for i, (t, b, c) in enumerate(components):
        x = 100 + i * 280
        rect(s, x, 150, 205, 90, fill=rgb(246, 248, 251), line=c, radius=True)
        text_box(s, t, x + 10, 168, 185, 20, size=14, bold=True, color=c, align=PP_ALIGN_CENTER)
        text_box(s, b, x + 18, 198, 170, 28, size=8.5, color=DARK, align=PP_ALIGN_CENTER)
    line(s, 185, 260, 775, 260, BVC_BLUE, 2)
    text_box(s, "S_stress = (S_vol + S_breadth + S_OIR) / 3", 215, 292, 530, 34, size=20, bold=True, color=NAVY, align=PP_ALIGN_CENTER)
    card(s, "Lecture metier", "Plus le score est eleve, plus la seance combine volatilite, desequilibre et faiblesse de breadth. Il sert d'indicateur de priorisation pour la surveillance.", 205, 365, 550, 72, RED)

    # 8. Statistical detection
    s = slide_at(8)
    add_header(s, 8, total, "3", "Detection statistique")
    add_title(s, "Six methodes complementaires, un consensus final")
    methods = [
        ("Z-score", "|z| > 3"),
        ("IQR", "bornes Q1/Q3"),
        ("Percentiles", "P5 / P95"),
        ("Bollinger", "moyenne +/- k sigma"),
        ("CUSUM", "derive cumulee"),
        ("Seuils metier", "OIR, volume, spread"),
    ]
    for i, (m, rule) in enumerate(methods):
        x = 75 + (i % 3) * 285
        y = 142 + (i // 3) * 92
        rect(s, x, y, 235, 62, fill=rgb(246, 248, 251), line=BVC_BLUE, radius=True)
        text_box(s, m, x + 10, y + 10, 215, 18, size=12.5, bold=True, color=NAVY, align=PP_ALIGN_CENTER)
        text_box(s, rule, x + 10, y + 34, 215, 15, size=8, color=DARK, align=PP_ALIGN_CENTER)
    card(s, "Regle de severite", "Normal / Faible / Modere / Critique selon le nombre de methodes concordantes et l'intensite du signal observe.", 145, 350, 670, 75, RED)

    # 9. ML
    s = slide_at(9)
    add_header(s, 9, total, "4", "Modeles ML non supervises")
    add_title(s, "Isolation Forest + Autoencoder")
    card(s, "Isolation Forest", "Isole les observations atypiques dans des arbres aleatoires. Contamination fixee a 0,05 pour capter environ 5 % de comportements rares.", 80, 135, 360, 120, BVC_BLUE)
    card(s, "Autoencoder 7-8-7", "Reconstruit les observations normales. Une erreur de reconstruction elevee signale une configuration inhabituelle.", 520, 135, 360, 120, TEAL)
    rect(s, 250, 300, 460, 55, fill=NAVY, line=NAVY, radius=True)
    text_box(s, "Score ML combine = 0,6 x IF + 0,4 x AE", 265, 316, 430, 18, size=16, bold=True, color=WHITE, align=PP_ALIGN_CENTER)
    card(s, "Pourquoi non supervise ?", "Le projet ne dispose pas de labels metier exhaustifs. Le ML non supervise permet donc de detecter des comportements atypiques sans apprentissage sur des fraudes connues.", 175, 385, 610, 66, GREEN)

    # 10. Comparison
    s = slide_at(10)
    add_header(s, 10, total, "4", "Justification ML")
    add_title(s, "Statistique vs Machine Learning : deux regards complementaires")
    headers = ["Critere", "Detection statistique", "ML non supervise"]
    widths = [170, 315, 315]
    x0, y0 = 80, 140
    for i, h in enumerate(headers):
        rect(s, x0 + sum(widths[:i]), y0, widths[i], 35, fill=NAVY)
        text_box(s, h, x0 + sum(widths[:i]) + 5, y0 + 9, widths[i] - 10, 12, size=8.7, bold=True, color=WHITE, align=PP_ALIGN_CENTER)
    rows = [
        ("Principe", "Seuils et ecarts aux distributions", "Apprentissage des formes rares"),
        ("Forces", "Lisible, explicable, rapide", "Detecte les combinaisons non lineaires"),
        ("Limites", "Sensible au parametrage", "Evaluation difficile sans labels"),
        ("Severite", "Consensus Normal a Critique", "Seuils 40 / 60 / 80"),
    ]
    for r, row in enumerate(rows):
        y = y0 + 35 + r * 47
        for i, cell in enumerate(row):
            fill = rgb(247, 248, 251) if r % 2 == 0 else WHITE
            rect(s, x0 + sum(widths[:i]), y, widths[i], 47, fill=fill, line=rgb(225, 230, 238))
            text_box(s, cell, x0 + sum(widths[:i]) + 8, y + 10, widths[i] - 16, 22, size=8.2, bold=(i == 0), color=DARK, align=PP_ALIGN_CENTER)
    card(s, "Decision finale", "La priorisation des alertes repose sur la convergence : plus les methodes concordent, plus l'alerte est investiguee rapidement.", 180, 390, 600, 60, RED)

    # 11. Results
    s = slide_at(11)
    add_header(s, 11, total, "5", "Resultats chiffres")
    add_title(s, "Bilan de detection sur les donnees 2025")
    metrics = [
        ("Seances", "247", "annee 2025", NAVY),
        ("Instruments", "80", "valeurs suivies", BVC_BLUE),
        ("Anomalies", "18 797", "toutes severites", TEAL),
        ("Critiques", "1 839", "alertes prioritaires", RED),
        ("Alertes", "77", "instruments alertes", GREEN),
    ]
    for i, (l, v, n, c) in enumerate(metrics):
        add_metric(s, l, v, n, 52 + i * 173, 135, c)
    rect(s, 110, 270, 740, 118, fill=rgb(247, 249, 252), line=rgb(215, 222, 232), radius=True)
    bars = [("Faible", 12211, BVC_BLUE), ("Modere", 4747, ORANGE), ("Critique", 1839, RED)]
    maxv = 12211
    for i, (name, val, color) in enumerate(bars):
        y = 298 + i * 28
        text_box(s, name, 150, y, 80, 14, size=8.5, bold=True, color=DARK)
        rect(s, 245, y + 1, 470, 13, fill=rgb(230, 234, 240))
        rect(s, 245, y + 1, 470 * val / maxv, 13, fill=color)
        text_box(s, f"{val:,}".replace(",", " "), 730, y, 80, 14, size=8.5, bold=True, color=color, align=PP_ALIGN_RIGHT)

    # 12. Screenshots
    s = slide_at(12)
    add_header(s, 12, total, "5", "Demonstration Streamlit")
    add_title(s, "Application multipage : KPIs, alertes et detection ML")
    rect(s, 45, 130, 270, 155, fill=WHITE, line=rgb(210, 218, 228), radius=True)
    fit_image(s, SCREEN_ACCUEIL, 52, 138, 256, 115)
    text_box(s, "Accueil : KPIs, stress de marche, alertes recentes", 55, 260, 250, 16, size=7.5, bold=True, color=NAVY, align=PP_ALIGN_CENTER)
    rect(s, 345, 130, 270, 155, fill=WHITE, line=rgb(210, 218, 228), radius=True)
    fit_image(s, SCREEN_ALERTES, 352, 138, 256, 115)
    text_box(s, "Alertes : filtres, heatmap, export CSV/Excel", 355, 260, 250, 16, size=7.5, bold=True, color=NAVY, align=PP_ALIGN_CENTER)
    rect(s, 645, 130, 270, 155, fill=WHITE, line=rgb(210, 218, 228), radius=True)
    fit_image(s, SCREEN_ML, 652, 138, 256, 115)
    text_box(s, "Detection ML : scores IF/AE et severite", 655, 260, 250, 16, size=7.5, bold=True, color=NAVY, align=PP_ALIGN_CENTER)
    rect(s, 205, 315, 255, 130, fill=WHITE, line=rgb(210, 218, 228), radius=True)
    fit_image(s, SCREEN_INSTRUMENT, 212, 323, 241, 88)
    text_box(s, "Instruments : profil par titre, volatilite, liquidite", 214, 418, 237, 16, size=7.2, bold=True, color=NAVY, align=PP_ALIGN_CENTER)
    rect(s, 500, 315, 255, 130, fill=WHITE, line=rgb(210, 218, 228), radius=True)
    fit_image(s, SCREEN_IMPORT, 507, 323, 241, 88)
    text_box(s, "Import : validation Excel et lancement du pipeline", 509, 418, 237, 16, size=7.2, bold=True, color=NAVY, align=PP_ALIGN_CENTER)

    # 13. Notifications
    s = slide_at(13)
    add_header(s, 13, total, "5", "Notifications et exploitation")
    add_title(s, "Du signal detecte a l'alerte exploitable")
    steps = [
        ("1", "Detection", "statistique + ML"),
        ("2", "Severite", "Normal / Faible / Modere / Critique"),
        ("3", "Deduplication", "empreinte JSON persistante"),
        ("4", "Notification", "e-mail / Slack + export"),
    ]
    for i, (n, t, b) in enumerate(steps):
        x = 90 + i * 210
        rect(s, x, 160, 135, 86, fill=rgb(246, 248, 251), line=BVC_BLUE, radius=True)
        rect(s, x + 49, 130, 36, 36, fill=NAVY, radius=True)
        text_box(s, n, x + 49, 140, 36, 12, size=11, bold=True, color=WHITE, align=PP_ALIGN_CENTER)
        text_box(s, t, x + 8, 178, 119, 18, size=11, bold=True, color=NAVY, align=PP_ALIGN_CENTER)
        text_box(s, b, x + 8, 204, 119, 20, size=7.8, color=DARK, align=PP_ALIGN_CENTER)
        if i < 3:
            line(s, x + 145, 203, x + 197, 203, BVC_BLUE, 2)
            text_box(s, ">", x + 185, 192, 22, 18, size=16, bold=True, color=BVC_BLUE, align=PP_ALIGN_CENTER)
    card(s, "Exemple d'alerte critique", "Instrument X - Desequilibre OIR eleve - score IF +0,22 - MSE AE 0,183 - volume relatif x2,8. L'analyste dispose du contexte pour investiguer.", 180, 320, 600, 85, RED)

    # 14. Conclusion
    s = slide_at(14)
    add_header(s, 14, total, "6", "Conclusion et perspectives")
    add_title(s, "Synthese et perspectives")
    card(s, "Apports", "Pipeline reproductible, indicateurs automatiques, detection multi-methodes, tableaux de bord Streamlit et notifications critiques.", 65, 140, 395, 105, BVC_BLUE)
    card(s, "Limites", "Absence de labels metier exhaustifs, architecture batch uniquement, validation reglementaire a conduire avec les equipes de surveillance.", 500, 140, 395, 105, RED)
    perspectives = [
        "Etiquetage metier et apprentissage actif",
        "LSTM-Autoencoder pour sequences temporelles",
        "API REST / webhooks pour integration SI",
    ]
    rect(s, 180, 290, 600, 80, fill=rgb(247, 249, 252), line=rgb(215, 222, 232), radius=True)
    text_box(s, "Perspectives", 205, 306, 150, 18, size=13, bold=True, color=NAVY)
    text_box(s, "\n".join(f"- {p}" for p in perspectives), 365, 303, 370, 45, size=9.2, color=DARK)
    text_box(s, "Merci pour votre attention", 250, 414, 460, 34, size=24, bold=True, color=NAVY, align=PP_ALIGN_CENTER)

    pres.SaveAs(str(OUTPUT))
    for i in range(1, pres.Slides.Count + 1):
        pres.Slides.Item(i).Export(str(PREVIEW_DIR / f"slide_{i:02d}.png"), "PNG", 1280, 720)
    pres.Close()
    ppt.Quit()
    print(OUTPUT)


if __name__ == "__main__":
    build_deck()
