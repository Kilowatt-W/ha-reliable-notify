/* Shared German/English UI catalog. HA language selects German; all other languages fall back to English. */
const RN_TRANSLATIONS = [
  [
    "Erfolgreich",
    "Successful"
  ],
  [
    "HA-Aktion",
    "HA action"
  ],
  [
    "Notify-Zielentität",
    "Notify target entity"
  ],
  [
    "Transportparameter",
    "Transport parameters"
  ],
  [
    "Person-Entität",
    "Person entity"
  ],
  [
    "Kanäle und Empfänger",
    "Channels and recipients"
  ],
  [
    "Bevorzugte Kanäle nach Priorität",
    "Preferred channels by priority"
  ],
  [
    "Kanäle nach Zone und Priorität",
    "Channels by zone and priority"
  ],
  [
    "Priorität",
    "Priority"
  ],
  [
    "Empfänger",
    "Recipients"
  ],
  [
    "Nachricht",
    "Message"
  ],
  [
    "Titel",
    "Title"
  ],
  [
    "Nachrichtentyp",
    "Message type"
  ],
  [
    "Archivierung",
    "Archiving"
  ],
  [
    "Aufbewahrung (Tage)",
    "Retention (days)"
  ],
  [
    "Gültigkeit (Sekunden)",
    "Lifetime (seconds)"
  ],
  [
    "Zustellstrategie",
    "Delivery strategy"
  ],
  [
    "Nur senden, wenn",
    "Only send if"
  ],
  [
    "Entität",
    "Entity"
  ],
  [
    "Zustand",
    "State"
  ],
  [
    "Testmodus",
    "Test mode"
  ],
  [
    "Ruhezeiten",
    "Quiet hours"
  ],
  [
    "Loglevel je Transport",
    "Log level by transport"
  ],
  [
    "Betroffene Testempfänger (leer = alle)",
    "Affected test recipients (empty = all)"
  ],
  [
    "Aufträge pro Minute und Benutzer",
    "Requests per minute and user"
  ],
  [
    "Bestätigung und Eskalation",
    "Acknowledgement and escalation"
  ],
  [
    "Bestätigung erforderlich",
    "Acknowledgement required"
  ],
  [
    "Eskalationsstufen",
    "Escalation steps"
  ],
  [
    "Nach Sekunden",
    "After seconds"
  ],
  [
    "Aktiviert",
    "Enabled"
  ],
  [
    "Beginn (HH:MM)",
    "Start (HH:MM)"
  ],
  [
    "Ende (HH:MM)",
    "End (HH:MM)"
  ],
  [
    "Während Ruhezeit erlaubte Prioritäten",
    "Priorities allowed during quiet hours"
  ],
  [
    "Versuche pro Minute und Ziel",
    "Attempts per minute and target"
  ],
  [
    "Digest-Zeitfenster (Sekunden)",
    "Digest window (seconds)"
  ],
  [
    "Maximale Versuche (0 = unbegrenzt)",
    "Maximum attempts (0 = unlimited)"
  ],
  [
    "Basisabstand (Sekunden)",
    "Base delay (seconds)"
  ],
  [
    "Maximaler Abstand (Sekunden)",
    "Maximum delay (seconds)"
  ],
  [
    "Information",
    "Information"
  ],
  [
    "Warnung",
    "Warning"
  ],
  [
    "Kritisch",
    "Critical"
  ],
  [
    "Telegram-Chat-ID",
    "Telegram chat ID"
  ],
  [
    "Telegram-Konfiguration",
    "Telegram configuration"
  ],
  [
    "Thema",
    "Topic"
  ],
  [
    "HTTPS-Basis-URL",
    "HTTPS base URL"
  ],
  [
    "Private Zieladressen erlauben",
    "Allow private target addresses"
  ],
  [
    "HTTP-Header",
    "HTTP headers"
  ],
  [
    "HTTP-Methode",
    "HTTP method"
  ],
  [
    "Telegram-Textformat",
    "Telegram text format"
  ],
  [
    "Lautlos senden",
    "Send silently"
  ],
  [
    "Mobilgerät",
    "Mobile device"
  ],
  [
    "E-Mail",
    "Email"
  ],
  [
    "Companion-App",
    "Companion app"
  ],
  [
    "YAML-Ansicht einblenden (nur Vorschau, ggf. mit Zugangsdaten)",
    "Show YAML (preview only; may contain credentials)"
  ],
  [
    ": Zahl erforderlich",
    ": number required"
  ],
  [
    "Feld existiert bereits",
    "Field already exists"
  ],
  [
    "Eintrag",
    "Entry"
  ],
  [
    "Entfernen",
    "Remove"
  ],
  [
    "Name des Feldes / Kanals / der Zone",
    "Field / channel / zone name"
  ],
  [
    "Eigenes Transportfeld",
    "Custom transport field"
  ],
  [
    "Eigenes Transportfeld …",
    "Custom transport field …"
  ],
  [
    "Text",
    "Text"
  ],
  [
    "Zahl",
    "Number"
  ],
  [
    "Schalter",
    "Switch"
  ],
  [
    "Liste",
    "List"
  ],
  [
    "Felder",
    "Fields"
  ],
  [
    "Eintrag hinzufügen",
    "Add entry"
  ],
  [
    "Feld hinzufügen",
    "Add field"
  ],
  [
    "Name erforderlich",
    "Name required"
  ],
  [
    "Ungültiger Name",
    "Invalid name"
  ],
  [
    "Benachrichtigungen • Zustellung • Eskalation • Diagnose",
    "Notifications • Delivery • Escalation • Diagnostics"
  ],
  [
    "Nachrichten",
    "Messages"
  ],
  [
    "Ziele & Personen",
    "Targets & people"
  ],
  [
    "Eskalationen",
    "Escalations"
  ],
  [
    "Statistik",
    "Statistics"
  ],
  [
    "Vorlagen",
    "Templates"
  ],
  [
    "Profile & API",
    "Profiles & API"
  ],
  [
    "Automation-Migration",
    "Automation migration"
  ],
  [
    "Einstellungen",
    "Settings"
  ],
  [
    "Die Verwaltungsfunktionen sind nur für Home-Assistant-Administratoren freigegeben.",
    "Administration is only available to Home Assistant administrators."
  ],
  [
    "Queue, Dead Letters und Archiv",
    "Queue, dead letters and archive"
  ],
  [
    "Hier neue Ziele anlegen: Unter Ziele / Empfänger auf „Neues Ziel anlegen“ klicken, einen Namen vergeben, HA-Aktion und gegebenenfalls Zielentität oder Transportparameter ausfüllen und speichern. Diesen Namen anschließend als Empfänger verwenden. Das optionale Standardziel ist nur ein Fallback für Nachrichten ohne explizite Empfänger.",
    "Create targets here: under Targets / recipients, click “Add target”, enter a name, select the HA action and any target entity or transport parameters, then save. Use that name as the recipient. The optional default target is only a fallback for messages without explicit recipients."
  ],
  [
    "Empfänger werden geladen …",
    "Loading recipients …"
  ],
  [
    "Ziele / Empfänger",
    "Targets / recipients"
  ],
  [
    "Gruppen",
    "Groups"
  ],
  [
    "Personen",
    "People"
  ],
  [
    "Eindeutiger Name",
    "Unique name"
  ],
  [
    "Neues Ziel anlegen",
    "Add target"
  ],
  [
    "Neue Gruppe anlegen",
    "Add group"
  ],
  [
    "Neue Person anlegen",
    "Add person"
  ],
  [
    "Speichern",
    "Save"
  ],
  [
    "Zum Umbenennen neuen Eintrag anlegen und den alten gezielt löschen.",
    "To rename, create a new entry and explicitly delete the old one."
  ],
  [
    "Gespeichert. Zum Aktualisieren der Liste diesen Bereich erneut öffnen.",
    "Saved. Reopen this section to refresh the list."
  ],
  [
    "Eintrag löschen",
    "Delete entry"
  ],
  [
    "UI-Eintrag ",
    "UI entry "
  ],
  [
    " löschen?",
    ": delete?"
  ],
  [
    "Unbestätigte Alarme",
    "Unacknowledged alerts"
  ],
  [
    "Lade ...",
    "Loading ..."
  ],
  [
    "ID: ",
    "ID: "
  ],
  [
    "Bestätigen",
    "Acknowledge"
  ],
  [
    "15 Min. verschieben",
    "Snooze 15 minutes"
  ],
  [
    "Sofort eskalieren",
    "Escalate now"
  ],
  [
    "Keine offenen Bestätigungen.",
    "No pending acknowledgements."
  ],
  [
    "Testbare Eskalationskette anlegen",
    "Create a testable escalation chain"
  ],
  [
    "Alarmtext",
    "Alert text"
  ],
  [
    "Dedup-Schlüssel",
    "Deduplication key"
  ],
  [
    "Erster Empfänger",
    "Initial recipient"
  ],
  [
    "Eskalationsempfänger",
    "Escalation recipient"
  ],
  [
    "Eskalation nach Sekunden",
    "Escalation delay (seconds)"
  ],
  [
    "Nur simulieren",
    "Simulate only"
  ],
  [
    "Alarm wirklich einreihen",
    "Queue real alert"
  ],
  [
    "Dieser Alarm wird tatsächlich verschickt. Fortfahren?",
    "This alert will actually be sent. Continue?"
  ],
  [
    "Telegram: gesendete Nachricht bearbeiten / entfernen",
    "Telegram: edit / delete sent message"
  ],
  [
    "Erfordert bekannte telegram_sent-Nachrichtenkennung und passenden konfigurierten Chat. Direktaufruf ohne Queue-Retry.",
    "Requires a known telegram_sent message ID and a matching configured chat. Direct call without queue retry."
  ],
  [
    "z.B. telegram_wolfgang",
    "e.g. telegram_wolfgang"
  ],
  [
    "Dedup-Schlüssel der versendeten Meldung",
    "Deduplication key of sent message"
  ],
  [
    "Neuer Nachrichtentext (nur bei edit)",
    "New message text (edit only)"
  ],
  [
    "Reliable-Notify-Telegram-Empfänger",
    "Reliable Notify Telegram recipient"
  ],
  [
    "Aktion",
    "Action"
  ],
  [
    "Neue Nachricht",
    "New message"
  ],
  [
    "Telegram-Aktion ausführen",
    "Run Telegram action"
  ],
  [
    "Empfänger und Dedup-Schlüssel erforderlich",
    "Recipient and deduplication key required"
  ],
  [
    "Neuer Text fehlt",
    "New text is missing"
  ],
  [
    "Diese Aktion verändert eine bereits zugestellte Telegram-Nachricht. Fortfahren?",
    "This action changes an already delivered Telegram message. Continue?"
  ],
  [
    "Simulation ohne Versand",
    "Simulation without delivery"
  ],
  [
    "Zeigt Routing, Aufbewahrung und Ruhezeiten an. Keine Queue-Einträge oder Push-Nachrichten.",
    "Preview routing, retention and quiet hours. No queue entries or push messages."
  ],
  [
    "Fenster seit 90 Minuten offen",
    "Window open for 90 minutes"
  ],
  [
    "Versand simulieren",
    "Simulate delivery"
  ],
  [
    "Transportstatistik & Systemzustand",
    "Transport statistics & system health"
  ],
  [
    " Tage",
    " days"
  ],
  [
    "Aktualisieren",
    "Refresh"
  ],
  [
    "Diagnose (ohne Nachrichtentexte) exportieren",
    "Export diagnostics (without message bodies)"
  ],
  [
    "Tägliche Zustellungen (letzte 30 Tage)",
    "Daily deliveries (last 30 days)"
  ],
  [
    " versendet",
    " sent"
  ],
  [
    "Noch keine Tagesstatistiken",
    "No daily statistics yet"
  ],
  [
    "Lade …",
    "Loading …"
  ],
  [
    "Name: Kleinbuchstaben, Ziffern und Unterstriche; mit Buchstaben beginnen.",
    "Name: use lowercase letters, digits and underscores; start with a letter."
  ],
  [
    "Doppelter Name: ",
    "Duplicate name: "
  ],
  [
    "Neu anlegen",
    "Add new"
  ],
  [
    "Wiederverwendbare Vorlagen",
    "Reusable templates"
  ],
  [
    "Benachrichtigungsprofile",
    "Notification profiles"
  ],
  [
    "Externe API",
    "External API"
  ],
  [
    "Nur HA-Administratoren mit Bearer-Token und ausdrücklich freigegebene Empfänger.",
    "HA administrators with bearer tokens and explicitly allowed recipients only."
  ],
  [
    "API-Einstellungen speichern",
    "Save API settings"
  ],
  [
    "Bestehende Automationen prüfen",
    "Check existing automations"
  ],
  [
    "Liest automations.yaml und scripts.yaml ausschließlich lesend. Es werden keine Dateien, Automationen oder Skripte verändert. Vorschläge bei Mehrdeutigkeiten sind ausdrücklich zu prüfen.",
    "Read-only scan of automations.yaml and scripts.yaml. No files, automations or scripts are changed by scanning. Review ambiguous suggestions explicitly."
  ],
  [
    "Benachrichtigungen analysieren",
    "Analyse notifications"
  ],
  [
    "Vorschläge als JSON herunterladen",
    "Download suggestions as JSON"
  ],
  [
    " direkte Vorschläge • ",
    " direct suggestions • "
  ],
  [
    " manuell zu prüfen",
    " to review manually"
  ],
  [
    " Treffer",
    " matches"
  ],
  [
    "manuelle Prüfung",
    "manual review"
  ],
  [
    "Einzelne Änderung mit Backup übernehmen",
    "Apply single change with backup"
  ],
  [
    "Nur dieser EINE Paket-Eintrag wird geändert. Backup wird erstellt. Keine automatische HA-Neuladung. Fortfahren?",
    "Only this ONE package entry will change. A backup will be created. No automatic HA reload. Continue?"
  ],
  [
    "Geändert. Backup: ",
    "Changed. Backup: "
  ],
  [
    " — Paket-Automationen über HA neu laden.",
    " — Reload package automations in HA."
  ],
  [
    "Alle Betriebsoptionen stehen gemeinsam im HA-Konfigurationsdialog. Neue Ziele und Empfänger unter „Ziele & Personen“ anlegen; Profile und Vorlagen in den gleichnamigen Bereichen bearbeiten.",
    "All operating options are in the HA configuration dialog. Add new targets and recipients under “Targets & people”; edit profiles and templates in their respective tabs."
  ],
  [
    "Alle Integrationsoptionen öffnen",
    "Open all integration options"
  ],
  [
    "Wiederholungen",
    "Retries"
  ],
  [
    "Archiv-Aufbewahrung (Tage)",
    "Archive retention (days)"
  ],
  [
    "Ruhezeiten, Limits und Digest",
    "Quiet hours, limits and digest"
  ],
  [
    "Testmodus und Transport-Logging",
    "Test mode and transport logging"
  ],
  [
    "Home Assistant nicht verfügbar",
    "Home Assistant unavailable"
  ],
  [
    "Schließen",
    "Close"
  ],
  [
    "Benachrichtigung",
    "Notification"
  ],
  [
    "Archiv: ",
    "Archive: "
  ],
  [
    "Keine archivierten Benachrichtigungen",
    "No archived notifications"
  ],
  [
    "Archivfehler: ",
    "Archive error: "
  ],
  [
    "Warteschlange",
    "Queue"
  ],
  [
    "Fehlgeschlagene Nachrichten",
    "Dead letters"
  ],
  [
    "Alle fehlgeschlagenen erneut versuchen",
    "Retry all dead"
  ],
  [
    "Alle wartenden erneut versuchen",
    "Retry all pending"
  ],
  [
    "Bestätigung erforderlich: ",
    "Acknowledgement needed: "
  ],
  [
    "Datenbank: ",
    "Database: "
  ],
  [
    " MiB • Integrität: ",
    " MiB • Integrity: "
  ],
  [
    "Konfigurierte Personen: ",
    "Configured people: "
  ],
  [
    "Zurückgestellt (kein Empfänger): ",
    "Staged (no recipient): "
  ],
  [
    "Zuweisen und senden",
    "Assign and send"
  ],
  [
    "Löschen",
    "Delete"
  ],
  [
    "Zurückgestellte Nachricht löschen #",
    "Delete staged #"
  ],
  [
    "Ziel",
    "Target"
  ],
  [
    "Kanal",
    "Channel"
  ],
  [
    "Versuche",
    "Attempts"
  ],
  [
    "Letzter Fehler",
    "Last error"
  ],
  [
    "Aktionen",
    "Actions"
  ],
  [
    "Erneut versuchen",
    "Retry"
  ],
  [
    "Keine Nachrichten",
    "No messages"
  ],
  [
    "Wiederholungsregeln und Verlauf",
    "Retry policies and history"
  ],
  [
    "Wiederholungsregeln (0 Versuche = unbegrenzt)",
    "Retry policies (0 attempts = unlimited)"
  ],
  [
    "Wiederholungsregeln speichern",
    "Save retry policies"
  ],
  [
    "Wiederholungsregeln konnten nicht gespeichert werden: ",
    "Cannot save retry policies: "
  ],
  [
    "Intelligente Benachrichtigungen: Ruhezeiten, Limit, Digest",
    "Smart notifications: quiet hours, rate limit, digest"
  ],
  [
    "Max. Sendungen/Min./Ziel ",
    "Max sends/min/target "
  ],
  [
    " Digest-Sekunden ",
    " Digest seconds "
  ],
  [
    "Intelligente Einstellungen speichern",
    "Save smart settings"
  ],
  [
    "Intelligente Einstellungen: ",
    "Smart settings: "
  ],
  [
    "Archiv-Aufbewahrung je Typ (Tage; 0 = nach Versand löschen)",
    "Archive retention by type (days; 0 = purge on send)"
  ],
  [
    "Archiv-Aufbewahrungsregeln JSON",
    "Archive retention rules JSON"
  ],
  [
    "Archiv-Aufbewahrung speichern",
    "Save archive retention"
  ],
  [
    "Archiv-Aufbewahrung: ",
    "Archive retention: "
  ],
  [
    "Benachrichtigungsarchiv (Aufbewahrung je Typ, max. 2000 abgeschlossene)",
    "Notification archive (per-type retention, max 2000 completed)"
  ],
  [
    "Vollständigen Nachrichtentext durchsuchen",
    "Search full notification text"
  ],
  [
    "Benachrichtigungsarchiv durchsuchen",
    "Search notification archive"
  ],
  [
    "Suchen",
    "Search"
  ],
  [
    "Dauerhafte Nachrichtenwarteschlange und interaktive Verwaltung",
    "Persistent notification queue and interactive administration"
  ],
  [
    "unbekannt",
    "unknown"
  ],
  [
    "Wartend: {queued} · Fehlgeschlagen: {dead} · Versendet: {sent} · Fehler: {failures} · Freier Speicher: {free}",
    "Queued: {queued} · Dead letters: {dead} · Sent: {sent} · Failures: {failures} · Disk free: {free}"
  ],
  [
    "Nachricht #{id} löschen?",
    "Delete #{id}?"
  ],
  [
    "Entität auswählen (optional)",
    "Select entity (optional)"
  ],
  [
    "Keine passenden Entitäten gefunden. Klassische Notify-Ziele unter HA-Aktion auswählen.",
    "No matching entities found. Select classic notify targets under HA action."
  ],
  [
    "Vorhandene Notify-Entitäten durchsuchen. Klassische notify.mobile_app_* Ziele werden unter HA-Aktion ausgewählt.",
    "Browse existing notify entities. Select classic notify.mobile_app_* targets under HA action."
  ],
  [
    "Vorhandene person.*-Entität auswählen.",
    "Select an existing person.* entity."
  ],
  [
    "Interner Name: 1–64 Zeichen, mit Kleinbuchstaben beginnen; nur a–z, 0–9 und Unterstriche (_). Beispiel: rn_kw_telegram. Großbuchstaben, Leerzeichen und Bindestriche sind nicht erlaubt.",
    "Internal name: 1–64 characters, starting with a lowercase letter; use only a–z, 0–9 and underscores (_). Example: rn_kw_telegram. Uppercase letters, spaces and hyphens are not allowed."
  ],
  [
    "Ungültiger interner Name „{name}“. Nur Kleinbuchstaben, Ziffern und Unterstriche; mit einem Buchstaben beginnen, maximal 64 Zeichen. Beispiel: {example}.",
    "Invalid internal name “{name}”. Use lowercase letters, digits and underscores; start with a letter, maximum 64 characters. Example: {example}."
  ],
  [
    "max_attempts",
    "max_attempts"
  ],
  [
    "base_seconds",
    "base_seconds"
  ],
  [
    "max_delay",
    "max_delay"
  ],
  [
    " | Eskalationsstufe: ",
    " | Escalation step: "
  ]
];
RN_TRANSLATIONS.push(['Keine passenden person.*-Entitäten gefunden.','No matching person.* entities found.']);
RN_TRANSLATIONS.push(...[["Test senden", "Send test"], ["Gespeichertes Ziel testen", "Test saved target"], ["Test wird eingereiht …", "Queueing test …"], ["Keine Empfänger aufgelöst. Zielkonfiguration prüfen.", "No recipients resolved. Check target configuration."], ["Test eingereiht (IDs: {ids}).", "Test queued (IDs: {ids})."], ["Vom Transport angenommen", "Accepted by transport"], ["Testmodus: zurückgestellt, nicht gesendet", "Test mode: staged, not sent"], ["Wartet auf Versand", "Waiting for delivery"], ["Versandfehler, erneuter Versuch folgt", "Delivery error; retry scheduled"], ["Versand fehlgeschlagen", "Delivery failed"], ["Abgelaufen", "Expired"], ["Abgebrochen", "Cancelled"], ["Unterdrückt", "Suppressed"], ["Geplant ab {time} (Ruhezeiten aktiv).", "Scheduled from {time} (quiet hours active)."], ["Weitere Details unter Nachrichten / Archiv.", "More details under Messages / archive."], ["Test fehlgeschlagen. Zielkonfiguration und Diagnose prüfen.", "Test failed. Check target configuration and diagnostics."], ["Test senden verschickt eine echte Nachricht über die gespeicherte Konfiguration. Testmodus und Ruhezeiten bleiben aktiv. Bei Gruppen und Personen können mehrere Empfänger erreicht werden.", "Send test sends a real notification using the saved configuration. Test mode and quiet hours remain active. Groups and people may reach multiple recipients."]]);
RN_TRANSLATIONS.push(...[["Wartend:", "Queued:"], ["Versendet:", "Sent:"], ["Fehler:", "Failures:"], ["Freier Speicher:", "Disk free:"], ["Hauptnavigation", "Main navigation"]]);
// 3.3.0: display names (Klarnamen), translated value labels and backend error texts.
RN_TRANSLATIONS.push(...[
  ['Anzeigename (Klarname)','Display name'],
  ['z. B. Telegram Wolfgang','e.g. Telegram Wolfgang'],
  ['Frei wählbarer Name mit Leerzeichen, Umlauten und Sonderzeichen (höchstens 100 Zeichen). Er erscheint in Listen und als Name der Notify-Entität.','Free text with spaces, accents and special characters (up to 100 characters). Shown in lists and as the name of the notify entity.'],
  ['Interner Name (ID)','Internal name (ID)'],
  ['Wird beim Anlegen automatisch aus dem Anzeigenamen vorgeschlagen und danach nicht mehr geändert. Automationen verwenden diesen Namen; die Entität heißt notify.reliable_<ID>.','Suggested automatically from the display name when creating and kept unchanged afterwards. Automations use this name; the entity is notify.reliable_<ID>.'],
  ['Anzeigename: höchstens 100 Zeichen.','Display name: at most 100 characters.'],
  ['Nur für Home-Assistant-Administratoren.','Home Assistant administrators only.'],
  ['Reliable Notify ist nicht geladen.','Reliable Notify is not loaded.'],
  ['Eintrag nicht gefunden. Bitte zuerst speichern.','Entry not found. Please save it first.'],
  ['Nur in dieser Oberfläche angelegte Einträge können gelöscht werden.','Only entries created in this interface can be deleted.'],
  ['Eingabe unvollständig.','Input incomplete.'],
  ['Ungültige Eingabe:','Invalid input:'],
  ['Ungültige Zielkonfiguration:','Invalid target configuration:'],
  ['Anzeigename: 1–100 Zeichen, keine Steuerzeichen.','Display name: 1–100 characters, no control characters.'],
  ['Ungültige Profile:','Invalid profiles:'],
  ['Ungültige Vorlagen:','Invalid templates:'],
  ['Ungültige Empfänger:','Invalid recipients:'],
  ['Ungültige Wiederholungsregeln:','Invalid retry policies:'],
  ['Migration fehlgeschlagen:','Migration failed:'],
  ['z. B. fenster_offen','e.g. window_open'],
  ['Interner Zielname, z. B. telegram_wolfgang','Internal target name, e.g. telegram_wolfgang'],
  ['Persistente Benachrichtigungswarteschlange mit Verwaltung','Persistent notification queue and interactive administration'],
  ['Neuer Nachrichtentext (nur beim Bearbeiten)','New message text (only when editing)'],
]);
// 3.3.1: in-panel help and translated automation check.
RN_TRANSLATIONS.push(...[
  ['Hilfe einblenden','Show help'],
  ['Hilfe ausblenden','Hide help'],
  ['Hilfe zu diesem Bereich','Help for this section'],
  ['Beispiel für eine Automation:','Example for an automation:'],
  ['Ausführliche Anleitung auf GitHub (Englisch)','Detailed guide on GitHub'],
  ['Liest automations.yaml, scripts.yaml sowie YAML-Dateien in packages/, automations/ und scripts/ ausschließlich lesend. Es werden keine Dateien verändert, solange du nicht ausdrücklich eine einzelne Paket-Änderung übernimmst.','Reads automations.yaml, scripts.yaml and YAML files in packages/, automations/ and scripts/ read-only. No files are changed unless you explicitly apply a single package change.'],
  ['{proposed} direkte Vorschläge • {manual} manuell zu prüfen • {files} Dateien geprüft','{proposed} direct suggestions • {manual} to review manually • {files} files checked'],
  ['Nicht vorhanden – übersprungen','Not present – skipped'],
  ['{count} Treffer','{count} matches'],
  ['Keine Benachrichtigungsaktionen gefunden.','No notification actions found.'],
  ['in Zeile {line}','on line {line}'],
  ['Tipp: Unter „Ziele & Personen“ ein passendes Ziel anlegen und erneut analysieren.','Tip: create a matching target under “Targets & people” and analyse again.'],
  ['Vorschlag im HA-Automationseditor übernehmen (diese Datei wird von HA verwaltet).','Apply the suggestion in the HA automation editor (this file is managed by HA).'],
  ['Aktion oder Daten mit Vorlage (service_template/data_template)','Action or data uses a template (service_template/data_template)'],
  ['Die Daten der Aktion sind keine Feldliste','The action data is not a set of fields'],
  ['Ziel nutzt Bereiche, Geräte oder ist dynamisch','Target uses areas, devices or is dynamic'],
  ['Aktion enthält erweiterte Felder (z. B. response_variable)','Action contains advanced fields (e.g. response_variable)'],
  ['Notify-Entität steht in data statt in target','Notify entity is in data instead of target'],
  ['Telegram-Ziel nicht eindeutig (keine oder mehrere Chat-Angaben)','Telegram destination is ambiguous (none or several chat fields)'],
  ['Telegram-Aktion hat zusätzlich ein target','Telegram action also has a separate target'],
  ['Klassische Notify-Aktion hat zusätzlich ein target','Classic notify action also has a target'],
  ['Kein eindeutiges festes Ziel (z. B. notify.notify)','No unique fixed destination (e.g. notify.notify)'],
  ['Ziel ist dynamisch (Vorlage) oder hat mehrere Empfänger','Destination is dynamic (template) or has several recipients'],
  ['Für dieses Ziel ist noch kein Reliable-Notify-Ziel angelegt','No Reliable Notify target is configured for this destination yet'],
  ['Mehrere Reliable-Notify-Ziele passen zu diesem Ziel','Several Reliable Notify targets match this destination'],
  ['Zusätzliche Transportdaten (z. B. Bilder, Buttons) müssen geprüft werden','Extra transport data (e.g. images, buttons) must be reviewed'],
  ['Aktion enthält keine Nachricht','Action has no message'],
  ['Verwendet !secret, !include o. Ä. – bitte manuell übernehmen','Uses !secret, !include or similar – please migrate manually'],
  ['Eindeutiges festes Ziel – Vorschlag kann übernommen werden','Unique fixed destination – the suggestion can be applied'],
  ['Symbolischer Link – aus Sicherheitsgründen nicht geprüft','Symbolic link – not checked for safety reasons'],
  ['Datei größer als 4 MiB – nicht geprüft','File larger than 4 MiB – not checked'],
  ['YAML-Syntaxfehler','YAML syntax error'],
  ['Keine UTF-8-Textdatei','Not a UTF-8 text file'],
  ['Enthält keine Automationen, Skripte oder Pakete','Contains no automations, scripts or packages'],
  ['Datei konnte nicht gelesen werden','File could not be read'],
  ['Ausdrückliche Bestätigung fehlt.','Explicit confirmation is missing.'],
  ['Diese Datei kann nicht automatisch geändert werden.','This file cannot be changed automatically.'],
  ['Automatische Änderungen nur für packages/*.yaml.','Automatic changes only for packages/*.yaml.'],
  ['Datei zu groß.','File too large.'],
  ['Datei wurde seit der Analyse geändert – bitte erneut analysieren.','The file changed since the analysis – please analyse again.'],
  ['Vorschlag ist nicht mehr eindeutig – bitte erneut analysieren.','The suggestion is no longer unique – please analyse again.'],
  ['Keine Änderung nötig.','No change needed.'],
  ['Kommentare oder YAML-Anker in dieser Aktion – bitte manuell ändern.','Comments or YAML anchors in this action – please change it manually.'],
  ['Aktion wurde in der Datei nicht gefunden – bitte erneut analysieren.','The action was not found in the file – please analyse again.'],
  ['Diese Stelle ist keine einzelne Notify-Aktion.','This location is not a single notify action.'],
  ['YAML-Syntaxfehler in der Datei.','YAML syntax error in the file.'],
  ['Eine Reliable-Notify-Entität kann kein Ziel sein (Endlosschleife). Bitte die Notify-Entität des eigentlichen Geräts wählen.','A Reliable Notify entity cannot be a target (endless loop). Please choose the notify entity of the actual device.'],
  ['Buttons, Bilder und Zusatzdaten je Transport','Buttons, images and extra data per transport'],
  ['Kopieren','Copy'],
  ['Kopiert','Copied'],
  ['Kopieren nicht möglich – Text markieren','Copy not possible – select the text'],
]);
// 3.4.0: failure analysis, time-based give-up and fallback targets.
RN_TRANSLATIONS.push(...[
  ['Aufgeben nach Stunden mit Fehlern (0 = nie)','Give up after hours of failures (0 = never)'],
  ['Ausweichziel bei endgültigem Fehler','Fallback target after final failure'],
  ['Fehleranalyse','Failure analysis'],
  ['Keine Fehler im gewählten Zeitraum.','No failures in the selected period.'],
  ['Endgültig fehlgeschlagene, abgelaufene und wiederholte Nachrichten sowie einzelne Fehlversuche, gruppiert nach Ursache und Ziel. Der Fehlertext ist bereinigt (Adressen, Token und IDs sind maskiert).','Finally failed, expired and retried notifications and single failed attempts, grouped by cause and target. The error text is sanitised (addresses, tokens and IDs are masked).'],
  ['Ursache','Cause'],
  ['Status','Status'],
  ['Ziel','Target'],
  ['Transport','Transport'],
  ['Anzahl','Count'],
  ['Zuletzt','Last seen'],
  ['Letzter Fehler','Last error'],
  ['Empfehlungen','Recommendations'],
  ['Netzwerk / Zeitüberschreitung','Network / timeout'],
  ['Dienst des Anbieters nicht erreichbar','Provider service unavailable'],
  ['Zu viele Nachrichten (Drosselung)','Too many messages (rate limited)'],
  ['Zugang abgelehnt','Access denied'],
  ['Ungültiger Aufruf oder ungültige Daten','Invalid call or invalid data'],
  ['Empfänger ungültig','Invalid recipient'],
  ['TLS-Zertifikat ungültig','Invalid TLS certificate'],
  ['Unerwartete Weiterleitung','Unexpected redirect'],
  ['Unbekannter Fehler','Unknown error'],
  ['HA-Aktion nicht geladen','HA action not loaded'],
  ['Notify-Entität fehlt oder ist nicht verfügbar','Notify entity missing or unavailable'],
  ['Gültigkeit (ttl) abgelaufen','Validity (ttl) expired'],
  ['Netzwerk bzw. Internet prüfen. Längere Ausfälle deckt „Aufgeben nach Stunden mit Fehlern“ ab.','Check the network or internet connection. Longer outages are covered by “Give up after hours of failures”.'],
  ['Der Anbieter war gestört. Nachrichten unter Nachrichten → Dead letters erneut senden.','The provider had an outage. Resend the notifications under Messages → Dead letters.'],
  ['Weniger Nachrichten an dieses Ziel senden oder „Versuche pro Minute und Ziel“ senken.','Send fewer notifications to this target or lower “Attempts per minute and target”.'],
  ['Token, Bot oder Chat prüfen: Bot im Chat gestartet und nicht blockiert? Zugangsdaten aktuell?','Check token, bot or chat: was the bot started in the chat and not blocked? Are the credentials current?'],
  ['Den Text unter „Letzter Fehler“ lesen: meist passen Zusatzdaten, chat_id oder config_entry_id nicht zum Transport. Ziel korrigieren und erneut senden.','Read the text under “Last error”: usually extra data, chat_id or config_entry_id do not fit the transport. Fix the target and resend.'],
  ['Empfängeradresse im Ziel korrigieren.','Correct the recipient address in the target.'],
  ['Zertifikat des Servers erneuern oder die richtige HTTPS-Adresse eintragen.','Renew the server certificate or enter the correct HTTPS address.'],
  ['Die Adresse des Dienstes im Ziel korrigieren (Weiterleitungen werden nicht verfolgt).','Correct the service address in the target (redirects are not followed).'],
  ['Den Text unter „Letzter Fehler“ und das HA-Protokoll prüfen.','Check the text under “Last error” and the HA log.'],
  ['Die Integration des Transports (z. B. Telegram, Companion-App) ist nicht geladen. Unter Einstellungen → Geräte & Dienste prüfen.','The transport integration (e.g. Telegram, Companion app) is not loaded. Check Settings → Devices & services.'],
  ['Die Notify-Entität fehlt oder ist nicht verfügbar. Im Ziel eine vorhandene Entität wählen.','The notify entity is missing or unavailable. Choose an existing entity in the target.'],
  ['Die Nachricht war zu lange unterwegs (z. B. Ruhezeiten oder Ausfall). ttl erhöhen oder weglassen.','The notification was pending too long (e.g. quiet hours or an outage). Increase or remove ttl.'],
  ['Fehlgeschlagen','Failed'],
  ['Abgelaufen','Expired'],
  ['Wird wiederholt','Retrying'],
  ['Senden ab (Datum und Uhrzeit)','Send at (date and time)'],
  ['Verzögerung (Sekunden)','Delay (seconds)'],
  ['„{title}“ quittieren?','Acknowledge “{title}”?'],
  ['seit {time}','since {time}'],
  ['behoben um {time}','resolved at {time}'],
  ['quittiert von {name}, besteht noch','acknowledged by {name}, still present'],
  ['Erinnerungen pausiert bis {time}','reminders paused until {time}'],
  ['Quittieren','Acknowledge'],
  ['Schlummern {minutes} min','Snooze {minutes} min'],
  ['Eskalieren','Escalate'],
  ['Als behoben markieren','Mark as resolved'],
  ['Alarmfenster nicht verfügbar:','Alarm window unavailable:'],
  ['Aktion nicht möglich:','Action not possible:'],
  ['Offene Vorfälle mit Quittieren und Schlummern','Open incidents with acknowledge and snooze'],
  ['Ursache: {name}','Cause: {name}'],
  ['Verlauf','History'],
  ['Bereiche (kommagetrennt, leer = alle)','Areas (comma separated, empty = all)'],
  ['Nachrichtentypen (kommagetrennt, leer = alle)','Message types (comma separated, empty = all)'],
  ['Mindestpriorität','Minimum priority'],
  ['Schlummer-Knöpfe in Minuten (bis zu 3, kommagetrennt)','Snooze buttons in minutes (up to 3, comma separated)'],
  ['Schlummer-Minuten: ganze Zahlen 1–1440, höchstens drei.','Snooze minutes: whole numbers 1–1440, at most three.'],
  ['Quittierte, noch bestehende Vorfälle anzeigen','Show acknowledged incidents that still persist'],
  ['Vor dem Quittieren nachfragen','Ask before acknowledging'],
  ['Kompakte Darstellung (eine Zeile pro Alarm)','Compact layout (one row per alarm)'],
]);
// 3.8.4: compact alarm rows and combining many alarms into one row.
RN_TRANSLATIONS.push(...[
  ['{minutes} min','{minutes} min'],
  ['Ab so vielen Alarmen zu einer Zeile zusammenfassen (leer = nie; kritische bleiben sichtbar)',
   'Combine into one row from this many alarms (empty = never; critical ones stay visible)'],
  ['Zusammenfassen: ganze Zahl 2–50 oder leer.','Combine: whole number 2–50 or empty.'],
  ['{count} offene Alarme','{count} open alarms'],
  ['{count} weitere Alarme','{count} more alarms'],
  ['Anzeigen','Show'],
  ['Weniger anzeigen','Show less'],
]);
// 3.8.5: group members in the target list.
RN_TRANSLATIONS.push(...[
  ['Enthält: {members}','Contains: {members}'],
  ['Leere Gruppe','Empty group'],
]);
// 3.8.7: one target list with type, filter and type selection.
RN_TRANSLATIONS.push(...[
  ['Hier neue Ziele anlegen: „Neues Ziel anlegen“ klicken, die Art wählen (Einzelziel, Gruppe oder Person), einen Namen vergeben, die Einstellungen ausfüllen und speichern. Diesen Namen anschließend als Empfänger verwenden. Das optionale Standardziel ist nur ein Fallback für Nachrichten ohne explizite Empfänger.',
   'Create targets here: click “Add target”, choose the type (single target, group or person), enter a name, fill in the settings and save. Then use this name as a recipient. The optional default target is only a fallback for notifications without explicit recipients.'],
  ['Ziele','Targets'],
  ['Alle','All'],
  ['Einzelziel','Single target'],
  ['Einzelziele','Single targets'],
  ['Gruppe','Group'],
  ['Person','Person'],
  ['Art des Ziels','Target type'],
  ['Nach Art filtern','Filter by type'],
  ['Kanäle: {channels}','Channels: {channels}'],
  ['Die Art lässt sich nach dem Speichern nicht mehr ändern; dafür einen neuen Eintrag anlegen.','The type cannot be changed after saving; create a new entry instead.'],
]);
// 3.8.8: target types as icons with hover text.
RN_TRANSLATIONS.push(...[
  ['Einzelziel: sendet über eine HA-Aktion an ein Gerät oder einen Kanal.','Single target: sends through an HA action to one device or channel.'],
  ['Gruppe: sendet an alle enthaltenen Ziele, jedes mit eigener Zustellung.','Group: sends to every target it contains, each with its own delivery.'],
  ['Person: wählt je nach Priorität und Anwesenheit einen ihrer Kanäle.','Person: picks one of their channels by priority and presence.'],
]);
// 3.9.0: automation check proposals.
RN_TRANSLATIONS.push(...[
  ['Aktion enthält weitere Felder, die nicht übernommen werden können','The action has further fields that cannot be carried over'],
  ['Die Antwort der Aktion wird weiterverwendet (z. B. Telegram-Nachrichten-ID) – Reliable Notify sendet über eine Warteschlange und liefert sie nicht zurück',
   'The action\'s response is used later (e.g. a Telegram message ID) – Reliable Notify sends through a queue and does not return it'],
  ['Eindeutiges festes Ziel – Zusatzdaten (z. B. Companion-Kanal, Tag, Telegram-Format) werden übernommen',
   'Unique fixed destination – extra data (e.g. Companion channel, tag, Telegram format) is carried over'],
  ['Manuell zu prüfen, nach Grund:','To check manually, by reason:'],
  ['Diese Notify-Aktion gibt es in Home Assistant nicht (umbenannt oder entfernt) – sie schlägt schon heute fehl',
   'This notify action does not exist in Home Assistant (renamed or removed) – it already fails today'],
  ['Ziel dafür anlegen','Create a target for it'],
  ['Automation im HA-Editor öffnen','Open the automation in the HA editor'],
  ['Skript im HA-Editor öffnen','Open the script in the HA editor'],
  ['Vorher: {action} – ersetzen durch:','Before: {action} – replace with:'],
  ['Vorschlag aus der Automation-Prüfung – prüfen und speichern.','Suggestion from the automation check – review and save.'],
]);
// 3.8.2: reset all errors in the settings.
RN_TRANSLATIONS.push(...[
  ['Fehler zurücksetzen','Reset errors'],
  ['Löscht alle unzustellbaren Nachrichten (Dead Letters), die Fehleranalyse und die Fehlerzähler. Erfolgreiche Zustellungen, das Archiv und Nachrichten, die noch erneut versucht werden, bleiben erhalten. Nicht rückgängig zu machen.',
   'Deletes all undeliverable messages (dead letters), the failure analysis and the failure counters. Successful deliveries, the archive and messages still waiting for a retry are kept. Cannot be undone.'],
  ['Alle Fehler löschen','Delete all errors'],
  ['Alle Fehler unwiderruflich löschen?','Permanently delete all errors?'],
  ['Zurückgesetzt: {dead} unzustellbare Nachrichten, {history} Einträge der Fehleranalyse.',
   'Reset: {dead} undeliverable messages, {history} failure analysis entries.'],
]);
// Labels for technical values; option values and stored data keep the raw value.
// 3.10.0: history of all notifications, also those sent past Reliable Notify.
RN_TRANSLATIONS.push(...[
  ['Verlauf aller Benachrichtigungen (auch direkte notify-Aufrufe)','History of all notifications (including direct notify calls)'],
  ['Quelle','Source'],['Alle Quellen','All sources'],
  ['Direkte Benachrichtigungen werden nicht protokolliert. Unter Einstellungen → „Direkte Benachrichtigungen protokollieren“ einschalten.',
   'Direct notifications are not being recorded. Turn on Settings → “Record direct notifications”.'],
  ['Letzte 30 Tage: {direct} direkt gesendet, {reliable} über Reliable Notify.','Last 30 days: {direct} sent directly, {reliable} through Reliable Notify.'],
  ['Wer direkt sendet (ohne Wiederholung und Zustellprüfung)','Who sends directly (without retries or delivery checks)'],
  ['{count}× · zuletzt {when}','{count}× · last {when}'],
  ['Automation öffnen','Open automation'],['Zur Automation-Migration','Go to automation migration'],
  ['Keine Benachrichtigungen gefunden','No notifications found'],['Verlauf: ','History: '],
  ['Direkt, nicht abgesichert: kein Retry, keine Zustellprüfung. Über Reliable Notify senden, um das zu ändern.',
   'Direct, not protected: no retries, no delivery check. Send it through Reliable Notify to change that.'],
  ['Aufgerufen – ob die Nachricht zugestellt wurde, ist unbekannt.','Called – whether it was delivered is unknown.'],
  ['Absender','Sender'],['Ziele','Targets'],['Gruppenmitglieder','Group members'],['Schaltflächen','Buttons'],['Getippt: {action}','Tapped: {action}'],
  ['Verlauf direkter Benachrichtigungen löschen','Delete history of direct notifications'],
  ['Alle protokollierten direkten Benachrichtigungen unwiderruflich löschen?','Delete all recorded direct notifications permanently?'],
  ['{count} Einträge gelöscht.','{count} entries deleted.'],['Aktualisieren','Refresh'],
  ['Direkte Benachrichtigungen protokollieren','Record direct notifications'],
  ['Protokolliert auch Benachrichtigungen, die nicht über Reliable Notify gehen (notify.*-Aufrufe aus Automationen, Skripten oder der Oberfläche), und zeigt sie unter Nachrichten im Verlauf. Gespeichert werden nur Titel, Text, Ziele, Absender und wenige Anzeigefelder, lokal in der Reliable-Notify-Datenbank. Eigene Zustellungen erscheinen nicht doppelt.',
   'Also records notifications that do not go through Reliable Notify (notify.* calls from automations, scripts or the UI) and shows them in the history under Messages. Only title, text, targets, sender and a few display fields are stored, locally in the Reliable Notify database. Own deliveries do not appear twice.'],
  ['Auch Glocken-Benachrichtigungen (persistent_notification.create)','Also bell notifications (persistent_notification.create)'],
  ['Nicht protokollieren (Aktionen oder Entitäten)','Do not record (actions or entities)'],
]);
// 3.11.0: settings as forms, "My notifications" and readable history entries.
RN_TRANSLATIONS.push(...[
  ['nach {count} Versuchen','after {count} attempts'],
  ['Fehlversuche (24 h):','Failed attempts (24 h):'],
  ['Seit der Installation: {count}','Since installation: {count}'],
  ['Letzte Zustellversuche','Recent delivery attempts'],
  ['Fehlversuch (danach wiederholt)','Failed attempt (then retried)'],
  ['Wiederholungen, Ruhezeiten, Limits und Aufbewahrung werden in Reliable Notify unter Einstellungen bearbeitet.','Retries, quiet hours, limits and retention are edited in Reliable Notify under Settings.'],
  ['Einstellungen öffnen','Open settings'],
  ['Heute','Today'],['Gestern','Yesterday'],['Zeit','Time'],['Antwort','Reply'],
  ['Verknüpfte Seite öffnen','Open linked page'],
  ['Meine Benachrichtigungen','My notifications'],
  ['In Titel und Text suchen','Search title and text'],
  ['Benutzer','User'],['Ich','Me'],['Alle Benutzer','All users'],
  ['Diesem Benutzer ist noch kein Gerät zugeordnet. Die Companion-App mit diesem Benutzer anmelden oder unter Reliable Notify → Einstellungen → „Meine Benachrichtigungen“ Ziele zuordnen.',
   'No device is assigned to this user yet. Sign in to the Companion app with this user or assign targets under Reliable Notify → Settings → “My notifications”.'],
  ['Reliable Notify – Meine Benachrichtigungen','Reliable Notify – My notifications'],
  ['Die letzten Benachrichtigungen an die eigenen Geräte, für alle Benutzer','The latest notifications sent to your own devices, for every user'],
  ['Zahl erforderlich','number required'],
  ['Keine Einträge','No entries'],
  ['Alle Betriebsoptionen lassen sich hier einstellen. Nach dem Speichern lädt Reliable Notify kurz neu; wartende Nachrichten bleiben erhalten. Neue Ziele und Empfänger unter „Ziele & Personen“ anlegen; Profile und Vorlagen in den gleichnamigen Bereichen bearbeiten.',
   'All operating options can be set here. After saving, Reliable Notify reloads briefly; waiting notifications are kept. Create new targets and recipients under “Targets & people”; edit profiles and templates in their own sections.'],
  ['Kein Standardziel','No default target'],
  ['Allgemein','General'],
  ['Grundeinstellungen für Zustellung, Vorfälle und den täglichen Fehlerbericht.','Basic settings for delivery, incidents and the daily failure report.'],
  ['Nicht spiegeln','Do not mirror'],['Als Glocken-Benachrichtigung','As a bell notification'],['Als Reparaturmeldung','As a repair issue'],
  ['Kein täglicher Bericht','No daily report'],
  ['Standardziel (für Nachrichten ohne Empfänger)','Default target (for notifications without recipients)'],
  ['Optional. Reliable-Notify-Entitäten sind ausgeschlossen.','Optional. Reliable Notify entities are excluded.'],
  ['Prüfintervall der Warteschlange (Sekunden)','Queue check interval (seconds)'],
  ['Fehlgeschlagene Nachrichten aufbewahren (Tage)','Keep failed notifications (days)'],
  ['Vorfälle zusätzlich anzeigen','Also show incidents'],
  ['Täglicher Fehlerbericht an','Daily failure report to'],
  ['Nur wenn es Fehler gab.','Only when there were failures.'],
  ['Uhrzeit des Berichts','Report time'],
  ['Klassische notify.reliable_*-Aktionen bereitstellen','Provide classic notify.reliable_* actions'],
  ['Companion-Benachrichtigungen nach Nachrichtentyp gruppieren','Group Companion notifications by message type'],
  ['Vorfälle nur durch Administratoren quittieren','Only administrators acknowledge incidents'],
  ['Schlägt eine Zustellung fehl, versucht Reliable Notify es erneut. Der Abstand verdoppelt sich mit jedem Versuch, bis zum Höchstabstand.',
   'When a delivery fails, Reliable Notify tries again. The interval doubles with every attempt, up to the maximum interval.'],
  ['Während der Ruhezeit warten Nachrichten bis zum Ende; erlaubte Prioritäten gehen sofort raus. Ziele und Personen können eigene Ruhezeiten haben.',
   'During quiet hours notifications wait until the end; allowed priorities are sent right away. Targets and people can have their own quiet hours.'],
  ['Ruhezeiten aktiv','Quiet hours on'],['Beginn','Start'],['Ende','End'],
  ['Während der Ruhezeit trotzdem senden','Send anyway during quiet hours'],
  ['Ersetzt die allgemeinen Ruhezeiten. Ist „Ruhezeiten aktiv“ aus, gelten hier gar keine Ruhezeiten. „Entfernen“ stellt die allgemeinen wieder her.',
    'Replaces the general quiet hours. If “Quiet hours on” is off, no quiet hours apply here at all. “Remove” restores the general ones.'],
  ['Schützt vor Nachrichtenfluten an ein einzelnes Ziel.','Protects a single target from floods of notifications.'],
  ['Nachrichten mit strategy: digest werden so lange gesammelt und dann gemeinsam gesendet.','Notifications with strategy: digest are collected this long and then sent together.'],
  ['Beginn und Ende angeben.','Enter start and end.'],
  ['Beginn und Ende müssen sich unterscheiden.','Start and end must differ.'],
  ['Wie lange gesendete Nachrichten im Archiv und unter „Meine Benachrichtigungen“ bleiben. 0 = nach dem Versand löschen. Eigene Nachrichtentypen (message_type) können eigene Fristen haben.',
   'How long sent notifications stay in the archive and under “My notifications”. 0 = delete after sending. Own message types (message_type) can have their own periods.'],
  ['Typ {type}','Type {type}'],
  ['Nachrichtentyp, z. B. waschmaschine','Message type, e.g. washing_machine'],
  ['Typ hinzufügen','Add type'],
  ['Typ: Kleinbuchstaben, Ziffern und _ (beginnt mit einem Buchstaben).','Type: lower-case letters, digits and _ (starting with a letter).'],
  ['Hinzufügen','Add'],
  ['Bitte eine Aktion oder Entität wie notify.mobile_app_handy angeben.','Enter an action or entity such as notify.mobile_app_phone.'],
  ['Jeder Benutzer sieht auf der Seite „Meine Benachrichtigungen“ die Nachrichten seiner eigenen Geräte. Companion-Apps werden über die Anmeldung in der App automatisch zugeordnet; weitere Ziele (z. B. einen eigenen Telegram-Chat) hier ergänzen.',
   'On the page “My notifications” every user sees the notifications of their own devices. Companion apps are assigned automatically by the login in the app; add further targets (e.g. an own Telegram chat) here.'],
  ['Nichts (App öffnet die Startseite)','Nothing (the app opens the start page)'],
  ['Seite „Meine Benachrichtigungen“','Page “My notifications”'],
  ['Eigene Adresse','Own address'],
  ['Eigene Adresse (Pfad in HA oder https://…)','Own address (path in HA or https://…)'],
  ['Tippen auf eine App-Benachrichtigung öffnet','Tapping an app notification opens'],
  ['Gilt für Benachrichtigungen, die Reliable Notify an die Companion-App sendet und die kein eigenes Ziel (clickAction/url) haben. Die angetippte Nachricht wird hervorgehoben.',
   'Applies to notifications Reliable Notify sends to the Companion app without their own target (clickAction/url). The tapped notification is highlighted.'],
  ['„Meine Benachrichtigungen“ in der Seitenleiste anzeigen','Show “My notifications” in the sidebar'],
  ['Ohne Eintrag bleibt die Seite über das Antippen und die Adresse erreichbar.','Without the entry the page is still reached by tapping and by its address.'],
  ['Seite öffnen','Open page'],
  ['Zuordnung je Benutzer','Assignment per user'],
  ['Automatisch: {items}','Automatic: {items}'],
  ['Keine Companion-App mit diesem Benutzer angemeldet.','No Companion app is signed in with this user.'],
  ['Keine weiteren Ziele vorhanden.','No further targets available.'],
  ['Adresse muss mit / oder https:// beginnen.','The address must start with / or https://.'],
  ['Im Testmodus werden Nachrichten nur zurückgestellt und nicht gesendet. Das Loglevel bestimmt, was Reliable Notify je Transport ins HA-Protokoll schreibt.',
   'In test mode notifications are only staged and not sent. The log level decides what Reliable Notify writes to the HA log per transport.'],
  ['Weiterhin enthalten: {name}','Still included: {name}'],
  ['Noch keine Ziele angelegt.','No targets created yet.'],
]);
export const RN_VALUE_LABELS = {
  source:{reliable:['Reliable Notify','Reliable Notify'],direct:['Direkt','Direct'],all:['Alle Quellen','All sources']},
  origin_kind:{automation:['Automation','Automation'],script:['Skript','Script'],user:['Benutzer','User'],unknown:['Unbekannt','Unknown']},
  priority:{info:['Information','Information'],warning:['Warnung','Warning'],critical:['Kritisch','Critical']},
  archive:{keep:['Im Archiv behalten','Keep in archive'],delete_after_send:['Nach Zustellung löschen','Delete after delivery']},
  strategy:{always:['Immer senden','Always send'],replace:['Wartende Nachricht ersetzen','Replace waiting message'],digest:['Zu Sammelnachricht bündeln','Combine into digest']},
  test_mode:{off:['Aus (normal zustellen)','Off (deliver normally)'],stage:['Nur zurückstellen (nicht senden)','Stage only (do not send)']},
  level:{off:['Aus','Off'],error:['Fehler','Errors'],warning:['Warnungen','Warnings'],info:['Information','Information'],debug:['Debug','Debug']},
  operation:{edit:['Bearbeiten','Edit'],delete:['Löschen','Delete']},
  incident_action:{created:['gemeldet','reported'],acknowledged:['quittiert','acknowledged'],snoozed:['geschlummert','snoozed'],
    escalated:['eskaliert','escalated'],resolved:['behoben','resolved'],reopened:['wieder geöffnet','reopened'],
    reactivated:['wieder aktiv (Ursache erneut)','active again (cause returned)'],closed:['automatisch erledigt','closed automatically']},
  incident_by:{auto_acknowledge:['automatisch, Ursache behoben','automatically, cause gone'],auto_close:['nach Wartezeit','after the waiting period']},
  status:{queued:['Wartend','Queued'],retry:['Erneuter Versuch','Retrying'],sent:['Gesendet','Sent'],dead:['Fehlgeschlagen','Failed'],
    expired:['Abgelaufen','Expired'],dead_expired:['Abgelaufen (fehlgeschlagen)','Expired (failed)'],cancelled:['Abgebrochen','Cancelled'],
    suppressed:['Unterdrückt','Suppressed'],replaced:['Ersetzt','Replaced'],cleared:['Geleert','Cleared'],deleted:['Gelöscht','Deleted'],
    staged:['Zurückgestellt','Staged'],called:['Aufgerufen','Called'],answered:['Beantwortet','Answered']},
};
const RN_CATALOG = new Map(RN_TRANSLATIONS.flatMap(([de,en])=>[[de,{de,en}],[en,{de,en}]]));
export function rnValueLabel(hass, kind, value) {
  const entry=RN_VALUE_LABELS[kind]?.[value];
  return entry ? entry[rnLanguage(hass)==='de'?0:1] : String(value);
}
// Suggest an internal route name from a display name: "Telegram Wölfi 2" -> "telegram_woelfi_2".
export function rnSlug(text) {
  const umlauts={ä:'ae',ö:'oe',ü:'ue',ß:'ss',Ä:'ae',Ö:'oe',Ü:'ue'};
  return String(text||'').replace(/[äöüßÄÖÜ]/g,c=>umlauts[c]).normalize('NFKD').replace(/[̀-ͯ]/g,'')
    .toLowerCase().replace(/[^a-z0-9]+/g,'_').replace(/^[^a-z]+/,'').slice(0,64).replace(/_+$/,'');
}
// "Display name (alias)" for pickers; the alias alone when no display name exists.
export function rnRouteLabel(labels, name) {
  const label=labels?.[name];
  return label && label!==name ? label+' ('+name+')' : name;
}
// Language before a hass object exists (card picker): HA's stored choice, then the page/browser.
export function rnPageLanguage() {
  try{const stored=JSON.parse(localStorage.getItem('selectedLanguage')||'null');if(stored)return {language:stored};}catch(_){/* no storage */}
  return {language:document.documentElement?.lang||navigator.language};
}
export function rnLanguage(hass) {
  return String(hass?.selectedLanguage || hass?.language || hass?.locale?.language || 'en').toLowerCase().split(/[-_]/)[0]==='de'?'de':'en';
}
export function rnTranslate(hass, text, values={}) {
  const entry=RN_CATALOG.get(text);
  const translated=entry?.[rnLanguage(hass)] ?? text;
  return String(translated).replace(/\{(\w+)\}/g,(match,key)=>Object.hasOwn(values,key)?String(values[key]):match);
}

