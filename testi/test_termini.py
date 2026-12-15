"""U2: termiņu skaitīšana atpakaļ (L2, L3, P5, P6)."""
import unittest
from datetime import date

from termini import darbdienas_atpakal, kalendara_dienas_atpakal


class TestKalendaraDienas(unittest.TestCase):
    def test_parasts_gadijums(self):
        # T1 1. gadījums: atklāts konkurss, termiņš 18.12.2026, sūdzība 7 dienas pirms
        t = kalendara_dienas_atpakal(date(2026, 12, 18), 7)
        self.assertEqual(t.aprekinatais, date(2026, 12, 11))
        self.assertEqual(t.galigais, date(2026, 12, 11))
        self.assertEqual(t.izlaistas, [])
        self.assertEqual(t.bridinajumi, [])

    def test_gadu_mija(self):
        # T1 2. gadījums
        t = kalendara_dienas_atpakal(date(2027, 1, 4), 7)
        self.assertEqual(t.galigais, date(2026, 12, 28))

    def test_svetku_diena_parcel_uz_iepriekseju_darbdienu(self):
        # T1 3. gadījums: 08.01.2027 − 7 = 01.01.2027 (svētki); 31.12. arī svētki → 30.12.2026
        t = kalendara_dienas_atpakal(date(2027, 1, 8), 7)
        self.assertEqual(t.aprekinatais, date(2027, 1, 1))
        self.assertEqual(t.galigais, date(2026, 12, 30))
        self.assertEqual([d for d, _ in t.izlaistas], [date(2027, 1, 1), date(2026, 12, 31)])
        self.assertEqual(t.izlaistas[0][1], "Jaungada diena")
        self.assertEqual(len(t.bridinajumi), 1)

    def test_lieldienas(self):
        # T1 4. gadījums: 10.04.2026 − 7 = 03.04.2026 (Lielā Piektdiena) → 02.04.2026
        t = kalendara_dienas_atpakal(date(2026, 4, 10), 7)
        self.assertEqual(t.aprekinatais, date(2026, 4, 3))
        self.assertEqual(t.galigais, date(2026, 4, 2))

    def test_nedelas_nogale(self):
        # 20.12.2026 (sv) − 7 = 13.12.2026 (sv) → 11.12.2026 (pk)
        t = kalendara_dienas_atpakal(date(2026, 12, 20), 7)
        self.assertEqual(t.galigais, date(2026, 12, 11))
        self.assertEqual([n for _, n in t.izlaistas], ["svētdiena", "sestdiena"])


class TestDarbdienas(unittest.TestCase):
    def test_bez_svetkiem(self):
        t = darbdienas_atpakal(date(2027, 1, 8), 4)
        self.assertEqual(t.galigais, date(2027, 1, 4))
        self.assertEqual(t.izlaistas, [])

    def test_ar_svetkiem_un_gadu_miju(self):
        # 4 darbdienas pirms 04.01.2027: 30., 29., 28.12. un 23.12.2026
        t = darbdienas_atpakal(date(2027, 1, 4), 4)
        self.assertEqual(t.galigais, date(2026, 12, 23))
        izlaistas = [d for d, _ in t.izlaistas]
        self.assertIn(date(2027, 1, 1), izlaistas)
        self.assertIn(date(2026, 12, 31), izlaistas)
        self.assertIn(date(2026, 12, 24), izlaistas)
        self.assertNotIn(date(2026, 12, 30), izlaistas)

    def test_rezultats_vienmer_darbdiena_bez_bridinajuma(self):
        t = darbdienas_atpakal(date(2026, 4, 10), 5)
        self.assertEqual(t.aprekinatais, t.galigais)
        self.assertEqual(t.bridinajumi, [])


if __name__ == "__main__":
    unittest.main()
