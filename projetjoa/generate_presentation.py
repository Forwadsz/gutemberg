# -*- coding: utf-8 -*-
"""Génère le rapport projet MediaJoa en format PowerPoint (.pptx) – présentation orale Master."""
from pathlib import Path

try:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
except ImportError:
    print("Installation de python-pptx nécessaire : pip install python-pptx")
    raise

OUTPUT_PATH = Path(__file__).parent / "RAPPORT_PROJET_MEDIAJOA_XAVIER_AGOGUE.pptx"

# —— Palette thème sombre (style Solar Monitor) ——
BG_DARK = RGBColor(27, 27, 47)        # Fond partout (1B1B2F)
CARD_DARK = RGBColor(36, 36, 62)     # Cartes / blocs (24243E)
GOLD = RGBColor(242, 169, 0)         # Accent principal (F2A900)
GOLD_LIGHT = RGBColor(255, 209, 106) # Or clair (FFD16A)
NAVY = RGBColor(15, 42, 76)
NAVY_LIGHT = RGBColor(30, 64, 120)
TEAL = RGBColor(0, 180, 216)         # 00B4D8 (liens, Supabase)
ORANGE = RGBColor(230, 120, 40)
WHITE = RGBColor(255, 255, 255)
GRAY_LIGHT = RGBColor(204, 204, 204) # Texte secondaire sur fond sombre
GRAY_MID = RGBColor(148, 163, 184)
TEXT_BODY = RGBColor(255, 255, 255) # Corps sur fond sombre
TEXT_BODY_DIM = RGBColor(200, 200, 210)


def set_shape_no_line(shape):
    """Enlève le contour d'une forme."""
    try:
        shape.line.fill.background()
    except Exception:
        pass


def add_dark_bg(slide, prs):
    """Arrière-plan sombre sur toute la slide (appelé en premier)."""
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG_DARK
    set_shape_no_line(bg)


def add_title_slide(prs, title, subtitle=""):
    """Slide de titre : fond sombre, bandeau or, titre blanc."""
    layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(layout)
    add_dark_bg(slide, prs)
    # Bandeau haut (or, comme la ref)
    band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(2.2))
    band.fill.solid()
    band.fill.fore_color.rgb = GOLD
    set_shape_no_line(band)
    # Titre
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.7), Inches(8.8), Inches(1.2))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = WHITE
    # Sous-titre
    if subtitle:
        st = slide.shapes.add_textbox(Inches(0.6), Inches(2.6), Inches(8.8), Inches(1.5))
        lines = subtitle.strip().split("\n")
        for i, line in enumerate(lines):
            p2 = st.text_frame.paragraphs[0] if i == 0 else st.text_frame.add_paragraph()
            p2.text = line
            p2.font.size = Pt(18)
            p2.font.color.rgb = GRAY_LIGHT
    return slide


def add_section_slide(prs, section_number, section_title):
    """Slide de section : fond sombre, numéro or, titre blanc."""
    layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(layout)
    add_dark_bg(slide, prs)
    num = slide.shapes.add_textbox(Inches(0.6), Inches(2.2), Inches(2), Inches(1.2))
    num.text_frame.paragraphs[0].text = str(section_number)
    num.text_frame.paragraphs[0].font.size = Pt(72)
    num.text_frame.paragraphs[0].font.bold = True
    num.text_frame.paragraphs[0].font.color.rgb = GOLD
    tit = slide.shapes.add_textbox(Inches(2.8), Inches(2.5), Inches(6.5), Inches(1.2))
    tit.text_frame.paragraphs[0].text = section_title
    tit.text_frame.paragraphs[0].font.size = Pt(36)
    tit.text_frame.paragraphs[0].font.bold = True
    tit.text_frame.paragraphs[0].font.color.rgb = WHITE
    return slide


