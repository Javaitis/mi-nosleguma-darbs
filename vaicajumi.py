"""Datu lasīšana. Šīs funkcijas lieto gan lapa, gan MCP rīki, tāpēc atbildes sakrīt."""
import unicodedata
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from aprekins import JAUTAJUMS, SUDZIBA
from datubaze import Iepirkums, IepirkumaTermins

# Termiņi, kuros jārīkojas piegādātājam (atbildes diena attiecas uz pasūtītāju)
PIEGADATAJA_TERMINI = (SUDZIBA, JAUTAJUMS)


def sodiena() -> date:
    return datetime.now(ZoneInfo("Europe/Riga")).date()


def pulkstenis() -> str:
    """Pašreizējais laiks Latvijā, piemēram, "09:05"."""
    return f"{datetime.now(ZoneInfo('Europe/Riga')):%H:%M}"


def vienkarsot(teksts: str) -> str:
    """Mazie burti bez garumzīmēm un mīkstinājumiem: "Ēku" → "eku"."""
    sadalits = unicodedata.normalize("NFKD", teksts.casefold())
    return "".join(z for z in sadalits if not unicodedata.combining(z))


def _celms(vards: str) -> str:
    """Garākam vārdam nogriež galotni; īsus vārdus un numurus nemaina."""
    return vards[:-2] if len(vards) >= 6 and vards.isalpha() else vards


def meklet(sesija: Session, teksts: str = "", procedura: str = "") -> list[Iepirkums]:
    """Iepirkumi, kuros ir visi meklētie vārdi; sakārtoti pēc iesniegšanas datuma."""
    vaicajums = (select(Iepirkums).options(selectinload(Iepirkums.termini))
                 .order_by(Iepirkums.iesniegsanas_datums, Iepirkums.eis_id))
    if procedura:
        vaicajums = vaicajums.where(Iepirkums.procedura == procedura)
    visi = [(i, vienkarsot(f"{i.eis_id} {i.id_numurs} {i.nosaukums} {i.pasutitajs} {i.procedura}"))
            for i in sesija.scalars(vaicajums)]
    vardi = vienkarsot(teksts).split()
    atrastie = [i for i, saturs in visi if all(v in saturs for v in vardi)]
    if not atrastie:  # cits locījums: "slimnīcas" atrod arī "slimnīca"
        celmi = [_celms(v) for v in vardi]
        atrastie = [i for i, saturs in visi if all(c in saturs for c in celmi)]
    return atrastie


def atrast_iepirkumu(sesija: Session, eis_id: int) -> Iepirkums | None:
    return sesija.scalar(select(Iepirkums).where(Iepirkums.eis_id == eis_id))


def tuvakie_termini(sesija: Session, no: date, dienas: int) -> list[IepirkumaTermins]:
    """Piegādātāja termiņi no datuma `no` līdz `no` + `dienas` (ieskaitot), agrākie pirmie."""
    return list(sesija.scalars(
        select(IepirkumaTermins).options(joinedload(IepirkumaTermins.iepirkums))
        .where(IepirkumaTermins.veids.in_(PIEGADATAJA_TERMINI),
               IepirkumaTermins.datums.between(no, no + timedelta(days=dienas)))
        .order_by(IepirkumaTermins.datums, IepirkumaTermins.iepirkuma_id)))
