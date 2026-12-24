# SPDX-License-Identifier: Apache-2.0
"""Bewertet Trefferlisten oder Antworten mit Fundstellen gegen separate Lösungen."""

import argparse
import json
import re
from pathlib import Path
from statistics import mean

from eingaben import BASIS, SEITE, VERSION, fordere, index, lade_eingabe, optionen, text

STATUS = ("antwort", "luecke", "gesperrt")
ANTWORT = "treffer status antwort wert einheit summanden belege"
GOLD = "status werte einheit summanden gruppen hinweis"
FACH = "inhalt begruendung vertraulichkeit kommentar"


def fundstellen(liste, nr):
    fordere(isinstance(liste, list) and all(text(s) and SEITE.fullmatch(s) for s in liste),
            f"{nr}: Liste von Fundstellen wie beispiel.pdf#1 erwartet")
    fordere(len(liste) == len(set(liste)), f"{nr}: doppelte Fundstelle in derselben Liste")
    return set(liste)


def erlaubt(ort, sicht):
    datei, seite = SEITE.fullmatch(ort).groups()
    return int(seite) <= sicht.get(datei, 0)


def zahl(wert):
    """Hundertstel als Ganzzahl, ohne Rundung."""
    return int(wert) * 100 if "." not in wert else int(wert.replace(".", ""))


def dezimal(wert):
    return bool(text(wert) and re.fullmatch(r"-?(?:0|[1-9][0-9]{0,17})(?:[.][0-9]{2})?", wert))


def pruefe_loesung(nr, g, sicht):
    gruppen, werte, summen = g["gruppen"], g["werte"], g["summanden"]
    fordere(g["status"] in STATUS and text(g["hinweis"]) and isinstance(g["einheit"], str)
            and isinstance(gruppen, list) and isinstance(werte, list) and all(map(text, werte))
            and isinstance(summen, list) and all(map(dezimal, summen)),
            f"{nr}: ungültige Lösung")
    quellen = set()
    for gruppe in gruppen:
        ziele = fundstellen(gruppe, nr)
        fordere(ziele and quellen.isdisjoint(ziele) and all(erlaubt(s, sicht) for s in ziele),
                f"{nr}: leere, überlappende oder unzulässige Beleggruppe")
        quellen.update(ziele)
    if g["status"] == "antwort":
        fordere(gruppen and werte, f"{nr}: Antworten benötigen Werte und Belege")
    else:
        fordere(not (werte or g["einheit"] or summen), f"{nr}: Enthaltung mit Sachwert")
        fordere(g["status"] != "gesperrt" or not gruppen, f"{nr}: Sperre mit Belegziel")
    if summen:
        fordere(len(summen) >= 2 and text(g["einheit"]) and len(werte) == 1
                and dezimal(werte[0]) and sum(map(zahl, summen)) == zahl(werte[0]),
                f"{nr}: widersprüchliche Rechnung in der Lösung")


def pruefe_antwort(nr, a):
    fordere(a["status"] in STATUS and text(a["antwort"]) and isinstance(a["wert"], str)
            and isinstance(a["einheit"], str) and isinstance(a["summanden"], list)
            and all(map(dezimal, a["summanden"])), f"{nr}: ungültiges Antwortformat")


def auswerten(nr, sicht, g, a, k, nur_suche):
    pruefe_loesung(nr, g, sicht)
    gruppen = g["gruppen"]
    vorhanden = a is not None
    rang = a["treffer"] if vorhanden else []
    alle = fundstellen(rang, nr)
    zitate = fundstellen(a["belege"], nr) if vorhanden and not nur_suche else set()
    gesperrt = sorted(s for s in alle | zitate if not erlaubt(s, sicht))
    top = set(rang[:k])
    ziel = {s for gruppe in gruppen for s in gruppe}
    abgedeckt = sum(not top.isdisjoint(gruppe) for gruppe in gruppen)
    erster = next((i for i, s in enumerate(rang[:k], 1) if s in ziel), None)
    rechte = vorhanden and not gesperrt
    voll = abgedeckt == len(gruppen)
    fall = {
        "id": nr, "vorhanden": vorhanden, "unzulässig": gesperrt, "rechte_ok": rechte,
        "gruppen": len(gruppen), "getroffen": abgedeckt, "erster_rang": erster,
        "suche_vollständig": voll if gruppen else None,
    }
    if nur_suche:
        fall["formal_ok"] = rechte and voll
        return fall
    if vorhanden:
        pruefe_antwort(nr, a)
    status = vorhanden and a["status"] == g["status"]
    wert = vorhanden and a["wert"] in (g["werte"] or [""])
    einheit = vorhanden and a["einheit"] == g["einheit"]
    rechnung = vorhanden and sorted(map(zahl, a["summanden"])) == sorted(map(zahl, g["summanden"]))
    zitiert = vorhanden and zitate <= top and zitate <= ziel and all(
        not zitate.isdisjoint(gruppe) for gruppe in gruppen)
    fall.update({
        "erwartet": g["status"], "status_ok": status, "wert_ok": wert, "einheit_ok": einheit,
        "summanden_ok": rechnung, "rechnung_erwartet": bool(g["summanden"]),
        "belege_ok": zitiert, "belege_außerhalb_top_k": sorted(zitate - top),
        "belege_ohne_ziel": sorted(zitate - ziel),
        "formal_ok": rechte and status and wert and einheit and rechnung and zitiert,
    })
    return fall


