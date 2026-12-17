"""W4: saraksta un iepirkuma skati."""
import re
import unittest
from datetime import date

from app import cik_atlicis, izveidot_lietotni
from datubaze import Iepirkums, Sesija, izveidot_tabulas, pieslegt
from testi.test_datubaze import iepirkums
from vaicajumi import atrast_iepirkumu, tuvakie_termini

SODIEN = date(2026, 12, 10)


class ArLapu(unittest.TestCase):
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


class Lapa(ArLapu):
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
        self.assertIn(f"Rādīt visas 14 dienas ({len(gaidami)} termiņi)", html)
        bloks = html[html.index("<details"):html.index("</details>")]
        self.assertEqual([int(n) for n in re.findall(r"<small>EIS (\d+)", bloks)], gaidami)

    def test_meklesana_un_atlase(self):
        html = self.atvert("/?q=eku")
        self.assertIn("Ēku remonts", html)
        self.assertNotIn("Datortehnikas", html)
        html = self.atvert("/?procedura=Slēgts konkurss")
        self.assertIn("Atrasts 1 iepirkums", html)

    def test_nekas_nav_atrasts(self):
        self.assertIn("atbilstošs iepirkums nav atrasts", self.atvert("/?q=kosmoss"))

    def test_nezinama_procedura_tiek_ignoreta(self):
        self.assertIn("Atrasti 4 iepirkumi", self.atvert("/?procedura=Nav tādas"))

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

    def test_redakcijas_bridinajums_tikai_pec_redakcijas_beigam(self):
        with Sesija(self.dzinejs) as sesija:
            sesija.add(iepirkums(5, iesniegsanas_datums=date(2028, 1, 14)))
            sesija.commit()
        self.assertNotIn("Noteikumi pārbaudīti", self.atvert("/iepirkums/2"))
        self.assertIn("Noteikumi pārbaudīti", self.atvert("/iepirkums/5"))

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


class MeklesanaArEisSaiti(ArLapu):
    def test_saite_atver_iepirkumu(self):
        atbilde = self.klients.get("/", query_string={"q": "https://www.eis.gov.lv/EKEIS/Supplier/Procurement/2"})
        self.assertEqual((atbilde.status_code, atbilde.location), (302, "/iepirkums/2"))

    def test_saite_kuras_nav_saraksta(self):
        saite = "https://www.eis.gov.lv/EKEIS/Supplier/Procurement/777"
        html = self.klients.get("/", query_string={"q": saite}).get_data(as_text=True)
        self.assertIn("atbilstošs iepirkums nav atrasts", html)
        self.assertIn(f'href="{saite}" target="_blank"', html)

    def test_svesa_saite(self):
        html = self.klients.get("/", query_string={"q": "https://example.com/Procurement/2"}).get_data(as_text=True)
        self.assertIn("atbilstošs iepirkums nav atrasts", html)
        self.assertNotIn('href="https://example.com', html)

    def test_pec_numura(self):
        self.assertIn("Atrasts 1 iepirkums", self.atvert("/?q=TEST 2026/2"))


class StatussPecPulkstena(ArLapu):
    """Iepirkumam ar termiņu šodien plkst. 09:00 statuss mainās plkst. 09:00, ne pusnaktī."""

    def skats(self, cikos):
        with Sesija(self.dzinejs) as s:
            if not s.query(Iepirkums).filter_by(eis_id=50).first():
                s.add_all([iepirkums(50, iesniegsanas_datums=SODIEN, iesniegsanas_laiks="09:00"),
                           iepirkums(51, iesniegsanas_datums=SODIEN, iesniegsanas_laiks="")])
                s.commit()
        klients = izveidot_lietotni(self.dzinejs, sodien=lambda: SODIEN, cikos=lambda: cikos).test_client()
        return lambda n: klients.get(f"/iepirkums/{n}").get_data(as_text=True).split("Piedāvājumu iesniegšanas termiņš")[1]

    def test_pirms_un_pec(self):
        self.assertIn("ceturtdiena, šodien", self.skats("08:59")(50))
        self.assertIn("ceturtdiena, termiņš beidzies", self.skats("09:00")(50))

    def test_tikai_datums(self):
        self.assertIn("ceturtdiena, šodien", self.skats("23:59")(51))


class Atzimes(ArLapu):
    def test_atzimes_un_saites_uz_likumu(self):
        html = self.atvert("/iepirkums/1")
        for teksts in ("Orientējoši", "Aprēķināts", "Publicēts EIS", "orientējošais datums pagājis",
                       "287760-publisko-iepirkumu-likums#p68", "287760-publisko-iepirkumu-likums#p36"):
            with self.subTest(teksts):
                self.assertIn(teksts, html)

    def test_labots_datums_nav_publicets_eis(self):
        with Sesija(self.dzinejs) as s:
            i = atrast_iepirkumu(s, 1)
            i.eis_termins, i.iesniegsanas_datums = i.iesniegsana, date(2027, 1, 20)
            i.parrekinat()
            s.commit()
        html = self.atvert("/iepirkums/1")
        self.assertIn("Labots ar roku; EIS datos bija 18.12.2026. plkst. 09:00", html)
        self.assertNotIn("Publicēts EIS", html)


class Prezentacija(ArLapu):
    def test_saite_un_fails(self):
        self.assertIn('href="/prezentacija" target="_blank"', self.atvert("/"))
        html = self.atvert("/prezentacija")
        self.assertTrue(6 <= html.count("<section>") <= 12)

    def test_atlauts_tikai_savs_skripts(self):
        politika = self.klients.get("/prezentacija").headers["Content-Security-Policy"]
        self.assertIn("script-src 'sha256-", politika)
        self.assertIn("default-src 'self'", self.klients.get("/").headers["Content-Security-Policy"])


class CikAtlicis(unittest.TestCase):
    def test_galotnes(self):
        for dienas, gaidamais in ((-1, "termiņš beidzies"), (0, "šodien"), (1, "rīt"), (2, "pēc 2 dienām"),
                                  (11, "pēc 11 dienām"), (21, "pēc 21 dienas")):
            with self.subTest(dienas):
                self.assertEqual(cik_atlicis(date.fromordinal(SODIEN.toordinal() + dienas), SODIEN), gaidamais)


if __name__ == "__main__":
    unittest.main()
