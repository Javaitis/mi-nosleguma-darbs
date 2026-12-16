"""Datumu attēlošana latviski; lieto lapa un MCP rīki."""
from datetime import date

NEDELAS_DIENAS = ("pirmdiena", "otrdiena", "trešdiena", "ceturtdiena", "piektdiena", "sestdiena", "svētdiena")
MENESI = ("jan.", "febr.", "marts", "apr.", "maijs", "jūn.", "jūl.", "aug.", "sept.", "okt.", "nov.", "dec.")


def cik_atlicis(diena: date, no: date) -> str:
    """Cik dienu palicis: "šodien", "rīt", "pēc 21 dienas", "pēc 5 dienām", "beidzies"."""
    dienas = (diena - no).days
    if dienas < 0:
        return "beidzies"
    if dienas < 2:
        return ("šodien", "rīt")[dienas]
    vienskaitlis = dienas % 10 == 1 and dienas % 100 != 11
    return f"pēc {dienas} {'dienas' if vienskaitlis else 'dienām'}"
