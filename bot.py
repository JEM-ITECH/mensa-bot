"""
bot.py – Hauptdatei des THI MensaBots

Telegram-Bot für Speisepläne rund um die THI.
Verbindet sich über Long Polling mit der Telegram API.
Unterstützt Deutsch und Englisch.
"""

import os
import sys
import asyncio
import logging
from datetime import date, timedelta

from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, BotCommand
from telegram.error import BadRequest
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

import re

import mensa_api
import formatting
import filters
import favorites
import pdf_export
import calendar_export
from i18n import t, get_list, DEFAULT_LANGUAGE

_STRIP_HTML = re.compile(r"<[^>]+>")

def _plain(text: str) -> str:
    """HTML-Tags entfernen für Telegram query.answer (nur Plaintext)."""
    return _STRIP_HTML.sub("", text)

# ── Konfiguration ──────────────────────────────────────────────

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


# ── Sprache ────────────────────────────────────────────────────

def get_lang(context: ContextTypes.DEFAULT_TYPE) -> str:
    """Gewählte Sprache des Nutzers zurückgeben."""
    return context.user_data.setdefault("lang", DEFAULT_LANGUAGE)


def get_price_role(context: ContextTypes.DEFAULT_TYPE) -> str | None:
    """Gewählte Preisgruppe des Nutzers zurückgeben (None = alle)."""
    return context.user_data.get("price_role")


# ── Keyboards ────────────────────────────────────────────────

