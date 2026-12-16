"""U5: EIS dati no data.gov.lv (P1, P2, P7, P9, P10). Bez tīkla – ar saglabātiem datiem."""
import copy
import json
import unittest
from datetime import date
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from eis import EisKluda, apvienot, iegut_id, iegut_iepirkumu, resursi_pa_gadiem

DATI = Path(__file__).parent / "dati"


def lasit(nosaukums):
    return json.loads((DATI / nosaukums).read_text(encoding="utf-8"))


def ieraksti(iepirkuma_id):
    return lasit(f"{iepirkuma_id}.json")["result"]["records"]


class ViltusIelade:
    """Aizstāj HTTP pieprasījumu: atgriež saglabātos datus un pieraksta URL."""

    def __init__(self, atrasts_resursa=None, iepirkuma_id=None):
        self.atrasts_resursa = atrasts_resursa
        self.iepirkuma_id = iepirkuma_id
        self.url = []

    def __call__(self, url):
        self.url.append(url)
        if "package_show" in url:
            return lasit("package_show.json")
        resurss = parse_qs(urlparse(url).query)["resource_id"][0]
        if resurss == self.atrasts_resursa:
            return lasit(f"{self.iepirkuma_id}.json")
        return {"success": True, "result": {"records": [], "total": 0}}


class TestIegutId(unittest.TestCase):
    def test_saite(self):
        self.assertEqual(iegut_id("https://www.eis.gov.lv/EKEIS/Supplier/Procurement/186942"), 186942)

    def test_saite_ar_parametriem_un_slipsvitru(self):
        self.assertEqual(iegut_id("https://www.eis.gov.lv/EKEIS/Supplier/Procurement/186942/?x=1"), 186942)

    def test_tikai_id(self):
        self.assertEqual(iegut_id(" 186942 "), 186942)

    def test_nederiga_ievade(self):
        for teksts in ["", "abc", "https://www.google.com/186942", "https://www.eis.gov.lv/EKEIS/Supplier"]:
            with self.subTest(teksts=teksts):
                with self.assertRaises(EisKluda):
                    iegut_id(teksts)


class TestResursi(unittest.TestCase):
    def test_gadi_no_jaunaka(self):
        resursi = resursi_pa_gadiem(lambda url: lasit("package_show.json"))
        self.assertEqual(resursi[0], (2026, "f2a08974-d59a-4d83-92f2-4194cb2bd97d"))
        gadi = [g for g, _ in resursi]
        self.assertEqual(gadi, sorted(gadi, reverse=True))
        self.assertNotIn(2016, gadi)  # 2016. gada resurss nav datu krātuvē


class TestApvienot(unittest.TestCase):
    def test_dalas_apvienotas(self):
        iep = apvienot(ieraksti(186942))
        self.assertEqual(iep.id, 186942)
        self.assertEqual(iep.likums, "Publisko iepirkumu likums")
        self.assertEqual(iep.procedura, "Atklāts konkurss")
        self.assertEqual(iep.termins, date(2026, 12, 18))
        self.assertEqual(iep.termina_laiks, "09:00")
        self.assertEqual(iep.izsludinats, date(2026, 11, 27))
        self.assertEqual(len(iep.dalas), 4)
        self.assertTrue(iep.vienads_termins)
        self.assertEqual(iep.eis_saite, "https://www.eis.gov.lv/EKEIS/Supplier/Procurement/186942")

    def test_nav_kontaktpersonas(self):
        # P9: kontaktpersonas dati netiek nodoti tālāk, pat ja tie ir ievaddatos
        dati = copy.deepcopy(ieraksti(186942))
        dati[0]["Pasutitaja_kontaktpersona"] = "Vārds Uzvārds, vards@piemers.lv"
        iep = apvienot(dati)
        self.assertNotIn("piemers.lv", repr(iep))

    def test_dalam_atskirigi_termini(self):
        # P10: reālajos 2026. g. datos tādu nav, tāpēc dati pielāgoti
        dati = copy.deepcopy(ieraksti(186942))
        dati[1]["Piedavajumu_iesniegsanas_datums"] = "21.12.2026"
        iep = apvienot(dati)
        self.assertFalse(iep.vienads_termins)
        self.assertEqual(iep.termins, date(2026, 12, 18))  # agrākais
        self.assertEqual(iep.dalas[1].termins, date(2026, 12, 21))

    def test_tuksi_ieraksti(self):
        with self.assertRaises(EisKluda):
            apvienot([])


class TestTeksts(unittest.TestCase):
    def test_pedinas_un_atstarpes(self):
        rindas = copy.deepcopy(ieraksti(186942))
        rindas[0]["Pasutitaja_nosaukums"] = " ''Rīgas  nami'', SIA "
        self.assertEqual(apvienot(rindas).pasutitajs, '"Rīgas nami", SIA')


class TestBezTermina(unittest.TestCase):
    """Daļai iepirkumu atvērtajos datos nav iesniegšanas termiņa (atrasts 16.12.2026.)."""

    def test_neviena_termina(self):
        rindas = copy.deepcopy(ieraksti(186942))
        for rinda in rindas:
            rinda["Piedavajumu_iesniegsanas_datums"] = None
        with self.assertRaisesRegex(EisKluda, "nav piedāvājumu iesniegšanas termiņa"):
            apvienot(rindas)

    def test_vienai_dalai_nav_termina(self):
        rindas = copy.deepcopy(ieraksti(186942))
        rindas[0]["Piedavajumu_iesniegsanas_datums"] = None
        self.assertEqual(apvienot(rindas).termins, date(2026, 12, 18))


class TestIegutIepirkumu(unittest.TestCase):
    def test_atrod_jaunakaja_gada(self):
        ielade = ViltusIelade("f2a08974-d59a-4d83-92f2-4194cb2bd97d", 186942)
        iep = iegut_iepirkumu("https://www.eis.gov.lv/EKEIS/Supplier/Procurement/186942", ielade)
        self.assertEqual(iep.id, 186942)
        self.assertIn("datastore_search", ielade.url[1])
        self.assertIn("186942", ielade.url[1])

    def test_mekle_iepriekseja_gada(self):
        # 2025. gada resurss
        ielade = ViltusIelade("42739f4f-d625-46a7-9668-ef2e0376e421", 186942)
        iep = iegut_iepirkumu("186942", ielade)
        self.assertEqual(iep.id, 186942)

    def test_nav_atrasts(self):
        with self.assertRaises(EisKluda):
            iegut_iepirkumu("999999999", ViltusIelade())


if __name__ == "__main__":
    unittest.main()
