"""W4: saraksta un iepirkuma skati."""
import re
import unittest
from datetime import date

from app import cik_atlicis, izveidot_lietotni
from datubaze import Sesija, izveidot_tabulas, pieslegt
from testi.test_datubaze import iepirkums
from vaicajumi import tuvakie_termini

SODIEN = date(2026, 12, 10)


class Lapa(unittest.TestCase):
    def setUp(self):
        self.dzinejs = pieslegt("sqlite://")
        izveidot_tabulas(self.dzinejs)
        with Sesija(self.dzinejs) as sesija:
            sesija.add_all([
                iepirkums(1),
                iepirkums(2, nosaukums="Ēku remonts", procedura="Slēgts konkurss",
                          iesniegsanas_datums=date(2027, 1, 15)),
                iepirkums(3, nosaukums="Pērnais iepirkums", iesniegsanas_datums=date(2026, 11, 2)),
                iepirkums(4, nosaukums="<script>alert(1)</script>", iesniegsanas_datums=date(2027, 2, 1)),
            ])
            sesija.commit()
        self.klients = izveidot_lietotni(self.dzinejs, sodien=lambda: SODIEN).test_client()

    def tearDown(self):
        self.dzinejs.dispose()

    def atvert(self, adrese, statuss=200):
        atbilde = self.klients.get(adrese)
        self.assertEqual(atbilde.status_code, statuss)
        return atbilde.get_data(as_text=True)

    def test_saraksts_rada_visus_beigusies_pedejie(self):
        html = self.atvert("/")
        tabula = html[html.index("<table>"):]
        self.assertLess(tabula.index("Datortehnikas"), tabula.index("Ēku remonts"))
        self.assertLess(tabula.index("Ēku remonts"), tabula.index("Pērnais"))
        self.assertIn("11.12.2026.", tabula)

    def test_visi_tuvakie_termini_lapa_sakrit_ar_vaicajumu(self):
        with Sesija(self.dzinejs) as sesija:
            sesija.add_all([iepirkums(n, iesniegsanas_datums=date(2026, 12, 21)) for n in range(10, 18)])
            sesija.commit()
            gaidami = [t.iepirkums.eis_id for t in tuvakie_termini(sesija, SODIEN, 14)]
        self.assertGreater(len(gaidami), 6)
        html = self.atvert("/")
        self.assertIn(f"Rādīt visus termiņus ({len(gaidami)})", html)
        bloks = html[html.index("<details"):html.index("</details>")]
        self.assertEqual([int(n) for n in re.findall(r"<small>EIS (\d+)", bloks)], gaidami)

    def test_meklesana_un_atlase(self):
        html = self.atvert("/?q=eku")
        self.assertIn("Ēku remonts", html)
        self.assertNotIn("Datortehnikas", html)
        html = self.atvert("/?procedura=Slēgts konkurss")
        self.assertIn("Atrasti: 1", html)

    def test_nekas_nav_atrasts(self):
        self.assertIn("Nekas nav atrasts", self.atvert("/?q=kosmoss"))

    def test_nezinama_procedura_tiek_ignoreta(self):
        self.assertIn("Atrasti: 4", self.atvert("/?procedura=Nav tādas"))

    def test_iepirkuma_skats(self):
        html = self.atvert("/iepirkums/1")
        for teksts in ("11.12.2026.", "04.12.2026.", "PIL 68. panta trešās daļas 1. punkts",
                       "18.12.2026 mīnus 7 kalendāra dienas", "/Procurement/1"):
            with self.subTest(teksts):
                self.assertIn(teksts, html)

    def test_eis_pogas_atveras_jauna_cilne(self):
        for lapa, adrese in (("/", "https://www.eis.gov.lv/EKEIS/Supplier"),
                             ("/iepirkums/1", "https://www.eis.gov.lv/EKEIS/Supplier/Procurement/1")):
            with self.subTest(lapa):
                self.assertIn(f'href="{adrese}" target="_blank" rel="noopener"', self.atvert(lapa))

    def test_redakcijas_bridinajums_tikai_pec_31_12(self):
        self.assertNotIn("Noteikumi pārbaudīti", self.atvert("/iepirkums/1"))
        self.assertIn("Noteikumi pārbaudīti", self.atvert("/iepirkums/2"))

    def test_nav_atrasts(self):
        self.assertIn("999", self.atvert("/iepirkums/999", 404))
        self.assertIn("Lapa nav atrasta", self.atvert("/nav", 404))

    def test_teksts_tiek_attelots_drosi(self):
        self.assertNotIn("<script>alert", self.atvert("/"))
        self.assertNotIn("<script>", self.atvert("/?q=<script>"))

    def test_tuksa_datubaze(self):
        dzinejs = pieslegt("sqlite://")
        html = izveidot_lietotni(dzinejs, sodien=lambda: SODIEN).test_client().get("/").get_data(as_text=True)
        self.assertIn("vēl nav neviena iepirkuma", html)
        dzinejs.dispose()


class CikAtlicis(unittest.TestCase):
    def test_galotnes(self):
        for dienas, gaidamais in ((-1, "beidzies"), (0, "šodien"), (1, "rīt"), (2, "pēc 2 dienām"),
                                  (11, "pēc 11 dienām"), (21, "pēc 21 dienas")):
            with self.subTest(dienas):
                self.assertEqual(cik_atlicis(date.fromordinal(SODIEN.toordinal() + dienas), SODIEN), gaidamais)


if __name__ == "__main__":
    unittest.main()
