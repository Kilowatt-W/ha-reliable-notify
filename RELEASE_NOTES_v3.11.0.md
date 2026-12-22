# Reliable Notify v3.11.0

## Deutsch
- **Meine Benachrichtigungen:** neue Seite `/reliable-notify-history` für **jeden** HA-Benutzer mit den letzten Nachrichten an die eigenen Geräte, nach Tagen sortiert, mit Suche. Auch als Lovelace-Karte `custom:reliable-notify-history-card`.
- **Direkt aus der App dorthin:** *Einstellungen → Meine Benachrichtigungen → Tippen auf eine App-Benachrichtigung öffnet*. Die Seite öffnet sich, die angetippte Nachricht ist aufgeklappt und hervorgehoben. Gilt für Nachrichten ohne eigenes `clickAction`/`url`. Standardmäßig unverändert, ebenso der Eintrag in der Seitenleiste (aus).
- **Zuordnung:** Companion-Apps gehören automatisch zum Benutzer, der in der App angemeldet ist, dazu die Kanäle verknüpfter Personen. Weitere Ziele (z. B. der eigene Telegram-Chat) lassen sich je Benutzer ankreuzen. Gefiltert wird auf dem Server; andere Benutzer oder alle Nachrichten sehen nur Administratoren.
- **Einstellungen als Formular statt YAML/JSON:** Allgemein (bisher nur im HA-Dialog), Wiederholungen, Ruhezeiten mit Uhrzeitfeldern, Limits, Archiv-Aufbewahrung mit eigenen Nachrichtentypen, direkte Benachrichtigungen, Testmodus und Loglevel. Die JSON-Felder der Karte sind durch einen Link dorthin ersetzt.
- **Fehlversuche sichtbar:** Jeder Fehlversuch steht mit Zeit und Ursache in der Fehleranalyse, auch wenn die Nachricht danach ankam. Die Kachel zeigt *Fehlversuche (24 h)* statt des Zählers seit der Installation. Der tägliche Fehlerbericht enthält weiterhin nur nicht zugestellte und noch wartende Nachrichten.
- **Fix:** Verbindungsfehler wie `httpx.ConnectError` (Telegram) werden als Netzwerkfehler eingeordnet statt als „Unbekannter Fehler“.
- Verlauf besser lesbar: Titel ohne `**…**` und HTML, Nachrichten ohne Titel mit Textanfang, Hinweis „nach n Versuchen“.

## English
- **My notifications:** new page `/reliable-notify-history` for **every** HA user with the latest notifications sent to their own devices, grouped by day, with search. Also available as the Lovelace card `custom:reliable-notify-history-card`.
- **Straight from the app:** *Settings → My notifications → Tapping an app notification opens*. The page opens with the tapped notification expanded and highlighted. Applies to notifications without their own `clickAction`/`url`. Unchanged by default, as is the sidebar entry (off).
- **Assignment:** Companion apps belong to the user signed in to the app, plus the channels of linked people. Further targets (e.g. a personal Telegram chat) can be ticked per user. The filter runs on the server; only administrators can view another user or all notifications.
- **Settings as forms instead of YAML/JSON:** general options (previously only in the HA dialog), retries, quiet hours with time fields, limits, archive retention with own message types, direct notifications, test mode and log levels. The card's JSON fields are replaced by a link to them.
- **Failed attempts are visible:** every failed attempt is listed with time and cause in the failure analysis, even if the notification arrived afterwards. The tile shows *Failed attempts (24 h)* instead of the counter since installation. The daily failure report still only contains undelivered and still waiting notifications.
- **Fix:** connection errors such as `httpx.ConnectError` (Telegram) are classified as network errors instead of "Unknown error".
- More readable history: titles without `**…**` and HTML, untitled notifications show the start of their text, note "after n attempts".

Update through Marketplace, restart Home Assistant and reload the browser once. / Über Marketplace aktualisieren, Home Assistant neu starten und die Browseransicht einmal neu laden.
