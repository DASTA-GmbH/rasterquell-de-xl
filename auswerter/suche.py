# SPDX-License-Identifier: Apache-2.0
"""Lokale Wortsuche ausschließlich auf sichtbaren Seiten. Liest keine Lösungen."""

import argparse
import heapq
import json
import re
from pathlib import Path

from eingaben import fordere, lade_eingabe, optionen, zeilen


def woerter(text):
    return set(re.findall(r"[^\W_]+(?:[-/][^\W_]+)*", text.casefold()))


def suche(fragen, rollen, seiten, k):
    begriffe = {nr: woerter(f["frage"]) for nr, f in fragen.items()}
    treffer = {nr: [] for nr in fragen}
    sichten = {nr: rollen[f["rolle"]] for nr, f in fragen.items()}
    erwartet = {}
    for sicht in sichten.values():
        for name, zahl in sicht.items():
            erwartet[name] = max(erwartet.get(name, 0), zahl)
    gelesen = set()
    for seite in zeilen(seiten, "datei seite text"):
        name, zahl = seite["datei"], seite["seite"]
        fordere(isinstance(name, str) and type(zahl) is int and zahl > 0
                and isinstance(seite["text"], str), "Ungültige Seitendaten")
        if zahl > erwartet.get(name, 0):
            continue
        ort = f"{name}#{zahl}"
        fordere(ort not in gelesen, "Doppelte Seite: " + ort)
        gelesen.add(ort)
        tokens = woerter(seite["text"])
        for nr, sicht in sichten.items():
            if zahl <= sicht.get(name, 0):
                punkte = len(tokens & begriffe[nr])
                if punkte:
                    treffer[nr].append((-punkte, ort))
    fehlt = sum(erwartet.values()) - len(gelesen)
    fordere(fehlt == 0, f"{fehlt} erwartete Seiten fehlen im Seitentext")
    return [{"id": nr, "treffer": [ort for _, ort in heapq.nsmallest(k, werte)]}
            for nr, werte in treffer.items()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seiten", type=Path, help="Seitentext im JSONL-Format")
    optionen(parser)
    args = parser.parse_args()
    try:
        ergebnis = suche(*lade_eingabe(args), args.seiten, args.k)
    except (OSError, ValueError) as fehler:
        parser.error(str(fehler))
    for zeile in ergebnis:
        print(json.dumps(zeile, ensure_ascii=False))


if __name__ == "__main__":
    main()
