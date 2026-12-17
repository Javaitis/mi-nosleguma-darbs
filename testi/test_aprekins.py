"""W2: trīs termiņu aprēķins (tēmas pieteikuma testa gadījumi 1–7, lēmumi L1–L3, L6)."""
import unittest
from datetime import date

from aprekins import ATBILDE, JAUTAJUMS, SUDZIBA, NeatbalstitsIepirkums, aprekinat, redakcijas_bridinajums
from noteikumi import PIL


def pec_veida(procedura, termins, saisinats=False):
    return {t.veids: t for t in aprekinat(PIL, procedura, termins, saisinats)}


class SudzibasTermins(unittest.TestCase):
    GADIJUMI = [
        # (Nr. pieteikumā, procedūra, iesniegšanas termiņš, gaidāmais)
        (1, "Atklāts konkurss", date(2026, 12, 18), date(2026, 12, 11)),
        (2, "Atklāts konkurss", date(2027, 1, 4), date(2026, 12, 28)),
        (3, "Atklāts konkurss", date(2027, 1, 8), date(2026, 12, 30)),   # 01.01. un 31.12. ir svētki
        (4, "Atklāts konkurss", date(2026, 4, 10), date(2026, 4, 2)),    # Lielā Piektdiena
        (5, "Slēgts konkurss", date(2026, 12, 18), date(2026, 12, 14)),
        (6, "Slēgts konkurss", date(2026, 12, 29), date(2026, 12, 21)),  # pāri Ziemassvētkiem
        (6, "Konkursa procedūra ar sarunām", date(2026, 12, 29), date(2026, 12, 21)),
    ]

    def test_pieteikuma_gadijumi(self):
        for nr, procedura, termins, gaidamais in self.GADIJUMI:
            with self.subTest(nr=nr, procedura=procedura):
                self.assertEqual(pec_veida(procedura, termins)[SUDZIBA].datums, gaidamais)


class JautajumuTermini(unittest.TestCase):
    def test_7_gadijums_atbilde_brivdiena(self):
        t = pec_veida("Atklāts konkurss", date(2026, 12, 18))
        self.assertEqual(t[ATBILDE].datums, date(2026, 12, 11))     # 12.12. ir sestdiena
        self.assertEqual(t[JAUTAJUMS].datums, date(2026, 12, 4))    # L1: no pārceltā datuma
        self.assertIn("12.12.2026", t[ATBILDE].bridinajums)

    def test_saisinats_termins(self):
        t = pec_veida("Atklāts konkurss", date(2026, 12, 18), saisinats=True)
        self.assertEqual(t[ATBILDE].datums, date(2026, 12, 14))
        self.assertEqual(t[JAUTAJUMS].datums, date(2026, 12, 9))
        self.assertEqual(t[SUDZIBA].datums, date(2026, 12, 11))     # sūdzības termiņš nemainās


class Pamatojums(unittest.TestCase):
    def test_katram_terminam_ir_norma_un_pamatojums(self):
        for t in aprekinat(PIL, "Slēgts konkurss", date(2026, 12, 29)):
            with self.subTest(t.veids):
                self.assertTrue(t.norma)
                self.assertIn(f"{t.datums:%d.%m.%Y}", t.pamatojums)

    def test_kalendara_dienas(self):
        p = pec_veida("Atklāts konkurss", date(2026, 12, 18))[SUDZIBA].pamatojums
        self.assertIn("18.12.2026", p)
        self.assertIn("7 kalendāra dienas", p)

    def test_darbdienas_ar_izlaistajam_dienam(self):
        p = pec_veida("Slēgts konkurss", date(2026, 12, 29))[SUDZIBA].pamatojums
        self.assertIn("4 darbdienas", p)
        self.assertIn("25.12.2026 (Ziemassvētki)", p)

    def test_parasta_gadijuma_nav_bridinajuma(self):
        self.assertEqual(pec_veida("Atklāts konkurss", date(2026, 12, 18))[SUDZIBA].bridinajums, "")

    def test_slegtam_konkursam_piezime_par_pieteikumu_terminu(self):
        self.assertIn("pieteikumu", pec_veida("Slēgts konkurss", date(2026, 12, 18))[SUDZIBA].bridinajums)


class Robezgadijumi(unittest.TestCase):
    def test_neatbalstita_procedura(self):
        with self.assertRaises(NeatbalstitsIepirkums) as k:
            aprekinat(PIL, "Metu konkurss", date(2026, 12, 18))
        self.assertIn("Metu konkurss", str(k.exception))

    def test_redakcijas_bridinajums(self):
        self.assertIsNone(redakcijas_bridinajums(date(2027, 12, 31)))
        self.assertIn("31.12.2027", redakcijas_bridinajums(date(2028, 1, 4)))


if __name__ == "__main__":
    unittest.main()
