"""U6: komandrinda (P1, P6, P7, P8, L4). Bez tīkla – ar saglabātiem datiem."""
import json
import unittest
from pathlib import Path

from main import ATRUNA, jautat_ja_ne, main

DATI = Path(__file__).parent / "dati"
RESURSS_2026 = "f2a08974-d59a-4d83-92f2-4194cb2bd97d"


def ielade_ar(iepirkuma_id):
    def ielade(url):
        if "package_show" in url:
            return json.loads((DATI / "package_show.json").read_text(encoding="utf-8"))
        if RESURSS_2026 in url and iepirkuma_id is not None:
            return json.loads((DATI / f"{iepirkuma_id}.json").read_text(encoding="utf-8"))
        return {"success": True, "result": {"records": [], "total": 0}}
    return ielade


class Izvade:
    def __init__(self):
        self.rindas = []

    def __call__(self, teksts=""):
        self.rindas.append(str(teksts))

    @property
    def teksts(self):
        return "\n".join(self.rindas)


def palaist(argumenti, iepirkuma_id, atbildes=(), aprekinat=None):
    izvade = Izvade()
    atbilzu_saraksts = list(atbildes)
    kods = main(argumenti, ievade=lambda _: atbilzu_saraksts.pop(0), izvade=izvade,
                ielade=ielade_ar(iepirkuma_id), aprekinat=aprekinat)
    return kods, izvade.teksts


class TestMain(unittest.TestCase):
    def test_iepirkuma_dati_un_atruna(self):
        kods, teksts = palaist(["https://www.eis.gov.lv/EKEIS/Supplier/Procurement/186942"], 186942)
        self.assertEqual(kods, 0)
        self.assertIn("Rīgas 2.slimnīca 2026/36 AK", teksts)
        self.assertIn("Atklāts konkurss", teksts)
        self.assertIn("18.12.2026 09:00", teksts)
        self.assertIn("https://www.eis.gov.lv/EKEIS/Supplier/Procurement/186942", teksts)
        self.assertIn(ATRUNA, teksts)

    def test_saite_no_ievades(self):
        kods, teksts = palaist([], 186942, atbildes=["186942"])
        self.assertEqual(kods, 0)
        self.assertIn("Medicīnisko cimdu piegāde", teksts)

    def test_nederiga_saite(self):
        kods, teksts = palaist(["abc"], None)
        self.assertEqual(kods, 1)
        self.assertIn("Nevar nolasīt iepirkuma ID", teksts)

    def test_nav_atrasts(self):
        kods, teksts = palaist(["999999999"], None)
        self.assertEqual(kods, 1)
        self.assertIn("nav atrasts", teksts)

    def test_neatbalstits_likums(self):
        kods, teksts = palaist(["147226"], 147226)
        self.assertEqual(kods, 2)
        self.assertIn("Aizsardzības un drošības jomas iepirkumu likums", teksts)
        self.assertIn(ATRUNA, teksts)

    def test_aprekina_rezultats_tiek_izvadits(self):
        def aprekinat(iepirkums, jautat):
            return ["Sūdzība IUB: līdz 11.12.2026"] if jautat("Vai termiņš saīsināts?") is False else []

        kods, teksts = palaist(["186942"], 186942, atbildes=["n"], aprekinat=aprekinat)
        self.assertEqual(kods, 0)
        self.assertIn("Sūdzība IUB: līdz 11.12.2026", teksts)

    def test_nav_kontaktpersonas(self):
        _, teksts = palaist(["186942"], 186942)
        self.assertNotIn("@", teksts)


class TestJautatJaNe(unittest.TestCase):
    def test_atbildes(self):
        for atbilde, gaidits in [("j", True), ("Jā", True), ("ja", True), ("n", False), ("Nē", False)]:
            with self.subTest(atbilde=atbilde):
                self.assertIs(jautat_ja_ne("?", ievade=lambda _: atbilde, izvade=lambda *_: None), gaidits)

    def test_atkarto_pec_nederigas_atbildes(self):
        atbildes = ["varbūt", "", "j"]
        izvade = Izvade()
        self.assertTrue(jautat_ja_ne("Vai?", ievade=lambda _: atbildes.pop(0), izvade=izvade))
        self.assertEqual(len(atbildes), 0)


if __name__ == "__main__":
    unittest.main()
