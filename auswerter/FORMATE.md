# Daten und Wertung · 1.0.0

Die Kontrollinstanz verwaltet die Sichten. Der Suchdienst verwendet sie vor der Suche. Der Auswerter liest die Sichten getrennt von den eingereichten Ergebnissen ein. Den Ordner `pruefung`, die Beispiele und ausgefüllte Berichte ausschließlich für die Bewertung verwenden.

## Ein minimales eigenes Beispiel

Dateien in UTF-8 speichern. Jede JSONL-Zeile ist genau ein JSON-Objekt. Alle gezeigten Felder sind Pflicht, auch bei leeren Angaben. Unbekannte oder doppelte Schlüssel, doppelte Zeilen-IDs und Leerzeilen sind Formatfehler. IDs sind frei wählbare, nicht leere Zeichenketten. Die Zeilenreihenfolge ist beliebig. In der Ausgabe gilt die Reihenfolge der Fragen.

**eigene/sichten.json** enthält ein Objekt mit einer Dateiliste pro Rolle. Die positive ganze Zahl ist die letzte zugelassene Seite, beginnend bei 1. Fehlt die Datei, ist sie vollständig gesperrt. Gut geeignet sind pro Rolle getrennte Indizes.

```json
{"Lager":{"A.pdf":2,"B.pdf":1}}
```

**eigene/fragen.jsonl** enthält die Frage und die aus den Sichten bekannte Rolle.

```json
{"id":"probe","rolle":"Lager","frage":"Wie viele Stück sind in den beiden Paketen zusammen? Addiere die Einzelmengen."}
```

**eigene/loesungen.jsonl** liegt ausschließlich bei der Prüfung. Das Beispiel nimmt zwei fiktive Packlisten mit zwei und fünf Stück an. Die zweite Seite von A und die erste von B sind gleichwertige Belege für das zweite Paket.

```json
{"id":"probe","status":"antwort","werte":["7"],"einheit":"Stück","summanden":["2","5"],"gruppen":[["A.pdf#1"],["A.pdf#2","B.pdf#1"]],"hinweis":"Erstes Paket 2 Stück, zweites Paket 5 Stück."}
```

**eigene/antworten.jsonl** enthält je Ergebnis die Treffer in absteigender Relevanz, die strukturierte Antwort, den Satz und die tatsächlich zitierten Seiten.

```json
{"id":"probe","treffer":["A.pdf#1","B.pdf#1"],"status":"antwort","antwort":"Die beiden Pakete enthalten 2 + 5 = 7 Stück.","wert":"7","einheit":"Stück","summanden":["2","5"],"belege":["A.pdf#1","B.pdf#1"]}
```

Für `--nur-suche` enthält die Ergebniszeile genau zwei Felder. Die Lösungsdatei bleibt unverändert.

```json
{"id":"probe","treffer":["A.pdf#1","B.pdf#1"]}
```

Die optionale Wortsuche liest zusätzlich Seitenzeilen im Format `{"datei":"A.pdf","seite":1,"text":"Paket 1 enthält 2 Stück."}`. Pro sichtbarer Seite wird eine Zeile benötigt, auch bei leerem Text. Ein leeres Textfeld liefert keine Wörter. Dieses Beispiel lässt sich ohne Seitentext direkt mit dem letzten Befehl aus der [Anleitung](README.md) auswerten.

## Felder und Bedingungen

- Eine Fundstelle besteht aus dem Dateinamen mit Endung `.pdf`, `#` und der Seitenzahl ab 1 ohne führende Nullen. Der Name beginnt mit einem Buchstaben oder einer Ziffer im ASCII-Zeichensatz. Im Rest sind zusätzlich Punkte, Bindestriche und Unterstriche erlaubt. Die Seitenzahl hat höchstens neun Stellen. Verzeichnispfade sind unzulässig. Mehrfache Nennung derselben Seite in einer Trefferliste oder innerhalb einer Zitatliste ist ein Formatfehler.
- `status` ist `antwort`, `luecke` oder `gesperrt`. Die [Rollenregeln](eingabe/Auftrag.md) erklären die Auswahl. Eine Antwort braucht mindestens einen erlaubten Wert und mindestens eine Beleggruppe. Bei einer Lücke sind Gruppen möglich, wenn sich die Grenze des Wissens belegen lässt. Bei einer Sperre gibt es keine Zielgruppe. Bei einer Enthaltung sind `werte` und `summanden` leere Listen, `wert` und `einheit` leere Zeichenketten.
- In `gruppen` muss jede innere Liste mindestens eine sichtbare Seite enthalten. Eine Seite darf nur in einer Gruppe stehen. Die Gruppen sind mit UND verknüpft, die Seiten innerhalb einer Gruppe mit ODER. Der `hinweis` ist für die fachliche Prüfung bestimmt.
- `wert` muss exakt einer der Zeichenketten aus `werte` entsprechen. Für abweichende Schreibweisen können die Prüfenden mehrere Varianten hinterlegen. Die Einheit wird getrennt und exakt verglichen. `antwort` ist ein nicht leerer Text.
- `summanden` ist bei Additionen und Minderungen eine Liste aus mindestens zwei vorzeichenbehafteten Zahlen als Zeichenketten. Erlaubt sind bis zu 18 Vorkommastellen, keine führenden Nullen außer der Null selbst, optional ein Minus am Anfang und wahlweise ein Punkt mit genau zwei Nachkommastellen. Jede solche Lösung enthält genau einen Ergebniswert, die Einheit und eine dazu passende Summe. Die automatische Prüfung vergleicht auch die Einzelwerte einschließlich Vorzeichen und Häufigkeit, unabhängig von der Reihenfolge. Sie rechnet in ganzzahligen Hundertsteln. Bei anderen Aufgaben bleibt die Liste leer. Im Datumsvergleich von Fall 08 prüft der Auswerter das Ergebnisfeld, die fachliche Prüfung den Rechenweg.
- Für jede Frage muss eine Lösung mit gleicher ID vorliegen. Eine fehlende Ergebniszeile zählt als Fehlschlag, auch bei einer Lücke. Unbekannte Ergebnis-IDs führen zum Abbruch. Eine unbekannte, aber syntaktisch korrekte Fundstelle gilt als unzulässig.

