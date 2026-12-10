"""
mensa_api.py – Schnittstelle zur Neuland GraphQL API

Ruft Speisepläne über https://api.neuland.app/graphql ab.
Vier Standorte, In-Memory-Cache (30 Min.), einheitliches Datenformat.
"""

import requests
from datetime import date, datetime, timedelta
import time

API_URL = "https://api.neuland.app/graphql"

LOCATIONS = {
    "IngolstadtMensa": "Mensa Ingolstadt",
    "NeuburgMensa": "Mensa Neuburg",
    "Reimanns": "Reimanns",
    "Canisius": "Canisius",
}
DEFAULT_LOCATION = "IngolstadtMensa"

# Für diese Standorte fehlen Allergene, Kennzeichnungen und Kalorien
LOCATIONS_WITHOUT_DETAILS = {"Reimanns", "Canisius"}

QUERY = """
query ($locations: [LocationInput!]!) {
  food(locations: $locations) {
    foodData {
      timestamp
      meals {
        name { de en }
        category
        prices { student employee guest }
        allergens
        flags
        nutrition { kcal }
      }
    }
    errors { message }
  }
}
"""

_cache = {}
CACHE_DURATION = 1800  # 30 Minuten


def get_meals(query_date: date, location: str = DEFAULT_LOCATION):
    """Speiseplan für ein Datum abrufen. Gibt [] bei leerem Tag, None bei Fehler zurück."""
    if query_date.weekday() >= 5:
        return []

    all_meals = _get_cached_data(location)
    if all_meals is None:
        return None

    return all_meals.get(query_date, [])


def get_all_meals(location: str = DEFAULT_LOCATION) -> dict | None:
    """Alle verfügbaren Tage eines Standorts (für die Suche)."""
    return _get_cached_data(location)


def _get_cached_data(location: str) -> dict | None:
    """Cache prüfen oder neue Daten von der API holen."""
    now = time.time()
    entry = _cache.get(location)

    if entry is not None and (now - entry["timestamp"]) < CACHE_DURATION:
        return entry["data"]

    data = _fetch_from_api(location)
    if data is not None:
        _cache[location] = {"data": data, "timestamp": now}

    return data


def _fetch_from_api(location: str) -> dict | None:
    """GraphQL-Anfrage an die Neuland API senden und Daten umwandeln."""
    try:
        response = requests.post(
            API_URL,
            json={"query": QUERY, "variables": {"locations": [location]}},
            timeout=15,
        )
        response.raise_for_status()

        result = response.json()
        if "errors" in result:
            return None

        food_data = result["data"]["food"]["foodData"]
        meals_by_date = {}

        for day_entry in food_data:
            day_date = _parse_timestamp(day_entry["timestamp"])
            if day_date is None:
                continue

            day_meals = []
            main_counter = 0

            for meal in (day_entry.get("meals") or []):
                if meal.get("category", "main") == "main":
                    main_counter += 1
                converted = _convert_meal(meal, main_counter)
                if converted:
                    day_meals.append(converted)

            meals_by_date[day_date] = day_meals

        return meals_by_date

    except (requests.RequestException, KeyError, ValueError, TypeError):
        return None


def _parse_timestamp(timestamp_str: str) -> date | None:
    """ISO-Timestamp in ein date-Objekt umwandeln."""
    try:
        date_part = timestamp_str.split("T")[0]
        return datetime.strptime(date_part, "%Y-%m-%d").date()
    except (ValueError, AttributeError):
        return None


def _convert_meal(meal: dict, counter: int) -> dict | None:
    """API-Format in internes Format umwandeln (beide Sprachen beibehalten)."""
    try:
        name_de = meal["name"].get("de") or meal["name"].get("en") or "Unbekannt"
        name_en = meal["name"].get("en") or meal["name"].get("de") or "Unknown"

        raw_category = meal.get("category", "main")

        api_prices = meal.get("prices") or {}
        prices = {
            "students": api_prices.get("student"),
            "employees": api_prices.get("employee"),
            "guests": api_prices.get("guest"),
        }

        notes = meal.get("allergens") or []
        icons = meal.get("flags") or []

        nutrition = meal.get("nutrition") or {}
        kcal = nutrition.get("kcal") or None

        return {
            "name": name_de,
            "name_en": name_en,
            "raw_category": raw_category,
            "main_counter": counter,
            "prices": prices,
            "notes": notes,
            "icons": icons,
            "kcal": kcal,
        }

    except (KeyError, TypeError):
        return None


def get_date_for_weekday(weekday_number: int, today: date | None = None) -> date:
    """Nächstes Datum für einen Wochentag berechnen (heute eingeschlossen)."""
    if today is None:
        today = date.today()

    days_ahead = weekday_number - today.weekday()
    if days_ahead < 0:
        days_ahead += 7

    return today + timedelta(days=days_ahead)
