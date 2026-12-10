# THI MensaBot 🍽

Telegram-Bot für die Speisepläne rund um die THI (Technische Hochschule Ingolstadt).  
Daten werden über die [Neuland GraphQL API](https://api.neuland.app/graphql) abgerufen.

## Voraussetzungen

- Python 3.10 oder neuer ([Download](https://www.python.org/downloads/))
- Ein Telegram-Account
- Ein Telegram Bot-Token (über [@BotFather](https://t.me/BotFather))

## Installation

1. **Ordner herunterladen** und im Terminal/PowerShell öffnen:
   ```
   cd pfad\zum\mensa-bot
   ```

2. **Abhängigkeiten installieren:**
   ```
   pip install -r requirements.txt
   ```

3. **Bot-Token einrichten:**
   ```
   copy .env.example .env
   ```
   Dann die `.env`-Datei öffnen und `HIER_DEINEN_TOKEN_EINTRAGEN` durch den
   echten Bot-Token ersetzen.

4. **Bot starten:**
   ```
   python bot.py
   ```

Der Bot läuft nun und antwortet in Telegram auf Befehle.  
Zum Beenden: `Strg+C` im Terminal drücken.

## Befehle

| Befehl       | Beschreibung                                      |
|--------------|---------------------------------------------------|
| /start       | Willkommensnachricht und Buttons                   |
| /heute       | Speiseplan für heute                               |
| /morgen      | Speiseplan für morgen                              |
| /woche       | Wochentag per Button auswählen                     |
| /standort    | Mensa bzw. Standort wechseln                       |
| /filter      | Nach vegan, Kalorien oder Allergenen filtern        |
| /wochenplan  | Wochenplan als HTML-Datei zum Ausdrucken            |
| /suche       | Gericht suchen, z.B. `/suche pasta`                |
| /hilfe       | Hilfe anzeigen                                     |

## Features

- **Vier Standorte:** Mensa Ingolstadt, Mensa Neuburg, Reimanns, Canisius
- **Filter:** Ernährungsform (vegan, vegetarisch, Fleisch, Fisch), Kalorien-Obergrenze, 14 Unverträglichkeiten (Gluten, Laktose, Nüsse etc.)
- **Wochenplan:** HTML-Datei zum Speichern oder Ausdrucken (druckoptimiert, A4 quer)
- **Suche:** Gericht in allen verfügbaren Tagen suchen
- **Button-Navigation:** Alle Funktionen per InlineKeyboard-Buttons bedienbar
- **Caching:** 30-Minuten-Cache vermeidet unnötige API-Aufrufe

## Verwendete APIs

- **Telegram Bot API** – Kommunikation mit Telegram-Nutzern  
  https://core.telegram.org/bots/api

- **Neuland GraphQL API** – Speiseplandaten der THI-Mensen  
  https://api.neuland.app/graphql  
  Betrieben von [Neuland Ingolstadt e.V.](https://neuland-ingolstadt.de/)  
  Liefert Speisepläne für ca. 10 Tage im Voraus (Mensen) bzw. die laufende Woche (Reimanns, Canisius).

> **Hinweis zur API-Wahl:** Die in der Aufgabenstellung genannte
> [OpenMensa-API](https://doc.openmensa.org/api/v2/) (Mensa-ID 272)
> liefert seit längerer Zeit keine Daten mehr (leere Antworten für alle Mensen).
> Daher verwenden wir die Neuland API, die auch von der offiziellen
> THI-Studenten-App genutzt wird und zuverlässig funktioniert.

## Projektstruktur

| Datei             | Beschreibung                                                |
|-------------------|-------------------------------------------------------------|
| `bot.py`          | Hauptdatei: Bot-Setup, Command- und Button-Handler, Start   |
| `mensa_api.py`    | API-Aufrufe an die Neuland GraphQL API (mit Cache)          |
| `formatting.py`   | Formatierung aller Telegram-Nachrichten (HTML)              |
| `filters.py`      | Filterlogik: Ernährungsform, Kalorien, Unverträglichkeiten  |
| `wochenplan.py`   | Wochenplan-Erstellung als druckfertige HTML-Datei           |
| `requirements.txt`| Python-Abhängigkeiten                                       |
| `.env.example`    | Vorlage für die Token-Konfiguration                         |
| `.env`            | Eigene Konfiguration mit Bot-Token (nicht committen!)       |
| `README.md`       | Diese Dokumentation                                         |

## Technologie-Stack

- **Python 3** – Programmiersprache
- **python-telegram-bot 21.x** – Telegram Bot Framework (async, Polling-Modus)
- **requests** – HTTP-Bibliothek für GraphQL-Anfragen
- **python-dotenv** – Laden von Umgebungsvariablen aus .env-Dateien

## Hinweis

Der Bot-Token in der `.env`-Datei ist geheim und darf nicht geteilt oder
in ein Repository hochgeladen werden. Die `.gitignore` schließt die Datei
automatisch aus.

---

Freies Projekt – Internettechnologien, THI, WS 2026/2027
