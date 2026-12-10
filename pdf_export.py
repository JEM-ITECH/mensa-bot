"""
pdf_export.py – Wochenplan als PDF exportieren

Erstellt eine übersichtliche PDF-Datei mit dem Speiseplan
der aktuellen oder nächsten Woche für einen Standort.
"""

import os
import tempfile
from datetime import date, timedelta

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable,
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT

import mensa_api
import filters
from formatting import PRICE_ROLES
from i18n import get_list, t

# ── Farben ────────────────────────────────────────────────────

COLOR_PRIMARY = colors.HexColor("#1a73e8")
COLOR_HEADER_BG = colors.HexColor("#e8f0fe")
COLOR_LIGHT_BG = colors.HexColor("#f8f9fa")
COLOR_WHITE = colors.white
COLOR_TEXT = colors.HexColor("#202124")
COLOR_GRAY = colors.HexColor("#5f6368")
COLOR_LINE = colors.HexColor("#dadce0")

# ── Styles ────────────────────────────────────────────────────

def _build_styles():
    """Paragraph-Styles für die PDF erstellen."""
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        "PDFTitle",
        parent=styles["Title"],
        fontSize=18,
        textColor=COLOR_PRIMARY,
        spaceAfter=4 * mm,
        alignment=TA_CENTER,
    ))

    styles.add(ParagraphStyle(
        "PDFSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=COLOR_GRAY,
        alignment=TA_CENTER,
        spaceAfter=6 * mm,
    ))

    styles.add(ParagraphStyle(
        "DayHeader",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=COLOR_PRIMARY,
        spaceBefore=4 * mm,
        spaceAfter=2 * mm,
    ))

    styles.add(ParagraphStyle(
        "MealName",
        parent=styles["Normal"],
        fontSize=9,
        textColor=COLOR_TEXT,
        leading=12,
    ))

    styles.add(ParagraphStyle(
        "MealInfo",
        parent=styles["Normal"],
        fontSize=8,
        textColor=COLOR_GRAY,
        leading=10,
    ))

    styles.add(ParagraphStyle(
        "Footer",
        parent=styles["Normal"],
        fontSize=7,
        textColor=COLOR_GRAY,
        alignment=TA_CENTER,
    ))

    return styles


def _format_price(price) -> str:
    """Preis als String, z.B. '3,50 €'."""
    if price is None:
        return "—"
    return f"{price:.2f} €".replace(".", ",")


def _get_diet_emoji(icons: list) -> str:
    """Ernährungsform-Symbol aus den Flags extrahieren."""
    icon_set = set(icons)
    if "V" in icon_set:
        return "🌱"  # Vegan
    if "R" in icon_set:
        return "🥚"  # Vegetarisch
    if "F" in icon_set or "MSC" in icon_set:
        return "🐟"  # Fisch
    return ""


def _get_category_name(meal: dict, lang: str = "de") -> str:
    """Kategorie des Gerichts als String."""
    raw = meal.get("raw_category", "main")
    cat_map_de = {"soup": "Suppe", "main": "Hauptgericht", "side": "Beilage",
                  "salad": "Salat", "dessert": "Dessert"}
    cat_map_en = {"soup": "Soup", "main": "Main course", "side": "Side dish",
                  "salad": "Salad", "dessert": "Dessert"}
    cat_map = cat_map_de if lang == "de" else cat_map_en
    if raw == "main":
        counter = meal.get("main_counter", 1)
        base = "Essen" if lang == "de" else "Meal"
        return f"{base} {counter}"
    return cat_map.get(raw, raw.capitalize())


def _get_week_dates(ref_date: date | None = None) -> list[date]:
    """Mo–Fr der aktuellen oder nächsten Woche ermitteln."""
    if ref_date is None:
        ref_date = date.today()

    # Wenn Samstag oder Sonntag → nächste Woche
    weekday = ref_date.weekday()
    if weekday >= 5:
        days_to_monday = 7 - weekday
        monday = ref_date + timedelta(days=days_to_monday)
    else:
        monday = ref_date - timedelta(days=weekday)

    return [monday + timedelta(days=i) for i in range(5)]


