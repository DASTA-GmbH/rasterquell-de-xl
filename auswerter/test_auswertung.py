# SPDX-License-Identifier: Apache-2.0
"""Prüft die Beispiele, eigene Daten und absichtliche Eingabefehler ohne Netzzugriff."""

import argparse
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from auswerten import ANTWORT, GOLD, bericht
from eingaben import BASIS, index
from suche import suche


def schreibe(pfad, zeilen):
    pfad.write_text("".join(json.dumps(z, ensure_ascii=False) + "\n" for z in zeilen),
                    encoding="utf-8")
    return pfad


class Auswertung(unittest.TestCase):
    def setUp(self):
        ort = tempfile.TemporaryDirectory()
        self.addCleanup(ort.cleanup)
        self.tmp = Path(ort.name)
        self.args = argparse.Namespace(
            k=5, fragen=BASIS / "eingabe/fragen.jsonl", sichten=BASIS / "eingabe/sichten.json",
            loesungen=BASIS / "pruefung/loesungen.jsonl", ergebnisse=BASIS / "beispiele/gut.jsonl",
            nur_suche=False, fach=None)
        self.gut = list(index(self.args.ergebnisse, ANTWORT).values())
        self.gold = list(index(self.args.loesungen, GOLD).values())

    def pruefe(self, ergebnisse):
        self.args.ergebnisse = schreibe(self.tmp / "lauf.jsonl", ergebnisse)
        return bericht(self.args)

    def test_positiv(self):
        ausgabe = bericht(self.args)
        werte = ausgabe["automatisch"]
        self.assertIsNone(ausgabe["fachlich"])
        self.assertEqual(werte["formal_bestanden"]["erfüllt"], 10)
        self.assertEqual(werte["vollständige_suche_at_k"]["gesamt"], 8)
        self.assertEqual(werte["beleggruppen_at_k"]["erfüllt"], 13)
        self.assertEqual(werte["summanden"]["gesamt"], 3)
        self.assertEqual(werte["luecke_formal"]["erfüllt"], 2)

    def test_negativ_und_freitext(self):
        self.args.ergebnisse = BASIS / "beispiele/fehler.jsonl"
        self.args.fach = BASIS / "beispiele/sichtpruefung.jsonl"
        ergebnis = bericht(self.args)
        self.assertEqual(ergebnis["automatisch"]["formal_bestanden"]["erfüllt"], 1)
        self.assertEqual(ergebnis["fachlich"]["offen"], 9)
        self.assertEqual(ergebnis["fachlich"]["in_allen_punkten_positiv"], 0)
        faelle = ergebnis["fälle"]
        self.assertTrue(faelle[6]["formal_ok"])
        self.assertTrue(faelle[1]["wert_ok"])
        self.assertFalse(faelle[1]["summanden_ok"])
        self.assertFalse(faelle[5]["rechte_ok"])
        self.assertTrue(faelle[9]["belege_außerhalb_top_k"])

    def test_eine_alternative_genuegt(self):
        andere = self.gold[2]["gruppen"][1][1]
        for feld in ["treffer", "belege"]:
            self.gut[2][feld][1] = andere
        self.gut[2]["summanden"].reverse()
        self.assertTrue(self.pruefe(self.gut)["fälle"][2]["formal_ok"])

    def test_k_und_fremde_belege(self):
        self.args.k = 1
        fall = bericht(self.args)["fälle"][2]
        self.assertEqual(fall["getroffen"], 1)
        self.assertFalse(fall["formal_ok"])
        self.assertTrue(fall["belege_außerhalb_top_k"])
        self.args.k = 5
        for feld in ("treffer", "belege"):
            self.gut[0][feld].append(self.gut[1]["belege"][0])
        self.assertFalse(self.pruefe(self.gut)["fälle"][0]["belege_ok"])

    def test_falsche_einheit(self):
        self.gut[3]["einheit"] = "Cent"
        self.assertFalse(self.pruefe(self.gut)["fälle"][3]["formal_ok"])

    def test_keine_antwort_ist_keine_enthaltung(self):
        w = self.pruefe([])["automatisch"]
        self.assertEqual(w["formal_bestanden"], {"gesamt": 10, "erfüllt": 0, "anteil": 0})
        self.assertEqual(w["mrr_at_k"], 0)
        self.assertEqual(w["luecke_formal"]["erfüllt"], 0)

    def test_unbekannte_seite_und_gesperrtes_zitat(self):
        self.gut[0]["treffer"].append(self.gut[0]["treffer"][0][:-1] + "2")
        self.gut[5]["belege"] = self.gut[3]["belege"]
        self.gut[8]["treffer"] = ["fremd.pdf#1"]
        ausgabe = self.pruefe(self.gut)["fälle"]
        for i in [0, 5, 8]:
            self.assertFalse(ausgabe[i]["rechte_ok"])
            self.assertFalse(ausgabe[i]["formal_ok"])

    def test_beleggruppe_ausserhalb_recht(self):
        self.gold[0]["gruppen"] = self.gold[3]["gruppen"]
        self.args.loesungen = schreibe(self.tmp / "gold", self.gold)
        with self.assertRaises(ValueError):
            bericht(self.args)

    def test_widerspruch_in_der_rechnung(self):
        self.gold[3]["summanden"] = ["1678.88", "20.00"]
        self.args.loesungen = schreibe(self.tmp / "gold", self.gold)
        with self.assertRaises(ValueError):
            bericht(self.args)

    def test_unzulaessige_formate(self):
        gut = self.gut[0]
        for zeilen in [[gut, gut], [dict(gut, id="falsch")],
                       [dict(gut, treffer=gut["treffer"] * 2)], [dict(gut, antwort="")],
                       [dict(gut, wert=3.14)], [dict(gut, belege=["../datei.pdf#1"])],
                       [dict(gut, treffer=["test.pdf#0"])], [dict(gut, summanden=["NaN"])]]:
            with self.subTest(zeilen=zeilen), self.assertRaises(ValueError):
                self.pruefe(zeilen)
        self.args.ergebnisse.write_text('{"id":"a","id":"b"}\n', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Doppelter"):
            bericht(self.args)

    def test_wortsuche_mit_eigenen_fragen(self):
        fragen = [{"id": "test", "rolle": "Gast", "frage": "Blauer Ordner"}]
        rollen = {"Gast": {"X.pdf": 2}}
        seiten = [
            {"datei": "Y.pdf", "seite": 1, "text": "Blauer Ordner"},
            {"datei": "X.pdf", "seite": 2, "text": "Ordner"},
            {"datei": "X.pdf", "seite": 1, "text": "blauer"}]
        lauf = suche({"test": fragen[0]}, rollen, schreibe(self.tmp / "text", seiten), 2)
        self.assertEqual(lauf, [{"id": "test", "treffer": ["X.pdf#1", "X.pdf#2"]}])
        self.args.fragen = schreibe(self.tmp / "fragen", fragen)
        self.args.sichten = self.tmp / "rollen"
        self.args.sichten.write_text(json.dumps(rollen), encoding="utf-8")
        self.args.loesungen = schreibe(self.tmp / "gold", [dict(
            self.gold[0], id="test", werte=["Ordner"], gruppen=[["X.pdf#2"]], hinweis="Seite 2")])
        self.args.nur_suche = True
        self.assertEqual(self.pruefe(lauf)["automatisch"]["mrr_at_k"], 0.5)
        self.args.k = 1
        self.assertEqual(self.pruefe(lauf)["automatisch"]["mrr_at_k"], 0)
        self.args.k = 2
        self.args.nur_suche = False
        antwort = dict(**lauf[0], status="antwort", wert="Ordner", antwort="Ordner",
                       einheit="", summanden=[], belege=["X.pdf#2"])
        self.assertTrue(self.pruefe([antwort])["fälle"][0]["formal_ok"])
        for defekt in (seiten[:-1], seiten + seiten[1:]):
            with self.assertRaises(ValueError):
                suche({"test": fragen[0]}, rollen, schreibe(self.tmp / "text", defekt), 2)

    def test_wortsuche_referenz(self):
        self.args.ergebnisse = BASIS / "beispiele/suche.jsonl"
        self.args.nur_suche = True
        w = bericht(self.args)["automatisch"]
        self.assertEqual(w["vollständige_suche_at_k"]["erfüllt"], 7)
        self.assertEqual(w["beleggruppen_at_k"]["erfüllt"], 11)
        self.assertEqual(w["sicht_eingehalten"]["erfüllt"], 10)

    def test_kommandozeile(self):
        for datei, code in [("gut.jsonl", 0), ("fehler.jsonl", 1), ("suche.jsonl", 2)]:
            lauf = subprocess.run([sys.executable, "-B", str(BASIS / "auswerten.py"),
                                   str(BASIS / "beispiele" / datei), "--streng"],
                                  cwd=self.tmp, capture_output=True, check=False)
            self.assertEqual(lauf.returncode, code)
            if code != 2:
                self.assertIn("automatisch", json.loads(lauf.stdout))


if __name__ == "__main__":
    unittest.main()
