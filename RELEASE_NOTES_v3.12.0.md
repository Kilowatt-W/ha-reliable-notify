# Reliable Notify v3.12.0

## Deutsch
- **Vorfälle quittieren sich auf Wunsch selbst:** Mit `auto_acknowledge: true` im Block `incident` wird ein Vorfall quittiert und geschlossen, sobald die Ursache weg ist – zum Beispiel „Fenster seit 30 Minuten offen“, wenn das Fenster wieder zu ist. Das gilt für die beobachtete Entität (`source_entity`, nach `resolve_after`) und für `reliable_notify.resolve`. Ausstehende Erinnerungen werden abgebrochen.
- Die Option gilt pro Vorfall, ist standardmäßig aus und auch bei `critical` erlaubt. Solange die Ursache besteht, laufen Erinnerungen und Eskalation wie bisher.
- Im Verlauf steht „automatisch, Ursache behoben“; wer vorher von Hand quittiert hat, bleibt eingetragen.
- Hinweis: Tritt das Problem erneut auf, muss die Automation es neu melden. Bei flatternden Sensoren `resolve_after` setzen. Für Alarme, die jemand gesehen haben muss (z. B. Brennerstörung), die Option weglassen.

## English
- **Incidents can acknowledge themselves:** with `auto_acknowledge: true` in the `incident` block an incident is acknowledged and closed as soon as the cause is gone – for example “window open for 30 minutes” once the window is closed. This applies to the watched entity (`source_entity`, after `resolve_after`) and to `reliable_notify.resolve`. Pending reminders are cancelled.
- The option is set per incident, off by default and also allowed for `critical`. While the cause persists, reminders and escalation run as before.
- The history shows “automatically, cause gone”; a person who acknowledged before stays recorded.
- Note: if the problem returns, the automation has to report it again. For flapping sensors set `resolve_after`. Leave the option out for alarms somebody must have seen (e.g. a burner fault).

Update through Marketplace, restart Home Assistant and reload the browser once. / Über Marketplace aktualisieren, Home Assistant neu starten und die Browseransicht einmal neu laden.