def generate_week_pdf(location: str = mensa_api.DEFAULT_LOCATION,
                      lang: str = "de",
                      ref_date: date | None = None,
                      price_role: str | None = None,
                      filter_settings: dict | None = None,
                      favorite_names: set | None = None) -> str | None:
    """
    Erstellt eine PDF mit dem Wochenplan und gibt den Dateipfad zurück.
    Gibt None zurück bei Fehler oder wenn keine Daten verfügbar.
    """
    week_dates = _get_week_dates(ref_date)
    all_data = mensa_api.get_all_meals(location)

    if all_data is None:
        return None

    # Prüfen ob mindestens ein Tag Daten hat
    has_data = any(all_data.get(d) for d in week_dates)
    if not has_data:
        return None

    styles = _build_styles()

    # Temporäre Datei erstellen
    fd, filepath = tempfile.mkstemp(suffix=".pdf", prefix="wochenplan_")
    os.close(fd)

    doc = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        topMargin=15 * mm,
        bottomMargin=15 * mm,
        leftMargin=15 * mm,
        rightMargin=15 * mm,
    )

    elements = []
    weekdays = get_list("weekdays", lang)
    location_name = mensa_api.LOCATIONS.get(location, location)

    # ── Titel ──
    if lang == "de":
        title = f"Wochenplan – {location_name}"
    else:
        title = f"Weekly Menu – {location_name}"

    date_range = f"{week_dates[0].strftime('%d.%m.%Y')} – {week_dates[-1].strftime('%d.%m.%Y')}"

    elements.append(Paragraph(title, styles["PDFTitle"]))
    elements.append(Paragraph(date_range, styles["PDFSubtitle"]))
    elements.append(HRFlowable(
        width="100%", thickness=1, color=COLOR_LINE, spaceAfter=4 * mm,
    ))

    # Filter-Hinweis anzeigen, falls aktiv
    if filter_settings and filters.is_active(filter_settings):
        filter_desc = filters.describe(filter_settings, lang)
        filter_label = "Filter" if lang == "de" else "Filter"
        elements.append(Paragraph(
            f"⚙️ {filter_label}: {filter_desc}", styles["MealInfo"]
        ))
        elements.append(Spacer(1, 3 * mm))

    no_data = "Keine Daten verfügbar" if lang == "de" else "No data available"
    is_location_simple = location in mensa_api.LOCATIONS_WITHOUT_DETAILS

    # ── Tages-Tabellen ──
    for day_date in week_dates:
        weekday_name = weekdays[day_date.weekday()]
        date_str = day_date.strftime("%d.%m.%Y")
        elements.append(Paragraph(f"📅 {weekday_name}, {date_str}", styles["DayHeader"]))

        meals = all_data.get(day_date, [])
        # Filter anwenden falls aktiv
        if meals and filter_settings and filters.is_active(filter_settings):
            meals = filters.apply_filters(meals, filter_settings)
        if not meals:
            elements.append(Paragraph(f"<i>{no_data}</i>", styles["MealInfo"]))
            elements.append(Spacer(1, 3 * mm))
            continue

        # Tabelle aufbauen
        if is_location_simple:
            # Ohne Details: nur Name und Kategorie
            header = [
                Paragraph("<b>Kategorie</b>" if lang == "de" else "<b>Category</b>", styles["MealInfo"]),
                Paragraph("<b>Gericht</b>" if lang == "de" else "<b>Dish</b>", styles["MealInfo"]),
            ]
            table_data = [header]
            for meal in meals:
                name = meal.get("name", "") if lang == "de" else meal.get("name_en", meal.get("name", ""))
                raw_name = meal.get("name", "")
                is_fav = favorite_names and raw_name in favorite_names
                if is_fav:
                    name = f"⭐ <b>{name}</b>"
                cat = _get_category_name(meal, lang)
                table_data.append([
                    Paragraph(cat, styles["MealInfo"]),
                    Paragraph(name, styles["MealName"]),
                ])
            col_widths = [30 * mm, 140 * mm]
        else:
            # Mit Details: Kategorie, Name, Infos, Preis
            # Dynamische Spaltenüberschrift je nach Preisgruppe
            if price_role and price_role in PRICE_ROLES:
                role_info = PRICE_ROLES[price_role]
                role_label = t(f"role_{price_role}", lang)
                price_header = f"<b>{role_info['emoji']} {role_label}</b>"
                price_key = role_info["key"]
            else:
                price_header = "<b>🎓 Preis</b>" if lang == "de" else "<b>🎓 Price</b>"
                price_key = "students"

            header = [
                Paragraph("<b>Kategorie</b>" if lang == "de" else "<b>Category</b>", styles["MealInfo"]),
                Paragraph("<b>Gericht</b>" if lang == "de" else "<b>Dish</b>", styles["MealInfo"]),
                Paragraph("<b>Info</b>", styles["MealInfo"]),
                Paragraph(price_header, styles["MealInfo"]),
            ]
            table_data = [header]
            for meal in meals:
                name = meal.get("name", "") if lang == "de" else meal.get("name_en", meal.get("name", ""))
                raw_name = meal.get("name", "")
                is_fav = favorite_names and raw_name in favorite_names
                if is_fav:
                    name = f"⭐ <b>{name}</b>"
                cat = _get_category_name(meal, lang)
                diet_emoji = _get_diet_emoji(meal.get("icons", []))
                kcal_str = f"🔥 {meal['kcal']:.0f} kcal" if meal.get("kcal") else ""
                info = f"{diet_emoji}  {kcal_str}".strip()
                price = _format_price(meal.get("prices", {}).get(price_key))

                table_data.append([
                    Paragraph(cat, styles["MealInfo"]),
                    Paragraph(name, styles["MealName"]),
                    Paragraph(info, styles["MealInfo"]),
                    Paragraph(price, styles["MealInfo"]),
                ])
            col_widths = [28 * mm, 95 * mm, 28 * mm, 22 * mm]

        table = Table(table_data, colWidths=col_widths, repeatRows=1)
        table.setStyle(TableStyle([
            # Header
            ("BACKGROUND", (0, 0), (-1, 0), COLOR_HEADER_BG),
            ("TEXTCOLOR", (0, 0), (-1, 0), COLOR_PRIMARY),
            # Zebrastreifen
            ("BACKGROUND", (0, 1), (-1, -1), COLOR_WHITE),
            *[
                ("BACKGROUND", (0, i), (-1, i), COLOR_LIGHT_BG)
                for i in range(2, len(table_data), 2)
            ],
            # Linien
            ("LINEBELOW", (0, 0), (-1, 0), 0.5, COLOR_PRIMARY),
            ("LINEBELOW", (0, 1), (-1, -2), 0.25, COLOR_LINE),
            ("LINEBELOW", (0, -1), (-1, -1), 0.5, COLOR_LINE),
            # Abstände
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))

        elements.append(table)
        elements.append(Spacer(1, 3 * mm))

    # ── Footer ──
    elements.append(Spacer(1, 6 * mm))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=COLOR_LINE, spaceAfter=2 * mm))
    if lang == "de":
        footer_text = f"Erstellt vom THI MensaBot · Daten: api.neuland.app · {date.today().strftime('%d.%m.%Y')}"
    else:
        footer_text = f"Generated by THI MensaBot · Data: api.neuland.app · {date.today().strftime('%d.%m.%Y')}"
    elements.append(Paragraph(footer_text, styles["Footer"]))

    try:
        doc.build(elements)
        return filepath
    except Exception:
        # Aufräumen bei Fehler
        if os.path.exists(filepath):
            os.remove(filepath)
        return None
