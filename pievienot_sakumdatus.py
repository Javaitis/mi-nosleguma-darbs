"""Pievieno datubāzei sākumdatus: īstus iepirkumus no data.gov.lv (atlasīti 16.12.2026.).

python pievienot_sakumdatus.py

Pievieno tikai trūkstošos iepirkumus; esošos nemaina, tāpēc drīkst palaist atkārtoti.
"""
import json
from datetime import date
from pathlib import Path

from sqlalchemy import select

from datubaze import Iepirkums, Sesija, izveidot_tabulas, pieslegt

FAILS = Path(__file__).parent / "sakumdati" / "iepirkumi.json"


def pievienot(sesija: Sesija) -> int:
    """Atgriež pievienoto iepirkumu skaitu."""
    esosie = set(sesija.scalars(select(Iepirkums.eis_id)))
    skaits = 0
    for dati in json.loads(FAILS.read_text(encoding="utf-8")):
        if dati["eis_id"] in esosie:
            continue
        dati["iesniegsanas_datums"] = date.fromisoformat(dati["iesniegsanas_datums"])
        iepirkums = Iepirkums(**dati)
        iepirkums.eis_termins = iepirkums.iesniegsana
        iepirkums.parrekinat()
        sesija.add(iepirkums)
        skaits += 1
    sesija.commit()
    return skaits


if __name__ == "__main__":
    dzinejs = pieslegt()
    izveidot_tabulas(dzinejs)
    with Sesija(dzinejs) as sesija:
        print("Pievienoti iepirkumi:", pievienot(sesija))
