"""Publisko iepirkumu likuma (PIL) termiņu noteikumi kā dati (prasibas.md, 4. sadaļa).

Avots: https://likumi.lv/ta/id/287760-publisko-iepirkumu-likums,
redakcijas 09.06.2026.–31.12.2026. un 01.01.2027.–31.12.2027.: 36. un 68. panta teksts
abās ir vienāds (salīdzināts 17.12.2026.). Mainoties likumam, jālabo tikai šis fails.
"""
from dataclasses import dataclass
from datetime import date

PIL = "Publisko iepirkumu likums"
PIL_SAITE = "https://likumi.lv/ta/id/287760-publisko-iepirkumu-likums"
SPEKA_LIDZ = date(2027, 12, 31)  # L6: pēc šī datuma noteikumi var būt mainījušies


@dataclass(frozen=True)
class Sudziba:
    """Sūdzība IUB: ne vēlāk kā `dienas` pirms iesniegšanas termiņa beigām."""
    dienas: int
    darbdienas: bool  # True – skaita darbdienas, False – kalendāra dienas
    norma: str
    piezime: str = ""


@dataclass(frozen=True)
class Atbilde:
    """Pasūtītājs atbild `atbildes_darbdienas` laikā, bet ne vēlāk kā `dienas_pirms` termiņa."""
    atbildes_darbdienas: int
    dienas_pirms: int
    norma: str


@dataclass(frozen=True)
class Noteikumi:
    sudziba: Sudziba
    atbilde: Atbilde


_SUDZIBA_ATKLATS = Sudziba(7, False, "PIL 68. panta trešās daļas 1. punkts")
# 2. punkts: prasības atlases dokumentos, skaita no pieteikumu termiņa;
# 3. punkts: prasības uzaicinājumā, skaita no piedāvājumu termiņa. Dienu skaits vienāds.
_SUDZIBA_DIVPOSMU = Sudziba(
    4, True, "PIL 68. panta trešās daļas 2. un 3. punkts",
    piezime="Ja iesniegums ir par atlases prasībām, termiņu skaita no pieteikumu, nevis piedāvājumu "
            "iesniegšanas termiņa.")

SUDZIBAS = {
    "Atklāts konkurss": _SUDZIBA_ATKLATS,
    "Slēgts konkurss": _SUDZIBA_DIVPOSMU,
    "Konkursa procedūra ar sarunām": _SUDZIBA_DIVPOSMU,
}

ATBILDE = Atbilde(5, 6, "PIL 36. panta otrā daļa")
ATBILDE_SAISINATS = Atbilde(3, 4, "PIL 36. panta otrā daļa (saīsināts termiņš)")


def atrast(likums: str, procedura: str, saisinats: bool = False) -> Noteikumi | None:
    """Noteikumi iepirkumam; None, ja likums vai procedūra netiek atbalstīta."""
    if likums != PIL or procedura not in SUDZIBAS:
        return None
    return Noteikumi(SUDZIBAS[procedura], ATBILDE_SAISINATS if saisinats else ATBILDE)


def neatbalsta_iemesls(likums: str, procedura: str) -> str | None:
    """P7: iemesls, kāpēc termiņus nerēķina; None, ja iepirkums tiek atbalstīts."""
    if likums != PIL:
        return f"Iepirkumu regulē \"{likums}\", bet termiņus aprēķina tikai pēc Publisko iepirkumu likuma."
    if procedura not in SUDZIBAS:
        return (f"Procedūra \"{procedura}\" netiek atbalstīta. "
                f"Termiņus aprēķina šādām procedūrām: {', '.join(SUDZIBAS)}.")
    return None
