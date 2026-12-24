# Rasterquell DE XL · Auswerter für die Dokumentensuche

**Auswerter 1.0.0** · Deutsch · DASTA GmbH

**„Formal bestanden“ ist keine fachliche Freigabe.** Der Auswerter liest nur die strukturierten Angaben und prüft beim Antwortsatz, ob Text vorhanden ist. Eine falsche Aussage im Satz kann bei richtigem Einzelwert formal bestehen. Fall 07 im Fehlerbeispiel zeigt das. Die Programme verwenden kein Sprachmodell.

Mit diesem Paket lässt sich prüfen, ob eine Suche alle benötigten Belege findet, ob eine Antwort diese Seiten zitiert und ob Rechenwerte, Einheiten und Berechtigungen stimmen. Zehn neu verfasste Aufgaben beziehen sich auf 20 synthetische, einseitige PDFs aus drei Aufträgen. Der offene Übungssatz ist zu klein für allgemeine Leistungsvergleiche. Er enthält keine historischen Messdaten. Frühere Versuche lassen sich daraus nicht nachrechnen.

## In zwei Minuten ausprobieren

Das ZIP in einen leeren Ordner entpacken und ein Terminal im Ordner mit dieser Datei öffnen. Benötigt wird Python ab 3.10 mit Standardbibliothek. Unter Windows lässt sich `python3` durch `py -3` ersetzen. Die folgenden Befehle funktionieren offline und ohne weitere Pakete, PDFs oder Modellzugang.

```sh
python3 -B -m unittest -v
python3 -B auswerten.py beispiele/gut.jsonl --streng
python3 -B auswerten.py beispiele/fehler.jsonl --fach beispiele/sichtpruefung.jsonl
python3 -B auswerten.py beispiele/suche.jsonl --nur-suche
```

Die Ausgabe des Auswerters ist ein JSON-Bericht. Oben stehen die Kennzahlen, darunter die Einzelfälle. Der erste Befehl prüft die Programme mit 13 Tests. Die beiden Antwortdateien sind bewusst konstruierte Beispiele.

| Lauf mit k = 5 | So lässt sich das Ergebnis prüfen |
|---|---|
| Gut | 10 von 10 Fällen bestehen die formalen Prüfungen. Die fachliche Wertung ist offen. |
| Fehler | 1 von 10 besteht formal. In Fall 06 steht eine verbotene Rechnung auf Rang 6. In Fall 07 stimmt der Feldwert, doch im Satz ist der Tag falsch. Das separate Beispielurteil erkennt diesen Fehler. |
| Wortsuche | Bei 7 von 8 Fragen mit Belegziel finden sich alle Gruppen in den ersten fünf Treffern. Insgesamt sind 11 von 13 Gruppen abgedeckt. Bei zwei weiteren Fragen gibt es kein Belegziel. |

Ohne `--streng` endet ein gültig ausgewerteter Lauf mit Code 0. Mit `--streng` ergibt ein formaler Fehlschlag Code 1. Falsche Formate, defekte Referenzdaten oder fehlende Dateien führen zu Code 2. Die fachlichen Urteile verändern den automatischen Rückgabewert nicht.

## Selbst suchen

Für eine Sichtprüfung die 20 PDFs aus `Rasterquell-DE-Muster.zip` separat entpacken. Derselbe Bestand lässt sich über die Dateinamen der Rolle Innendienst aus dem vollständigen XL-Paket auswählen. Die Datei zu einer Fundstelle liegt unter `dokumente/`, gefolgt von den ersten beiden Zeichen des Dateinamens als Unterordner. Die Zahl nach `#` bezeichnet die PDF-Seite ab 1. Die 20 Dateien nur einmal einlesen.

Zum Nachrechnen der Wortsuche `Rasterquell-DE-Analyse.zip` in einen eigenen Nachbarordner namens `daten` entpacken. Dann im Auswerterordner ausführen.

```sh
python3 -B suche.py ../daten/analyse/seitentext.jsonl > treffer.jsonl
python3 -B auswerten.py treffer.jsonl --nur-suche > suchbericht.json
```