/* Reliable Notify v3.12.1 - interactive, admin-only Home Assistant Lovelace card. */
// Semantic styling is keyed by section/action, independent from translated labels.
export const RN_SECTIONS = {
  messages:{icon:'mdi:bell-badge-outline',tone:'teal'},
  routes:{icon:'mdi:account-multiple-outline',tone:'blue'},
  incidents:{icon:'mdi:alert-decagram-outline',tone:'amber'},
  simulation:{icon:'mdi:flask-outline',tone:'purple'},
  analytics:{icon:'mdi:chart-box-outline',tone:'cyan'},
  templates:{icon:'mdi:text-box-multiple-outline',tone:'indigo'},
  profiles:{icon:'mdi:shield-account-outline',tone:'purple'},
  migration:{icon:'mdi:source-branch',tone:'orange'},
  settings:{icon:'mdi:cog-outline',tone:'slate'},
};
export function rnIcon(name) {
  const icon=document.createElement('ha-icon');icon.setAttribute('icon',name);
  icon.setAttribute('aria-hidden','true');return icon;
}
export function rnDecorate(node,icon,tone='blue') {
  node.prepend(rnIcon(icon));node.dataset.tone=tone;node.classList.add('rn-icon-label');return node;
}
export const RN_UI_STYLES = `
  :host{--rn-teal:var(--success-color,#00897b);--rn-blue:var(--info-color,#1976d2);
    --rn-cyan:var(--cyan-color,#00838f);--rn-purple:var(--purple-color,#8e5bb7);
    --rn-indigo:var(--indigo-color,#5c6bc0);--rn-orange:var(--orange-color,#ef6c00);
    --rn-amber:var(--warning-color,#d99500);--rn-slate:var(--secondary-text-color,#607d8b);
    --rn-red:var(--error-color,#db4437);--rn-accent:var(--rn-blue)}
  [data-tone=teal]{--rn-accent:var(--rn-teal)}[data-tone=blue]{--rn-accent:var(--rn-blue)}
  [data-tone=cyan]{--rn-accent:var(--rn-cyan)}[data-tone=purple]{--rn-accent:var(--rn-purple)}
  [data-tone=indigo]{--rn-accent:var(--rn-indigo)}[data-tone=orange]{--rn-accent:var(--rn-orange)}
  [data-tone=amber]{--rn-accent:var(--rn-amber)}[data-tone=slate]{--rn-accent:var(--rn-slate)}
  [data-tone=red]{--rn-accent:var(--rn-red)}
  .rn-icon-label{display:flex;align-items:center;gap:8px;min-width:0}
  .rn-icon-label ha-icon{--mdc-icon-size:20px;flex:none;color:var(--rn-accent)}
  button.rn-icon-label,a.rn-icon-label{display:inline-flex}
  button{min-height:38px}button ha-icon{--mdc-icon-size:19px}
  button:focus-visible,a:focus-visible,summary:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{
    outline:2px solid var(--primary-color,#03a9f4);outline-offset:3px}
  .rn-icon-label.primary ha-icon{color:inherit}
  button[data-tone],a[data-tone]{border-color:color-mix(in srgb,var(--rn-accent) 42%,var(--divider-color));
    background:color-mix(in srgb,var(--rn-accent) 9%,var(--card-background-color));color:var(--primary-text-color)}
  button[data-tone]:hover,a[data-tone]:hover{background:color-mix(in srgb,var(--rn-accent) 17%,var(--card-background-color))}
  button:disabled{opacity:.55;cursor:default}
  h2.rn-icon-label,h3.rn-icon-label{gap:11px;line-height:1.35}
  h2.rn-icon-label ha-icon{--mdc-icon-size:24px;border-radius:10px;padding:8px;
    background:color-mix(in srgb,var(--rn-accent) 13%,var(--card-background-color))}
  summary.rn-icon-label{display:list-item}summary.rn-icon-label ha-icon{vertical-align:middle;margin-right:9px}
  .rn-stat{display:flex;align-items:center;gap:10px;padding:13px;border:1px solid var(--divider-color);border-radius:12px;
    border-top:3px solid var(--rn-accent);background:color-mix(in srgb,var(--rn-accent) 8%,var(--card-background-color))}
  .rn-stat ha-icon{color:var(--rn-accent);--mdc-icon-size:25px}.rn-stat-value{font-size:23px;font-weight:700;line-height:1.3}
  .rn-stat-label{font-size:12px;color:var(--secondary-text-color)}
  .rn-priority{display:inline-flex;align-items:center;gap:5px;border-radius:20px;padding:4px 8px;
    background:color-mix(in srgb,var(--rn-accent) 12%,var(--card-background-color))}
  .rn-priority ha-icon{--mdc-icon-size:16px;color:var(--rn-accent)}
  @media(prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
`;