def add_content_slide(prs, title, body_points):
    """Slide de contenu : fond sombre, titre or, barre or, corps blanc."""
    layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(layout)
    add_dark_bg(slide, prs)
    left, top = Inches(0.6), Inches(0.45)
    tb = slide.shapes.add_textbox(left, top, Inches(8.8), Inches(0.9))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = GOLD
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, Inches(1.28), Inches(1.2), Pt(4))
    bar.fill.solid()
    bar.fill.fore_color.rgb = GOLD
    set_shape_no_line(bar)
    body_top = Inches(1.55)
    tb2 = slide.shapes.add_textbox(Inches(0.6), body_top, Inches(8.8), Inches(5.5))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    for i, line in enumerate(body_points):
        p2 = tf2.paragraphs[i] if i < len(tf2.paragraphs) else tf2.add_paragraph()
        p2.text = "  •  " + line if not line.strip().startswith("•") else line
        p2.font.size = Pt(18)
        p2.space_after = Pt(14)
        p2.font.color.rgb = TEXT_BODY
    return slide


def add_table_slide(prs, title, headers, rows):
    """Tableau : fond sombre, titre or, en-tête or, lignes alternées sombres."""
    layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(layout)
    add_dark_bg(slide, prs)
    left, top = Inches(0.6), Inches(0.45)
    tb = slide.shapes.add_textbox(left, top, Inches(8.8), Inches(0.7))
    tb.text_frame.paragraphs[0].text = title
    tb.text_frame.paragraphs[0].font.size = Pt(32)
    tb.text_frame.paragraphs[0].font.bold = True
    tb.text_frame.paragraphs[0].font.color.rgb = GOLD
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, Inches(1.12), Inches(1.2), Pt(4))
    bar.fill.solid()
    bar.fill.fore_color.rgb = GOLD
    set_shape_no_line(bar)
    cols, rows_count = len(headers), 1 + len(rows)
    table_width = Inches(8.8)
    row_height = Inches(0.5)
    table_height = row_height * rows_count
    table = slide.shapes.add_table(rows_count, cols, Inches(0.6), Inches(1.35), table_width, table_height).table
    for c, h in enumerate(headers):
        cell = table.cell(0, c)
        cell.text = h
        cell.text_frame.paragraphs[0].font.bold = True
        cell.text_frame.paragraphs[0].font.size = Pt(13)
        cell.fill.solid()
        cell.fill.fore_color.rgb = GOLD
        cell.text_frame.paragraphs[0].font.color.rgb = BG_DARK
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            if c < cols:
                cell = table.cell(r + 1, c)
                cell.text = str(val)[:90]
                cell.text_frame.paragraphs[0].font.size = Pt(14)
                cell.fill.solid()
                cell.fill.fore_color.rgb = CARD_DARK if r % 2 == 1 else RGBColor(45, 45, 70)
                cell.text_frame.paragraphs[0].font.color.rgb = WHITE
    return slide


def draw_simple_sequence(slide):
    """Schéma de séquence : fond sombre, blocs CARD_DARK bordure or."""
    actors = ["Utilisateur", "Angular", "Supabase", "API Django"]
    box_w, box_h = Inches(1.5), Inches(0.5)
    top = Inches(1.9)
    for i, name in enumerate(actors):
        left = Inches(0.5 + i * 2.25)
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, box_w, box_h)
        shape.text = name
        shape.text_frame.paragraphs[0].font.size = Pt(12)
        shape.text_frame.paragraphs[0].font.bold = True
        shape.fill.solid()
        shape.fill.fore_color.rgb = CARD_DARK
        shape.line.color.rgb = GOLD
        shape.text_frame.paragraphs[0].font.color.rgb = WHITE
    for i in range(len(actors)):
        x = Inches(1.25 + i * 2.25)
        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, Inches(2.5), Inches(0.02), Inches(2.6))
        line.fill.solid()
        line.fill.fore_color.rgb = GRAY_MID
        set_shape_no_line(line)
    msg_top = Inches(2.75)
    messages = [
        (1, 2, "email / mdp"),
        (2, 3, "signInWithPassword()"),
        (3, 2, "JWT"),
        (2, 4, "GET /api/MediaItems/ + Bearer"),
        (4, 2, "200 + JSON"),
    ]
    for a1, a2, label in messages:
        x1 = Inches(1.25 + (a1 - 1) * 2.25)
        x2 = Inches(1.25 + (a2 - 1) * 2.25)
        arrow = slide.shapes.add_shape(
            MSO_SHAPE.RIGHT_ARROW if x2 > x1 else MSO_SHAPE.LEFT_ARROW,
            min(x1, x2), msg_top, max(abs(x2 - x1) - 0.15, 0.3), Inches(0.28)
        )
        arrow.text = label
        arrow.text_frame.paragraphs[0].font.size = Pt(10)
        arrow.fill.solid()
        arrow.fill.fore_color.rgb = GOLD
        set_shape_no_line(arrow)
        msg_top += Inches(0.52)


