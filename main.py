"""Iepirkuma jautājumu un sūdzību termiņu kalkulators – komandrinda.

Lietošana:
    python main.py https://www.eis.gov.lv/EKEIS/Supplier/Procurement/186942
    python main.py 186942
    python main.py            (saiti vai ID prasa ievadīt)
"""
import sys
from typing import Callable

from eis import EisKluda, Iepirkums, atbalsta_iemesls, http_ielade, iegut_iepirkumu

ATRUNA = ("Aprēķins ir informatīvs un nav juridisks atzinums. Termiņus pārbaudiet "
          "iepirkuma dokumentos un likuma aktuālajā redakcijā.")

Jautat = Callable[[str], bool]
# Aprēķins: (iepirkums, jautāt lietotājam) -> izvades rindas. Pievieno U4.
Aprekinat = Callable[[Iepirkums, Jautat], list[str]]


def jautat_ja_ne(jautajums: str, ievade=input, izvade=print) -> bool:
    """L4: jautājums lietotājam, ja datos trūkst pazīmes; atkārto, līdz atbilde ir j vai n."""
    while True:
        atbilde = ievade(f"{jautajums} (j/n): ").strip().lower()
        if atbilde in ("j", "ja", "jā"):
            return True
        if atbilde in ("n", "ne", "nē"):
            return False
        izvade("Lūdzu, atbildiet ar j (jā) vai n (nē).")


def _iepirkuma_apraksts(iep: Iepirkums) -> list[str]:
    rindas = [
        f"Iepirkums:    {iep.id_numurs} – {iep.nosaukums}",
        f"Pasūtītājs:   {iep.pasutitajs}",
        f"Likums:       {iep.likums}",
        f"Procedūra:    {iep.procedura}",
        f"Piedāvājumu iesniegšanas termiņš: {iep.termins:%d.%m.%Y} {iep.termina_laiks}".rstrip(),
    ]
    if not iep.vienads_termins:
        rindas.append("Daļām ir atšķirīgi termiņi; aprēķinā izmantots agrākais:")
        rindas += [f"  {d.nr}. daļa: {d.termins:%d.%m.%Y} – {d.nosaukums}" for d in iep.dalas]
    rindas.append(f"EIS:          {iep.eis_saite}")
    return rindas


def main(argumenti: list[str], ievade=input, izvade=print, ielade=http_ielade,
         aprekinat: Aprekinat | None = None) -> int:
    """Atgriež 0 – aprēķināts, 1 – kļūda (ievade vai dati), 2 – iepirkums netiek atbalstīts."""
    teksts = argumenti[0] if argumenti else ievade("EIS saite vai iepirkuma ID: ")
    try:
        iepirkums = iegut_iepirkumu(teksts, ielade)
    except EisKluda as kluda:
        izvade(f"Kļūda: {kluda}")
        return 1
    except OSError as kluda:
        izvade(f"Kļūda: neizdevās savienoties ar data.gov.lv ({kluda}).")
        return 1

    for rinda in _iepirkuma_apraksts(iepirkums):
        izvade(rinda)
    izvade()

    iemesls = atbalsta_iemesls(iepirkums)
    if iemesls:
        izvade(f"Termiņi netiek aprēķināti: {iemesls}")
        izvade()
        izvade(ATRUNA)
        return 2

    if aprekinat:
        jautat = lambda jautajums: jautat_ja_ne(jautajums, ievade, izvade)
        for rinda in aprekinat(iepirkums, jautat):
            izvade(rinda)
        izvade()
    izvade(ATRUNA)
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
