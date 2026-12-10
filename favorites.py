"""
favorites.py – Favoritenverwaltung mit SQLite

Speichert Lieblingsgerichte pro User persistent in einer SQLite-Datenbank.
Ermöglicht das Hinzufügen, Entfernen und Prüfen von Favoriten.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "favorites.db")

def _get_connection() -> sqlite3.Connection:
    """Datenbankverbindung herstellen und Tabellen erstellen falls nötig."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS favorites (
            user_id INTEGER NOT NULL,
            dish_name TEXT NOT NULL,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, dish_name)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS notification_prefs (
            user_id INTEGER PRIMARY KEY,
            enabled INTEGER NOT NULL DEFAULT 1,
            location TEXT NOT NULL DEFAULT 'mensa'
        )
    """)
    conn.commit()
    return conn


def add_favorite(user_id: int, dish_name: str) -> bool:
    """Gericht zu den Favoriten hinzufügen. Gibt True zurück wenn neu hinzugefügt."""
    conn = _get_connection()
    try:
        conn.execute(
            "INSERT OR IGNORE INTO favorites (user_id, dish_name) VALUES (?, ?)",
            (user_id, dish_name),
        )
        conn.commit()
        return conn.total_changes > 0
    finally:
        conn.close()


def remove_favorite(user_id: int, dish_name: str) -> bool:
    """Gericht aus den Favoriten entfernen. Gibt True zurück wenn entfernt."""
    conn = _get_connection()
    try:
        cursor = conn.execute(
            "DELETE FROM favorites WHERE user_id = ? AND dish_name = ?",
            (user_id, dish_name),
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def get_favorites(user_id: int) -> list[str]:
    """Alle Favoriten eines Users als Liste von Gerichtnamen zurückgeben."""
    conn = _get_connection()
    try:
        rows = conn.execute(
            "SELECT dish_name FROM favorites WHERE user_id = ? ORDER BY added_at DESC",
            (user_id,),
        ).fetchall()
        return [row[0] for row in rows]
    finally:
        conn.close()


def is_favorite(user_id: int, dish_name: str) -> bool:
    """Prüft, ob ein Gericht ein Favorit des Users ist."""
    conn = _get_connection()
    try:
        row = conn.execute(
            "SELECT 1 FROM favorites WHERE user_id = ? AND dish_name = ?",
            (user_id, dish_name),
        ).fetchone()
        return row is not None
    finally:
        conn.close()


def check_favorites_today(user_id: int, meals: list) -> list[dict]:
    """Prüft welche Favoriten heute auf dem Speiseplan stehen."""
    favs = get_favorites(user_id)
    if not favs:
        return []

    fav_set = {f.lower() for f in favs}
    matches = []
    for meal in meals:
        if meal.get("name", "").lower() in fav_set:
            matches.append(meal)
    return matches


def count_favorites(user_id: int) -> int:
    """Anzahl der Favoriten eines Users."""
    conn = _get_connection()
    try:
        row = conn.execute(
            "SELECT COUNT(*) FROM favorites WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        return row[0]
    finally:
        conn.close()


def clear_favorites(user_id: int) -> int:
    """Alle Favoriten eines Users löschen. Gibt Anzahl gelöschter zurück."""
    conn = _get_connection()
    try:
        cursor = conn.execute(
            "DELETE FROM favorites WHERE user_id = ?",
            (user_id,),
        )
        conn.commit()
        return cursor.rowcount
    finally:
        conn.close()


# ── Benachrichtigungen ──────────────────────────────────────────

def get_all_users_with_favorites() -> list[int]:
    """Alle User-IDs zurückgeben, die mindestens einen Favoriten haben."""
    conn = _get_connection()
    try:
        rows = conn.execute(
            "SELECT DISTINCT user_id FROM favorites"
        ).fetchall()
        return [row[0] for row in rows]
    finally:
        conn.close()


def set_notification_pref(user_id: int, enabled: bool, location: str = "mensa") -> None:
    """Benachrichtigungs-Einstellung für einen User speichern."""
    conn = _get_connection()
    try:
        conn.execute(
            """INSERT INTO notification_prefs (user_id, enabled, location)
               VALUES (?, ?, ?)
               ON CONFLICT(user_id) DO UPDATE SET enabled = ?, location = ?""",
            (user_id, int(enabled), location, int(enabled), location),
        )
        conn.commit()
    finally:
        conn.close()


def get_notification_pref(user_id: int) -> bool:
    """Prüft ob Benachrichtigungen für einen User aktiv sind (Standard: aus)."""
    conn = _get_connection()
    try:
        row = conn.execute(
            "SELECT enabled FROM notification_prefs WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        return bool(row[0]) if row else False
    finally:
        conn.close()


def get_users_with_notifications_enabled() -> list[int]:
    """Alle User-IDs zurückgeben, die Benachrichtigungen aktiviert haben."""
    conn = _get_connection()
    try:
        rows = conn.execute(
            """SELECT np.user_id FROM notification_prefs np
               INNER JOIN (SELECT DISTINCT user_id FROM favorites) f
               ON np.user_id = f.user_id
               WHERE np.enabled = 1"""
        ).fetchall()
        return [row[0] for row in rows]
    finally:
        conn.close()