def draw_use_case_simple(slide):
    """Use cases : fond sombre, blocs CARD_DARK, ovales or."""
    sys = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.7), Inches(1.3), Inches(5.6), Inches(4))
    sys.text_frame.paragraphs[0].text = "MediaJoa"
    sys.text_frame.paragraphs[0].font.size = Pt(16)
    sys.text_frame.paragraphs[0].font.bold = True
    sys.fill.solid()
    sys.fill.fore_color.rgb = CARD_DARK
    sys.line.color.rgb = GOLD
    sys.text_frame.paragraphs[0].font.color.rgb = WHITE
    cases = [
        (1.4, 2.1, "S'authentifier"),
        (1.4, 3.3, "Consulter le catalogue"),
        (1.4, 4.5, "Se déconnecter"),
    ]
    for x, y, t in cases:
        ell = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(2.3), Inches(0.75))
        ell.text = t
        ell.text_frame.paragraphs[0].font.size = Pt(13)
        ell.text_frame.paragraphs[0].font.bold = True
        ell.fill.solid()
        ell.fill.fore_color.rgb = GOLD
        ell.text_frame.paragraphs[0].font.color.rgb = BG_DARK
        set_shape_no_line(ell)
    for x, y, _ in cases:
        conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(7.4), Inches(3.2), Inches(x + 1.15), Inches(y + 0.38))
        conn.line.color.rgb = GRAY_MID
    slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(7.3), Inches(2.2), Inches(1.2), Inches(1.4))
    actor = slide.shapes.add_textbox(Inches(7.35), Inches(2.55), Inches(1.1), Inches(0.5))
    actor.text_frame.paragraphs[0].text = "Utilisateur"
    actor.text_frame.paragraphs[0].font.size = Pt(14)
    actor.text_frame.paragraphs[0].font.bold = True
    actor.text_frame.paragraphs[0].font.color.rgb = WHITE


def draw_deployment_simple(slide):
    """Diagramme déploiement : fond sombre, blocs CARD_DARK bordure colorée."""
    boxes = [
        (0.5, 1.3, 2.3, 1.05, "Navigateur\n(Utilisateur)", GOLD),
        (3.1, 1.3, 2.3, 1.05, "Angular\n(Frontend)", GOLD),
        (5.7, 1.3, 2.1, 1.05, "Supabase\n(Auth)", TEAL),
        (3.1, 2.9, 2.3, 1.05, "API Django\n(Backend)", GOLD),
        (3.1, 4.3, 2.3, 0.85, "SQLite\n(Données)", GRAY_MID),
    ]
    for x, y, w, h, text, color in boxes:
        sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.text = text
        sh.text_frame.paragraphs[0].font.size = Pt(13)
        sh.text_frame.paragraphs[0].font.bold = True
        sh.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
        sh.fill.solid()
        sh.fill.fore_color.rgb = CARD_DARK
        sh.line.color.rgb = color
        sh.text_frame.paragraphs[0].font.color.rgb = WHITE if color != GRAY_MID else GRAY_LIGHT
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.4), Inches(9), Inches(0.7))
    tb.text_frame.paragraphs[0].text = "8. Diagramme d'utilisation – Architecture MediaJoa"
    tb.text_frame.paragraphs[0].font.size = Pt(26)
    tb.text_frame.paragraphs[0].font.bold = True
    tb.text_frame.paragraphs[0].font.color.rgb = GOLD
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(1.02), Inches(1.2), Pt(4))
    bar.fill.solid()
    bar.fill.fore_color.rgb = GOLD
    set_shape_no_line(bar)


def add_diagram_title(slide, prs, title_text):
    """Ajoute fond sombre + titre or + barre or sur une slide de diagramme."""
    add_dark_bg(slide, prs)
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.35), Inches(9), Inches(0.7))
    tb.text_frame.paragraphs[0].text = title_text
    tb.text_frame.paragraphs[0].font.size = Pt(26)
    tb.text_frame.paragraphs[0].font.bold = True
    tb.text_frame.paragraphs[0].font.color.rgb = GOLD
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.98), Inches(1.2), Pt(4))
    bar.fill.solid()
    bar.fill.fore_color.rgb = GOLD
    set_shape_no_line(bar)