class ReliableNotifyCard extends HTMLElement {
  t(text, values={}) { return rnTranslate(this._hass,text,values); }
  setConfig(config) {
    this.config = config || {};
    if (!this.shadowRoot) this.attachShadow({mode: 'open'});
    this.showDead = false;
    this.refresh();
  }
  set hass(value) {
    const changed = this._hass !== value;
    const changedLanguage=this._hass && rnLanguage(this._hass)!==rnLanguage(value);
    this._hass = value;
    if(changedLanguage && this._timer)this.refresh();
    if (changed && !this._timer) {
      this._timer = setInterval(() => this.refresh(), 60000);
      this._subscribe();
      this.refresh();
    }
  }
  disconnectedCallback() {
    if (this._timer) clearInterval(this._timer);
    this._timer = null;
    if (this._unsubscribe) this._unsubscribe();
    this._unsubscribe=null;
  }
  async _subscribe() {
    if (!this._hass?.connection?.subscribeEvents || this._unsubscribe) return;
    try {
      this._unsubscribe = await this._hass.connection.subscribeEvents(
        () => this.refresh(), 'reliable_notify_updated');
    } catch (_) { /* periodic refresh remains available */ }
  }
  static getStubConfig() { return {title: 'Reliable Notify'}; }
  getCardSize() { return 7; }
  async refresh() {
    if (!this._hass || this._loading) return;
    this._loading = true;
    try {
      const data = await this._hass.callWS({type:'reliable_notify/dashboard', limit:75});
      this.render(data);
    } catch (error) {
      this.shadowRoot.textContent = 'Reliable Notify: ' + error.message;
    } finally { this._loading = false; }
  }
  async command(service, id, dead) {
    try {
      await this._hass.callService('reliable_notify', service, {id, dead});
      await this.refresh();
    } catch (error) { alert('Reliable Notify: ' + error.message); }
  }
  async showArchiveMessage(id) {
    try {
      const entry = await this._hass.callWS({type:'reliable_notify/archive_detail', message_id:Number(id)});
      const root = this.shadowRoot;
      root.querySelector('.rn-message-overlay')?.remove();
      const panel=document.createElement('section');panel.className='rn-message-overlay';
      const close=document.createElement('button');close.textContent=this.t('Close');rnDecorate(close,'mdi:close','slate');close.addEventListener('click',()=>panel.remove());
      const heading=document.createElement('h3');heading.textContent=(rnPlain(entry.title).trim()||this.t('Notification'))+' #'+entry.id;rnDecorate(heading,'mdi:email-open-outline','teal');
      const meta=document.createElement('div');meta.className='muted';
      meta.textContent=[rnValueLabel(this._hass,'status',entry.status),rnValueLabel(this._hass,'priority',entry.priority),entry.target,new Date(entry.created_at*1000).toLocaleString(rnLanguage(this._hass))].join(' • ');
      const body=document.createElement('pre');body.style.whiteSpace='pre-wrap';body.style.overflowWrap='anywhere';body.textContent=entry.message;
      panel.append(close,heading,meta,body);root.querySelector('ha-card')?.prepend(panel);
    } catch(e) {alert(this.t('Archive: ')+e.message);}
  }
  // 3.10.0: one timeline for Reliable Notify deliveries and direct notify calls.
  originText(entry) {
    if(!entry.origin_kind) return '';
    const kind=rnValueLabel(this._hass,'origin_kind',entry.origin_kind);
    return entry.origin_name||entry.origin_entity ? kind+': '+(entry.origin_name||entry.origin_entity) : kind;
  }
  senderLinks(entry) {
    const links=[];
    if(entry.origin_config_id) {
      const open=document.createElement('a');open.textContent=this.t('Automation öffnen');
      open.href='/config/automation/edit/'+encodeURIComponent(entry.origin_config_id);rnDecorate(open,'mdi:robot-outline','blue');links.push(open);
    }
    const migrate=document.createElement('button');migrate.textContent=this.t('Zur Automation-Migration');rnDecorate(migrate,'mdi:source-branch','orange');
    migrate.addEventListener('click',()=>this.dispatchEvent(new CustomEvent('rn-navigate',{detail:{section:'migration'},bubbles:true,composed:true})));
    links.push(migrate);
    return links;
  }
  async showExternalMessage(id) {
    try {
      const entry = await this._hass.callWS({type:'reliable_notify/external_detail', notification_id:Number(id)});
      const root = this.shadowRoot;
      root.querySelector('.rn-message-overlay')?.remove();
      const panel=document.createElement('section');panel.className='rn-message-overlay';
      const close=document.createElement('button');close.textContent=this.t('Close');rnDecorate(close,'mdi:close','slate');close.addEventListener('click',()=>panel.remove());
      const heading=document.createElement('h3');heading.textContent=(rnPlain(entry.title).trim()||this.t('Notification'))+' · '+rnValueLabel(this._hass,'source','direct');rnDecorate(heading,'mdi:bell-outline','orange');
      const meta=document.createElement('div');meta.className='muted';
      meta.textContent=[rnValueLabel(this._hass,'status',entry.status),entry.service,new Date(entry.occurred_at*1000).toLocaleString(rnLanguage(this._hass))].join(' • ');
      const rows=document.createElement('dl');
      const add=(label,value)=>{if(!value)return;const dt=document.createElement('dt');dt.textContent=label;const dd=document.createElement('dd');dd.textContent=value;rows.append(dt,dd);};
      add(this.t('Absender'),this.originText(entry));add(this.t('Ziele'),(entry.targets||[]).join(', '));
      add(this.t('Gruppenmitglieder'),(entry.details?.members||[]).join(', '));
      add('Tag',entry.details?.tag);add('Channel',entry.details?.channel);add('Group',entry.details?.group);
      add(this.t('Schaltflächen'),(entry.details?.actions||[]).map(a=>a.title).join(', '));
      if(entry.answer)add(rnValueLabel(this._hass,'status','answered'),this.t('Getippt: {action}',{action:entry.answer}));
      const body=document.createElement('pre');body.style.whiteSpace='pre-wrap';body.style.overflowWrap='anywhere';body.textContent=entry.message;
      const note=document.createElement('p');note.className='muted';rnDecorate(note,'mdi:shield-alert-outline','orange');
      note.textContent=this.t('Direkt, nicht abgesichert: kein Retry, keine Zustellprüfung. Über Reliable Notify senden, um das zu ändern.')+' '+this.t('Aufgerufen – ob die Nachricht zugestellt wurde, ist unbekannt.');
      const links=document.createElement('div');links.className='actions';links.append(...this.senderLinks(entry));
      panel.append(close,heading,meta,rows,body,note,links);root.querySelector('ha-card')?.prepend(panel);
    } catch(e) {alert(this.t('Verlauf: ')+e.message);}
  }
  async loadTimeline(box, source='all', search='') {
    try {
      const [result,summary]=await Promise.all([
        this._hass.callWS({type:'reliable_notify/timeline',source,limit:100,search}),
        this._hass.callWS({type:'reliable_notify/external_summary',days:30})]);
      box.replaceChildren();
      if(!summary.recording){const off=document.createElement('p');off.className='muted';off.textContent=this.t('Direkte Benachrichtigungen werden nicht protokolliert. Unter Einstellungen → „Direkte Benachrichtigungen protokollieren“ einschalten.');rnDecorate(off,'mdi:record-circle-outline','slate');box.append(off);}
      const counts=document.createElement('p');counts.textContent=this.t('Letzte 30 Tage: {direct} direkt gesendet, {reliable} über Reliable Notify.',{direct:summary.direct,reliable:summary.reliable});rnDecorate(counts,'mdi:chart-donut','cyan');box.append(counts);
      if((summary.senders||[]).length) {
        const senders=document.createElement('details');const head=document.createElement('summary');
        head.textContent=this.t('Wer direkt sendet (ohne Wiederholung und Zustellprüfung)');rnDecorate(head,'mdi:shield-alert-outline','orange');senders.append(head);
        const list=document.createElement('ul');
        for(const sender of summary.senders) {
          const item=document.createElement('li');
          item.append(this.originText(sender)+' — '+(sender.services||[]).join(', ')+' — '+
            this.t('{count}× · zuletzt {when}',{count:sender.count,when:new Date(sender.last_at*1000).toLocaleString(rnLanguage(this._hass))})+' ');
          if(sender.origin_config_id) item.append(this.senderLinks(sender)[0]);
          list.append(item);
        }
        const migrate=this.senderLinks({})[0];
        senders.append(list,migrate);box.append(senders);
      }
      const list=document.createElement('div');
      for(const entry of result.items||[]) {
        const button=document.createElement('button');button.style.margin='4px';
        const when=new Date(entry.occurred_at*1000).toLocaleString(rnLanguage(this._hass));
        const sourceLabel=rnValueLabel(this._hass,'source',entry.source);
        const who=entry.source==='direct'?this.originText(entry):'';
        const name=rnPlain(entry.title).trim()||rnPlain(entry.excerpt).replace(/\s+/g,' ').trim().slice(0,80)||(entry.targets||[]).map(t=>rnRouteLabel(this._labels,t)).join(', ')||entry.service;
        const tries=(entry.attempts||0)>1?this.t('nach {count} Versuchen',{count:entry.attempts}):'';
        button.textContent=[sourceLabel,when,name,rnValueLabel(this._hass,'status',entry.status),tries,who].filter(Boolean).join(' · ');
        button.dataset.source=entry.source;
        rnDecorate(button,entry.source==='direct'?'mdi:bell-outline':'mdi:bell-check-outline',entry.source==='direct'?'orange':'teal');
        button.addEventListener('click',()=>entry.source==='direct'?this.showExternalMessage(entry.id):this.showArchiveMessage(entry.id));
        list.append(button);
      }
      if(!(result.items||[]).length) list.textContent=this.t('Keine Benachrichtigungen gefunden');
      box.append(list);
    } catch(e) { box.textContent=this.t('Verlauf: ')+e.message; }
  }
  historySection(card) {
    const history=document.createElement('details');history.className='rn-history';
    const heading=document.createElement('summary');heading.textContent=this.t('Verlauf aller Benachrichtigungen (auch direkte notify-Aufrufe)');rnDecorate(heading,'mdi:history','cyan');history.append(heading);
    const source=document.createElement('select');source.setAttribute('aria-label',this.t('Quelle'));source.style.margin='10px 8px 10px 0';
    for(const value of ['all','reliable','direct']){const option=document.createElement('option');option.value=value;option.textContent=rnValueLabel(this._hass,'source',value);source.append(option);}
    const search=document.createElement('input');search.type='search';search.placeholder=this.t('Search full notification text');search.style.margin='10px 8px 10px 0';
    search.setAttribute('aria-label',this.t('Search full notification text'));
    const find=document.createElement('button');find.textContent=this.t('Search');rnDecorate(find,'mdi:magnify','blue');
    const results=document.createElement('div');
    const load=()=>this.loadTimeline(results,source.value,search.value);
    find.addEventListener('click',load);source.addEventListener('change',load);
    search.addEventListener('keydown',e=>{if(e.key==='Enter')load();});
    history.addEventListener('toggle',()=>{if(history.open)load();});
    history.append(source,search,find,results);card.append(history);
  }
  async loadArchive(box, search='') {
    try {
      const result=await this._hass.callWS({type:'reliable_notify/archive',limit:75,search});
      box.replaceChildren();
      for(const entry of result.items||[]) {
        const button=document.createElement('button');button.style.margin='4px';
        button.textContent='#'+entry.id+' '+(entry.title||entry.action)+' — '+rnValueLabel(this._hass,'status',entry.status)+' ['+(entry.message_type||rnValueLabel(this._hass,'priority',entry.priority))+', '+entry.retention_days+'d]';
        rnDecorate(button,'mdi:email-open-outline','indigo');button.addEventListener('click',()=>this.showArchiveMessage(entry.id));box.append(button);
      }
      if(!(result.items||[]).length) box.textContent=this.t('No archived notifications');
    } catch(e) { box.textContent=this.t('Archive error: ')+e.message; }
  }
  render(data) {
    const root = this.shadowRoot;
    root.replaceChildren();
    const style = document.createElement('style');
    style.textContent = `:host{display:block;color:var(--primary-text-color)}ha-card{padding:18px}h2{margin:0 0 12px} .stats{display:flex;gap:18px;flex-wrap:wrap} .tabs{margin:12px 0}button{border:1px solid var(--divider-color);border-radius:8px;padding:5px 10px;background:var(--card-background-color);color:inherit;cursor:pointer}button:hover{background:var(--secondary-background-color)}table{width:100%;border-collapse:collapse;font-size:13px}th,td{padding:7px;text-align:left;border-bottom:1px solid var(--divider-color)} .scroll{overflow-x:auto} .muted{color:var(--secondary-text-color)} .actions{white-space:nowrap}`;
    style.textContent += '.rn-message-overlay{border:1px solid var(--divider-color);border-radius:10px;background:var(--card-background-color);padding:14px;margin-bottom:16px}.rn-message-overlay pre{max-height:55vh;overflow:auto}';
    style.textContent += '@media(max-width:600px){ha-card{padding:10px!important}.scroll{overflow-x:auto}table{min-width:630px}button{margin:2px}}';
    style.textContent+=RN_UI_STYLES;
    style.textContent+=`.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:10px;margin:16px 0}.tabs{display:flex;flex-wrap:wrap;gap:8px}details{border:1px solid var(--divider-color);border-radius:12px;padding:12px;margin:12px 0;background:color-mix(in srgb,var(--rn-blue) 3%,var(--card-background-color))}summary{cursor:pointer;font-weight:600}ha-card{border-radius:16px;border-top:4px solid var(--rn-teal)}th.rn-icon-label{display:table-cell;white-space:nowrap}th ha-icon{vertical-align:middle;margin-right:6px}button{gap:6px}.actions button{margin:3px}tbody tr:hover{background:var(--secondary-background-color)}`;
    root.append(style);
    this._labels=data.labels||{};
    const card = document.createElement('ha-card');
    const heading = document.createElement('h2'); heading.textContent = this.config.title || 'Reliable Notify'; rnDecorate(heading,this.config.icon||'mdi:bell-check-outline','teal');card.append(heading);
    const stats = document.createElement('div'); stats.className='stats';
    const free = data.storage.free_bytes == null ? this.t('unknown') : `${(data.storage.free_bytes/1048576).toFixed(0)} MiB`;
    for(const [label,value,icon,tone,hint] of [
      [this.t('Wartend:'),data.count,'mdi:tray-arrow-down','blue'],
      [this.t('Dead letters'),data.dead,'mdi:email-alert-outline','orange'],
      [this.t('Versendet:'),data.metrics.sent||0,'mdi:send-check-outline','teal'],
      [this.t('Fehlversuche (24 h):'),data.recent_failures??0,'mdi:alert-circle-outline','red',this.t('Seit der Installation: {count}',{count:data.metrics.failures||0})],
      [this.t('Freier Speicher:'),free,'mdi:harddisk','purple']]){
      const tile=document.createElement('div');tile.className='rn-stat';tile.dataset.tone=tone;tile.append(rnIcon(icon));
      const text=document.createElement('div'),caption=document.createElement('div'),amount=document.createElement('div');
      caption.className='rn-stat-label';caption.textContent=label;amount.className='rn-stat-value';amount.textContent=value;
      text.append(caption,amount);tile.append(text);if(hint)tile.title=hint;stats.append(tile);
    }
    card.append(stats);
    const tabs=document.createElement('div');tabs.className='tabs';
    for (const [label,value] of [[this.t('Queue'),false],[this.t('Dead letters'),true]]) {
      const button=document.createElement('button'); button.textContent=this.t(label); button.disabled=this.showDead===value;rnDecorate(button,value?'mdi:email-alert-outline':'mdi:tray-full',value?'orange':'blue');
      button.addEventListener('click',()=>{this.showDead=value;this.render(data);}); tabs.append(button);
    }
    const refresh=document.createElement('button');refresh.textContent=this.t('Refresh');rnDecorate(refresh,'mdi:refresh','cyan');refresh.addEventListener('click',()=>this.refresh());tabs.append(refresh);
    const bulk=document.createElement('button');bulk.textContent=this.showDead?this.t('Retry all dead'):this.t('Retry all pending');rnDecorate(bulk,'mdi:reload','amber');
    bulk.addEventListener('click',async()=>{try {await this._hass.callService('reliable_notify',this.showDead?'retry_dead':'retry_all',{});await this.refresh();}catch(e){alert(e.message);}});
    tabs.append(bulk);card.append(tabs);
    const acks=document.createElement('details');
    const ackTitle=document.createElement('summary');
    ackTitle.textContent=this.t('Acknowledgement needed: ')+(data.acknowledgements||[]).length;rnDecorate(ackTitle,'mdi:check-decagram-outline','amber');
    acks.append(ackTitle);
    for(const ack of data.acknowledgements||[]) {
      const row=document.createElement('div');row.style.margin='9px 0';
      const label=document.createElement('span');
      label.textContent=(ack.title||ack.ack_key)+' • '+rnValueLabel(this._hass,'priority',ack.priority)+' • '+ack.ack_key+' ';
      const button=document.createElement('button');button.textContent=this.t('Acknowledge');rnDecorate(button,'mdi:check-circle-outline','teal');
      button.addEventListener('click',async()=>{
        try {await this._hass.callWS({type:'reliable_notify/acknowledge',key:ack.ack_key});await this.refresh();}
        catch(error){alert(error.message);}
      });
      row.append(label,button);acks.append(row);
    }
    card.append(acks);
    if(data.maintenance?.database_bytes) {
      const health=document.createElement('p');
      health.textContent=this.t('Database: ')+(data.maintenance.database_bytes/1048576).toFixed(1)+this.t(' MiB • Integrity: ')+data.maintenance.integrity;rnDecorate(health,'mdi:database-check-outline','teal');
      card.append(health);
    }
    if((data.persons||[]).length) {
      const persons=document.createElement('p');
      persons.className='muted';
      persons.textContent=this.t('Configured people: ')+data.persons.join(', ');rnDecorate(persons,'mdi:account-group-outline','blue');
      card.append(persons);
    }
    const stagedBox=document.createElement('details');
    const stagedSummary=document.createElement('summary');stagedSummary.textContent=this.t('Staged (no recipient): ')+(data.staged_count||0);rnDecorate(stagedSummary,'mdi:pause-circle-outline','purple');stagedBox.append(stagedSummary);
    for(const item of data.staged||[]){
      const row=document.createElement('div');row.style.margin='12px 0';
      const preview=document.createElement('div');preview.style.whiteSpace='pre-wrap';
      preview.textContent='#'+item.id+' '+(item.title||'')+' — '+item.message;row.append(preview);
      const select=document.createElement('select');
      for(const name of data.recipient_names||[]){const opt=document.createElement('option');opt.value=name;opt.textContent=rnRouteLabel(data.labels,name);select.append(opt);}row.append(select);
      const send=document.createElement('button');send.textContent=this.t('Assign and send');rnDecorate(send,'mdi:send-outline','teal');send.disabled=!select.options.length;
      send.addEventListener('click',async()=>{try{await this._hass.callWS({type:'reliable_notify/send_staged',id:item.id,recipient:select.value});await this.refresh();}catch(e){alert(e.message);}});row.append(send);
      const del=document.createElement('button');del.textContent=this.t('Delete');rnDecorate(del,'mdi:delete-outline','red');del.addEventListener('click',()=>{if(confirm(this.t('Delete staged #')+item.id+'?'))this.command('delete_one',item.id,false);});row.append(del);
      stagedBox.append(row);
    }
    card.append(stagedBox);
    const wrap=document.createElement('div');wrap.className='scroll';
    const table=document.createElement('table');
    const head=document.createElement('tr');
    for(const [index,name] of ['ID',this.t('Target'),this.t('Priority'),this.t('Channel'),this.t('Attempts'),this.t('Last error'),this.t('Actions')].entries()){const th=document.createElement('th');th.textContent=this.t(name);rnDecorate(th,['mdi:identifier','mdi:send-outline','mdi:flag-outline','mdi:transit-connection-variant','mdi:reload','mdi:alert-circle-outline','mdi:gesture-tap-button'][index]);head.append(th);} table.append(head);
    const rows=this.showDead?data.dead_letters:data.queue;
    for (const row of rows) {
      const tr=document.createElement('tr');
      for(const [index,value] of [row.id,row.target,row.priority,row.action,row.attempts,row.last_error||'-'].entries()){
        const td=document.createElement('td');
        if(index===2){const badge=document.createElement('span');badge.className='rn-priority';badge.textContent=rnValueLabel(this._hass,'priority',value);badge.title=String(value);
          rnDecorate(badge,value==='critical'?'mdi:alert-octagon-outline':value==='warning'?'mdi:alert-outline':'mdi:information-outline',value==='critical'?'red':value==='warning'?'amber':'blue');td.append(badge);
        }else td.textContent=String(value);tr.append(td);
      }
      const actions=document.createElement('td'); actions.className='actions';
      for (const [name,service] of [[this.t('Retry'),'retry_one'],[this.t('Delete'),'delete_one']]) {
        const b=document.createElement('button');b.textContent=this.t(name);rnDecorate(b,service==='delete_one'?'mdi:delete-outline':'mdi:reload',service==='delete_one'?'red':'amber');
        b.addEventListener('click',()=>{if(service==='delete_one' && !confirm(this.t('Delete #{id}?',{id:row.id})))return;this.command(service,row.id,this.showDead);});actions.append(b);
      }
      tr.append(actions);table.append(tr);
    }
    if(!rows.length){const tr=document.createElement('tr');const td=document.createElement('td');td.colSpan=7;td.className='muted';td.textContent=this.t('No messages');tr.append(td);table.append(tr);}
    wrap.append(table);card.append(wrap);
    const details=document.createElement('details');const summary=document.createElement('summary');summary.textContent=this.t('Letzte Zustellversuche');rnDecorate(summary,'mdi:history','blue');details.append(summary);
    const recent=document.createElement('div');recent.textContent=(data.history||[]).slice(0,15).map(r=>`#${r.id} ${rnValueLabel(this._hass,'status',r.status)} ${r.action} (${r.attempts})`).join('\n');recent.style.whiteSpace='pre-line';details.append(recent);card.append(details);
    // 3.11.0: retries, quiet hours and retention are edited as forms in the panel settings.
    const settingsHint=document.createElement('p');settingsHint.className='muted';
    settingsHint.textContent=this.t('Wiederholungen, Ruhezeiten, Limits und Aufbewahrung werden in Reliable Notify unter Einstellungen bearbeitet.');rnDecorate(settingsHint,'mdi:cog-outline','slate');
    const openSettings=document.createElement('a');openSettings.textContent=this.t('Einstellungen öffnen');openSettings.href='/reliable-notify?section=settings';rnDecorate(openSettings,'mdi:cog-outline','slate');
    openSettings.addEventListener('click',event=>{
      const navigate=new CustomEvent('rn-navigate',{detail:{section:'settings'},bubbles:true,composed:true,cancelable:true});
      this.dispatchEvent(navigate);if(navigate.defaultPrevented)event.preventDefault();
    });
    settingsHint.append(' ',openSettings);card.append(settingsHint);
    const archive=document.createElement('details');
    const archiveHeading=document.createElement('summary');archiveHeading.textContent=this.t('Notification archive (per-type retention, max 2000 completed)');rnDecorate(archiveHeading,'mdi:archive-outline','indigo');archive.append(archiveHeading);
    const search=document.createElement('input');search.type='search';search.placeholder=this.t('Search full notification text');search.style.margin='10px 8px 10px 0';
    search.setAttribute('aria-label',this.t('Search notification archive'));
    const find=document.createElement('button');find.textContent=this.t('Search');rnDecorate(find,'mdi:magnify','blue');
    const results=document.createElement('div');
    find.addEventListener('click',()=>this.loadArchive(results,search.value));
    search.addEventListener('keydown',e=>{if(e.key==='Enter')this.loadArchive(results,search.value);});
    archive.addEventListener('toggle',()=>{if(archive.open)this.loadArchive(results,search.value);});
    archive.append(search,find,results);card.append(archive);
    this.historySection(card);
    root.append(card);
    const linked = new URLSearchParams(window.location.search).get('rn_message');
    if(linked && /^\\d+$/.test(linked) && this._lastDeepLink !== linked) {
      this._lastDeepLink=linked;
      queueMicrotask(()=>this.showArchiveMessage(Number(linked)));
    }
  }
}
if(!customElements.get('reliable-notify-card'))customElements.define('reliable-notify-card', ReliableNotifyCard);
window.customCards=window.customCards||[];
// The card picker has no hass object yet; HA sets the page language on <html lang>.
window.customCards.push({type:'reliable-notify-card',name:'Reliable Notify',
  description:rnTranslate(rnPageLanguage(),'Persistente Benachrichtigungswarteschlange mit Verwaltung')});