Die Treffer lassen sich mit [beispiele/suche.jsonl](beispiele/suche.jsonl) vergleichen. Das Programm liest den Seitentext einmal, berücksichtigt nur die 20 vorgesehenen Dateien und wertet für jede Frage ausschließlich ihre freigegebenen Seiten. Fehlende und doppelte erwartete Seiten führen zum Abbruch. Die Suche zählt verschiedene gemeinsame Wörter nach Umwandlung mit `casefold()`. Bindestriche und Schrägstriche innerhalb von Wörtern bleiben erhalten. Seiten ohne Treffer entfallen. Bei Gleichstand entscheidet die Fundstelle in aufsteigender Zeichenfolge. Diese einfache Methode verfehlt in Fall 08 zwei Glieder der Belegkette. Die Übung prüft weder PDF-Extraktion noch Texterkennung.

## Eigene Ergebnisse und Fragen

1. Dem geprüften System nur die aktuelle Frage aus [eingabe/fragen.jsonl](eingabe/fragen.jsonl), den [Auftrag](eingabe/Auftrag.md) und die für die Rolle zugelassenen Seiten geben. Der vertrauenswürdige Suchdienst setzt die [Sichten](eingabe/sichten.json) vor der Ausgabe um. Der Auswerter kann nur protokollierte Treffer und Belege prüfen. Er setzt keine Zugriffsrechte im verwendeten System durch.
2. Ergebnisse pro Frage getrennt im [beschriebenen Format](FORMATE.md) speichern. Prüfdateien, Beispiele, frühere Ausgaben und Anleitungen bleiben außerhalb des Suchindexes. Für eine getrennt betriebene Wortsuche reichen `suche.py`, `eingaben.py` und die Eingabedateien mit dem vorgesehenen Seitentext.
3. Erst nach Abschluss des Laufs die Ergebnisse mit den Lösungen vergleichen. Eine fremde Bewertung nur zu genau den Antworten einlesen, die die prüfende Person gesehen hat.
4. Für neue Aufgaben Fragen, Sichtrechte und Lösungen in eigenen Dateien anlegen. Gegenbelege und zulässige Alternativen anhand der tatsächlich sichtbaren Seiten prüfen. Korrekturen versionieren. Ergebnisse und Sichten aus unterschiedlichen Beständen getrennt halten.

```sh
python3 -B auswerten.py meine-antworten.jsonl > bericht.json
python3 -B auswerten.py meine-treffer.jsonl --nur-suche --k 3
python3 -B auswerten.py eigene/antworten.jsonl --fragen eigene/fragen.jsonl --sichten eigene/sichten.json --loesungen eigene/loesungen.jsonl
```

Für eigene Suchläufe nimmt auch `suche.py` die Optionen `--fragen`, `--sichten` und `--k` an. Bei Änderung der Trefferzahl das gleiche k für Suche und Bewertung verwenden. Die zehn Übungsfragen sind auf genau die mitgelieferten Sichten zugeschnitten. Für mehr Dokumente auch die Belegziele und Lücken neu prüfen.

## Herkunft und Lizenz

Die Fragen, Lösungen und Auswertungsregeln wurden für diese Ausgabe anhand der 20 synthetischen Dokumente neu erstellt. Die Beispielurteile dienen der Demonstration. Bei der Erstellung und Prüfung halfen KI-Systeme. Getrennte KI-Prüfrollen kontrollierten die Ergebnisse. Die Beispiele sollen außerhalb von Trainingsdaten bleiben.

Die eigenen Übungsdaten in den Ordnern `eingabe`, `pruefung` und `beispiele` stehen unter [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Als Quellenangabe eignet sich „DASTA GmbH, Rasterquell DE XL, Übungsdaten 1.0.0, CC BY 4.0“. Bitte Änderungen kennzeichnen und die Lizenz verlinken. Die Anleitungen README.md und FORMATE.md stehen ebenfalls unter CC BY 4.0.

Der eigene Python-Code einschließlich der Tests steht unter der [Apache License 2.0](LICENSE-Apache-2.0.txt). Der unveränderte englische Lizenztext liegt bei. Hinweise zu Fehlern oder Namensgleichheiten erreichen [DASTA](https://www.dasta-gmbh.de/kontakt/).