def add_tech_cards_slide(prs):
    """Slide Choix des technologies : fond sombre, cartes CARD_DARK bordure colorée, liens."""
    layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(layout)
    add_dark_bg(slide, prs)
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(8.8), Inches(0.65))
    tb.text_frame.paragraphs[0].text = "2. Choix des technologies"
    tb.text_frame.paragraphs[0].font.size = Pt(32)
    tb.text_frame.paragraphs[0].font.bold = True
    tb.text_frame.paragraphs[0].font.color.rgb = GOLD
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.02), Inches(1.2), Pt(4))
    bar.fill.solid()
    bar.fill.fore_color.rgb = GOLD
    set_shape_no_line(bar)
    cards = [
        (0.6, 1.4, 4.2, 2.0, "Angular", "SPA · Frontend\nport 4200", "https://angular.io", GOLD),
        (5.0, 1.4, 4.2, 2.0, "Django REST", "API REST · Backend\nport 8001", "https://www.djangoproject.com", RGBColor(46, 204, 113)),
        (0.6, 3.6, 4.2, 2.0, "Supabase", "Auth · email/mdp · JWT", "https://supabase.com", TEAL),
        (5.0, 3.6, 4.2, 2.0, "SQLite", "Base de données\nmédias (Django)", "https://www.sqlite.org", GRAY_MID),
    ]
    for left, top, w, h, title, subtitle, url, border_color in cards:
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_DARK
        card.line.color.rgb = border_color
        card.line.width = Pt(2.5)
        try:
            card.click_action.hyperlink.address = url
        except Exception:
            pass
        tit_box = slide.shapes.add_textbox(Inches(left + 0.15), Inches(top + 0.2), Inches(w - 0.3), Inches(0.5))
        tit_box.text_frame.paragraphs[0].text = title
        tit_box.text_frame.paragraphs[0].font.size = Pt(20)
        tit_box.text_frame.paragraphs[0].font.bold = True
        tit_box.text_frame.paragraphs[0].font.color.rgb = border_color
        st_box = slide.shapes.add_textbox(Inches(left + 0.15), Inches(top + 0.75), Inches(w - 0.3), Inches(1.1))
        st_box.text_frame.word_wrap = True
        for i, line in enumerate(subtitle.split("\n")):
            p = st_box.text_frame.paragraphs[i] if i < len(st_box.text_frame.paragraphs) else st_box.text_frame.add_paragraph()
            p.text = line
            p.font.size = Pt(13)
            p.font.color.rgb = GRAY_LIGHT
            p.space_after = Pt(2)
        short_url = url.replace("https://", "").replace("http://", "").split("/")[0]
        link_box = slide.shapes.add_textbox(Inches(left + 0.15), Inches(top + h - 0.45), Inches(w - 0.3), Inches(0.35))
        p = link_box.text_frame.paragraphs[0]
        p.text = "🔗 " + short_url
        if p.runs:
            r = p.runs[0]
            r.font.size = Pt(11)
            r.font.color.rgb = TEAL
            r.font.underline = True
            try:
                r.hyperlink.address = url
            except Exception:
                pass
    note = slide.shapes.add_textbox(Inches(0.6), Inches(5.85), Inches(8.8), Inches(0.5))
    note.text_frame.paragraphs[0].text = "Chaque carte est cliquable pour ouvrir le site officiel."
    note.text_frame.paragraphs[0].font.size = Pt(11)
    note.text_frame.paragraphs[0].font.color.rgb = GRAY_MID
    return slide


