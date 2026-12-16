"""Datumu attēlošana latviski; lieto lapa un MCP rīki."""
from datetime import date

NEDELAS_DIENAS = ("pirmdiena", "otrdiena", "trešdiena", "ceturtdiena", "piektdiena", "sestdiena", "svētdiena")
MENESI = ("jan.", "febr.", "marts", "apr.", "maijs", "jūn.", "jūl.", "aug.", "sept.", "okt.", "nov.", "dec.")


def skaits(n: int, vienskaitlis: str, daudzskaitlis: str) -> str:
    """Skaitlis ar pareizo galotni: "1 termiņš", "7 termiņi", "21 termiņš"."""
    return f"{n} {vienskaitlis if n % 10 == 1 and n % 100 != 11 else daudzskaitlis}"


def ir_beidzies(diena: date, no: date, laiks: str = "", pulkstenis: str = "") -> bool:
    """Vai termiņš pagājis. Ja zināms pulksteņa laiks ("09:00"), to ņem vērā arī pēdējā dienā."""
    if diena == no and laiks and pulkstenis:
        return pulkstenis >= laiks.zfill(5)
    return diena < no


def cik_atlicis(diena: date, no: date, laiks: str = "", pulkstenis: str = "",
                pagajis: str = "termiņš beidzies") -> str:
    """Cik dienu palicis: "šodien", "rīt", "pēc 21 dienas", "pēc 5 dienām" vai teksts `pagajis`."""
    if ir_beidzies(diena, no, laiks, pulkstenis):
        return pagajis
    dienas = (diena - no).days
    if dienas < 2:
        return ("šodien", "rīt")[dienas]
    return f"pēc {skaits(dienas, 'dienas', 'dienām')}"
