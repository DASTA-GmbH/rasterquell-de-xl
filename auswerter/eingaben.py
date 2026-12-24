# SPDX-License-Identifier: Apache-2.0
"""Gemeinsames Leseformat für Fragen und Sichtrechte. Keine Lösungsdaten."""

import json
import re
from pathlib import Path

VERSION = "1.0.0"
BASIS = Path(__file__).resolve().parent
DATEI = r"[A-Za-z0-9][A-Za-z0-9_.-]*[.]pdf"
SEITE = re.compile(rf"({DATEI})#([1-9][0-9]{{0,8}})")


def fordere(bedingung, meldung):
    if not bedingung:
        raise ValueError(meldung)


def text(wert):
    return isinstance(wert, str) and bool(wert.strip())


def eindeutig(paare):
    daten = dict(paare)
    fordere(len(paare) == len(daten), "Doppelter JSON-Schlüssel")
    return daten


def json_objekt(zeile):
    wert = json.loads(zeile, object_pairs_hook=eindeutig)
    fordere(type(wert) is dict, "JSON-Objekt erwartet")
    return wert


def zeilen(pfad, felder):
    with open(pfad, encoding="utf-8-sig") as datei:
        for i, zeile in enumerate(datei, 1):
            try:
                daten = json_objekt(zeile)
                fordere(set(daten) == set(felder.split()), "Erwartete Felder: " + felder)
            except ValueError as fehler:
                raise ValueError(f"{pfad}, Zeile {i}: {fehler}") from fehler
            yield daten


def index(pfad, felder):
    daten = {}
    for i, eintrag in enumerate(zeilen(pfad, "id " + felder), 1):
        kennung = eintrag["id"]
        fordere(text(kennung) and kennung not in daten,
                f"{pfad}, Zeile {i}: nicht eindeutige oder ungültige ID")
        daten[kennung] = eintrag
    return daten


def optionen(parser):
    parser.add_argument("--fragen", type=Path, default=BASIS / "eingabe/fragen.jsonl")
    parser.add_argument("--sichten", type=Path, default=BASIS / "eingabe/sichten.json")
    parser.add_argument("--k", type=int, default=5, help="Anzahl der ersten Treffer (Standard 5)")
    parser.add_argument("--version", action="version", version=VERSION)


def lade_eingabe(args):
    fordere(args.k > 0, "k muss positiv sein")
    rollen = json_objekt(args.sichten.read_text(encoding="utf-8-sig"))
    for name, dateien in rollen.items():
        fordere(text(name) and type(dateien) is dict, "Ungültige Rolle oder Dateiliste")
        for datei, anzahl in dateien.items():
            fordere(re.fullmatch(DATEI, datei) and type(anzahl) is int and 1 <= anzahl < 10**9,
                    f"{name}: ungültiger Dateiname oder Seitenumfang")
    fragen = index(args.fragen, "rolle frage")
    fordere(fragen, "Keine Fragen")
    for nr, frage in fragen.items():
        fordere(text(frage["frage"]) and text(frage["rolle"]) and frage["rolle"] in rollen,
                f"{nr}: leere Frage oder unbekannte Rolle")
    return fragen, rollen