def main():
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # 1. Titre
    add_title_slide(prs, "MediaJoa", "Rapport de projet – Catalogue de médias\nXavier Agogué · Master")

    # 2. Sommaire (visuel)
    add_content_slide(prs, "Sommaire", [
        "Contexte du projet",
        "Choix des technologies",
        "Problématique Azure et changement d'architecture",
        "Tableau comparatif des technologies",
        "Refonte de l'authentification",
        "Diagramme de séquence",
        "Diagramme de cas d'utilisation",
        "Diagramme d'utilisation",
        "Démo",
        "Conclusion",
    ])

    # 3. Section + Contexte
    add_section_slide(prs, "1", "Contexte du projet")
    add_content_slide(prs, "1. Contexte du projet", [
        "Projet dans le cadre du cours Architectures logicielles et cloud (CFA INSTA).",
        "Objectifs : backend API REST, frontend, authentification via un service externe, au moins deux services.",
        "Domaine retenu : catalogue de médias (vidéos et ebooks).",
        "Utilisateurs authentifiés consultent la liste des contenus (titre, type, description).",
    ])

    # 4. Section + Choix tech (cartes avec liens)
    add_section_slide(prs, "2", "Choix des technologies")
    add_tech_cards_slide(prs)

    # 5. Section + Problème Azure
    add_section_slide(prs, "3", "Problématique Azure et changement d'architecture")
    add_content_slide(prs, "3. Problématique Azure et changement d'architecture", [
        "Première version : Microsoft Entra ID (Azure AD) + API ASP.NET Core.",
        "Problèmes : comptes personnels (@gmail.com) non autorisés (tenant « Mon organisation uniquement »), configuration lourde (redirections, scopes, MSAL).",
        "Décision : abandon Azure AD et .NET ; passage à Supabase (auth) + Django (API).",
        "Refonte des classes d'authentification et du flux côté front et back.",
    ])

    # 6. Tableau comparatif
    add_section_slide(prs, "4", "Tableau comparatif des technologies")
    add_table_slide(prs, "4. Tableau comparatif des technologies",
        ["Critère", "Azure AD + .NET", "Supabase + Django"],
        [
            ["Auth", "Entra ID (OAuth2/OIDC)", "Supabase Auth (email/mdp, JWT)"],
            ["Backend", "ASP.NET Core (C#)", "Django REST Framework (Python)"],
            ["Utilisateurs", "Comptes Microsoft / annuaire", "Tout email (inscription libre)"],
            ["Complexité", "Élevée", "Plus faible"],
        ])

    # 7. Refonte auth
    add_section_slide(prs, "5", "Refonte de l'authentification")
    add_content_slide(prs, "5. Refonte authentification et changement de service", [
        "Frontend : client Supabase, formulaire email/mot de passe, JWT envoyé en Bearer à l'API.",
        "Backend Django : classe SupabaseJWTAuthentication – vérification du JWT via JWKS Supabase.",
        "Service d'authentification exigé par le sujet = Supabase (à la place de Microsoft Entra ID).",
    ])

    # 8. Diagramme de séquence
    add_section_slide(prs, "6", "Diagramme de séquence")
    layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(layout)
    add_diagram_title(slide, prs, "6. Diagramme de séquence – Connexion et accès au catalogue")
    draw_simple_sequence(slide)

    # 9. Use cases
    add_section_slide(prs, "7", "Diagramme de cas d'utilisation")
    layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(layout)
    add_diagram_title(slide, prs, "7. Diagramme de cas d'utilisation")
    draw_use_case_simple(slide)

    # 10. Diagramme d'utilisation
    add_section_slide(prs, "8", "Diagramme d'utilisation")
    layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(layout)
    add_dark_bg(slide, prs)
    draw_deployment_simple(slide)

    # 11. Démo
    add_section_slide(prs, "9", "Démo")
    add_content_slide(prs, "9. Démo", [
        "Ouvrir l'application (http://localhost:4200).",
        "Écran de connexion : formulaire email / mot de passe.",
        "Saisir les identifiants d'un utilisateur Supabase.",
        "Après connexion : affichage du catalogue (Film 1, Ebook 1, etc.).",
        "Bouton « Se déconnecter » : retour à l'écran de connexion.",
    ])

    # 12. Conclusion
    add_section_slide(prs, "10", "Conclusion")
    add_content_slide(prs, "10. Conclusion", [
        "MediaJoa : architecture Angular + Supabase + Django opérationnelle.",
        "Changement Azure → Supabase pour simplifier l'auth et permettre tout type de compte.",
        "Objectifs du cours atteints : API REST, auth via service externe, deux services (Supabase + API Django).",
        "Pistes : déploiement (Render, Vercel), recherche/filtres, PostgreSQL.",
    ])

    prs.save(OUTPUT_PATH)
    print(f"Présentation enregistrée : {OUTPUT_PATH}")

if __name__ == "__main__":
    main()
