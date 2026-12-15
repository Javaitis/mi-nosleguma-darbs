"""Termiņu skaitīšana atpakaļ no piedāvājumu iesniegšanas termiņa.

L3: "N dienas pirms termiņa beigām" = termiņa datums − N kalendāra dienas.
L2: ja rezultāts iekrīt brīvdienā vai svētku dienā, to pārceļ uz iepriekšējo darbdienu
    un pievieno brīdinājumu.
Darbdienas: N darbdienas atpakaļ no termiņa datuma (pašu termiņa dienu neskaita).
"""
from dataclasses import dataclass, field
from datetime import date, timedelta

from svetki import ir_darbdiena, svetku_nosaukums

NEDELAS_NOGALE = {5: "sestdiena", 6: "svētdiena"}


@dataclass
class Termins:
    aprekinatais: date            # datums pēc skaitīšanas
    galigais: date                # datums pēc pārcelšanas (L2)
    izlaistas: list[tuple[date, str]] = field(default_factory=list)  # izlaistās dienas ar iemeslu
    bridinajumi: list[str] = field(default_factory=list)


def _iemesls(diena: date) -> str:
    return svetku_nosaukums(diena) or NEDELAS_NOGALE.get(diena.weekday(), "brīvdiena")


def kalendara_dienas_atpakal(termins: date, dienas: int) -> Termins:
    aprekinatais = termins - timedelta(days=dienas)
    rezultats = Termins(aprekinatais, aprekinatais)
    diena = aprekinatais
    while not ir_darbdiena(diena):
        rezultats.izlaistas.append((diena, _iemesls(diena)))
        diena -= timedelta(days=1)
    if diena != aprekinatais:
        rezultats.galigais = diena
        rezultats.bridinajumi.append(
            f"Aprēķinātais datums {aprekinatais:%d.%m.%Y} nav darbdiena "
            f"({_iemesls(aprekinatais)}); termiņš pārcelts uz iepriekšējo darbdienu "
            f"{diena:%d.%m.%Y}."
        )
    return rezultats


def darbdienas_atpakal(termins: date, darbdienas: int) -> Termins:
    izlaistas = []
    diena = termins
    skaitits = 0
    while skaitits < darbdienas:
        diena -= timedelta(days=1)
        if ir_darbdiena(diena):
            skaitits += 1
        else:
            izlaistas.append((diena, _iemesls(diena)))
    return Termins(diena, diena, izlaistas)
