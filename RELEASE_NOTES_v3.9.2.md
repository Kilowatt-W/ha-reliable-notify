# Reliable Notify v3.9.2

## Deutsch
Fehlerbehebung für die Alarm-Karte:
- **Alarm-Karte nach einem Home-Assistant-Neustart:** Hat sich der Browser wieder verbunden, bevor Reliable Notify fertig geladen war, ist die automatische Neuanmeldung der Karte gescheitert („unknown command“) und wurde stillschweigend verworfen. Offene Alarm-Karten, etwa auf einem Wandtablet, zeigten dann weiter den Stand von vor dem Neustart und bekamen keine neuen Alarme, bis die Seite neu geladen wurde. Jetzt meldet sich die Karte nach jedem Wiederverbinden selbst neu an und versucht es weiter (2 s, 5 s, 10 s, 30 s, danach alle 60 s), bis Reliable Notify antwortet. Die bisher angezeigten Alarme bleiben so lange sichtbar. Eine gescheiterte erste Anmeldung wird genauso wiederholt.

## English
Fix for the alarm card:
- **Alarm card after a Home Assistant restart:** when the browser reconnected before Reliable Notify had finished loading, the card's automatic re-subscription failed (“unknown command”) and was dropped silently. Open alarm cards, e.g. on a wall tablet, kept showing the state from before the restart and received no new alarms until the page was reloaded. The card now subscribes again after every reconnect and keeps trying (2 s, 5 s, 10 s, 30 s, then every 60 s) until Reliable Notify answers. The alarms shown so far stay visible meanwhile. A failed first subscription is retried the same way.

Update through Marketplace, restart Home Assistant and reload the browser once. / Über Marketplace aktualisieren, Home Assistant neu starten und die Browseransicht einmal neu laden.
