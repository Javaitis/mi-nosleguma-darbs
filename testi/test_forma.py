"""W5: pieteikšanās, pievienošana no EIS, labošana, dzēšana un datu pārbaude."""
import os
import re
import unittest
from datetime import date
from unittest import mock

import pieteiksanas
from app import izveidot_lietotni
from datubaze import Sesija, izveidot_tabulas, pieslegt
from testi.test_datubaze import iepirkums
from testi.test_eis import ViltusIelade
from vaicajumi import atrast_iepirkumu, meklet

SODIEN = date(2026, 12, 10)
RESURSS_2026 = "f2a08974-d59a-4d83-92f2-4194cb2bd97d"
PAROLE = "testa-parole-123"


def bez_tikla(_url):
    raise OSError("nav tīkla")


class ArLapu(unittest.TestCase):
    def setUp(self):
        vide = mock.patch.dict(os.environ, {"ADMIN_PAROLE": PAROLE, "ADMIN_LIETOTAJS": "admin"})
        vide.start()
        self.addCleanup(vide.stop)
        pieteiksanas._neveiksmes.clear()
        self.dzinejs = pieslegt("sqlite://")
        self.addCleanup(self.dzinejs.dispose)
        izveidot_tabulas(self.dzinejs)
        with Sesija(self.dzinejs) as s:
            s.add(iepirkums(1))
            s.commit()
        self.palaist(bez_tikla)

    def palaist(self, ielade):
        app = izveidot_lietotni(self.dzinejs, sodien=lambda: SODIEN, ielade=ielade)
        self.klients = app.test_client()

    def sutit(self, adrese, dati=None, forma="/pieteikties"):
        """Atver formu, paņem CSRF zīmi un nosūta datus."""
        html = self.klients.get(forma, base_url="https://localhost").get_data(as_text=True)
        zime = re.search(r'name="csrf" value="([^"]+)"', html).group(1)
        atbilde = self.klients.post(adrese, data={"csrf": zime, **(dati or {})}, base_url="https://localhost")
        return atbilde.status_code, atbilde.get_data(as_text=True)

    def pieteikties(self, parole=PAROLE):
        return self.sutit("/pieteikties", {"lietotajs": "admin", "parole": parole})

    def db(self, funkcija, *args):
        with Sesija(self.dzinejs) as s:
            return funkcija(s, *args)


class Pieteiksanas(ArLapu):
    def test_bez_pieteiksanas_datus_nemaina(self):
        for adrese in ("/pievienot", "/iepirkums/1/labot", "/iepirkums/1/dzest"):
            with self.subTest(adrese):
                statuss, _ = self.sutit(adrese, {"saite": "2"})
                self.assertEqual(statuss, 302)
        self.assertIsNotNone(self.db(atrast_iepirkumu, 1))

    def test_nepareiza_un_pareiza_parole(self):
        statuss, html = self.pieteikties("nepareiza")
        self.assertEqual(statuss, 401)
        self.assertIn("nav pareiza", html)
        self.assertEqual(self.pieteikties()[0], 302)

    def test_pec_pieciem_meginajumiem_pauze(self):
        for _ in range(5):
            self.pieteikties("nepareiza")
        statuss, html = self.pieteikties()      # arī pareizu paroli vairs nepieņem
        self.assertEqual(statuss, 401)
        self.assertIn("15 minūtēm", html)

    def test_bez_iestatitas_paroles_pieteikties_nevar(self):
        with mock.patch.dict(os.environ, {"ADMIN_PAROLE": ""}):
            html = self.klients.get("/pieteikties").get_data(as_text=True)
            self.assertIn("nav iestatīta parole", html)
            self.assertFalse(pieteiksanas.pieteikt("admin", "", "x"))

    def test_bez_csrf_zimes_noraida(self):
        self.pieteikties()
        atbilde = self.klients.post("/iepirkums/1/dzest", base_url="https://localhost")
        self.assertEqual(atbilde.status_code, 400)
        self.assertIsNotNone(self.db(atrast_iepirkumu, 1))


