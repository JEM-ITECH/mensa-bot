"""
formatting.py – Formatierung der Bot-Nachrichten

Wandelt API-Daten in HTML-formatierte Telegram-Nachrichten um.
Unterstützt Deutsch und Englisch über das i18n-Modul.
"""

import html
from datetime import date

import filters
import mensa_api
from i18n import t, get_dict, get_list

CATEGORY_MAP = {
    "soup": "cat_soup",
    "main": "cat_main",
    "side": "cat_side",
    "salad": "cat_salad",
    "dessert": "cat_dessert",
}


def _get_meal_name(meal: dict, lang: str = "de") -> str:
    """Gerichtname in der gewählten Sprache."""
    if lang == "en" and meal.get("name_en"):
        return meal["name_en"]
    return meal.get("name", t("unknown_dish", lang))


def _get_category(meal: dict, lang: str = "de") -> str:
    """Kategorie in der gewählten Sprache."""
    raw = meal.get("raw_category", "main")
    if raw == "main":
        return t("cat_meal", lang, n=meal.get("main_counter", 1))
    i18n_key = CATEGORY_MAP.get(raw)
    if i18n_key:
        return t(i18n_key, lang)
    return raw.capitalize()


def format_price(price) -> str:
    """Preis formatieren, z.B. '3,50 €' oder '—'."""
    if price is None:
        return "—"
    return f"{price:.2f} €".replace(".", ",")


# ── Preisrollen ───────────────────────────────────────────────

PRICE_ROLES = {
    "student":  {"key": "students",  "emoji": "🎓"},
    "employee": {"key": "employees", "emoji": "👔"},
    "guest":    {"key": "guests",    "emoji": "🧑"},
}

DEFAULT_PRICE_ROLE = None  # None = alle Preise anzeigen


def format_price_line(prices: dict, price_role: str | None = None) -> str:
    """Preiszeile formatieren – eine Rolle oder alle drei."""
    if price_role and price_role in PRICE_ROLES:
        role = PRICE_ROLES[price_role]
        price = format_price(prices.get(role["key"]))
        return f"  {role['emoji']} {price}"
    # Alle Preise
    student_price = format_price(prices.get("students"))
    employee_price = format_price(prices.get("employees"))
    guest_price = format_price(prices.get("guests"))
    return f"  🎓 {student_price}  |  👔 {employee_price}  |  🧑 {guest_price}"


def get_price_for_role(prices: dict, price_role: str | None = None) -> str:
    """Einzelnen Preis für eine Rolle als String zurückgeben (für Suche etc.)."""
    if price_role and price_role in PRICE_ROLES:
        return format_price(prices.get(PRICE_ROLES[price_role]["key"]))
    return format_price(prices.get("students"))


def format_meals(meals: list, query_date: date, location: str, settings: dict,
                 hidden: int = 0, filters_ignored: bool = False, lang: str = "de",
                 price_role: str | None = None,
                 favorite_names: set | None = None) -> str:
    """Gerichtliste als Telegram-Nachricht formatieren."""
    weekdays = get_list("weekdays", lang)
    weekday_name = weekdays[query_date.weekday()]
    date_str = query_date.strftime("%d.%m.%Y")

    text = t("menu_header", lang, weekday=weekday_name, date=date_str) + "\n"
    text += f"📍 {mensa_api.LOCATIONS[location]}\n"
    if filters_ignored:
        if filters.is_active(settings):
            text += t("filter_not_possible", lang) + "\n"
    elif filters.is_active(settings):
        text += t("filter_active", lang, desc=filters.describe(settings, lang)) + "\n"
    text += "━" * 30 + "\n\n"

    allergen_names = get_dict("allergen_names", lang)
    additive_names = get_dict("additive_names", lang)

    for meal in meals:
        name = html.escape(_get_meal_name(meal, lang), quote=False)
        raw_name = meal.get("name", "")
        category = _get_category(meal, lang)
        prices = meal.get("prices", {})
        is_fav = favorite_names and raw_name in favorite_names

        if category:
            text += f"<b>📌 {category}</b>\n"

        if is_fav:
            text += f"  ⭐ <b>{name}</b>\n"
        else:
            text += f"  {name}\n"

        info = []
        diet = filters.get_diet(meal)
        if diet:
            emoji = filters.DIET_EMOJIS.get(diet, "")
            label = filters.get_diet_label(diet, lang)
            info.append(f"{emoji} {label}")
        if meal.get("kcal"):
            info.append(f"🔥 {meal['kcal']:.0f} kcal")
        if info:
            text += "  " + "  ·  ".join(info) + "\n"

        text += format_price_line(prices, price_role) + "\n"

        notes = meal.get("notes", [])
        allergens = [allergen_names[n] for n in notes if n in allergen_names]
        additives = [additive_names[n] for n in notes if n in additive_names]
        if allergens:
            text += f"  <i>{t('allergens_label', lang)}: {', '.join(allergens)}</i>\n"
        if additives:
            text += f"  <i>{t('additives_label', lang)}: {', '.join(additives)}</i>\n"

        text += "\n"

    if hidden:
        text += t("meals_hidden", lang, count=hidden)

    return text.strip()


