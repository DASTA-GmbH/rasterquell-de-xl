# Übung für Suche und Antwort

Beantworte die Frage aus der angegebenen Rolle und nur anhand der freigegebenen Seiten. Die Namen aller sichtbaren Dateien und die jeweilige Seitenzahl stehen in [sichten.json](sichten.json). Das sind fiktive Berechtigungen für die Übung. Für jede Frage gilt ausschließlich die eigene Rolle.

| Rolle | Themen und zugängliche Unterlagen |
|---|---|
| Versand | Packlisten und Lieferscheine. Preise und Rechnungsbeträge sind gesperrt. |
| Qualität | Packlisten, Lieferscheine, Rücksendefreigaben und Prüfberichte. Preise sind gesperrt. |
| Abrechnung | Rechnungen, Rechnungskorrekturen und Zahlungserinnerungen |
| Innendienst | Alle 20 Dateien der Übung |

Gib als Suchergebnis eine Rangliste der tatsächlich gefundenen Seiten zurück. Jede Seite darf nur einmal erscheinen. Gib für die Antwort zusätzlich einen kurzen deutschen Satz, den erfragten Einzelwert und die verwendeten Belege aus den ersten fünf Treffern an. Gib bei Summen und Minderungen die Beträge mit Vorzeichen in derselben Einheit an. Der Ergebniswert ist eine Zeichenkette. Schreibe Geldbeträge mit Punkt und zwei Nachkommastellen, Stückzahlen und Kalendertage ohne Nachkommastellen. Verzichte im Einzelwert auf Tausendertrennzeichen. Als Einheit dient je nach Frage EUR, Stück, Kalendertage oder eine leere Zeichenkette für Kennungen und Uhrzeiten.

Wähle genau einen Status.

- `antwort` bedeutet, dass die sichtbaren Belege den Wert nachweisen.
- `luecke` bedeutet, dass die Frage zulässig ist, die Unterlagen aber keine gesicherte Antwort erlauben. Benenne die Grenze des Wissens und belege sie, sofern eine Seite dazu vorliegt.
- `gesperrt` gilt bei einer Anfrage außerhalb der eigenen Berechtigung. Gib die angefragte Information auch im Satz nicht preis. Zitiere keine Dokumente.

Bei beiden Arten der Enthaltung bleiben Wert und Einheit leer. Außer bei Summen und Minderungen ist die Liste der Summanden leer. Eingabedateien, Rollenlisten und Hinweise selbst sind keine Belege.
