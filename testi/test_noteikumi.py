"""W1: PIL noteikumu tabula (prasibas.md, 4. sadaļa)."""
import unittest
from datetime import date

from noteikumi import PIL, SPEKA_LIDZ, atrast, neatbalsta_iemesls

SPSIL = "Sabiedrisko pakalpojumu sniedzēju iepirkumu likums"


class NoteikumuTabula(unittest.TestCase):
    def test_atklats_konkurss(self):
        n = atrast(PIL, "Atklāts konkurss")
        self.assertEqual((n.sudziba.dienas, n.sudziba.darbdienas), (7, False))
        self.assertIn("68. panta trešās daļas 1. punkts", n.sudziba.norma)

    def test_slegts_konkurss_un_procedura_ar_sarunam(self):
        for procedura in ("Slēgts konkurss", "Konkursa procedūra ar sarunām"):
            with self.subTest(procedura):
                n = atrast(PIL, procedura)
                self.assertEqual((n.sudziba.dienas, n.sudziba.darbdienas), (4, True))
                self.assertIn("68. panta trešās daļas 2. un 3. punkts", n.sudziba.norma)

    def test_atbilde_parasta(self):
        for procedura in ("Atklāts konkurss", "Slēgts konkurss", "Konkursa procedūra ar sarunām"):
            with self.subTest(procedura):
                a = atrast(PIL, procedura).atbilde
                self.assertEqual((a.atbildes_darbdienas, a.dienas_pirms), (5, 6))
                self.assertIn("36. panta otrā daļa", a.norma)

    def test_saisinats_termins_maina_tikai_atbildi(self):
        parasts = atrast(PIL, "Atklāts konkurss")
        saisinats = atrast(PIL, "Atklāts konkurss", saisinats=True)
        self.assertEqual((saisinats.atbilde.atbildes_darbdienas, saisinats.atbilde.dienas_pirms), (3, 4))
        self.assertEqual(saisinats.sudziba, parasts.sudziba)

    def test_redakcijas_beigas(self):
        self.assertEqual(SPEKA_LIDZ, date(2026, 12, 31))


class Neatbalstitie(unittest.TestCase):
    def test_atbalstitai_procedurai_nav_iemesla(self):
        self.assertIsNone(neatbalsta_iemesls(PIL, "Atklāts konkurss"))

    def test_cits_likums(self):
        self.assertIsNone(atrast(SPSIL, "Atklāts konkurss"))
        self.assertIn(SPSIL, neatbalsta_iemesls(SPSIL, "Atklāts konkurss"))

    def test_cita_procedura(self):
        for procedura in ("Mazie iepirkumi", "Metu konkurss", "Apspriede ar piegādātājiem", ""):
            with self.subTest(procedura):
                self.assertIsNone(atrast(PIL, procedura))
                self.assertIn("Atklāts konkurss", neatbalsta_iemesls(PIL, procedura))


if __name__ == "__main__":
    unittest.main()
