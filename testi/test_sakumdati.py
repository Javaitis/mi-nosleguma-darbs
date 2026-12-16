"""W6: sākumdati."""
import unittest

from datubaze import Sesija, izveidot_tabulas, pieslegt
from noteikumi import SUDZIBAS
from pievienot_sakumdatus import FAILS, pievienot
from vaicajumi import meklet


class Sakumdati(unittest.TestCase):
    def setUp(self):
        self.dzinejs = pieslegt("sqlite://")
        izveidot_tabulas(self.dzinejs)
        self.sesija = Sesija(self.dzinejs)

    def tearDown(self):
        self.sesija.close()
        self.dzinejs.dispose()

    def test_vismaz_15_iepirkumi_visas_proceduras(self):
        self.assertGreaterEqual(pievienot(self.sesija), 15)
        iepirkumi = meklet(self.sesija)
        self.assertEqual({i.procedura for i in iepirkumi}, set(SUDZIBAS))
        for i in iepirkumi:
            self.assertEqual(len(i.termini), 3)
            self.assertTrue(i.eis_saite.startswith("https://www.eis.gov.lv/"))

    def test_atkartota_palaisana_neko_nedubulto(self):
        pievienot(self.sesija)
        self.assertEqual(pievienot(self.sesija), 0)

    def test_nav_kontaktpersonu_datu(self):
        teksts = FAILS.read_text(encoding="utf-8")
        self.assertNotIn("@", teksts)
        self.assertNotIn("kontaktpersona", teksts.lower())


if __name__ == "__main__":
    unittest.main()
