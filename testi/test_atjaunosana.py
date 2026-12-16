"""Esošas datubāzes atjaunošana: jauns lauks, pārrēķins, dati nepazūd."""
import unittest

from sqlalchemy import text

from atjaunot_datubazi import atjaunot
from datubaze import Sesija, izveidot_tabulas, pieslegt
from testi.test_datubaze import iepirkums
from vaicajumi import atrast_iepirkumu


class Atjaunosana(unittest.TestCase):
    def test_veca_datubaze(self):
        dzinejs = pieslegt("sqlite://")
        self.addCleanup(dzinejs.dispose)
        izveidot_tabulas(dzinejs)
        with Sesija(dzinejs) as s:
            s.add(iepirkums(1))
            s.commit()
        with dzinejs.begin() as c:
            c.execute(text("ALTER TABLE iepirkumi DROP COLUMN eis_termins"))
            c.execute(text("UPDATE termini SET pamatojums = 'vecs'"))
        for _ in range(2):  # otrreiz palaižot, nekas nesabojājas
            self.assertEqual(atjaunot(dzinejs), 1)
        with Sesija(dzinejs) as s:
            i = atrast_iepirkumu(s, 1)
            self.assertEqual(i.eis_termins, "2026-12-18 09:00")
            self.assertFalse(i.ir_labots)
            self.assertEqual(len(i.termini), 3)
            self.assertNotIn("vecs", [t.pamatojums for t in i.termini])


if __name__ == "__main__":
    unittest.main()
