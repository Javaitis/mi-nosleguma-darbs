"""Termiņu aprēķins: likuma noteikums + iesniegšanas datums → trīs termiņi ar pamatojumu.

Secība: sūdzība IUB; pasūtītāja pēdējā atbildes diena; ieteicamā pēdējā jautāšanas diena.
"""
from dataclasses import dataclass
from datetime import date

from noteikumi import SPEKA_LIDZ, atrast, neatbalsta_iemesls
from termini import Termins, darbdienas_atpakal, kalendara_dienas_atpakal

SUDZIBA = "sudziba"
ATBILDE = "atbilde"
JAUTAJUMS = "jautajums"

NOSAUKUMI = {
    SUDZIBA: "Iesnieguma termiņš IUB par iepirkuma dokumentu prasībām",
    ATBILDE: "Pasūtītāja atbildes robeždatums",
    JAUTAJUMS: "Orientējošais datums jautājumiem",
}
# No kurienes datums: likumā noteikts un aprēķināts vai tikai orientējošs
ATZIMES = {
    SUDZIBA: "Aprēķināts",
    ATBILDE: "Aprēķināts, ja papildu informācija pieprasīta laikus",
    JAUTAJUMS: "Orientējoši",
}


class NeatbalstitsIepirkums(ValueError):
    """Likums vai procedūra netiek atbalstīta; ziņojumā ir iemesls (P7)."""


@dataclass(frozen=True)
class AprekinatsTermins:
    veids: str
    datums: date
    norma: str
    pamatojums: str
    bridinajums: str = ""


def _pamatojums(no: date, skaits: int, vieniba: str, rezultats: Termins) -> str:
    teksts = f"{no:%d.%m.%Y} mīnus {skaits} {vieniba} = {rezultats.aprekinatais:%d.%m.%Y}."
    if rezultats.galigais != rezultats.aprekinatais:
        teksts += f" Pārcelts uz iepriekšējo darbdienu {rezultats.galigais:%d.%m.%Y}."
    if rezultats.izlaistas:
        dienas = ", ".join(f"{d:%d.%m.%Y} ({iemesls})" for d, iemesls in rezultats.izlaistas)
        teksts += f" Izlaistās dienas: {dienas}."
    return teksts


def aprekinat(likums: str, procedura: str, iesniegsana: date,
              saisinats: bool = False) -> list[AprekinatsTermins]:
    noteikumi = atrast(likums, procedura, saisinats)
    if noteikumi is None:
        raise NeatbalstitsIepirkums(neatbalsta_iemesls(likums, procedura))

    # 1. Sūdzība IUB
    s = noteikumi.sudziba
    if s.darbdienas:
        sudziba, vieniba = darbdienas_atpakal(iesniegsana, s.dienas), "darbdienas"
    else:
        sudziba, vieniba = kalendara_dienas_atpakal(iesniegsana, s.dienas), "kalendāra dienas"

    # 2. Pasūtītāja atbilde
    a = noteikumi.atbilde
    atbilde = kalendara_dienas_atpakal(iesniegsana, a.dienas_pirms)

    # 3. Ieteicamais jautājums: no atbildes dienas pēc pārcelšanas (L1)
    jautajums = darbdienas_atpakal(atbilde.galigais, a.atbildes_darbdienas)

    return [
        AprekinatsTermins(SUDZIBA, sudziba.galigais, s.norma,
                          _pamatojums(iesniegsana, s.dienas, vieniba, sudziba),
                          " ".join(sudziba.bridinajumi + ([s.piezime] if s.piezime else []))),
        AprekinatsTermins(ATBILDE, atbilde.galigais, a.norma,
                          _pamatojums(iesniegsana, a.dienas_pirms, "kalendāra dienas", atbilde),
                          " ".join(atbilde.bridinajumi)),
        AprekinatsTermins(JAUTAJUMS, jautajums.galigais, a.norma,
                          _pamatojums(atbilde.galigais, a.atbildes_darbdienas, "darbdienas", jautajums)
                          + " Likums nosaka tikai, ka jājautā laikus; šis datums ir orientējošs."),
    ]


def redakcijas_bridinajums(iesniegsana: date) -> str | None:
    """L6: brīdinājums, ja iesniegšanas termiņš ir pēc pārbaudītās likuma redakcijas beigām."""
    if iesniegsana <= SPEKA_LIDZ:
        return None
    return (f"Noteikumi pārbaudīti likuma redakcijā, kas ir spēkā līdz {SPEKA_LIDZ:%d.%m.%Y}. "
            "Iesniegšanas termiņš ir vēlāk, tāpēc noteikumi var būt mainījušies.")
