# Rasterquell DE XL

**100.000 synthetische Dokumente eines fiktiven deutschen Unternehmens · Version 1.0.0 · DASTA GmbH**

Eine Rechnung nennt den richtigen Betrag. Aber passt die Menge zur Lieferung, und wurde die Rückgabe schon berücksichtigt? Mit Rasterquell lässt sich prüfen, ob eine Suche die zusammengehörigen Seiten findet und ob eine Antwort tatsächlich durch diese Seiten gedeckt ist.

[20 Beispiel-PDFs](https://huggingface.co/datasets/Dasta-GmbH/rasterquell-de-xl/resolve/v1.0.0/Rasterquell-DE-Muster.zip?download=true) · [Auswerter und zehn Aufgaben](https://huggingface.co/datasets/Dasta-GmbH/rasterquell-de-xl/resolve/v1.0.0/Rasterquell-DE-Auswerter.zip?download=true) · [Datensatz](https://huggingface.co/datasets/Dasta-GmbH/rasterquell-de-xl) · [RAG-Vergleich von DASTA](https://www.dasta-gmbh.de/wissen/rag-benchmark/)

## Die erste Auswertung

Eine lokale Probe gelingt mit dem Auswerter allein. Python ab 3.10 genügt. Nach dem Herunterladen von `Rasterquell-DE-Auswerter.zip` in einem leeren Ordner ausführen.

```sh
python3 -m zipfile -e Rasterquell-DE-Auswerter.zip .
cd auswerter
python3 -B -m unittest -v
python3 -B auswerten.py beispiele/gut.jsonl --streng
python3 -B auswerten.py beispiele/fehler.jsonl --fach beispiele/sichtpruefung.jsonl
python3 -B auswerten.py beispiele/suche.jsonl --nur-suche
```

Die 13 Tests prüfen unter anderem Quellenangaben, Zugriffsgrenzen und fehlende Antworten. Das gute Beispiel besteht zehn von zehn formalen Prüfungen. Im Fehlerbeispiel besteht nur eine. Selbst dort ist die Aussage im Freitext falsch, obwohl der strukturierte Wert stimmt. Für die fachliche Beurteilung braucht es daher eine eigene Prüfung.

Die mitgelieferte Wortsuche findet bei sieben der acht Aufgaben mit einem Belegziel alle nötigen Gruppen unter den ersten fünf Treffern. Sie deckt insgesamt elf von 13 Gruppen ab. Dieser kleine Übungssatz erlaubt keine Rangliste von Sprachmodellen. Die Modellmessungen im Blog beruhen auf einem separaten, geschützten Prüfsatz.

[Anleitung für die eigene Suche](auswerter/README.md) · [Eingabe- und Ausgabeformate](auswerter/FORMATE.md) · [Alle Dateien der Ausgabe](https://github.com/DASTA-GmbH/rasterquell-de-xl/releases/tag/v1.0.0)

### 840 Euro stimmen. Stimmt auch der Beleg?

Vergleichen Sie `fall-04` in `beispiele/gut.jsonl` und `beispiele/fehler.jsonl`. Die Felder `treffer` und `belege` sind identisch. Die fehlerhafte Antwort zieht jedoch die Bruttominderung von 23,80 Euro vom Nettobetrag ab. Richtig sind 20,00 Euro netto.

Prüfen Sie nun die Quellenwahl mit zwei eigenen Testbelegen außerhalb der zehn Aufgaben. Rechnung R-17 nennt 840 Euro, die Zahlungserinnerung zu R-17 ebenfalls. Geben Sie beide Texte vor und fragen Sie „Welcher Betrag ist laut Zahlungserinnerung zu R-17 offen?“ Wiederholen Sie die Frage mit dem kürzeren Wort „Erinnerung“.

Halten Sie jeweils Betrag und Quelle vor und nach der automatischen Nachbearbeitung fest. Wechselt erst dort der Verweis von der Erinnerung zur Rechnung, haben Sie den Fehler trotz richtiger Zahl gefunden. Ändern Sie nach einer Teilzahlung von 240 Euro nur den offenen Betrag der Erinnerung. Jetzt müssen beide Antworten 600 Euro nennen und weiterhin die Erinnerung belegen. Das [Beispiel zur Nachbearbeitung](https://www.dasta-gmbh.de/wissen/ki-nachbearbeitung/) zeigt, warum eine Regel die Kurzform übersehen kann.

## Die sechs Pakete

| Download | Verwendung |
| --- | --- |
| [Muster](https://huggingface.co/datasets/Dasta-GmbH/rasterquell-de-xl/resolve/v1.0.0/Rasterquell-DE-Muster.zip?download=true) | 20 einseitige Originale aus drei Vorgängen für den Einstieg |
| [Auswerter](https://huggingface.co/datasets/Dasta-GmbH/rasterquell-de-xl/resolve/v1.0.0/Rasterquell-DE-Auswerter.zip?download=true) | Zehn Aufgaben, vier Rollen, Musterlösungen, Prüfcode und Tests |
| [Digitalfassungen](https://huggingface.co/datasets/Dasta-GmbH/rasterquell-de-xl/resolve/v1.0.0/Rasterquell-DE-XL.tar.zst?download=true) | 100.000 jüngste Fassungen und 26 ältere Ausgaben, insgesamt 103.424 Seiten. Zum Entpacken TAR mit Zstandard verwenden. |
| [Bildkopien](https://huggingface.co/datasets/Dasta-GmbH/rasterquell-de-xl/resolve/v1.0.0/Rasterquell-DE-Bildkopien.zip?download=true) | 30 bereits im Digitalbestand enthaltene Dokumente als 36 Bildseiten ohne Textschicht |
| [Analyse](https://huggingface.co/datasets/Dasta-GmbH/rasterquell-de-xl/resolve/v1.0.0/Rasterquell-DE-Analyse.zip?download=true) | Verzeichnis, extrahierter Seitentext, Zählung und Prüfsummen |
| [Begleitinformationen](https://huggingface.co/datasets/Dasta-GmbH/rasterquell-de-xl/resolve/v1.0.0/Rasterquell-DE-Begleitinformationen.zip?download=true) | Datensatzkarte, Zitiervorschlag, Prüfstand, Lizenzen und Metadaten |

[SHA-256-Prüfsummen](SHA256SUMS) · [Maschinenlesbare Beschreibung der Datenarchive](croissant.json)

Das Muster ist eine Teilmenge. Bei einem OCR-Versuch die Digitalfassungen der gewählten Bildkopien zurückhalten. Für eine Bewertung mit Stichtag die seinerzeit verfügbare Fassung und die Zugriffsrechte der Rolle festlegen. Der Inhalt einer Datei kann Informationen vorwegnehmen, die zu einem früheren Zeitpunkt noch nicht vorlagen.

## Vollständigen Download prüfen

Die sechs Archive und `SHA256SUMS` in einen eigenen Ordner `daten` legen. Der folgende Aufruf aus dem Stammverzeichnis des Projekts benötigt Python und das Programm `zstd`.

```sh
python3 -I -B pakettest.py daten
```

Der Test prüft die Archive und die einzelnen PDFs anhand der Prüfsummen. Er wiederholt die Wortsuche aus den Seitentexten und vergleicht die Treffer mit den Referenzdaten.

## Herkunft und Lizenz

Die Rasterquell Lagerkennzeichnung GmbH ist fiktiv. Die Geschäftsvorgänge wurden simuliert und die Dokumente programmgesteuert aus gemeinsamen Daten gesetzt. KI-Systeme halfen bei Entwicklung, Texten und Prüfung. Die historischen Modellstände sind nur teilweise dokumentiert. Alle Dokumente sind als synthetisch gekennzeichnet. Es bestehen keine echten Forderungen.

Eigene Daten, Übungen und redaktionelle Texte stehen unter [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.de), eigener Programmcode unter [Apache 2.0](https://github.com/DASTA-GmbH/rasterquell-de-xl/blob/main/LICENSE). Für die eingebetteten Lato-Schriften gilt die SIL Open Font License 1.1.

[Herkunft und Rechte](Rechte.md) · [Prüfstand](Pruefstand.md) · [Grenzen](Grenzen.md) · [Fehler, Namensgleichheiten oder Löschwünsche melden](https://www.dasta-gmbh.de/kontakt/)

## Zitieren

DASTA GmbH (2026). *Rasterquell DE XL. Deutsche synthetische Geschäftsdokumente.* Version 1.0.0. [DOI 10.57967/hf/12791](https://doi.org/10.57967/hf/12791)

Bitte bei Auswertungen Paket, Prüfsumme, zugelassene Dokumente und Änderungen nennen. Die Lösungen der Übungen bitte vom Suchindex trennen und aus Trainingsdaten heraushalten.
