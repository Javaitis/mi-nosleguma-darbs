"""Formas datu pārbaude serverī. Nederīgus datus nesaglabā, bet pasaka, kas jālabo."""
from datetime import date, datetime

from noteikumi import SUDZIBAS

AGRAKAIS_GADS = 2020
GADI_UZ_PRIEKSU = 3


def _datums(teksts: str, sodien: date) -> tuple[date | None, str | None]:
    if not teksts:
        return None, "Ievadi iesniegšanas datumu."
    try:
        datums = datetime.strptime(teksts, "%Y-%m-%d").date()
    except ValueError:
        return None, f"Datums \"{teksts}\" nav derīgs. Izvēlies datumu kalendārā."
    if not AGRAKAIS_GADS <= datums.year <= sodien.year + GADI_UZ_PRIEKSU:
        return None, f"Gadam jābūt no {AGRAKAIS_GADS} līdz {sodien.year + GADI_UZ_PRIEKSU}."
    return datums, None


def parbaudit_labojumu(forma, sodien: date) -> tuple[dict, dict]:
    """Atgriež (pārbaudītie dati, kļūdas pa laukiem). Saglabāt drīkst tikai, ja kļūdu nav."""
    dati, kludas = {}, {}

    for lauks, nosaukums, garums in (("nosaukums", "nosaukumu", 1000), ("pasutitajs", "pasūtītāju", 500)):
        dati[lauks] = " ".join(forma.get(lauks, "").split())
        if not dati[lauks]:
            kludas[lauks] = f"Ievadi {nosaukums}."
        elif len(dati[lauks]) > garums:
            kludas[lauks] = f"Teksts ir par garu: atļautas {garums} rakstzīmes."

    dati["procedura"] = forma.get("procedura", "")
    if dati["procedura"] not in SUDZIBAS:
        kludas["procedura"] = "Izvēlies vienu no trim atbalstītajām procedūrām."

    dati["iesniegsanas_datums"], kluda = _datums(forma.get("iesniegsanas_datums", "").strip(), sodien)
    if kluda:
        kludas["iesniegsanas_datums"] = kluda

    dati["iesniegsanas_laiks"] = forma.get("iesniegsanas_laiks", "").strip()
    if dati["iesniegsanas_laiks"]:
        try:
            laiks = datetime.strptime(dati["iesniegsanas_laiks"], "%H:%M")
            dati["iesniegsanas_laiks"] = f"{laiks:%H:%M}"
        except ValueError:
            kludas["iesniegsanas_laiks"] = "Laikam jābūt formātā 10:00."

    dati["saisinats"] = forma.get("saisinats") == "1"
    return dati, kludas