def build_main_keyboard(lang: str = "de") -> InlineKeyboardMarkup:
    """Haupt-Tastatur mit den wichtigsten Aktionen."""
    keyboard = [
        [
            InlineKeyboardButton(t("btn_today", lang), callback_data="day_today"),
            InlineKeyboardButton(t("btn_weekdays", lang), callback_data="show_weekdays"),
        ],
        [
            InlineKeyboardButton(t("btn_filter", lang), callback_data="filter_menu"),
            InlineKeyboardButton(t("btn_favorites", lang), callback_data="show_favorites"),
        ],
        [
            InlineKeyboardButton(t("btn_location", lang), callback_data="location_menu"),
            InlineKeyboardButton(t("btn_export", lang), callback_data="export_menu"),
        ],
        [
            InlineKeyboardButton(t("btn_role", lang), callback_data="role_menu"),
            InlineKeyboardButton(t("btn_notify", lang), callback_data="notify_menu"),
        ],
        [
            InlineKeyboardButton(t("btn_language", lang), callback_data="toggle_lang"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def build_meals_keyboard(user_id: int, meals: list, lang: str = "de") -> InlineKeyboardMarkup:
    """Haupt-Tastatur mit ⭐-Buttons für jedes angezeigte Gericht."""
    fav_buttons = []
    for i, meal in enumerate(meals):
        name = meal.get("name", "")
        if not name:
            continue
        is_fav = favorites.is_favorite(user_id, name)
        star = "★" if is_fav else "☆"
        short_name = name[:40] + "…" if len(name) > 40 else name
        # Index statt Name in callback_data (voller Name via shown_meals)
        cb = f"fav_toggle_{i}"
        fav_buttons.append(InlineKeyboardButton(f"{star} {short_name}", callback_data=cb))

    # ⭐-Buttons in 1er-Reihen, dann Haupt-Keyboard darunter
    keyboard = [[btn] for btn in fav_buttons]
    keyboard.extend([
        [
            InlineKeyboardButton(t("btn_today", lang), callback_data="day_today"),
            InlineKeyboardButton(t("btn_weekdays", lang), callback_data="show_weekdays"),
        ],
        [
            InlineKeyboardButton(t("btn_filter", lang), callback_data="filter_menu"),
            InlineKeyboardButton(t("btn_favorites", lang), callback_data="show_favorites"),
        ],
        [
            InlineKeyboardButton(t("btn_location", lang), callback_data="location_menu"),
            InlineKeyboardButton(t("btn_export", lang), callback_data="export_menu"),
        ],
        [
            InlineKeyboardButton(t("btn_role", lang), callback_data="role_menu"),
            InlineKeyboardButton(t("btn_notify", lang), callback_data="notify_menu"),
        ],
        [
            InlineKeyboardButton(t("btn_language", lang), callback_data="toggle_lang"),
        ],
    ])
    return InlineKeyboardMarkup(keyboard)


def build_role_keyboard(current_role: str | None, lang: str = "de") -> InlineKeyboardMarkup:
    """Preisgruppen-Auswahl (aktive mit ✅ markiert)."""
    def label(role_key, text):
        return f"✅ {text}" if current_role == role_key else text

    keyboard = [
        [InlineKeyboardButton(label(None, t("role_all", lang)), callback_data="set_role_all")],
        [InlineKeyboardButton(label("student", t("role_student", lang)), callback_data="set_role_student")],
        [InlineKeyboardButton(label("employee", t("role_employee", lang)), callback_data="set_role_employee")],
        [InlineKeyboardButton(label("guest", t("role_guest", lang)), callback_data="set_role_guest")],
        [InlineKeyboardButton(t("btn_back", lang), callback_data="back_to_main")],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_location(context: ContextTypes.DEFAULT_TYPE) -> str:
    """Gewählten Standort des Nutzers zurückgeben."""
    return context.user_data.setdefault("location", mensa_api.DEFAULT_LOCATION)


def build_location_keyboard(current: str, lang: str = "de") -> InlineKeyboardMarkup:
    """Standort-Auswahl (aktueller mit ✅ markiert)."""
    keyboard = []
    for key, name in mensa_api.LOCATIONS.items():
        text = f"✅ {name}" if key == current else name
        keyboard.append([InlineKeyboardButton(text, callback_data=f"set_loc_{key}")])
    keyboard.append([InlineKeyboardButton(t("btn_back", lang), callback_data="back_to_main")])
    return InlineKeyboardMarkup(keyboard)


def get_settings(context: ContextTypes.DEFAULT_TYPE) -> dict:
    """Filter-Einstellungen des Nutzers zurückgeben."""
    return context.user_data.setdefault("filters", filters.default_settings())


def build_filter_keyboard(lang: str = "de") -> InlineKeyboardMarkup:
    """Filter-Hauptmenü."""
    keyboard = [
        [InlineKeyboardButton(t("btn_diet", lang), callback_data="filter_diet")],
        [InlineKeyboardButton(t("btn_kcal", lang), callback_data="filter_kcal")],
        [InlineKeyboardButton(t("btn_price", lang), callback_data="filter_price")],
        [InlineKeyboardButton(t("btn_allergy", lang), callback_data="filter_allergy")],
        [
            InlineKeyboardButton(t("btn_reset", lang), callback_data="filter_reset"),
            InlineKeyboardButton(t("btn_back", lang), callback_data="back_to_main"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def build_diet_keyboard(settings: dict, lang: str = "de") -> InlineKeyboardMarkup:
    """Ernährungsform-Auswahl (aktive mit ✅ markiert)."""
    def label(key, text):
        return f"✅ {text}" if settings["diet"] == key else text

    keyboard = [
        [InlineKeyboardButton(label(None, t("diet_all", lang)), callback_data="set_diet_all")],
    ]
    for key in filters.DIETS:
        emoji = filters.DIET_EMOJIS[key]
        name = filters.get_diet_label(key, lang)
        keyboard.append([
            InlineKeyboardButton(label(key, f"{emoji} {name}"), callback_data=f"set_diet_{key}")
        ])
    keyboard.append([InlineKeyboardButton(t("btn_back", lang), callback_data="filter_menu")])
    return InlineKeyboardMarkup(keyboard)


def build_kcal_keyboard(settings: dict, lang: str = "de") -> InlineKeyboardMarkup:
    """Kalorien-Obergrenze-Auswahl."""
    def label(limit, text):
        return f"✅ {text}" if settings["max_kcal"] == limit else text

    keyboard = [
        [InlineKeyboardButton(label(None, t("kcal_any", lang)), callback_data="set_kcal_all")],
        [
            InlineKeyboardButton(label(limit, t("kcal_up_to", lang, limit=limit)), callback_data=f"set_kcal_{limit}")
            for limit in filters.KCAL_LIMITS
        ],
        [InlineKeyboardButton(t("btn_back", lang), callback_data="filter_menu")],
    ]
    return InlineKeyboardMarkup(keyboard)


def build_price_keyboard(settings: dict, lang: str = "de") -> InlineKeyboardMarkup:
    """Preis-Obergrenze-Auswahl (Studierendenpreis)."""
    def label(limit, text):
        return f"✅ {text}" if settings.get("max_price") == limit else text

    keyboard = [
        [InlineKeyboardButton(label(None, t("price_any", lang)), callback_data="set_price_all")],
        [
            InlineKeyboardButton(
                label(limit, t("price_up_to", lang, limit=limit)),
                callback_data=f"set_price_{limit}"
            )
            for limit in filters.PRICE_LIMITS
        ],
        [InlineKeyboardButton(t("btn_back", lang), callback_data="filter_menu")],
    ]
    return InlineKeyboardMarkup(keyboard)


def build_intolerance_keyboard(settings: dict, lang: str = "de") -> InlineKeyboardMarkup:
    """Unverträglichkeiten-Auswahl (Mehrfachauswahl, 🚫 = ausgeblendet)."""
    buttons = []
    for key in filters.INTOLERANCES:
        name = filters.get_intolerance_name(key, lang)
        text = f"🚫 {name}" if key in settings["exclude"] else name
        buttons.append(InlineKeyboardButton(text, callback_data=f"toggle_excl_{key}"))

    keyboard = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    keyboard.append([InlineKeyboardButton(t("btn_back", lang), callback_data="filter_menu")])
    return InlineKeyboardMarkup(keyboard)


async def edit_message(query, text: str, keyboard: InlineKeyboardMarkup):
    """Nachricht bearbeiten (ignoriert 'not modified'-Fehler)."""
    try:
        await query.edit_message_text(text=text, parse_mode="HTML", reply_markup=keyboard)
    except BadRequest as e:
        if "not modified" not in str(e).lower():
            raise


def build_weekday_keyboard(lang: str = "de") -> InlineKeyboardMarkup:
    """Wochentag-Auswahl (Mo–Fr mit Datum)."""
    days_short = get_list("weekdays_short", lang)
    buttons = [
        InlineKeyboardButton(
            f"{day} {mensa_api.get_date_for_weekday(i).strftime('%d.%m.')}",
            callback_data=f"weekday_{i}",
        )
        for i, day in enumerate(days_short)
    ]
    keyboard = [
        buttons[:3],
        buttons[3:],
        [InlineKeyboardButton(t("btn_back", lang), callback_data="back_to_main")],
    ]
    return InlineKeyboardMarkup(keyboard)


async def send_meals_for_date(query_date: date, update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Speiseplan für ein Datum abrufen, filtern und senden."""
    lang = get_lang(context)
    location = get_location(context)
    meals = mensa_api.get_meals(query_date, location)
    settings = get_settings(context)
    user_id = update.effective_user.id
    fav_names = set(favorites.get_favorites(user_id))
    shown_meals = []  # Gerichte die angezeigt werden (für ⭐-Buttons)

    if meals is None:
        text = formatting.format_error(lang)
    elif len(meals) == 0:
        text = formatting.format_no_meals(query_date, location, lang)
    elif location in mensa_api.LOCATIONS_WITHOUT_DETAILS:
        text = formatting.format_meals(meals, query_date, location, settings, filters_ignored=True, lang=lang, price_role=get_price_role(context), favorite_names=fav_names)
        shown_meals = meals
    else:
        shown = filters.apply_filters(meals, settings)
        hidden = len(meals) - len(shown)

        if len(shown) == 0:
            text = formatting.format_all_filtered(query_date, location, settings, hidden, lang)
        else:
            text = formatting.format_meals(shown, query_date, location, settings, hidden, lang=lang, price_role=get_price_role(context), favorite_names=fav_names)
            shown_meals = shown

    # Angezeigte Gerichte merken (für ⭐-Toggle-Keyboard-Update)
    context.user_data["shown_meals"] = shown_meals
    keyboard = build_meals_keyboard(update.effective_user.id, shown_meals, lang)

    if update.callback_query:
        await edit_message(update.callback_query, text, keyboard)
    else:
        await update.message.reply_text(
            text=text, parse_mode="HTML", reply_markup=keyboard,
        )


# ── Command-Handler ───────────────────────────────────────────

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler für /start und /hilfe."""
    lang = get_lang(context)
    await update.message.reply_text(
        text=formatting.format_welcome(lang),
        parse_mode="HTML",
        reply_markup=build_main_keyboard(lang),
    )


async def cmd_heute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler für /heute."""
    await send_meals_for_date(date.today(), update, context)


async def cmd_morgen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler für /morgen."""
    await send_meals_for_date(date.today() + timedelta(days=1), update, context)


async def cmd_woche(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler für /woche."""
    lang = get_lang(context)
    await update.message.reply_text(
        text=t("weekday_title", lang),
        parse_mode="HTML",
        reply_markup=build_weekday_keyboard(lang),
    )


async def cmd_standort(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler für /standort."""
    lang = get_lang(context)
    location = get_location(context)
    await update.message.reply_text(
        text=formatting.format_location_menu(location, lang),
        parse_mode="HTML",
        reply_markup=build_location_keyboard(location, lang),
    )


async def cmd_filter(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler für /filter."""
    lang = get_lang(context)
    await update.message.reply_text(
        text=formatting.format_filter_menu(get_settings(context), lang),
        parse_mode="HTML",
        reply_markup=build_filter_keyboard(lang),
    )


async def cmd_suche(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler für /suche – Gericht in allen verfügbaren Tagen suchen."""
    lang = get_lang(context)
    term = " ".join(context.args).strip()
    if not term:
        await update.message.reply_text(formatting.format_search_help(lang), parse_mode="HTML")
        return

    location = get_location(context)
    all_meals = mensa_api.get_all_meals(location)

    if all_meals is None:
        text = formatting.format_error(lang)
    else:
        settings = get_settings(context)
        use_filters = location not in mensa_api.LOCATIONS_WITHOUT_DETAILS

        results = []
        for day in sorted(all_meals):
            if day < date.today():
                continue
            meals = all_meals[day]
            if use_filters:
                meals = filters.apply_filters(meals, settings)
            for meal in meals:
                if term.lower() in meal["name"].lower():
                    results.append((day, meal))

        fav_names = set(favorites.get_favorites(update.effective_user.id))
        text = formatting.format_search_results(term, results, location, settings, use_filters, lang, price_role=get_price_role(context), favorite_names=fav_names)

    await update.message.reply_text(text=text, parse_mode="HTML", reply_markup=build_main_keyboard(lang))


async def cmd_rolle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler für /rolle – Preisgruppe wählen."""
    lang = get_lang(context)
    role = get_price_role(context)
    text = t("role_title", lang)
    if role:
        role_label = t(f"role_{role}", lang)
        text += "\n" + t("role_current", lang, role=role_label)
    else:
        text += "\n" + t("role_current", lang, role=t("role_all", lang))
    await update.message.reply_text(
        text=text, parse_mode="HTML",
        reply_markup=build_role_keyboard(role, lang),
    )


async def cmd_benachrichtigung(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler für /benachrichtigung – Benachrichtigungen an/aus."""
    lang = get_lang(context)
    user_id = update.effective_user.id

    # Prüfen ob User Favoriten hat
    fav_count = favorites.count_favorites(user_id)
    if fav_count == 0:
        await update.message.reply_text(
            text=t("notify_no_favs", lang),
            parse_mode="HTML",
            reply_markup=build_main_keyboard(lang),
        )
        return

    enabled = favorites.get_notification_pref(user_id)
    text = t("notify_title", lang) + "\n"
    text += t("notify_status_on" if enabled else "notify_status_off", lang) + "\n\n"
    text += t("notify_desc", lang)

    toggle_btn = t("notify_toggle_off" if enabled else "notify_toggle_on", lang)
    toggle_data = "notify_off" if enabled else "notify_on"
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(toggle_btn, callback_data=toggle_data)],
        [InlineKeyboardButton(t("btn_back", lang), callback_data="back_to_main")],
    ])
    await update.message.reply_text(text=text, parse_mode="HTML", reply_markup=keyboard)


async def notify_favorites_job(context: ContextTypes.DEFAULT_TYPE):
    """Täglicher Job: Prüft Favoriten gegen heutigen Speiseplan und benachrichtigt User."""
    logger.info("Favoriten-Benachrichtigungs-Job gestartet")
    users = favorites.get_users_with_notifications_enabled()

    if not users:
        logger.info("Keine User mit aktiven Benachrichtigungen")
        return

    for user_id in users:
        try:
            # Sprache und Standort aus user_data holen (falls vorhanden)
            user_data = context.application.user_data.get(user_id, {})
            lang = user_data.get("lang", DEFAULT_LANGUAGE)
            location = user_data.get("location", mensa_api.DEFAULT_LOCATION)
            location_name = mensa_api.LOCATIONS.get(location, location)

            meals = mensa_api.get_meals(date.today(), location)
            if not meals:
                continue

            matches = favorites.check_favorites_today(user_id, meals)
            if not matches:
                continue

            # Nachricht zusammenbauen
            text = t("notify_morning_title", lang)
            text += t("notify_morning_intro", lang, location=location_name)
            for meal in matches:
                text += t("notify_morning_dish", lang, name=meal["name"])
            text += t("notify_morning_footer", lang)

            await context.bot.send_message(
                chat_id=user_id,
                text=text,
                parse_mode="HTML",
            )
            logger.info(f"Benachrichtigung an User {user_id}: {len(matches)} Favoriten")
        except Exception as e:
            logger.error(f"Fehler bei Benachrichtigung an User {user_id}: {e}")


async def cmd_wochenplan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler für /wochenplan – Wochenplan als PDF senden."""
    lang = get_lang(context)
    location = get_location(context)
    location_name = mensa_api.LOCATIONS.get(location, location)

    # Statusmeldung senden
    status_msg = await update.message.reply_text(t("pdf_generating", lang))

    fs = get_settings(context)
    fav_names = set(favorites.get_favorites(update.effective_user.id))
    filepath = pdf_export.generate_week_pdf(location=location, lang=lang, price_role=get_price_role(context), filter_settings=fs, favorite_names=fav_names)

    if filepath is None:
        await status_msg.edit_text(t("pdf_no_data", lang))
        return

    try:
        week_dates = pdf_export._get_week_dates()
        dates_str = f"{week_dates[0].strftime('%d.%m.')} – {week_dates[-1].strftime('%d.%m.%Y')}"
        caption = t("pdf_caption", lang, location=location_name, dates=dates_str)

        with open(filepath, "rb") as pdf_file:
            await update.message.reply_document(
                document=pdf_file,
                filename=f"Wochenplan_{location_name.replace(' ', '_')}.pdf",
                caption=caption,
            )
        await status_msg.delete()
    except Exception:
        await status_msg.edit_text(t("pdf_error", lang))
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


async def cmd_kalender(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler für /kalender – Kalender-Export-Menü anzeigen."""
    lang = get_lang(context)
    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton(t("btn_cal_today", lang), callback_data="cal_today"),
            InlineKeyboardButton(t("btn_cal_tomorrow", lang), callback_data="cal_tomorrow"),
        ],
        [
            InlineKeyboardButton(t("btn_cal_week", lang), callback_data="cal_week"),
        ],
        [
            InlineKeyboardButton(t("btn_back", lang), callback_data="back_to_main"),
        ],
    ])
    await update.message.reply_text(
        text=t("cal_choose", lang),
        parse_mode="HTML",
        reply_markup=keyboard,
    )


async def _send_day_ics(update: Update, context: ContextTypes.DEFAULT_TYPE, query_date: date):
    """Hilfsfunktion: .ics für einen Tag senden."""
    lang = get_lang(context)
    location = get_location(context)
    location_name = mensa_api.LOCATIONS.get(location, location)
    weekdays = get_list("weekdays", lang)

    filepath = calendar_export.generate_day_ics(query_date, location=location, lang=lang, price_role=get_price_role(context))

    if filepath is None:
        text = t("cal_no_data", lang)
        if update.callback_query:
            await update.callback_query.edit_message_text(text)
        else:
            await update.message.reply_text(text)
        return

    try:
        weekday_name = weekdays[query_date.weekday()]
        date_str = query_date.strftime("%d.%m.%Y")
        caption = t("cal_caption_day", lang, weekday=weekday_name, date=date_str)

        chat = update.effective_chat
        with open(filepath, "rb") as ics_file:
            await context.bot.send_document(
                chat_id=chat.id,
                document=ics_file,
                filename=f"Mensa_{location_name.replace(' ', '_')}_{query_date.strftime('%Y-%m-%d')}.ics",
                caption=caption,
            )
    except Exception:
        text = t("cal_error", lang)
        if update.callback_query:
            await update.callback_query.edit_message_text(text)
        else:
            await update.message.reply_text(text)
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


async def _send_week_ics(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Hilfsfunktion: .ics für die ganze Woche senden."""
    lang = get_lang(context)
    location = get_location(context)
    location_name = mensa_api.LOCATIONS.get(location, location)

    filepath = calendar_export.generate_week_ics(location=location, lang=lang, price_role=get_price_role(context))

    if filepath is None:
        text = t("cal_no_data", lang)
        if update.callback_query:
            await update.callback_query.edit_message_text(text)
        else:
            await update.message.reply_text(text)
        return

    try:
        week_dates = pdf_export._get_week_dates()
        dates_str = f"{week_dates[0].strftime('%d.%m.')} – {week_dates[-1].strftime('%d.%m.%Y')}"
        caption = t("cal_caption_week", lang, dates=dates_str)

        chat = update.effective_chat
        with open(filepath, "rb") as ics_file:
            await context.bot.send_document(
                chat_id=chat.id,
                document=ics_file,
                filename=f"Mensa_Woche_{location_name.replace(' ', '_')}.ics",
                caption=caption,
            )
    except Exception:
        text = t("cal_error", lang)
        if update.callback_query:
            await update.callback_query.edit_message_text(text)
        else:
            await update.message.reply_text(text)
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


async def cmd_favoriten(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler für /favoriten – Favoritenliste anzeigen oder Favorit hinzufügen."""
    lang = get_lang(context)
    user_id = update.effective_user.id

    # /favoriten <name> → Gericht hinzufügen
    term = " ".join(context.args).strip() if context.args else ""
    if term:
        added = favorites.add_favorite(user_id, term)
        if added:
            msg = t("fav_added", lang, name=term)
        else:
            msg = t("fav_already", lang, name=term)
        await update.message.reply_text(text=msg, parse_mode="HTML", reply_markup=build_main_keyboard(lang))
        return

    text, keyboard = _build_favorites_view(user_id, context, lang)
    await update.message.reply_text(text=text, parse_mode="HTML", reply_markup=keyboard)


def _build_favorites_view(user_id: int, context: ContextTypes.DEFAULT_TYPE, lang: str):
    """Erstellt Text und Keyboard für die Favoriten-Ansicht."""
    favs = favorites.get_favorites(user_id)

    if not favs:
        text = t("fav_list_title", lang) + "\n\n" + t("fav_list_empty", lang)
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(t("btn_back", lang), callback_data="back_to_main")],
        ])
        return text, keyboard

    # Prüfen welche Favoriten heute verfügbar sind
    location = get_location(context)
    today_meals = mensa_api.get_meals(date.today(), location) or []
    today_matches = favorites.check_favorites_today(user_id, today_meals)

    text = t("fav_list_title", lang) + "\n"
    text += t("fav_list_count", lang, count=len(favs)) + "\n"

    if today_matches:
        text += t("fav_today_header", lang)
        for meal in today_matches:
            text += f"  • {meal['name']}\n"
    else:
        text += t("fav_today_none", lang)

    # Keyboard: Einzeln-löschen-Buttons + Alle löschen + Zurück
    buttons = []
    for name in favs:
        short = name[:30] + "…" if len(name) > 30 else name
        buttons.append([InlineKeyboardButton(
            t("fav_remove_prefix", lang) + short,
            callback_data=f"fav_remove_{name[:50]}",
        )])
    buttons.append([
        InlineKeyboardButton(t("fav_clear", lang), callback_data="fav_clear"),
        InlineKeyboardButton(t("btn_back", lang), callback_data="back_to_main"),
    ])
    keyboard = InlineKeyboardMarkup(buttons)
    return text, keyboard


# ── Callback-Handler ─────────────────────────────────────────

async def handle_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Verarbeitet alle Button-Klicks (InlineKeyboard Callbacks)."""
    query = update.callback_query
    data = query.data
    lang = get_lang(context)

    # ── Favoriten (eigenes query.answer, daher VOR dem generischen) ──

    if data.startswith("fav_toggle_"):
        idx_str = data.removeprefix("fav_toggle_")
        user_id = update.effective_user.id
        shown_meals = context.user_data.get("shown_meals", [])
        try:
            idx = int(idx_str)
            dish_name = shown_meals[idx].get("name", "")
        except (ValueError, IndexError):
            await query.answer("⚠️")
            return
        if favorites.is_favorite(user_id, dish_name):
            favorites.remove_favorite(user_id, dish_name)
            await query.answer(_plain(t("fav_removed", lang, name=dish_name)))
        else:
            favorites.add_favorite(user_id, dish_name)
            await query.answer(_plain(t("fav_added", lang, name=dish_name)), show_alert=True)
        # Keyboard aktualisieren damit ☆/★ wechselt
        try:
            new_kb = build_meals_keyboard(user_id, shown_meals, lang)
            await query.edit_message_reply_markup(reply_markup=new_kb)
        except BadRequest:
            pass
        return

    if data.startswith("fav_remove_"):
        dish_name = data.removeprefix("fav_remove_")
        user_id = update.effective_user.id
        favorites.remove_favorite(user_id, dish_name)
        await query.answer(_plain(t("fav_removed", lang, name=dish_name)))
        text, keyboard = _build_favorites_view(user_id, context, lang)
        await edit_message(query, text, keyboard)
        return

    if data == "fav_clear":
        user_id = update.effective_user.id
        favorites.clear_favorites(user_id)
        await query.answer(_plain(t("fav_cleared", lang)))
        text, keyboard = _build_favorites_view(user_id, context, lang)
        await edit_message(query, text, keyboard)
        return

    # ── Benachrichtigungen ──

    if data == "notify_menu":
        user_id = update.effective_user.id
        fav_count = favorites.count_favorites(user_id)
        if fav_count == 0:
            await query.answer(_plain(t("notify_no_favs", lang)))
            return
        enabled = favorites.get_notification_pref(user_id)
        text = t("notify_title", lang) + "\n"
        text += t("notify_status_on" if enabled else "notify_status_off", lang) + "\n\n"
        text += t("notify_desc", lang)
        toggle_btn = t("notify_toggle_off" if enabled else "notify_toggle_on", lang)
        toggle_data = "notify_off" if enabled else "notify_on"
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(toggle_btn, callback_data=toggle_data)],
            [InlineKeyboardButton(t("btn_back", lang), callback_data="back_to_main")],
        ])
        await edit_message(query, text, keyboard)
        return

    if data == "notify_on":
        user_id = update.effective_user.id
        fav_count = favorites.count_favorites(user_id)
        if fav_count == 0:
            await query.answer(_plain(t("notify_no_favs", lang)))
            return
        location = get_location(context)
        favorites.set_notification_pref(user_id, True, location)
        await query.answer(_plain(t("notify_enabled", lang)))
        # Menü aktualisieren
        text = t("notify_title", lang) + "\n"
        text += t("notify_status_on", lang) + "\n\n"
        text += t("notify_desc", lang)
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(t("notify_toggle_off", lang), callback_data="notify_off")],
            [InlineKeyboardButton(t("btn_back", lang), callback_data="back_to_main")],
        ])
        await edit_message(query, text, keyboard)
        return

    if data == "notify_off":
        user_id = update.effective_user.id
        location = get_location(context)
        favorites.set_notification_pref(user_id, False, location)
        await query.answer(_plain(t("notify_disabled", lang)))
        text = t("notify_title", lang) + "\n"
        text += t("notify_status_off", lang) + "\n\n"
        text += t("notify_desc", lang)
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(t("notify_toggle_on", lang), callback_data="notify_on")],
            [InlineKeyboardButton(t("btn_back", lang), callback_data="back_to_main")],
        ])
        await edit_message(query, text, keyboard)
        return

    # ── Preisgruppe ──

    if data == "role_menu" or data.startswith("set_role_"):
        if data.startswith("set_role_"):
            choice = data.removeprefix("set_role_")
            if choice == "all":
                context.user_data["price_role"] = None
            else:
                context.user_data["price_role"] = choice
            role_label = t("role_all", lang) if choice == "all" else t(f"role_{choice}", lang)
            await query.answer(_plain(t("role_changed", lang, role=role_label)))
        else:
            await query.answer()
        role = get_price_role(context)
        text = t("role_title", lang)
        if role:
            role_label = t(f"role_{role}", lang)
            text += "\n" + t("role_current", lang, role=role_label)
        else:
            text += "\n" + t("role_current", lang, role=t("role_all", lang))
        await edit_message(query, text, build_role_keyboard(role, lang))
        return

    # ── Export-Menü (PDF / Kalender) ──

    if data == "export_menu":
        await query.answer()
        export_keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(t("btn_export_pdf", lang), callback_data="export_pdf")],
            [InlineKeyboardButton(t("btn_export_ics", lang), callback_data="export_calendar")],
            [InlineKeyboardButton(t("btn_back", lang), callback_data="back_to_main")],
        ])
        await edit_message(query, t("export_choose", lang), export_keyboard)
        return

    if data == "export_pdf":
        await query.answer(t("pdf_generating", lang))
        location = get_location(context)
        location_name = mensa_api.LOCATIONS.get(location, location)
        fs = get_settings(context)
        fav_names = set(favorites.get_favorites(update.effective_user.id))
        filepath = pdf_export.generate_week_pdf(location=location, lang=lang, price_role=get_price_role(context), filter_settings=fs, favorite_names=fav_names)
        if filepath is None:
            await query.edit_message_text(t("pdf_no_data", lang), reply_markup=build_main_keyboard(lang))
            return
        try:
            week_dates = pdf_export._get_week_dates()
            dates_str = f"{week_dates[0].strftime('%d.%m.')} – {week_dates[-1].strftime('%d.%m.%Y')}"
            caption = t("pdf_caption", lang, location=location_name, dates=dates_str)
            chat = update.effective_chat
            with open(filepath, "rb") as pdf_file:
                await context.bot.send_document(
                    chat_id=chat.id,
                    document=pdf_file,
                    filename=f"Wochenplan_{location_name.replace(' ', '_')}.pdf",
                    caption=caption,
                )
        except Exception:
            await query.edit_message_text(t("pdf_error", lang), reply_markup=build_main_keyboard(lang))
        finally:
            if os.path.exists(filepath):
                os.remove(filepath)
        return

    # ── Kalender-Export Menü ──

    if data == "export_calendar":
        await query.answer()
        cal_keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton(t("btn_cal_today", lang), callback_data="cal_today"),
                InlineKeyboardButton(t("btn_cal_tomorrow", lang), callback_data="cal_tomorrow"),
            ],
            [
                InlineKeyboardButton(t("btn_cal_week", lang), callback_data="cal_week"),
            ],
            [
                InlineKeyboardButton(t("btn_back", lang), callback_data="export_menu"),
            ],
        ])
        await edit_message(query, t("cal_choose", lang), cal_keyboard)
        return

    if data == "cal_today":
        await query.answer()
        await _send_day_ics(update, context, date.today())
        return

    if data == "cal_tomorrow":
        await query.answer()
        await _send_day_ics(update, context, date.today() + timedelta(days=1))
        return

    if data == "cal_week":
        await query.answer()
        await _send_week_ics(update, context)
        return

    # ── Generisches Answer für alle anderen Buttons ──
    await query.answer()

    # ── Sprache umschalten ──

    if data == "toggle_lang":
        new_lang = "en" if lang == "de" else "de"
        context.user_data["lang"] = new_lang
        lang = new_lang
        await edit_message(
            query,
            t("language_changed", lang) + "\n\n" + formatting.format_welcome(lang),
            build_main_keyboard(lang),
        )
        return

    # ── Favoriten-Liste ──

    if data == "show_favorites":
        user_id = update.effective_user.id
        text, keyboard = _build_favorites_view(user_id, context, lang)
        await edit_message(query, text, keyboard)
        return

    # ── Speiseplan ──

    if data == "day_today":
        await send_meals_for_date(date.today(), update, context)

    elif data == "day_tomorrow":
        await send_meals_for_date(date.today() + timedelta(days=1), update, context)

    elif data == "show_weekdays":
        await query.edit_message_text(
            text=t("weekday_title", lang),
            parse_mode="HTML",
            reply_markup=build_weekday_keyboard(lang),
        )

    elif data.startswith("weekday_"):
        weekday_num = int(data.split("_")[1])
        target_date = mensa_api.get_date_for_weekday(weekday_num)
        await send_meals_for_date(target_date, update, context)

    elif data == "back_to_main":
        await query.edit_message_text(
            text=formatting.format_welcome(lang),
            parse_mode="HTML",
            reply_markup=build_main_keyboard(lang),
        )

    # ── Standort ──

    elif data == "location_menu" or data.startswith("set_loc_"):
        if data.startswith("set_loc_"):
            choice = data.removeprefix("set_loc_")
            if choice in mensa_api.LOCATIONS:
                context.user_data["location"] = choice
        location = get_location(context)
        await edit_message(query, formatting.format_location_menu(location, lang), build_location_keyboard(location, lang))

    # ── Filter ──

    elif data == "filter_menu":
        settings = get_settings(context)
        await edit_message(query, formatting.format_filter_menu(settings, lang), build_filter_keyboard(lang))

    elif data == "filter_reset":
        settings = get_settings(context)
        settings.update(filters.default_settings())
        await edit_message(query, formatting.format_filter_menu(settings, lang), build_filter_keyboard(lang))

    elif data == "filter_diet" or data.startswith("set_diet_"):
        settings = get_settings(context)
        if data.startswith("set_diet_"):
            choice = data.removeprefix("set_diet_")
            settings["diet"] = None if choice == "all" else choice
        await edit_message(query, formatting.format_filter_menu(settings, lang), build_diet_keyboard(settings, lang))

    elif data == "filter_kcal" or data.startswith("set_kcal_"):
        settings = get_settings(context)
        if data.startswith("set_kcal_"):
            choice = data.removeprefix("set_kcal_")
            settings["max_kcal"] = None if choice == "all" else int(choice)
        await edit_message(query, formatting.format_filter_menu(settings, lang), build_kcal_keyboard(settings, lang))

    elif data == "filter_price" or data.startswith("set_price_"):
        settings = get_settings(context)
        if data.startswith("set_price_"):
            choice = data.removeprefix("set_price_")
            settings["max_price"] = None if choice == "all" else int(choice)
        await edit_message(query, formatting.format_filter_menu(settings, lang), build_price_keyboard(settings, lang))

    elif data == "filter_allergy" or data.startswith("toggle_excl_"):
        settings = get_settings(context)
        if data.startswith("toggle_excl_"):
            key = data.removeprefix("toggle_excl_")
            if key in settings["exclude"]:
                settings["exclude"].remove(key)
            else:
                settings["exclude"].append(key)
        await edit_message(query, formatting.format_filter_menu(settings, lang), build_intolerance_keyboard(settings, lang))


# ── Bot starten ───────────────────────────────────────────────

BOT_COMMANDS_DE = [
    BotCommand("heute", "Speiseplan für heute"),
    BotCommand("morgen", "Speiseplan für morgen"),
    BotCommand("woche", "Wochentag auswählen"),
    BotCommand("standort", "Mensa bzw. Standort wechseln"),
    BotCommand("filter", "Nach vegan, Kalorien, Preis oder Allergenen filtern"),
    BotCommand("favoriten", t("cmd_favoriten", "de")),
    BotCommand("wochenplan", t("cmd_wochenplan", "de")),
    BotCommand("kalender", t("cmd_kalender", "de")),
    BotCommand("rolle", t("cmd_rolle", "de")),
    BotCommand("benachrichtigung", t("cmd_benachrichtigung", "de")),
    BotCommand("suche", "Gericht suchen, z.B. /suche pasta"),
    BotCommand("hilfe", "Hilfe anzeigen"),
]

BOT_COMMANDS_EN = [
    BotCommand("heute", "Today's menu"),
    BotCommand("morgen", "Tomorrow's menu"),
    BotCommand("woche", "Choose weekday"),
    BotCommand("standort", "Change location"),
    BotCommand("filter", "Filter by vegan, calories, price or allergens"),
    BotCommand("favoriten", t("cmd_favoriten", "en")),
    BotCommand("wochenplan", t("cmd_wochenplan", "en")),
    BotCommand("kalender", t("cmd_kalender", "en")),
    BotCommand("rolle", t("cmd_rolle", "en")),
    BotCommand("benachrichtigung", t("cmd_benachrichtigung", "en")),
    BotCommand("suche", "Search dish, e.g. /suche pasta"),
    BotCommand("hilfe", "Show help"),
]


async def set_commands(app: Application):
    """Befehlsliste bei Telegram registrieren (Deutsch + Englisch)."""
    await app.bot.set_my_commands(BOT_COMMANDS_DE, language_code="de")
    await app.bot.set_my_commands(BOT_COMMANDS_EN, language_code="en")
    await app.bot.set_my_commands(BOT_COMMANDS_DE)


def main():
    """Bot erstellen und Long Polling starten."""
    if not BOT_TOKEN:
        print("❌ Kein BOT_TOKEN in .env gefunden!")
        return

    app = Application.builder().token(BOT_TOKEN).post_init(set_commands).build()

    # Command-Handler
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("hilfe", cmd_start))
    app.add_handler(CommandHandler("heute", cmd_heute))
    app.add_handler(CommandHandler("morgen", cmd_morgen))
    app.add_handler(CommandHandler("woche", cmd_woche))
    app.add_handler(CommandHandler("filter", cmd_filter))
    app.add_handler(CommandHandler("standort", cmd_standort))
    app.add_handler(CommandHandler("suche", cmd_suche))
    app.add_handler(CommandHandler("favoriten", cmd_favoriten))
    app.add_handler(CommandHandler("wochenplan", cmd_wochenplan))
    app.add_handler(CommandHandler("kalender", cmd_kalender))
    app.add_handler(CommandHandler("rolle", cmd_rolle))
    app.add_handler(CommandHandler("benachrichtigung", cmd_benachrichtigung))

    # Button-Handler
    app.add_handler(CallbackQueryHandler(handle_button))

    # Täglicher Job: Favoriten-Benachrichtigungen um 7:00 Uhr (CET/CEST)
    from datetime import time as dt_time, timezone
    # UTC+1 (CET) – im Sommer ist es CEST (UTC+2), aber 7:00 CET = 8:00 CEST
    # ist ein guter Kompromiss für Mensa-Öffnung
    cet = timezone(timedelta(hours=1))
    app.job_queue.run_daily(
        notify_favorites_job,
        time=dt_time(hour=7, minute=0, tzinfo=cet),
        name="daily_fav_notify",
    )

    print("✅ MensaBot gestartet! Drücke Strg+C zum Beenden.")
    print("🔔 Favoriten-Benachrichtigungen: täglich um 07:00 Uhr (CET)")

    if sys.version_info >= (3, 14):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