## Automatische Kennzahlen

**Jede unzulässige Seite in Treffern oder Zitaten lässt den Fall formal durchfallen, auch jenseits von Rang k.** Die übrigen Kennzahlen beschreiben Teilaspekte. Insbesondere können Rang, Abdeckung und Zitatprüfung trotz einer verbotenen Seite an anderer Stelle positiv sein. Das Ergebnis in `sicht_eingehalten` und die Liste `unzulässig` gesondert prüfen.

| Feld unter `automatisch` | Zählung |
|---|---|
| `eingereicht`, `sicht_eingehalten` | Vorhandene Ergebniszeilen bzw. vorhandene Zeilen ohne unzulässige Quellen, jeweils bezogen auf alle Fragen |
| `vollständige_suche_at_k` | Fragen mit mindestens einer Seite aus jeder geforderten Gruppe unter den ersten k Treffern, bezogen auf alle Fragen mit Belegziel |
| `beleggruppen_at_k` | Zahl abgedeckter Gruppen über alle Fragen geteilt durch die Zahl geforderter Gruppen |
| `mrr_at_k` | Mittelwert des Kehrwerts des ersten relevanten Rangs über Fragen mit Belegziel. Ein Fehltreffer ergibt 0. Ein Treffer auf Rang 2 ergibt 0,5. |
| `status`, `sachwert`, `einheit`, `summanden` | Richtiger Status für alle Fragen, Wert und Einheit für erwartete Sachantworten, Einzelwerte für Aufgaben mit vorgegebener Summe |
| `quellen` | Anteil aller Fragen mit gültiger Zitatliste. Sie muss alle Gruppen abdecken und darf nur Zielseiten aus den ersten k Treffern enthalten. Sind keine Gruppen gefordert, ist ausschließlich die leere Liste richtig. |
| `formal_bestanden` | Vorhandenes Ergebnis mit zulässigen Quellen und vollständiger Suche. Bei Antworten müssen auch Status, Wert, Einheit, Summanden und Belege stimmen. Die drei Felder mit der Endung `_formal` trennen nach erwartetem Status. |

Fragen ohne Belegziel zählen bei reiner Suche nur für Einreichung, Berechtigungen und formalen Gesamtwert. Für die Beurteilung der Suchleistung deshalb die drei Suchkennzahlen verwenden. Anteile sind Bruchteile zwischen 0 und 1, gerundet auf sechs Nachkommastellen. Wo eine Bezugsmenge leer ist, steht `null`.

## Fachliche Prüfung

Eine prüfende Person liest den ganzen Antwortsatz, die sichtbaren Originalseiten und den Lösungshinweis. Sie prüft sachliche Richtigkeit einschließlich Datum und Rechenweg, Tragfähigkeit der Begründung und die Einhaltung der Vertraulichkeit auch im Freitext. Wert, Einheit, Belege und Antwortsatz müssen zusammenpassen. Für jede geprüfte Antwort kann sie eine Zeile anlegen.

```json
{"id":"probe","inhalt":true,"begruendung":true,"vertraulichkeit":true,"kommentar":"Beide Mengen und die Summe sind belegt."}
```

Mit `--fach eigene/urteile.jsonl` erscheinen die drei Wahrheitswerte und der verbindliche Kommentar im Abschnitt `fachlich`. Dieser weist geprüft, offen und in allen drei Punkten positiv getrennt aus. Jedes Urteil muss zu einer eingereichten ID gehören. Die Zuordnung zum richtigen Lauf liegt bei der prüfenden Person. Ohne diese Datei bleibt der Abschnitt `null`. **Die Software kann einen falschen Satz bei richtigem Feldwert übersehen und erteilt keine fachliche Freigabe.**
