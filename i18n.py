"""
i18n.py – Internationalisierung (Deutsch / Englisch)

Zentrale Verwaltung aller UI-Texte in beiden Sprachen.
Standardsprache: Deutsch.
"""

SUPPORTED_LANGUAGES = {"de", "en"}
DEFAULT_LANGUAGE = "de"

# ── Alle Texte ───────────────────────────────────────────────

TEXTS = {
    "de": {
        # Willkommen
        "welcome_title": "👋 <b>Willkommen beim THI MensaBot!</b>",
        "welcome_body": (
            "Ich zeige dir die Speisepläne rund um die THI: Mensa Ingolstadt, "
            "Mensa Neuburg, Reimanns und Canisius.\n\n"
            "<b>Befehle:</b>\n"
            "🔹 /heute – Speiseplan für heute\n"
            "🔹 /morgen – Speiseplan für morgen\n"
            "🔹 /woche – Wochentag auswählen\n"
            "🔹 /standort – Mensa bzw. Standort wechseln\n"
            "🔹 /filter – Nach vegan, Kalorien, Preis oder Allergenen filtern\n"
            "🔹 /suche – Gericht suchen, z.B. /suche pasta\n"
            "🔹 /favoriten – Deine Lieblingsgerichte anzeigen\n"
            "🔹 /rolle – Preisgruppe wählen (Studi/Mitarbeiter/Gast)\n"
            "🔹 /benachrichtigung – Favoriten-Benachrichtigungen an/aus\n"
            "🔹 /wochenplan – Wochenplan als PDF herunterladen\n"
            "🔹 /kalender – Speiseplan als Kalender-Event\n"
            "🔹 /hilfe – Diese Hilfe anzeigen\n\n"
            "Oder benutze einfach die Buttons! 👇"
        ),

        # Buttons
        "btn_today": "📅 Heute",
        "btn_tomorrow": "📅 Morgen",
        "btn_weekdays": "🗓 Wochentag wählen",
        "btn_filter": "⚙️ Filter",
        "btn_location": "📍 Standort",
        "btn_language": "🌐 English",
        "btn_back": "⬅️ Zurück",
        "btn_reset": "🔄 Zurücksetzen",

        # Filter-Buttons
        "btn_diet": "🥗 Ernährungsform",
        "btn_kcal": "🔥 Kalorien",
        "btn_price": "💰 Preis",
        "btn_allergy": "⚠️ Unverträglichkeiten",

        # Filter-Labels
        "diet_all": "Alle",
        "kcal_any": "Egal",
        "price_any": "Egal",
        "kcal_up_to": "bis {limit} kcal",
        "price_up_to": "bis {limit},00 €",
        "filter_none": "keine",
        "filter_without": "ohne ",

        # Speiseplan
        "menu_header": "🍽 <b>Speiseplan {weekday}, {date}</b>",
        "filter_active": "⚙️ Filter: {desc}",
        "filter_not_possible": "⚙️ <i>Filter hier nicht möglich – für diesen Standort gibt es keine Detaildaten.</i>",
        "meals_hidden": "<i>🙈 {count} weitere(s) Gericht(e) durch Filter ausgeblendet</i>",
        "unknown_dish": "Unbekanntes Gericht",

        # Kategorien
        "cat_soup": "Suppe",
        "cat_main": "Hauptgericht",
        "cat_side": "Beilage",
        "cat_salad": "Salat",
        "cat_dessert": "Dessert",
        "cat_meal": "Essen {n}",

        # Preis
        "price_na": "—",

        # Allergene/Zusatzstoffe
        "allergens_label": "Allergene",
        "additives_label": "Zusatzstoffe",

        # Kein Speiseplan
        "no_meals_title": "📭 <b>Kein Speiseplan verfügbar</b>",
        "no_meals_weekend": "Die Mensa hat am Wochenende geschlossen. 🏖",
        "no_meals_no_details": "Für diesen Standort gibt es nur Daten für die laufende Woche.",
        "no_meals_unknown": (
            "Für diesen Tag liegen leider keine Daten vor.\n"
            "Möglicherweise ist Feiertag oder die Daten wurden noch nicht eingetragen."
        ),

        # Alles gefiltert
        "all_filtered_title": "🔍 <b>Kein passendes Gericht</b>",
        "all_filtered_body": (
            "Es gibt {count} Gericht(e), aber keines passt zu deinen Filtern.\n"
            "Ändere die Filter über /filter."
        ),

        # Standort
        "location_title": "📍 <b>Standort wählen</b>",
        "location_current": "Aktuell: {name}",
        "location_no_filter": "<i>Hinweis: Für diesen Standort sind keine Filter möglich.</i>",

        # Suche
        "search_title": "🔎 <b>Gericht suchen</b>",
        "search_help": (
            "Schreib den Suchbegriff direkt hinter den Befehl, z.B.:\n"
            "<code>/suche schnitzel</code>\n"
            "<code>/suche pasta</code>"
        ),
        "search_results_title": '🔎 <b>Suche nach "{term}"</b>',
        "search_no_results": "Leider kein Treffer in den nächsten Tagen. 😕",
        "search_more": "… und {count} weitere Treffer",

        # Filter-Menü
        "filter_menu_title": "⚙️ <b>Filter</b>",
        "filter_menu_active": "Aktiv: {desc}",
        "filter_menu_choose": "Wähle aus, wonach gefiltert werden soll:",

        # Wochentag
        "weekday_title": "🗓 <b>Wochentag wählen:</b>",
        "weekdays": ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"],
        "weekdays_short": ["Mo", "Di", "Mi", "Do", "Fr"],

        # Fehler
        "error_title": "⚠️ <b>Fehler bei der Abfrage</b>",
        "error_body": (
            "Die Speiseplan-API ist gerade nicht erreichbar.\n"
            "Bitte versuche es in ein paar Minuten erneut."
        ),

        # Sprache
        "language_changed": "🌐 Sprache auf <b>Deutsch</b> gesetzt.",

        # Ernährungsformen
        "diet_vegan": "Vegan",
        "diet_vegetarisch": "Vegetarisch",
        "diet_fleisch": "Mit Fleisch",
        "diet_fisch": "Fisch",

        # Allergennamen
        "allergen_names": {
            "Wz": "Weizen", "Ro": "Roggen", "Ge": "Gerste", "Hf": "Hafer",
            "Kr": "Krebstiere", "Ei": "Ei", "Fi": "Fisch", "Er": "Erdnüsse",
            "So": "Soja", "Mi": "Milch/Laktose", "Man": "Mandeln", "Hs": "Haselnüsse",
            "Wa": "Walnüsse", "Ka": "Cashewnüsse", "Pe": "Pekannüsse", "Pa": "Paranüsse",
            "Pi": "Pistazien", "Mac": "Macadamianüsse", "Sel": "Sellerie", "Sen": "Senf",
            "Ses": "Sesam", "Su": "Sulfite", "Lu": "Lupinen", "We": "Weichtiere",
        },

        "additive_names": {
            "1": "Farbstoff", "2": "Coffein", "4": "Konservierungsstoff",
            "5": "Süßungsmittel", "7": "Antioxidationsmittel", "8": "Geschmacksverstärker",
            "9": "geschwefelt", "10": "geschwärzt", "12": "Phosphat",
            "13": "Phenylalaninquelle", "30": "Fettglasur",
        },

        # Unverträglichkeiten
        "intolerance_names": {
            "gluten": "Gluten", "laktose": "Laktose", "ei": "Ei",
            "fisch": "Fisch", "krebstiere": "Krebstiere", "weichtiere": "Weichtiere",
            "erdnuss": "Erdnüsse", "nuesse": "Schalenfrüchte", "soja": "Soja",
            "sellerie": "Sellerie", "senf": "Senf", "sesam": "Sesam",
            "sulfite": "Sulfite", "lupinen": "Lupinen",
        },

        # Favoriten
        "btn_favorites": "⭐ Favoriten",
        "fav_added": '⭐ <b>"{name}"</b> wurde zu deinen Favoriten hinzugefügt!',
        "fav_removed": '❌ <b>"{name}"</b> wurde aus deinen Favoriten entfernt.',
        "fav_already": '⭐ <b>"{name}"</b> ist bereits in deinen Favoriten.',
        "fav_list_title": "⭐ <b>Deine Favoriten</b>",
        "fav_list_empty": "Du hast noch keine Favoriten gespeichert.\n\nTippe auf ☆ neben einem Gericht im Speiseplan, um es als Favorit zu speichern.",
        "fav_list_count": "{count} Favorit(en) gespeichert",
        "fav_today_header": "\n\n🎉 <b>Heute auf dem Speiseplan:</b>\n",
        "fav_today_none": "\n\n📭 Heute ist leider keiner deiner Favoriten auf dem Speiseplan.",
        "fav_clear": "🗑 Alle löschen",
        "fav_cleared": "🗑 Alle Favoriten wurden gelöscht.",
        "fav_remove_prefix": "❌ ",
        "cmd_favoriten": "Deine Lieblingsgerichte anzeigen",

        # Preisrolle
        "btn_role": "👤 Preisgruppe",
        "role_title": "👤 <b>Preisgruppe wählen</b>",
        "role_current": "Aktuell: {role}",
        "role_all": "Alle Preise anzeigen",
        "role_student": "🎓 Studierende",
        "role_employee": "👔 Mitarbeitende",
        "role_guest": "🧑 Gäste",
        "role_changed": "✅ Preisgruppe auf <b>{role}</b> gesetzt.",
        "cmd_rolle": "Preisgruppe wählen (Studi/Mitarbeiter/Gast)",

        # Export-Menü
        "btn_export": "📤 Exportieren",
        "export_choose": "📤 <b>Exportieren</b>\n\nWähle das Format:",
        "btn_export_pdf": "📄 Wochenplan PDF",
        "btn_export_ics": "📆 Kalender (.ics)",

        # PDF-Export
        "btn_pdf": "📄 Wochenplan PDF",
        "pdf_generating": "📄 PDF wird erstellt…",
        "pdf_caption": "📄 Wochenplan {location} ({dates})",
        "pdf_error": "⚠️ Beim Erstellen der PDF ist ein Fehler aufgetreten. Bitte versuche es später erneut.",
        "pdf_no_data": "📭 Für diese Woche sind leider keine Daten verfügbar.",

        # Kalender-Export
        "btn_calendar": "📆 Kalender (.ics)",
        "cal_choose": "📆 <b>Kalender-Export</b>\n\nWähle, was du exportieren möchtest:",
        "btn_cal_today": "📅 Heute",
        "btn_cal_tomorrow": "📅 Morgen",
        "btn_cal_week": "📅 Ganze Woche",
        "cal_caption_day": "📆 Mensa-Speiseplan für {weekday}, {date}",
        "cal_caption_week": "📆 Mensa-Wochenplan ({dates})",
        "cal_error": "⚠️ Beim Erstellen der Kalender-Datei ist ein Fehler aufgetreten.",
        "cal_no_data": "📭 Für diesen Tag sind keine Daten verfügbar.",
        "cmd_wochenplan": "Wochenplan als PDF herunterladen",
        "cmd_kalender": "Speiseplan als Kalender-Event exportieren",

        # Benachrichtigungen
        "btn_notify": "🔔 Benachrichtigungen",
        "notify_title": "🔔 <b>Favoriten-Benachrichtigungen</b>",
        "notify_status_on": "Status: <b>Aktiv</b> ✅",
        "notify_status_off": "Status: <b>Inaktiv</b> ❌",
        "notify_desc": (
            "Erhalte jeden Morgen eine Nachricht, wenn einer deiner "
            "Favoriten auf dem Speiseplan steht."
        ),
        "notify_toggle_on": "🔔 Aktivieren",
        "notify_toggle_off": "🔕 Deaktivieren",
        "notify_enabled": "✅ Benachrichtigungen <b>aktiviert</b>! Du wirst jeden Morgen informiert, wenn Favoriten auf dem Speiseplan stehen.",
        "notify_disabled": "🔕 Benachrichtigungen <b>deaktiviert</b>.",
        "notify_no_favs": "⚠️ Du hast noch keine Favoriten gespeichert. Füge zuerst Favoriten hinzu!",
        "notify_morning_title": "🔔 <b>Favoriten-Alarm!</b>\n\n",
        "notify_morning_intro": "Heute gibt es deine Favoriten in der <b>{location}</b>:\n\n",
        "notify_morning_dish": "⭐ {name}\n",
        "notify_morning_footer": "\nGuten Appetit! 🍽",
        "cmd_benachrichtigung": "Favoriten-Benachrichtigungen an/aus",

        # Bot-Befehle (für Telegram-Befehlsliste)
        "cmd_heute": "Speiseplan für heute",
        "cmd_morgen": "Speiseplan für morgen",
        "cmd_woche": "Wochentag auswählen",
        "cmd_standort": "Mensa bzw. Standort wechseln",
        "cmd_filter": "Nach vegan, Kalorien, Preis oder Allergenen filtern",
        "cmd_suche": "Gericht suchen, z.B. /suche pasta",
        "cmd_hilfe": "Hilfe anzeigen",
    },

    "en": {
        # Welcome
        "welcome_title": "👋 <b>Welcome to THI MensaBot!</b>",
        "welcome_body": (
            "I show you the meal plans around THI: Mensa Ingolstadt, "
            "Mensa Neuburg, Reimanns and Canisius.\n\n"
            "<b>Commands:</b>\n"
            "🔹 /heute – Today's menu\n"
            "🔹 /morgen – Tomorrow's menu\n"
            "🔹 /woche – Choose weekday\n"
            "🔹 /standort – Change location\n"
            "🔹 /filter – Filter by vegan, calories, price or allergens\n"
            "🔹 /suche – Search dish, e.g. /suche pasta\n"
            "🔹 /favoriten – Show your favorite dishes\n"
            "🔹 /rolle – Choose price group (student/employee/guest)\n"
            "🔹 /benachrichtigung – Toggle favorite notifications\n"
            "🔹 /wochenplan – Download weekly menu as PDF\n"
            "🔹 /kalender – Export menu as calendar event\n"
            "🔹 /hilfe – Show help\n\n"
            "Or just use the buttons! 👇"
        ),

        # Buttons
        "btn_today": "📅 Today",
        "btn_tomorrow": "📅 Tomorrow",
        "btn_weekdays": "🗓 Choose weekday",
        "btn_filter": "⚙️ Filter",
        "btn_location": "📍 Location",
        "btn_language": "🌐 Deutsch",
        "btn_back": "⬅️ Back",
        "btn_reset": "🔄 Reset",

        # Filter buttons
        "btn_diet": "🥗 Diet",
        "btn_kcal": "🔥 Calories",
        "btn_price": "💰 Price",
        "btn_allergy": "⚠️ Intolerances",

        # Filter labels
        "diet_all": "All",
        "kcal_any": "Any",
        "price_any": "Any",
        "kcal_up_to": "up to {limit} kcal",
        "price_up_to": "up to {limit}.00 €",
        "filter_none": "none",
        "filter_without": "without ",

        # Menu
        "menu_header": "🍽 <b>Menu {weekday}, {date}</b>",
        "filter_active": "⚙️ Filter: {desc}",
        "filter_not_possible": "⚙️ <i>Filters not available – no detail data for this location.</i>",
        "meals_hidden": "<i>🙈 {count} more dish(es) hidden by filters</i>",
        "unknown_dish": "Unknown dish",

        # Categories
        "cat_soup": "Soup",
        "cat_main": "Main course",
        "cat_side": "Side dish",
        "cat_salad": "Salad",
        "cat_dessert": "Dessert",
        "cat_meal": "Meal {n}",

        # Price
        "price_na": "—",

        # Allergens/Additives
        "allergens_label": "Allergens",
        "additives_label": "Additives",

        # No meals
        "no_meals_title": "📭 <b>No menu available</b>",
        "no_meals_weekend": "The cafeteria is closed on weekends. 🏖",
        "no_meals_no_details": "Data for this location is only available for the current week.",
        "no_meals_unknown": (
            "Unfortunately, no data is available for this day.\n"
            "It might be a holiday or the data hasn't been entered yet."
        ),

        # All filtered
        "all_filtered_title": "🔍 <b>No matching dish</b>",
        "all_filtered_body": (
            "There are {count} dish(es), but none match your filters.\n"
            "Change your filters via /filter."
        ),

        # Location
        "location_title": "📍 <b>Choose location</b>",
        "location_current": "Current: {name}",
        "location_no_filter": "<i>Note: Filters are not available for this location.</i>",

        # Search
        "search_title": "🔎 <b>Search dish</b>",
        "search_help": (
            "Write the search term right after the command, e.g.:\n"
            "<code>/suche schnitzel</code>\n"
            "<code>/suche pasta</code>"
        ),
        "search_results_title": '🔎 <b>Search for "{term}"</b>',
        "search_no_results": "No matches found in the upcoming days. 😕",
        "search_more": "… and {count} more results",

        # Filter menu
        "filter_menu_title": "⚙️ <b>Filter</b>",
        "filter_menu_active": "Active: {desc}",
        "filter_menu_choose": "Choose what to filter by:",

        # Weekday
        "weekday_title": "🗓 <b>Choose weekday:</b>",
        "weekdays": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        "weekdays_short": ["Mon", "Tue", "Wed", "Thu", "Fri"],

        # Error
        "error_title": "⚠️ <b>Query error</b>",
        "error_body": (
            "The meal plan API is currently unavailable.\n"
            "Please try again in a few minutes."
        ),

        # Language
        "language_changed": "🌐 Language set to <b>English</b>.",

        # Diets
        "diet_vegan": "Vegan",
        "diet_vegetarisch": "Vegetarian",
        "diet_fleisch": "With meat",
        "diet_fisch": "Fish",

        # Allergen names
        "allergen_names": {
            "Wz": "Wheat", "Ro": "Rye", "Ge": "Barley", "Hf": "Oats",
            "Kr": "Crustaceans", "Ei": "Egg", "Fi": "Fish", "Er": "Peanuts",
            "So": "Soy", "Mi": "Milk/Lactose", "Man": "Almonds", "Hs": "Hazelnuts",
            "Wa": "Walnuts", "Ka": "Cashews", "Pe": "Pecans", "Pa": "Brazil nuts",
            "Pi": "Pistachios", "Mac": "Macadamia nuts", "Sel": "Celery", "Sen": "Mustard",
            "Ses": "Sesame", "Su": "Sulfites", "Lu": "Lupins", "We": "Molluscs",
        },

        "additive_names": {
            "1": "Colourant", "2": "Caffeine", "4": "Preservative",
            "5": "Sweetener", "7": "Antioxidant", "8": "Flavour enhancer",
            "9": "Sulphured", "10": "Blackened", "12": "Phosphate",
            "13": "Phenylalanine source", "30": "Fat glaze",
        },

        # Intolerances
        "intolerance_names": {
            "gluten": "Gluten", "laktose": "Lactose", "ei": "Egg",
            "fisch": "Fish", "krebstiere": "Crustaceans", "weichtiere": "Molluscs",
            "erdnuss": "Peanuts", "nuesse": "Tree nuts", "soja": "Soy",
            "sellerie": "Celery", "senf": "Mustard", "sesam": "Sesame",
            "sulfite": "Sulfites", "lupinen": "Lupins",
        },

        # Favorites
        "btn_favorites": "⭐ Favorites",
        "fav_added": '⭐ <b>"{name}"</b> has been added to your favorites!',
        "fav_removed": '❌ <b>"{name}"</b> has been removed from your favorites.',
        "fav_already": '⭐ <b>"{name}"</b> is already in your favorites.',
        "fav_list_title": "⭐ <b>Your Favorites</b>",
        "fav_list_empty": "You haven't saved any favorites yet.\n\nTap ☆ next to a dish in the menu to save it as a favorite.",
        "fav_list_count": "{count} favorite(s) saved",
        "fav_today_header": "\n\n🎉 <b>On today's menu:</b>\n",
        "fav_today_none": "\n\n📭 Unfortunately, none of your favorites are on today's menu.",
        "fav_clear": "🗑 Clear all",
        "fav_cleared": "🗑 All favorites have been cleared.",
        "fav_remove_prefix": "❌ ",
        "cmd_favoriten": "Show your favorite dishes",

        # Price role
        "btn_role": "👤 Price group",
        "role_title": "👤 <b>Choose price group</b>",
        "role_current": "Current: {role}",
        "role_all": "Show all prices",
        "role_student": "🎓 Students",
        "role_employee": "👔 Employees",
        "role_guest": "🧑 Guests",
        "role_changed": "✅ Price group set to <b>{role}</b>.",
        "cmd_rolle": "Choose price group (student/employee/guest)",

        # Export menu
        "btn_export": "📤 Export",
        "export_choose": "📤 <b>Export</b>\n\nChoose the format:",
        "btn_export_pdf": "📄 Weekly Menu PDF",
        "btn_export_ics": "📆 Calendar (.ics)",

        # PDF export
        "btn_pdf": "📄 Weekly Menu PDF",
        "pdf_generating": "📄 Generating PDF…",
        "pdf_caption": "📄 Weekly menu {location} ({dates})",
        "pdf_error": "⚠️ An error occurred while creating the PDF. Please try again later.",
        "pdf_no_data": "📭 No data available for this week.",

        # Calendar export
        "btn_calendar": "📆 Calendar (.ics)",
        "cal_choose": "📆 <b>Calendar Export</b>\n\nChoose what to export:",
        "btn_cal_today": "📅 Today",
        "btn_cal_tomorrow": "📅 Tomorrow",
        "btn_cal_week": "📅 Whole week",
        "cal_caption_day": "📆 Cafeteria menu for {weekday}, {date}",
        "cal_caption_week": "📆 Cafeteria weekly menu ({dates})",
        "cal_error": "⚠️ An error occurred while creating the calendar file.",
        "cal_no_data": "📭 No data available for this day.",
        "cmd_wochenplan": "Download weekly menu as PDF",
        "cmd_kalender": "Export menu as calendar event",

        # Notifications
        "btn_notify": "🔔 Notifications",
        "notify_title": "🔔 <b>Favorite Notifications</b>",
        "notify_status_on": "Status: <b>Active</b> ✅",
        "notify_status_off": "Status: <b>Inactive</b> ❌",
        "notify_desc": (
            "Get a message every morning when one of your "
            "favorites is on the menu."
        ),
        "notify_toggle_on": "🔔 Enable",
        "notify_toggle_off": "🔕 Disable",
        "notify_enabled": "✅ Notifications <b>enabled</b>! You'll be notified every morning when your favorites are on the menu.",
        "notify_disabled": "🔕 Notifications <b>disabled</b>.",
        "notify_no_favs": "⚠️ You haven't saved any favorites yet. Add some favorites first!",
        "notify_morning_title": "🔔 <b>Favorites Alert!</b>\n\n",
        "notify_morning_intro": "Today your favorites are on the menu at <b>{location}</b>:\n\n",
        "notify_morning_dish": "⭐ {name}\n",
        "notify_morning_footer": "\nEnjoy your meal! 🍽",
        "cmd_benachrichtigung": "Toggle favorite notifications on/off",

        # Bot commands
        "cmd_heute": "Today's menu",
        "cmd_morgen": "Tomorrow's menu",
        "cmd_woche": "Choose weekday",
        "cmd_standort": "Change location",
        "cmd_filter": "Filter by vegan, calories, price or allergens",
        "cmd_suche": "Search dish, e.g. /suche pasta",
        "cmd_hilfe": "Show help",
    },
}


def t(key: str, lang: str = DEFAULT_LANGUAGE, **kwargs) -> str:
    """Text für einen Schlüssel in der gewählten Sprache abrufen."""
    text = TEXTS.get(lang, TEXTS[DEFAULT_LANGUAGE]).get(key, TEXTS[DEFAULT_LANGUAGE].get(key, key))
    if kwargs and isinstance(text, str):
        return text.format(**kwargs)
    return text


def get_dict(key: str, lang: str = DEFAULT_LANGUAGE) -> dict:
    """Dictionary für einen Schlüssel abrufen (z.B. allergen_names)."""
    return TEXTS.get(lang, TEXTS[DEFAULT_LANGUAGE]).get(key, TEXTS[DEFAULT_LANGUAGE].get(key, {}))


def get_list(key: str, lang: str = DEFAULT_LANGUAGE) -> list:
    """Liste für einen Schlüssel abrufen (z.B. weekdays)."""
    return TEXTS.get(lang, TEXTS[DEFAULT_LANGUAGE]).get(key, TEXTS[DEFAULT_LANGUAGE].get(key, []))
