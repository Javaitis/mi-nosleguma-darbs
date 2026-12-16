"""W3: datubāze – divas saistītas tabulas, pārrēķins, saglabāšanās, vaicājumi."""
import tempfile
import unittest
from datetime import date
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from aprekins import ATBILDE, JAUTAJUMS, SUDZIBA, NeatbalstitsIepirkums
from datubaze import Iepirkums, IepirkumaTermins, Sesija, izveidot_tabulas, pieslegt
from vaicajumi import atrast_iepirkumu, meklet, tuvakie_termini


def iepirkums(eis_id=1, **lauki):
    dati = dict(eis_id=eis_id, id_numurs=f"TEST 2026/{eis_id}", nosaukums="Datortehnikas piegāde",
                pasutitajs="Rīgas 2. slimnīca", procedura="Atklāts konkurss",
                iesniegsanas_datums=date(2026, 12, 18), iesniegsanas_laiks="09:00",
                eis_saite=f"https://www.eis.gov.lv/EKEIS/Supplier/Procurement/{eis_id}")
    dati.update(lauki)
    jauns = Iepirkums(**dati)
    jauns.parrekinat()
    return jauns


class ArDatubazi(unittest.TestCase):
    def setUp(self):
        self.dzinejs = pieslegt("sqlite://")
        izveidot_tabulas(self.dzinejs)
        self.sesija = Sesija(self.dzinejs)

    def tearDown(self):
        self.sesija.close()
        self.dzinejs.dispose()

    def skaits(self, tabula):
        return self.sesija.scalar(select(func.count()).select_from(tabula))

    def pievienot(self, *iepirkumi):
        self.sesija.add_all(iepirkumi)
        self.sesija.commit()


class Saglabasana(ArDatubazi):
    def test_iepirkumam_ir_tris_termini(self):
        self.pievienot(iepirkums())
        i = atrast_iepirkumu(self.sesija, 1)
        self.assertEqual([t.veids for t in i.termini], [SUDZIBA, ATBILDE, JAUTAJUMS])
        self.assertEqual(i.termini[0].datums, date(2026, 12, 11))
        self.assertEqual(i.termini[0].iepirkuma_id, i.id)

    def test_datuma_maina_parrekina_terminus(self):
        self.pievienot(iepirkums())
        i = atrast_iepirkumu(self.sesija, 1)
        i.iesniegsanas_datums = date(2027, 1, 15)
        i.parrekinat()
        self.sesija.commit()
        self.sesija.expire_all()
        self.assertEqual(atrast_iepirkumu(self.sesija, 1).termini[0].datums, date(2027, 1, 8))
        self.assertEqual(self.skaits(IepirkumaTermins), 3)

    def test_dzesana_dzes_abas_tabulas(self):
        self.pievienot(iepirkums(1), iepirkums(2))
        self.sesija.delete(atrast_iepirkumu(self.sesija, 1))
        self.sesija.commit()
        self.assertEqual((self.skaits(Iepirkums), self.skaits(IepirkumaTermins)), (1, 3))

    def test_eis_id_ir_unikals(self):
        self.pievienot(iepirkums(1))
        with self.assertRaises(IntegrityError):
            self.pievienot(iepirkums(1))
        self.sesija.rollback()

    def test_termins_bez_iepirkuma_nav_iespejams(self):
        self.sesija.add(IepirkumaTermins(iepirkuma_id=999, veids=SUDZIBA, datums=date(2026, 12, 11),
                                         norma="-", pamatojums="-"))
        with self.assertRaises(IntegrityError):
            self.sesija.commit()
        self.sesija.rollback()

    def test_neatbalstitu_proceduru_nesaglaba(self):
        with self.assertRaises(NeatbalstitsIepirkums):
            iepirkums(procedura="Metu konkurss")


class SaglabajasPecParstartesanas(unittest.TestCase):
    def test_dati_paliek_faila(self):
        with tempfile.TemporaryDirectory() as mape:
            adrese = f"sqlite:///{Path(mape).as_posix()}/tests.db"
            for solis in ("ieraksta", "nolasa"):
                dzinejs = pieslegt(adrese)      # jauns savienojums = pārstartēta lietotne
                izveidot_tabulas(dzinejs)
                with Sesija(dzinejs) as sesija:
                    if solis == "ieraksta":
                        sesija.add(iepirkums(7))
                        sesija.commit()
                    else:
                        self.assertEqual(len(atrast_iepirkumu(sesija, 7).termini), 3)
                dzinejs.dispose()


class Vaicajumi(ArDatubazi):
    def setUp(self):
        super().setUp()
        self.pievienot(
            iepirkums(1),
            iepirkums(2, nosaukums="Ēku remonts", pasutitajs="Liepājas pašvaldība",
                      procedura="Slēgts konkurss", iesniegsanas_datums=date(2026, 12, 29)),
            iepirkums(3, nosaukums="Degvielas piegāde", iesniegsanas_datums=date(2026, 12, 10)),
        )

    def idi(self, rezultats):
        return [i.eis_id for i in rezultats]

    def test_visi_pec_iesniegsanas_datuma(self):
        self.assertEqual(self.idi(meklet(self.sesija)), [3, 1, 2])

    def test_meklesana_bez_garumzimem_un_lielajiem_burtiem(self):
        self.assertEqual(self.idi(meklet(self.sesija, "EKU")), [2])
        self.assertEqual(self.idi(meklet(self.sesija, "liepajas")), [2])
        self.assertEqual(self.idi(meklet(self.sesija, "piegāde slimnīca degvielas")), [3])
        self.assertEqual(self.idi(meklet(self.sesija, "2026/1")), [1])

    def test_atlase_pec_proceduras(self):
        self.assertEqual(self.idi(meklet(self.sesija, procedura="Slēgts konkurss")), [2])
        self.assertEqual(self.idi(meklet(self.sesija, "piegāde", "Slēgts konkurss")), [])

    def test_nav_atrasts(self):
        self.assertEqual(meklet(self.sesija, "kosmosa kuģis"), [])
        self.assertIsNone(atrast_iepirkumu(self.sesija, 404))

    def test_tuvakie_termini(self):
        # no 11.12. septiņas dienas: 1. iepirkuma sūdzība 11.12.; 2. iepirkuma jautājums 16.12.
        termini = tuvakie_termini(self.sesija, date(2026, 12, 11), 7)
        self.assertEqual([(t.iepirkums.eis_id, t.veids, t.datums) for t in termini],
                         [(1, SUDZIBA, date(2026, 12, 11)), (2, JAUTAJUMS, date(2026, 12, 16))])


if __name__ == "__main__":
    unittest.main()
