"""Atjauno esošu datubāzi pēc koda izmaiņām: pievieno trūkstošo lauku un pārrēķina termiņus.

python atjaunot_datubazi.py      (pirms lietotnes pārstartēšanas; drīkst palaist atkārtoti)
"""
from sqlalchemy import Engine, inspect, select, text

from datubaze import Iepirkums, Sesija, izveidot_tabulas, pieslegt


def atjaunot(dzinejs: Engine) -> int:
    """Atgriež pārrēķināto iepirkumu skaitu."""
    izveidot_tabulas(dzinejs)
    lauki = {lauks["name"] for lauks in inspect(dzinejs).get_columns("iepirkumi")}
    if "eis_termins" not in lauki:
        with dzinejs.begin() as savienojums:
            savienojums.execute(text("ALTER TABLE iepirkumi ADD COLUMN eis_termins VARCHAR(16) NULL"))
    with Sesija(dzinejs) as sesija:
        iepirkumi = list(sesija.scalars(select(Iepirkums)))
        for i in iepirkumi:
            if i.eis_termins is None:
                i.eis_termins = i.iesniegsana
            i.parrekinat()
        sesija.commit()
        return len(iepirkumi)


if __name__ == "__main__":
    print("Pārrēķināti iepirkumi:", atjaunot(pieslegt()))
