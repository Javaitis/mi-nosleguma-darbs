"""U1: Latvijas svētku dienas un darbdienas."""
import unittest
from datetime import date

from svetki import ir_darbdiena, ir_svetku_diena, lieldienas, svetku_nosaukums


class TestLieldienas(unittest.TestCase):
    def test_lieldienas_2026(self):
        self.assertEqual(lieldienas(2026), date(2026, 4, 5))

    def test_lieldienas_2027(self):
        self.assertEqual(lieldienas(2027), date(2027, 3, 28))

    def test_liela_piektdiena_un_otras_lieldienas(self):
        self.assertTrue(ir_svetku_diena(date(2026, 4, 3)))   # Lielā Piektdiena
        self.assertTrue(ir_svetku_diena(date(2026, 4, 6)))   # Otrās Lieldienas
        self.assertTrue(ir_svetku_diena(date(2027, 3, 26)))
        self.assertTrue(ir_svetku_diena(date(2027, 3, 29)))
        self.assertFalse(ir_svetku_diena(date(2026, 4, 2)))  # Zaļā Ceturtdiena – darbdiena


class TestFiksetasDienas(unittest.TestCase):
    def test_fiksetas_dienas_2026(self):
        for m, d in [(1, 1), (5, 1), (5, 4), (6, 23), (6, 24), (11, 18),
                     (12, 24), (12, 25), (12, 26), (12, 31)]:
            with self.subTest(datums=f"{d}.{m}."):
                self.assertTrue(ir_svetku_diena(date(2026, m, d)))

    def test_nosaukums(self):
        self.assertEqual(svetku_nosaukums(date(2026, 11, 18)), "Latvijas Republikas Proklamēšanas diena")
        self.assertIsNone(svetku_nosaukums(date(2026, 12, 16)))


class TestParcelsanaUzPirmdienu(unittest.TestCase):
    def test_4_maijs_svetdiena_2025(self):
        self.assertTrue(ir_svetku_diena(date(2025, 5, 5)))

    def test_18_novembris_sestdiena_2023(self):
        self.assertTrue(ir_svetku_diena(date(2023, 11, 20)))

    def test_4_maijs_pirmdiena_nav_parcelsanas(self):
        self.assertFalse(ir_svetku_diena(date(2026, 5, 5)))


class TestDarbdienas(unittest.TestCase):
    def test_parasta_tresdiena(self):
        self.assertTrue(ir_darbdiena(date(2026, 12, 16)))

    def test_sestdiena_svetdiena(self):
        self.assertFalse(ir_darbdiena(date(2026, 12, 19)))
        self.assertFalse(ir_darbdiena(date(2026, 12, 20)))

    def test_svetku_diena_darbadiena_nav(self):
        self.assertFalse(ir_darbdiena(date(2026, 12, 31)))


if __name__ == "__main__":
    unittest.main()