def format_all_filtered(query_date: date, location: str, settings: dict,
                        hidden: int, lang: str = "de") -> str:
    """Nachricht wenn alle Gerichte herausgefiltert wurden."""
    weekdays = get_list("weekdays", lang)
    weekday_name = weekdays[query_date.weekday()]
    date_str = query_date.strftime("%d.%m.%Y")

    return (
        t("all_filtered_title", lang) + "\n"
        f"für {weekday_name}, {date_str}\n" if lang == "de" else
        t("all_filtered_title", lang) + "\n"
        f"for {weekday_name}, {date_str}\n"
    ) + (
        f"📍 {mensa_api.LOCATIONS[location]}\n\n"
        f"{t('filter_active', lang, desc=filters.describe(settings, lang))}\n\n"
        f"{t('all_filtered_body', lang, count=hidden)}"
    )


def format_location_menu(location: str, lang: str = "de") -> str:
    """Text für die Standort-Auswahl."""
    text = (
        t("location_title", lang) + "\n\n"
        + t("location_current", lang, name=mensa_api.LOCATIONS[location]) + "\n"
    )
    if location in mensa_api.LOCATIONS_WITHOUT_DETAILS:
        text += t("location_no_filter", lang) + "\n"
    return text


def format_search_help(lang: str = "de") -> str:
    """Erklärt den /suche-Befehl."""
    return t("search_title", lang) + "\n\n" + t("search_help", lang)


def format_search_results(term: str, results: list, location: str,
                          settings: dict, use_filters: bool, lang: str = "de",
                          price_role: str | None = None,
                          favorite_names: set | None = None) -> str:
    """Suchtreffer formatieren."""
    max_results = 15
    weekdays = get_list("weekdays", lang)

    text = t("search_results_title", lang, term=html.escape(term)) + "\n"
    text += f"📍 {mensa_api.LOCATIONS[location]}\n"
    if use_filters and filters.is_active(settings):
        text += t("filter_active", lang, desc=filters.describe(settings, lang)) + "\n"
    text += "\n"

    if not results:
        text += t("search_no_results", lang)
        return text

    for day, meal in results[:max_results]:
        weekday_short = weekdays[day.weekday()][:3] if lang == "en" else weekdays[day.weekday()][:2]
        price = get_price_for_role(meal["prices"], price_role)
        name = html.escape(_get_meal_name(meal, lang), quote=False)
        raw_name = meal.get("name", "")
        is_fav = favorite_names and raw_name in favorite_names
        fav_mark = "⭐ " if is_fav else ""
        text += f"📅 <b>{weekday_short} {day.strftime('%d.%m.')}</b> – {fav_mark}{name} ({price})\n"

    if len(results) > max_results:
        text += "\n" + t("search_more", lang, count=len(results) - max_results)

    return text


def format_filter_menu(settings: dict, lang: str = "de") -> str:
    """Text für das Filter-Menü."""
    return (
        t("filter_menu_title", lang) + "\n\n"
        + t("filter_menu_active", lang, desc=filters.describe(settings, lang)) + "\n\n"
        + t("filter_menu_choose", lang)
    )


def format_no_meals(query_date: date, location: str, lang: str = "de") -> str:
    """Nachricht wenn keine Gerichte verfügbar sind."""
    weekdays = get_list("weekdays", lang)
    weekday_name = weekdays[query_date.weekday()]
    date_str = query_date.strftime("%d.%m.%Y")

    text = t("no_meals_title", lang) + "\n"
    if lang == "de":
        text += f"für {weekday_name}, {date_str}\n"
    else:
        text += f"for {weekday_name}, {date_str}\n"
    text += f"📍 {mensa_api.LOCATIONS[location]}\n\n"

    if query_date.weekday() >= 5:
        text += t("no_meals_weekend", lang)
    elif location in mensa_api.LOCATIONS_WITHOUT_DETAILS:
        text += t("no_meals_no_details", lang)
    else:
        text += t("no_meals_unknown", lang)

    return text


def format_error(lang: str = "de") -> str:
    """Fehlermeldung bei API-Problemen."""
    return t("error_title", lang) + "\n\n" + t("error_body", lang)


def format_welcome(lang: str = "de") -> str:
    """Willkommensnachricht beim /start-Befehl."""
    return t("welcome_title", lang) + "\n\n" + t("welcome_body", lang)
