"""Latvijas svētku dienas un darbdienas.

Avots: likums "Par svētku, atceres un atzīmējamām dienām" (svētku dienas, 4. maija
un 18. novembra pārcelšana uz pirmdienu) un MK rīkojumi par darbdienu pārcelšanu.
"""
from datetime import date, timedelta

# Fiksētās svētku dienas: (mēnesis, diena) -> nosaukums
FIKSETAS_DIENAS = {
    (1, 1): "Jaungada diena",
    (5, 1): "Darba svētki, Latvijas Republikas Satversmes sapulces sasaukšanas diena",
    (5, 4): "Latvijas Republikas Neatkarības atjaunošanas diena",
    (6, 23): "Līgo diena",
    (6, 24): "Jāņu diena",
    (11, 18): "Latvijas Republikas Proklamēšanas diena",
    (12, 24): "Ziemassvētku vakars",
    (12, 25): "Ziemassvētki",
    (12, 26): "Otrie Ziemassvētki",
    (12, 31): "Vecgada diena",
}

# Svētki, kurus pārceļ uz nākamo pirmdienu, ja tie iekrīt sestdienā vai svētdienā
PARCELAMIE_UZ_PIRMDIENU = {(5, 4), (11, 18)}

# Papildu brīvdienas: MK rīkojumos pārceltās darbdienas (brīvā diena) un
# Vispārējo latviešu Dziesmu un Deju svētku noslēguma dienas.
# Pārbaudīts 17.12.2026.: 2027. gadā darbdienas nav pārceltas. 2026. gadā pārceltas
# 02.01. un 22.06. (MK rīkojums Nr. 330), bet tas saista tikai valsts budžeta iestādes un
# ietekmētu tikai termiņus līdz 11.07.2026., tāpēc nav ievadīts. datums -> nosaukums
PAPILDU_BRIVDIENAS: dict[date, str] = {}

# Sestdienas, kas ar MK rīkojumu noteiktas par darbdienām (sk. iepriekšējo piezīmi).
PARCELTAS_DARBDIENAS: set[date] = set()


def lieldienas(gads: int) -> date:
    """Lieldienu svētdiena pēc Gregora kalendāra (anonīmais Gausa algoritms)."""
    a = gads % 19
    b, c = divmod(gads, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    menesis, diena = divmod(h + l - 7 * m + 114, 31)
    return date(gads, menesis, diena + 1)


def _gada_svetki(gads: int) -> dict[date, str]:
    svetki = {date(gads, m, d): n for (m, d), n in FIKSETAS_DIENAS.items()}
    ld = lieldienas(gads)
    svetki[ld - timedelta(days=2)] = "Lielā Piektdiena"
    svetki[ld] = "Lieldienas"
    svetki[ld + timedelta(days=1)] = "Otrās Lieldienas"
    for m, d in PARCELAMIE_UZ_PIRMDIENU:
        diena = date(gads, m, d)
        if diena.weekday() >= 5:  # sestdiena vai svētdiena
            pirmdiena = diena + timedelta(days=7 - diena.weekday())
            svetki[pirmdiena] = f"{FIKSETAS_DIENAS[(m, d)]} (pārceltā brīvdiena)"
    for diena, nosaukums in PAPILDU_BRIVDIENAS.items():
        if diena.year == gads:
            svetki[diena] = nosaukums
    return svetki


def svetku_nosaukums(diena: date) -> str | None:
    """Svētku vai papildu brīvdienas nosaukums; None, ja tā nav svētku diena."""
    return _gada_svetki(diena.year).get(diena)


def ir_svetku_diena(diena: date) -> bool:
    return svetku_nosaukums(diena) is not None


def ir_darbdiena(diena: date) -> bool:
    """Darbdiena: pirmdiena–piektdiena, kas nav svētku diena, vai MK noteikta darba sestdiena."""
    if diena in PARCELTAS_DARBDIENAS:
        return True
    return diena.weekday() < 5 and not ir_svetku_diena(diena)
