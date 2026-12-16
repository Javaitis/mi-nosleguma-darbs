"""W9: MCP rīki atbild pēc tiem pašiem datiem, ko rāda lapa."""
import unittest
from datetime import date

from app import izveidot_lietotni
from datubaze import Sesija, izveidot_tabulas, pieslegt
from testi.test_datubaze import iepirkums
from vaicajumi import atrast_iepirkumu, meklet

SODIEN = date(2026, 12, 10)


class Mcp(unittest.TestCase):
    def setUp(self):
        self.dzinejs = pieslegt("sqlite://")
        self.addCleanup(self.dzinejs.dispose)
        izveidot_tabulas(self.dzinejs)
        with Sesija(self.dzinejs) as s:
            s.add_all([iepirkums(1),
                       iepirkums(2, nosaukums="Ēku remonts", pasutitajs="Liepājas pašvaldība",
                                 procedura="Slēgts konkurss", iesniegsanas_datums=date(2027, 1, 15)),
                       iepirkums(3, nosaukums="Pērnais iepirkums", iesniegsanas_datums=date(2026, 11, 2))])
            s.commit()
        self.klients = izveidot_lietotni(self.dzinejs, sodien=lambda: SODIEN).test_client()

    def rpc(self, metode, parametri=None, statuss=200):
        atbilde = self.klients.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": metode,
                                                  "params": parametri or {}})
        self.assertEqual(atbilde.status_code, statuss)
        return atbilde.get_json()

    def riks(self, nosaukums, kluda=False, **argumenti):
        rezultats = self.rpc("tools/call", {"name": nosaukums, "arguments": argumenti})["result"]
        self.assertEqual(rezultats["isError"], kluda)
        return rezultats["content"][0]["text"]


class Protokols(Mcp):
    def test_savienojums(self):
        r = self.rpc("initialize", {"protocolVersion": "2025-06-18"})["result"]
        self.assertEqual(r["protocolVersion"], "2025-06-18")
        self.assertIn("tools", r["capabilities"])
        self.assertEqual(self.rpc("initialize", {"protocolVersion": "1999"})["result"]["protocolVersion"], "2025-11-25")

    def test_tris_riki_tikai_lasa(self):
        riki = self.rpc("tools/list")["result"]["tools"]
        self.assertEqual([r["name"] for r in riki], ["meklet_iepirkumu", "iepirkuma_termini", "tuvakie_termini"])
        for r in riki:
            self.assertTrue(r["annotations"]["readOnlyHint"])
            self.assertIn("Lieto, kad", r["description"])

    def test_pazinojums_un_kludas(self):
        self.assertEqual(self.klients.post("/mcp", json={"jsonrpc": "2.0", "method": "notifications/initialized"}).status_code, 202)
        self.assertEqual(self.klients.post("/mcp", data="{x").status_code, 400)
        self.assertEqual(self.klients.post("/mcp", json=[]).status_code, 400)
        self.assertEqual(self.klients.get("/mcp").status_code, 405)
        self.assertEqual(self.rpc("nav/tadas")["error"]["code"], -32601)
        self.assertEqual(self.rpc("tools/call", {"name": "dzest_visu"})["error"]["code"], -32602)


class IepirkumaTermini(Mcp):
    def test_visi_termini_ar_normu(self):
        t = self.riks("iepirkuma_termini", eis_id=1)
        for teksts in ("11.12.2026. (piektdiena, rīt)", "04.12.2026.", "PIL 68. panta trešās daļas 1. punkts",
                       "mīnus 7 kalendāra dienas", "/iepirkums/1", "nav juridisks atzinums"):
            with self.subTest(teksts):
                self.assertIn(teksts, t)

    def test_sakrit_ar_lapu_ari_pec_datu_mainas(self):
        for datums, gaidamais in ((None, "11.12.2026."), (date(2027, 1, 20), "13.01.2027.")):
            if datums:
                with Sesija(self.dzinejs) as s:
                    i = atrast_iepirkumu(s, 1)
                    i.iesniegsanas_datums = datums
                    i.parrekinat()
                    s.commit()
            with self.subTest(gaidamais):
                self.assertIn(gaidamais, self.riks("iepirkuma_termini", eis_id=1))
                self.assertIn(gaidamais, self.klients.get("/iepirkums/1").get_data(as_text=True))

    def test_nav_atrasts(self):
        self.assertIn("Nekas nav atrasts", self.riks("iepirkuma_termini", eis_id=999))

    def test_nederigs_id(self):
        for vertiba in ("abc", 0, None, True):
            with self.subTest(vertiba):
                self.assertIn("eis_id", self.riks("iepirkuma_termini", kluda=True, eis_id=vertiba))


class Meklesana(Mcp):
    def test_pec_proceduras(self):
        t = self.riks("meklet_iepirkumu", procedura="Slēgts konkurss")
        self.assertIn("Atrasti iepirkumi: 1.", t)
        self.assertIn("EIS 2: Ēku remonts", t)
        self.assertIn("15.01.2027.", t)

    def test_tikai_aktualie(self):
        self.assertIn("Atrasti iepirkumi: 3.", self.riks("meklet_iepirkumu"))
        self.assertNotIn("Pērnais", self.riks("meklet_iepirkumu", tikai_aktualie=True))

    def test_cits_locijums(self):
        with Sesija(self.dzinejs) as s:
            self.assertEqual([i.eis_id for i in meklet(s, "remontam")], [2])
            self.assertEqual([i.eis_id for i in meklet(s, "Liepājai")], [2])

    def test_nav_atrasts_un_nederigs(self):
        self.assertIn("Nekas nav atrasts", self.riks("meklet_iepirkumu", teksts="kosmosa kuģis"))
        self.assertIn("Atklāts konkurss", self.riks("meklet_iepirkumu", kluda=True, procedura="Metu konkurss"))


class Tuvakie(Mcp):
    def test_periods_un_veids(self):
        t = self.riks("tuvakie_termini", dienas=5)
        self.assertIn("no 10.12.2026. līdz 15.12.2026.", t)
        self.assertIn("11.12.2026. (piektdiena, rīt): iesnieguma termiņš IUB", t)
        self.assertIn("Nekas nav atrasts", self.riks("tuvakie_termini", dienas=5, veids="jautajums"))

    def test_nederigs_dienu_skaits(self):
        for vertiba in (-1, 366, "divas"):
            with self.subTest(vertiba):
                self.assertIn("dienas", self.riks("tuvakie_termini", kluda=True, dienas=vertiba))


if __name__ == "__main__":
    unittest.main()
