# SPDX-License-Identifier: Apache-2.0
"""Sechs lokale Rasterquell-Archive prüfen. Python 3.10+ und zstd, kein Netz."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile
import zipfile


def digest(stream):
    h = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        h.update(block)
    return h.hexdigest()


def check(folder):
    assert __debug__, "Für die Prüfung Python ohne Optimierung aufrufen"
    names = {"Rasterquell-DE-" + part for part in (
        "Analyse.zip", "Auswerter.zip", "Begleitinformationen.zip",
        "Bildkopien.zip", "Muster.zip", "XL.tar.zst")}
    lines = (folder / "SHA256SUMS").read_text().splitlines()
    checks = {name: h for h, name in (line.split() for line in lines)}
    assert len(lines) == 6 and set(checks) == names
    for name in sorted(names):
        with (folder / name).open("rb") as f:
            assert digest(f) == checks[name], name
    print("Alle sechs Prüfsummen stimmen.")

    def archive(part):
        return zipfile.ZipFile(folder / ("Rasterquell-DE-" + part + ".zip"))

    with archive("Analyse") as z:
        assert z.testzip() is None
        rows = z.read("analyse/gesamt.sha256").decode().splitlines()
        expected = {p: h for h, p in (entry.split() for entry in rows)}
        assert len(rows) == len(expected) == 100056
        assert all(re.fullmatch(r"(?:dokumente/[0-9a-f]{2}|bildkopien)/[0-9a-f]{32}\.pdf", p)
                   for p in expected)
    left = expected.copy()
    count = 0
    with subprocess.Popen(["zstd", "-dc", str(folder / "Rasterquell-DE-XL.tar.zst")],
                          stdout=subprocess.PIPE) as proc:
        with tarfile.open(fileobj=proc.stdout, mode="r|") as t:
            for member in t:
                assert member.isfile() and member.name.startswith("dokumente/")
                with t.extractfile(member) as f:
                    assert digest(f) == left.pop(member.name), member.name
                count += 1
        tail = proc.stdout.read()
        assert not tail.strip(b"\0") and proc.wait() == 0
    assert count == 100026
    for title, size in (("Bildkopien", 30), ("Muster", 20)):
        with archive(title) as z:
            assert len(z.namelist()) == len(set(z.namelist())) == size
            for member in z.namelist():
                with z.open(member) as f:
                    h = digest(f)
                    if title == "Bildkopien":
                        assert h == left.pop(member)
                    else:
                        assert member.startswith("dokumente/") and h == expected[member]
    assert not left
    print("100.026 digitale PDF-Dateien, 30 Bildkopien und 20 inhaltsgleiche Muster geprüft.")

    with archive("Begleitinformationen") as z:
        assert z.testzip() is None
        file_info = json.loads(z.read("croissant.json"))["distribution"]
        assert len(file_info) >= 4
        for item in file_info:
            name = item["contentUrl"].split("/")[-1]
            assert item["sha256"] == checks[name]
    with tempfile.TemporaryDirectory() as temp:
        dest = Path(temp)
        with archive("Auswerter") as z:
            z.extractall(dest, members=[m for m in z.namelist()
                                      if m.startswith("auswerter/") and ".." not in m.split("/")])
        work = dest / "auswerter"

        def run(*args):
            return subprocess.run([sys.executable, "-B", *args], cwd=work, check=True,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        test = run("-m", "unittest", "-v")
        assert b"Ran 13 tests" in test.stderr and b"OK" in test.stderr
        good = json.loads(run("auswerten.py", "beispiele/gut.jsonl", "--streng").stdout)
        bad = json.loads(run("auswerten.py", "beispiele/fehler.jsonl", "--fach",
                             "beispiele/sichtpruefung.jsonl").stdout)
        assert good["automatisch"]["formal_bestanden"]["erfüllt"] == 10
        assert bad["automatisch"]["formal_bestanden"]["erfüllt"] == 1
        assert bad["fachlich"]["in_allen_punkten_positiv"] == 0
        with archive("Analyse") as z:
            z.extract("analyse/seitentext.jsonl", dest)
        result = run("suche.py", str(dest / "analyse/seitentext.jsonl")).stdout
        assert result == (work / "beispiele/suche.jsonl").read_bytes()
        (dest / "treffer.jsonl").write_bytes(result)
        score = json.loads(run("auswerten.py", "../treffer.jsonl", "--nur-suche").stdout)
        for key, target in (("vollständige_suche_at_k", (7, 8)), ("beleggruppen_at_k", (11, 13))):
            actual = score["automatisch"][key]
            assert (actual["erfüllt"], actual["gesamt"]) == target
        print("13 Tests bestanden. Beispiele 10/10 und 1/10 formal. Suche 7/8 und 11/13.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Bitte Python ohne -O oder -OO ausführen.")
    check(Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve())