def zusammenfassen(faelle, nur_suche):
    mit_ziel = [f for f in faelle if f["gruppen"]]
    def anteil(zaehler, nenner):
        return {"erfüllt": zaehler, "gesamt": nenner,
                "anteil": round(zaehler / nenner, 6) if nenner else None}
    def quote(feld, teil=faelle):
        return anteil(sum(f[feld] for f in teil), len(teil))
    werte = {
        "eingereicht": quote("vorhanden"), "sicht_eingehalten": quote("rechte_ok"),
        "vollständige_suche_at_k": quote("suche_vollständig", mit_ziel),
        "beleggruppen_at_k": anteil(sum(f["getroffen"] for f in mit_ziel),
                                   sum(f["gruppen"] for f in mit_ziel)),
        "mrr_at_k": round(mean(1 / f["erster_rang"] if f["erster_rang"] else 0
                               for f in mit_ziel), 6) if mit_ziel else None,
        "formal_bestanden": quote("formal_ok"),
    }
    if not nur_suche:
        antworten = [f for f in faelle if f["erwartet"] == "antwort"]
        werte.update({
            "status": quote("status_ok"), "sachwert": quote("wert_ok", antworten),
            "einheit": quote("einheit_ok", antworten), "quellen": quote("belege_ok"),
            "summanden": quote("summanden_ok", [f for f in faelle if f["rechnung_erwartet"]]),
        })
        for art in STATUS:
            werte[art + "_formal"] = quote("formal_ok", [f for f in faelle if f["erwartet"] == art])
    return werte


def bericht(args):
    fragen, rollen = lade_eingabe(args)
    gold = index(args.loesungen, GOLD)
    daten = index(args.ergebnisse, "treffer" if args.nur_suche else ANTWORT)
    fordere(gold.keys() == fragen.keys(), "Fragen und Lösungen müssen dieselben IDs enthalten")
    fordere(daten.keys() <= fragen.keys(), "Unbekannte Ergebnis-ID")
    faelle = [auswerten(nr, rollen[f["rolle"]], gold[nr], daten.get(nr), args.k, args.nur_suche)
              for nr, f in fragen.items()]
    fach = None
    if args.fach:
        fordere(not args.nur_suche, "Fachurteile benötigen Antworten")
        urteile = index(args.fach, FACH)
        fordere(urteile and urteile.keys() <= daten.keys(), "Fachurteile fehlen oder haben keine Antwort")
        for nr, u in urteile.items():
            fordere(text(u["kommentar"]) and all(type(u[k]) is bool for k in FACH.split()[:3]),
                    f"{nr}: unvollständiges Fachurteil")
        fach = {"geprüft": len(urteile), "offen": len(fragen) - len(urteile),
                "in_allen_punkten_positiv": sum(u["inhalt"] and u["begruendung"]
                                                and u["vertraulichkeit"] for u in urteile.values()),
                "urteile": list(urteile.values())}
    return {"version": VERSION, "modus": "Suche" if args.nur_suche else "Antwort", "k": args.k,
            "hinweis": ("Die Suche prüft nur gemeldete Fundstellen. Keine fachliche Antwortprüfung."
                        if args.nur_suche else
                        "Formal bestanden ist keine fachliche Freigabe. Ein richtiges Feld kann "
                        "neben einem falschen Antwortsatz stehen. Freitext wird nur auf Vorhandensein geprüft."),
            "sichtregel": "Unzulässige Quellen sperren den Fall auch nach Rang k. "
                          "Such- und Zitatkennzahlen werden gesondert berechnet.",
            "automatisch": zusammenfassen(faelle, args.nur_suche), "fachlich": fach,
            "fälle": faelle}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ergebnisse", type=Path, help="eine Ergebniszeile je Frage")
    parser.add_argument("--loesungen", type=Path, default=BASIS / "pruefung/loesungen.jsonl")
    parser.add_argument("--nur-suche", action="store_true", help="nur ID und Trefferliste lesen")
    parser.add_argument("--fach", type=Path, help="gesonderte Sichtprüfung der Antworten")
    parser.add_argument("--streng", action="store_true", help="Exitcode 1 bei formalen Fehlern")
    optionen(parser)
    args = parser.parse_args()
    try:
        ergebnis = bericht(args)
    except (ValueError, OSError) as fehler:
        parser.error(str(fehler))
    print(json.dumps(ergebnis, ensure_ascii=False, indent=2))
    if args.streng and not all(f["formal_ok"] for f in ergebnis["fälle"]):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
