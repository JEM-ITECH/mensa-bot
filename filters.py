"""
filters.py – Filter für den Speiseplan

Drei Filterarten plus Preisfilter:
1. Ernährungsform (vegan, vegetarisch, Fleisch, Fisch)
2. Kalorien-Obergrenze
3. Unverträglichkeiten (Allergene ausblenden)
4. Preis-Obergrenze (Studierendenpreis)
"""

from i18n import t, get_dict

# ── Ernährungsform ────────────────────────────────────────────

MEAT_FLAGS = {"G", "S", "R", "W", "L"}

DIETS = {
    "vegan": ("Vegan", "🌱"),
    "vegetarisch": ("Vegetarisch", "🥕"),
    "fleisch": ("Mit Fleisch", "🍖"),
    "fisch": ("Fisch", "🐟"),
}

DIET_I18N_KEYS = {
    "vegan": "diet_vegan",
    "vegetarisch": "diet_vegetarisch",
    "fleisch": "diet_fleisch",
    "fisch": "diet_fisch",
}

DIET_EMOJIS = {
    "vegan": "🌱",
    "vegetarisch": "🥕",
    "fleisch": "🍖",
    "fisch": "🐟",
}


def get_diet_label(key: str, lang: str = "de") -> str:
    """Übersetzte Bezeichnung für eine Ernährungsform."""
    return t(DIET_I18N_KEYS.get(key, key), lang)


def get_diet(meal: dict) -> str | None:
    """Bestimmt die Ernährungsform anhand der Kennzeichnungen."""
    icons = set(meal.get("icons", []))
    if "veg" in icons:
        return "vegan"
    if "V" in icons:
        return "vegetarisch"
    if icons & MEAT_FLAGS:
        return "fleisch"
    if "F" in icons:
        return "fisch"
    return None


def matches_diet(meal: dict, diet: str) -> bool:
    """Prüft, ob ein Gericht zur gewählten Ernährungsform passt."""
    meal_diet = get_diet(meal)
    if diet == "vegetarisch":
        return meal_diet in ("vegan", "vegetarisch")
    return meal_diet == diet


# ── Kalorien ──────────────────────────────────────────────────

KCAL_LIMITS = [500, 700, 900]

# ── Preis ─────────────────────────────────────────────────────

PRICE_LIMITS = [2, 3, 4, 5]

# ── Unverträglichkeiten ───────────────────────────────────────

INTOLERANCES = {
    "gluten": ("Gluten", {"Wz", "Ro", "Ge", "Hf"}),
    "laktose": ("Laktose", {"Mi"}),
    "ei": ("Ei", {"Ei"}),
    "fisch": ("Fisch", {"Fi"}),
    "krebstiere": ("Krebstiere", {"Kr"}),
    "weichtiere": ("Weichtiere", {"We"}),
    "erdnuss": ("Erdnüsse", {"Er"}),
    "nuesse": ("Schalenfrüchte", {"Man", "Hs", "Wa", "Ka", "Pe", "Pa", "Pi", "Mac"}),
    "soja": ("Soja", {"So"}),
    "sellerie": ("Sellerie", {"Sel"}),
    "senf": ("Senf", {"Sen"}),
    "sesam": ("Sesam", {"Ses"}),
    "sulfite": ("Sulfite", {"Su"}),
    "lupinen": ("Lupinen", {"Lu"}),
}


def get_intolerance_name(key: str, lang: str = "de") -> str:
    """Übersetzte Bezeichnung für eine Unverträglichkeit."""
    names = get_dict("intolerance_names", lang)
    return names.get(key, INTOLERANCES.get(key, (key,))[0])


def contains_intolerance(meal: dict, intolerance: str) -> bool:
    """Prüft, ob ein Gericht ein Allergen der gewählten Unverträglichkeit enthält."""
    _, codes = INTOLERANCES[intolerance]
    return bool(set(meal.get("notes", [])) & codes)


# ── Filter anwenden ───────────────────────────────────────────

def default_settings() -> dict:
    """Standard-Einstellungen (kein Filter aktiv)."""
    return {"diet": None, "max_kcal": None, "max_price": None, "exclude": []}


def is_active(settings: dict) -> bool:
    """Prüft, ob mindestens ein Filter aktiv ist."""
    return bool(settings["diet"] or settings["max_kcal"] or settings.get("max_price") or settings["exclude"])


def apply_filters(meals: list, settings: dict) -> list:
    """Gibt nur Gerichte zurück, die zu allen aktiven Filtern passen."""
    result = []

    for meal in meals:
        if settings["diet"] and not matches_diet(meal, settings["diet"]):
            continue

        if settings["max_kcal"]:
            kcal = meal.get("kcal")
            if kcal is None or kcal > settings["max_kcal"]:
                continue

        if settings.get("max_price"):
            price = meal.get("prices", {}).get("students")
            if price is None or price > settings["max_price"]:
                continue

        if any(contains_intolerance(meal, i) for i in settings["exclude"]):
            continue

        result.append(meal)

    return result


def describe(settings: dict, lang: str = "de") -> str:
    """Beschreibt die aktiven Filter in der gewählten Sprache."""
    parts = []
    if settings["diet"]:
        parts.append(get_diet_label(settings["diet"], lang))
    if settings["max_kcal"]:
        parts.append(t("kcal_up_to", lang, limit=settings["max_kcal"]))
    if settings.get("max_price"):
        price_str = f"max. {settings['max_price']:.2f} €".replace(".", ",") if lang == "de" else f"max. {settings['max_price']:.2f} €"
        parts.append(price_str)
    if settings["exclude"]:
        names = [get_intolerance_name(i, lang) for i in settings["exclude"]]
        parts.append(t("filter_without", lang) + ", ".join(names))
    return " · ".join(parts) if parts else t("filter_none", lang)