// 3.11.0: plain text for display. Telegram Markdown/HTML marks (**bold**, <b>) are removed;
// stored messages stay unchanged. Entity IDs keep their underscores.
export function rnPlain(text) {
  return String(text??'').replace(/<[^>]{1,200}>/g,'').replace(/\*\*|__|`/g,'')
    .replace(/(^|[\s(])[*_~]([^\s*_~](?:[^*_~\n]*[^\s*_~])?)[*_~](?=$|[\s).,!?:;])/g,'$1$2')
    .replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&amp;/g,'&');
}
function rnSafeImage(value) {
  const text=String(value||'');
  return /^\/(?!\/)\S+$/.test(text)||/^https:\/\/\S+$/i.test(text)?text:'';
}
function rnChannelIcon(service) {
  const text=String(service||'');
  return text.includes('mobile_app')?'mdi:cellphone-message':text.includes('telegram')?'mdi:send-outline':
    text.includes('smtp')||text.includes('mail')?'mdi:email-outline':text.startsWith('persistent_notification')?'mdi:bell-badge-outline':'mdi:bell-outline';
}

/* "My notifications": the notifications that reached the viewer's own devices (every HA user). */
class ReliableNotifyHistoryCard extends HTMLElement {
  t(text, values={}) { return rnTranslate(this._hass,text,values); }
  setConfig(config) {
    const limit=Number(config?.limit??50);
    this.config={...(config||{}),limit:Number.isInteger(limit)&&limit>=1&&limit<=200?limit:50};
    if(!this.shadowRoot)this.attachShadow({mode:'open'});
    this._search='';this._user=this.config.user_id||'';
    if(this._hass)this.load();
  }
  static getStubConfig() { return {}; }
  getCardSize() { return 6; }
  set hass(value) {
    const first=!this._hass;
    const changedLanguage=this._hass&&rnLanguage(this._hass)!==rnLanguage(value);
    this._hass=value;
    if(!this.config)this.setConfig({});
    if(first){this._start();this.load();}
    else if(changedLanguage)this.load();
  }
  connectedCallback() {
    // Tapping another notification while the page is open only changes the address.
    this._onLocation=()=>{if(this.highlighted()!==this._shownHighlight)this.load();};
    window.addEventListener('location-changed',this._onLocation);window.addEventListener('popstate',this._onLocation);
    if(this._hass&&!this._timer){this._start();this.load();}
  }
  disconnectedCallback() {
    window.removeEventListener('location-changed',this._onLocation);window.removeEventListener('popstate',this._onLocation);
    if(this._timer)clearInterval(this._timer);this._timer=null;
    if(this._unsubscribe)this._unsubscribe();this._unsubscribe=null;
  }
  async _start() {
    if(!this._timer)this._timer=setInterval(()=>this.load(true),60000);
    // Only administrators may subscribe to Reliable Notify's own events; others refresh every minute.
    if(this._hass?.user?.is_admin&&this._hass.connection?.subscribeEvents&&!this._unsubscribe){
      try{this._unsubscribe=await this._hass.connection.subscribeEvents(()=>this.load(true),'reliable_notify_updated');}catch(_){/* periodic refresh */}
    }
  }
  highlighted() {
    const value=new URLSearchParams(window.location.search).get('rn_message');
    return value&&/^\d+$/.test(value)?Number(value):null;
  }
  // background: periodic refresh; it never interrupts typing in the search field.
  async load(background=false) {
    if(!this._hass||!this.shadowRoot)return;
    if(background&&['INPUT','SELECT'].includes(this.shadowRoot.activeElement?.tagName))return;
    if(this._loading){this._again=this._again||!background;return;}
    this._loading=true;
    try{
      const request={type:'reliable_notify/my_history',limit:this.config.limit,search:this._search};
      if(this._user)request.user_id=this._user;
      const tapped=this._search?null:this.highlighted();if(tapped)request.message_id=tapped;
      this.render(await this._hass.callWS(request));
    }catch(e){this.render(null,e);}
    finally{this._loading=false;}
    if(this._again){this._again=false;await this.load();}
  }
  dayLabel(date) {
    const today=new Date();today.setHours(0,0,0,0);
    const day=new Date(date);day.setHours(0,0,0,0);
    const diff=Math.round((today-day)/86400000);
    if(diff===0)return this.t('Heute');
    if(diff===1)return this.t('Gestern');
    return day.toLocaleDateString(rnLanguage(this._hass),{weekday:'long',day:'numeric',month:'long'});
  }
  entry(item, highlight, open) {
    const lang=rnLanguage(this._hass);
    const box=document.createElement('details');box.className='rn-entry';
    box.dataset.source=item.source;box.dataset.priority=item.priority||'info';box.dataset.status=item.status||'';
    const tone=item.priority==='critical'?'red':item.priority==='warning'?'amber':item.source==='direct'?'orange':'teal';
    box.dataset.tone=tone;
    const summary=document.createElement('summary');
    const icon=rnIcon(rnChannelIcon(item.service));
    const time=document.createElement('span');time.className='rn-time';
    time.textContent=new Date(item.occurred_at*1000).toLocaleTimeString(lang,{hour:'2-digit',minute:'2-digit'});
    const text=document.createElement('span');text.className='rn-text';
    const title=rnPlain(item.title).trim(),message=rnPlain(item.message).trim();
    const strong=document.createElement('strong');strong.textContent=title||message.split('\n')[0]||this.t('Benachrichtigung');
    text.append(strong);
    if(title&&message){const excerpt=document.createElement('span');excerpt.className='rn-excerpt';excerpt.textContent=message.replace(/\s+/g,' ');text.append(excerpt);}
    summary.append(icon,time,text);
    const badges=[];
    if(item.priority==='critical'||item.priority==='warning')badges.push([rnValueLabel(this._hass,'priority',item.priority),tone]);
    if(['dead','expired','dead_expired','cancelled'].includes(item.status))badges.push([rnValueLabel(this._hass,'status',item.status),'red']);
    else if(['retry','queued','staged'].includes(item.status))badges.push([rnValueLabel(this._hass,'status',item.status),'amber']);
    else if(item.status==='answered')badges.push([rnValueLabel(this._hass,'status','answered'),'teal']);
    if((item.attempts||0)>1&&item.status==='sent')badges.push([this.t('nach {count} Versuchen',{count:item.attempts}),'slate']);
    for(const [label,badgeTone] of badges){const badge=document.createElement('span');badge.className='rn-badge';badge.dataset.tone=badgeTone;badge.textContent=label;summary.append(badge);}
    box.append(summary);
    const body=document.createElement('div');body.className='rn-body';
    if(message){const pre=document.createElement('p');pre.className='rn-message';pre.textContent=message;body.append(pre);}
    const image=rnSafeImage(item.details?.image);
    if(image){const img=document.createElement('img');img.src=image;img.alt='';img.loading='lazy';img.addEventListener('error',()=>img.remove());body.append(img);}
    const meta=document.createElement('dl');
    const add=(label,value)=>{if(!value)return;const dt=document.createElement('dt');dt.textContent=label;const dd=document.createElement('dd');dd.textContent=value;meta.append(dt,dd);};
    add(this.t('Zeit'),new Date(item.occurred_at*1000).toLocaleString(lang));
    add(this.t('Ziel'),(item.targets||[]).map(name=>this._labels?.[name]||name).join(', '));
    add(this.t('Quelle'),rnValueLabel(this._hass,'source',item.source));
    if(item.origin_name)add(this.t('Absender'),item.origin_name);
    add(this.t('Status'),rnValueLabel(this._hass,'status',item.status));
    if((item.details?.actions||[]).length)add(this.t('Schaltflächen'),item.details.actions.map(a=>a.title||a.action).join(', '));
    if(item.answer)add(this.t('Antwort'),item.answer);
    body.append(meta);
    const link=item.details?.url;
    if(link){const a=document.createElement('a');a.href=link;a.textContent=this.t('Verknüpfte Seite öffnen');rnDecorate(a,'mdi:open-in-new','blue');
      if(/^https?:/i.test(link)){a.target='_blank';a.rel='noopener noreferrer';}body.append(a);}
    box.append(body);
    box.dataset.key=item.source+':'+item.id;box.open=open;if(highlight)box.classList.add('rn-highlight');
    return box;
  }
  render(data, error=null) {
    const root=this.shadowRoot;
    const opened=new Set([...root.querySelectorAll('details.rn-entry')].filter(node=>node.open).map(node=>node.dataset.key));
    root.replaceChildren();
    const style=document.createElement('style');
    style.textContent=RN_UI_STYLES+`
      :host{display:block;color:var(--primary-text-color)}ha-card{padding:16px;border-radius:16px;border-top:4px solid var(--rn-teal)}
      h2{margin:0 0 10px}.rn-tools{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 12px}
      .rn-tools input,.rn-tools select{flex:1 1 180px;min-width:0;padding:8px;border-radius:8px;border:1px solid var(--divider-color);
        background:var(--primary-background-color);color:var(--primary-text-color)}
      button{border:1px solid var(--divider-color);border-radius:8px;padding:6px 12px;background:var(--card-background-color);color:inherit;cursor:pointer;display:inline-flex;align-items:center;gap:6px}
      h3.rn-day{font-size:13px;text-transform:uppercase;letter-spacing:.04em;color:var(--secondary-text-color);margin:16px 0 6px}
      details.rn-entry{border:1px solid var(--divider-color);border-left:4px solid var(--rn-accent);border-radius:10px;margin:6px 0;
        background:color-mix(in srgb,var(--rn-accent) 4%,var(--card-background-color))}
      details.rn-entry summary{display:flex;align-items:center;gap:10px;padding:10px 12px;cursor:pointer;list-style:none;min-width:0}
      details.rn-entry summary::-webkit-details-marker{display:none}
      details.rn-entry summary ha-icon{color:var(--rn-accent);flex:none}
      .rn-time{font-variant-numeric:tabular-nums;color:var(--secondary-text-color);flex:none}
      .rn-text{display:flex;flex-direction:column;min-width:0;flex:1}.rn-text strong,.rn-excerpt{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
      .rn-excerpt{color:var(--secondary-text-color);font-size:13px}
      details[open] .rn-text strong,details[open] .rn-excerpt{white-space:normal}details[open] .rn-excerpt{display:none}
      .rn-badge{flex:none;font-size:12px;border-radius:999px;padding:2px 8px;border:1px solid color-mix(in srgb,var(--rn-accent) 45%,var(--divider-color));
        background:color-mix(in srgb,var(--rn-accent) 12%,var(--card-background-color))}
      .rn-body{padding:0 14px 12px 14px}.rn-message{white-space:pre-wrap;overflow-wrap:anywhere;margin:4px 0 10px;line-height:1.45}
      .rn-body img{max-width:100%;border-radius:8px;margin:4px 0 8px}
      dl{display:grid;grid-template-columns:max-content 1fr;gap:3px 12px;font-size:13px;margin:0 0 8px}dt{color:var(--secondary-text-color)}dd{margin:0;overflow-wrap:anywhere}
      a.rn-icon-label{color:var(--primary-color);text-decoration:none}
      .rn-highlight{box-shadow:0 0 0 2px var(--rn-accent)}.muted{color:var(--secondary-text-color)}
      @media(max-width:600px){ha-card{padding:10px}details.rn-entry summary{flex-wrap:wrap;row-gap:6px}.rn-text{flex:1 1 calc(100% - 130px)}}`;
    root.append(style);
    const card=document.createElement('ha-card');root.append(card);
    if(this.config.show_title!==false){const heading=document.createElement('h2');heading.textContent=this.config.title||this.t('Meine Benachrichtigungen');rnDecorate(heading,'mdi:bell-ring-outline','teal');card.append(heading);}
    if(error){const p=document.createElement('p');p.className='muted';p.textContent=this.t('Verlauf: ')+(error.message||error);card.append(p);return;}
    this._labels=data.labels||{};
    const tools=document.createElement('div');tools.className='rn-tools';
    const search=document.createElement('input');search.type='search';search.value=this._search;search.placeholder=this.t('In Titel und Text suchen');
    search.setAttribute('aria-label',this.t('In Titel und Text suchen'));
    search.addEventListener('keydown',event=>{if(event.key==='Enter'){this._search=search.value.trim();this.load();}});
    tools.append(search);
    if(Array.isArray(data.users)&&data.users.length){
      const select=document.createElement('select');select.setAttribute('aria-label',this.t('Benutzer'));
      for(const [value,label] of [['',this.t('Ich')],...data.users.filter(u=>u.id!==this._hass?.user?.id).map(u=>[u.id,u.name]),['__all__',this.t('Alle Benutzer')]]){
        const option=document.createElement('option');option.value=value;option.textContent=label;select.append(option);}
      select.value=this._user;select.addEventListener('change',()=>{this._user=select.value;this.load();});tools.append(select);
    }
    const refresh=document.createElement('button');refresh.type='button';refresh.textContent=this.t('Aktualisieren');rnDecorate(refresh,'mdi:refresh','cyan');
    refresh.addEventListener('click',()=>{this._search=search.value.trim();this.load();});tools.append(refresh);
    card.append(tools);
    if(!data.linked){
      const p=document.createElement('p');p.className='muted';rnDecorate(p,'mdi:cellphone-link-off','slate');
      p.textContent=this.t('Diesem Benutzer ist noch kein Gerät zugeordnet. Die Companion-App mit diesem Benutzer anmelden oder unter Reliable Notify → Einstellungen → „Meine Benachrichtigungen“ Ziele zuordnen.');
      card.append(p);
    }
    const items=data.items||[];
    if(!items.length&&data.linked){const p=document.createElement('p');p.className='muted';p.textContent=this.t('Keine Benachrichtigungen gefunden');card.append(p);}
    const wanted=this.highlighted();let marked=null,day='';
    for(const item of items){
      const label=this.dayLabel(item.occurred_at*1000);
      if(label!==day){day=label;const h=document.createElement('h3');h.className='rn-day';h.textContent=label;card.append(h);}
      const highlight=wanted!==null&&item.source==='reliable'&&item.id===wanted;
      const jump=highlight&&this._shownHighlight!==wanted;
      const node=this.entry(item,highlight,jump||opened.has(item.source+':'+item.id));if(jump)marked=node;card.append(node);
    }
    if(marked){this._shownHighlight=wanted;requestAnimationFrame(()=>marked.scrollIntoView?.({block:'center'}));}
  }
}
if(!customElements.get('reliable-notify-history-card'))customElements.define('reliable-notify-history-card',ReliableNotifyHistoryCard);

/* Page "My notifications" (/reliable-notify-history) for every user; tap target of Companion notifications. */
class ReliableNotifyHistoryPanel extends HTMLElement {
  set hass(value) {
    this._hass=value;
    if(!this._card){
      this.attachShadow({mode:'open'});
      const style=document.createElement('style');
      style.textContent=`:host{display:block;min-height:100%;background:var(--primary-background-color)}
        .toolbar{display:flex;align-items:center;gap:6px;height:56px;padding:0 8px;background:var(--app-header-background-color,var(--primary-color));
          color:var(--app-header-text-color,var(--text-primary-color,#fff));font-size:20px}
        .content{max-width:860px;margin:0 auto;padding:16px}@media(max-width:600px){.content{padding:8px}}`;
      const bar=document.createElement('div');bar.className='toolbar';
      this._menu=document.createElement('ha-menu-button');
      this._title=document.createElement('div');bar.append(this._menu,this._title);
      const content=document.createElement('div');content.className='content';
      this._card=document.createElement('reliable-notify-history-card');this._card.setConfig({show_title:false});
      content.append(this._card);this.shadowRoot.append(style,bar,content);
    }
    this._title.textContent=rnTranslate(value,'Meine Benachrichtigungen');
    this._menu.hass=value;this._menu.narrow=this._narrow;
    this._card.hass=value;
  }
  set narrow(value) { this._narrow=value;if(this._menu)this._menu.narrow=value; }
  set panel(value) { this._panel=value; }
}
if(!customElements.get('reliable-notify-history-panel'))customElements.define('reliable-notify-history-panel',ReliableNotifyHistoryPanel);
if(!window.customCards.some(card=>card.type==='reliable-notify-history-card'))window.customCards.push({type:'reliable-notify-history-card',
  name:rnTranslate(rnPageLanguage(),'Reliable Notify – Meine Benachrichtigungen'),
  description:rnTranslate(rnPageLanguage(),'Die letzten Benachrichtigungen an die eigenen Geräte, für alle Benutzer')});