class Pievienosana(ArLapu):
    def pievienot(self, saite, **dati):
        self.pieteikties()
        return self.sutit("/pievienot", {"saite": saite, **dati}, "/pievienot")

    def test_no_eis_saites(self):
        self.palaist(ViltusIelade(RESURSS_2026, 186942))
        statuss, _ = self.pievienot("https://www.eis.gov.lv/EKEIS/Supplier/Procurement/186942")
        self.assertEqual(statuss, 302)
        i = self.db(lambda s: atrast_iepirkumu(s, 186942).pec_veida["sudziba"].datums)
        self.assertEqual(i, date(2026, 12, 11))

    def test_noraida_ar_iemeslu(self):
        for saite, iemesls in (("https://example.com/abc", "Nevar nolasīt iepirkuma ID"), ("", "Nevar nolasīt"),
                               ("1", "jau ir sarakstā"), ("555", "Neizdevās savienoties")):
            with self.subTest(saite):
                statuss, html = self.pievienot(saite)
                self.assertEqual(statuss, 422)
                self.assertIn(iemesls, html)
        self.assertEqual(len(self.db(meklet)), 1)

    def test_noraida_neatbalstitu_proceduru(self):
        self.palaist(ViltusIelade(RESURSS_2026, 160182))
        statuss, html = self.pievienot("160182")
        self.assertEqual(statuss, 422)
        self.assertIn("Apspriede ar piegādātājiem", html)


class Labosana(ArLapu):
    DERIGI = {"nosaukums": "Datori", "pasutitajs": "Slimnīca", "procedura": "Atklāts konkurss",
              "iesniegsanas_datums": "2027-01-15", "iesniegsanas_laiks": "9:30"}

    def labot(self, **izmainas):
        self.pieteikties()
        return self.sutit("/iepirkums/1/labot", {**self.DERIGI, **izmainas}, "/iepirkums/1/labot")

    def test_datuma_maina_parrekina_terminus(self):
        self.assertEqual(self.labot()[0], 302)
        with Sesija(self.dzinejs) as s:
            i = atrast_iepirkumu(s, 1)
            self.assertEqual((i.nosaukums, i.iesniegsanas_laiks), ("Datori", "09:30"))
            self.assertEqual(i.pec_veida["sudziba"].datums, date(2027, 1, 8))

    def test_nederigus_datus_noraida_un_neko_nemaina(self):
        for lauks, vertiba, zina in (
                ("iesniegsanas_datums", "2027-02-30", "nav derīgs"), ("iesniegsanas_datums", "", "Ievadi iesniegšanas datumu"),
                ("iesniegsanas_datums", "1999-01-01", "Gadam jābūt"), ("iesniegsanas_laiks", "25:00", "formātā 10:00"),
                ("nosaukums", "  ", "Ievadi nosaukumu"), ("procedura", "Metu konkurss", "atbalstītajām")):
            with self.subTest(lauks=lauks, vertiba=vertiba):
                statuss, html = self.labot(**{lauks: vertiba})
                self.assertEqual(statuss, 422)
                self.assertIn(zina, html)
        self.assertEqual(self.db(atrast_iepirkumu, 1).iesniegsanas_datums, date(2026, 12, 18))

    def test_saisinats_termins(self):
        self.labot(saisinats="1", iesniegsanas_datums="2026-12-18")
        self.assertEqual(self.db(lambda s: atrast_iepirkumu(s, 1).pec_veida["jautajums"].datums), date(2026, 12, 9))

    def test_dzesana(self):
        self.pieteikties()
        statuss, _ = self.sutit("/iepirkums/1/dzest", forma="/iepirkums/1/labot")
        self.assertEqual(statuss, 302)
        self.assertEqual(self.db(meklet), [])

    def test_nav_iepirkuma(self):
        self.pieteikties()
        self.assertEqual(self.klients.get("/iepirkums/999/labot", base_url="https://localhost").status_code, 404)


if __name__ == "__main__":
    unittest.main()
