# Reliable Notify v3.10.0

## Deutsch
Neu: ein Verlauf **aller** Benachrichtigungen, auch der, die an Reliable Notify vorbeigehen.
- **Direkte Benachrichtigungen protokollieren** (Einstellungen, standardmäßig aus): Reliable Notify zeichnet dann auch jeden `notify.*`-Aufruf aus Automationen, Skripten, der Oberfläche oder anderen Integrationen auf, auf Wunsch auch `persistent_notification.create` (Glocke). Der Aufruf wird nur mitgelesen, nie verändert oder verzögert.
- **Nachrichten → Verlauf aller Benachrichtigungen:** Archiv und direkte Aufrufe in einer Zeitleiste, mit Filter *Alle / Reliable Notify / Direkt*, Suche, Absender (Automation, Skript, Benutzer) und Detailansicht (Text, Ziele, Gruppenmitglieder, Tag/Kanal/Gruppe, Schaltflächen).
- **Wer direkt sendet:** die Absender der letzten 30 Tage nach Anzahl, mit Link zur Automation im HA-Editor und zur Automation-Migration. Das sind die Nachrichten ohne Wiederholung und Zustellprüfung, die sich auf Reliable Notify umstellen lassen.
- Status direkter Nachrichten: aufgerufen, ersetzt (gleicher `tag`), geleert (`clear_notification`), beantwortet (Companion-Schaltfläche getippt). Ein Aufruf an eine Notify-Gruppe ist ein Eintrag; die Aufrufe der Gruppe an ihre Mitglieder stehen dort als *Gruppenmitglieder*.
- Nichts doppelt: eigene Zustellungen (auch über klassische Notify-Gruppen), die eigenen Notify-Entitäten, `notify.reliable_*`, Companion-Befehle und die eigenen Glocken-Einträge werden nicht protokolliert. Dazu eine Ausschlussliste für Aktionen und Entitäten.
- Datenschutz: nur Titel, Text (max. 2000 Zeichen), Ziele, Absender und wenige Anzeigefelder; Links und Bildpfade ohne Query und Fragment. Lokal in `reliable_notify.db`, höchstens 2000 Einträge, Aufbewahrung 1–365 Tage (Standard 30), Löschen per Knopf. Nur für Administratoren.

## English
New: a history of **all** notifications, including those that bypass Reliable Notify.
- **Record direct notifications** (Settings, off by default): Reliable Notify then also records every `notify.*` call from automations, scripts, the UI or other integrations, optionally also `persistent_notification.create` (bell). The call is only read, never changed or delayed.
- **Messages → History of all notifications:** archive and direct calls in one timeline, with an *All / Reliable Notify / Direct* filter, search, the sender (automation, script, user) and a detail view (text, targets, group members, tag/channel/group, buttons).
- **Who sends directly:** the senders of the last 30 days by count, with a link to the automation in the HA editor and to the automation migration. These are the notifications without retries or delivery checks that can be moved to Reliable Notify.
- Status of direct notifications: called, replaced (same `tag`), cleared (`clear_notification`), answered (Companion button tapped). A call to a notify group is one entry; the calls the group makes to its members are listed there as *Group members*.
- Nothing twice: own deliveries (also through legacy notify groups), its own notify entities, `notify.reliable_*`, Companion commands and its own bell entries are not recorded. Plus an exclusion list for actions and entities.
- Privacy: only title, text (max. 2000 characters), targets, sender and a few display fields; links and image paths without query and fragment. Stored locally in `reliable_notify.db`, at most 2000 entries, retention 1–365 days (default 30), delete button. Administrators only.

Update through Marketplace, restart Home Assistant, reload the browser once and turn the history on under Settings. / Über Marketplace aktualisieren, Home Assistant neu starten, die Browseransicht einmal neu laden und den Verlauf unter Einstellungen einschalten.
