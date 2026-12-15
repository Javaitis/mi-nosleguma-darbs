"""Iepirkuma dati no EIS atvērtajiem datiem portālā data.gov.lv.

Datu kopa "Izsludinātie iepirkumi (e-konkursi)" (VDAA, CC0), katram gadam atsevišķs resurss.
Datus nolasa ar CKAN API datastore_search, filtrējot pēc Iepirkuma_ID.
Iepirkumam ar daļām katrai daļai ir sava rinda – tās tiek apvienotas (P2, P10).
Pasūtītāja kontaktpersonas dati netiek nolasīti (P9).
"""
import json
import re
from dataclasses import dataclass
from datetime import date, datetime
from typing import Callable
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

API = "https://data.gov.lv/dati/api/3/action/"
DATU_KOPA = "izsludinato-iepirkumu-datu-grupa"

ATBALSTITIE_LIKUMI = {
    "Publisko iepirkumu likums",
    "Sabiedrisko pakalpojumu sniedzēju iepirkumu likums",
}
NAV_PROCEDURA = {"Apspriede ar piegādātājiem", "Neregulēts iepirkums"}

Ielade = Callable[[str], dict]


class EisKluda(Exception):
    """Nederīga ievade vai iepirkums nav atrasts."""


@dataclass
class Dala:
    nr: str
    nosaukums: str
    termins: date


@dataclass
class Iepirkums:
    id: int
    nosaukums: str
    id_numurs: str
    pasutitajs: str
    likums: str
    procedura: str
    izsludinats: date | None
    termins: date              # agrākais piedāvājumu iesniegšanas termiņš
    termina_laiks: str
    eis_saite: str
    ligumcena: float | None
    dalas: list[Dala]
    vienads_termins: bool      # vai visām daļām ir viens termiņš (P10)


def http_ielade(url: str) -> dict:
    pieprasijums = Request(url, headers={"User-Agent": "iepirkumu-terminu-kalkulators"})
    with urlopen(pieprasijums, timeout=30) as atbilde:
        return json.load(atbilde)


def iegut_id(teksts: str) -> int:
    """P1: iepirkuma ID no EIS saites vai paša ID."""
    teksts = (teksts or "").strip()
    if teksts.isdigit():
        return int(teksts)
    atbilstiba = re.match(r"^https?://(www\.)?eis\.gov\.lv/.*/Procurement/(\d+)/?(\?.*)?$", teksts)
    if not atbilstiba:
        raise EisKluda(f"Nevar nolasīt iepirkuma ID: \"{teksts}\". Ievadi EIS saiti "
                       "(…/EKEIS/Supplier/Procurement/123456) vai ID.")
    return int(atbilstiba.group(2))


def resursi_pa_gadiem(ielade: Ielade = http_ielade) -> list[tuple[int, str]]:
    """Datu kopas gadu resursi (gads, resursa ID), jaunākais pirmais."""
    dati = ielade(f"{API}package_show?id={DATU_KOPA}")
    resursi = []
    for resurss in dati["result"]["resources"]:
        gads = re.search(r"(\d{4})\.csv$", resurss["name"])
        if gads and resurss.get("datastore_active"):
            resursi.append((int(gads.group(1)), resurss["id"]))
    return sorted(resursi, reverse=True)


def _datums(teksts: str | None) -> date | None:
    if not teksts:
        return None
    return datetime.strptime(teksts.strip(), "%d.%m.%Y").date()


def _skaitlis(vertiba) -> float | None:
    try:
        return float(vertiba) if vertiba not in (None, "") else None
    except (TypeError, ValueError):
        return None


def apvienot(ieraksti: list[dict]) -> Iepirkums:
    """Apvieno iepirkuma daļu rindas vienā iepirkumā."""
    if not ieraksti:
        raise EisKluda("Iepirkuma dati nav atrasti.")
    pirmais = ieraksti[0]
    dalas = [
        Dala(str(r.get("Iepirkuma_dalas_nr") or ""), r.get("Iepirkuma_dalas_nosaukums") or "",
             _datums(r["Piedavajumu_iesniegsanas_datums"]))
        for r in ieraksti
    ]
    termini = {d.termins for d in dalas}
    return Iepirkums(
        id=int(pirmais["Iepirkuma_ID"]),
        nosaukums=pirmais.get("Iepirkuma_nosaukums") or "",
        id_numurs=pirmais.get("Iepirkuma_identifikacijas_numurs") or "",
        pasutitajs=pirmais.get("Pasutitaja_nosaukums") or "",
        likums=pirmais.get("Regulejosais_tiesibu_akts") or "",
        procedura=pirmais.get("Proceduras_veids") or "",
        izsludinats=_datums(pirmais.get("Iepirkuma_izsludinasanas_datums")),
        termins=min(termini),
        termina_laiks=pirmais.get("Piedavajumu_iesniegsanas_laiks") or "",
        eis_saite=pirmais.get("Hipersaite_EIS_kura_pieejams_zinojums") or "",
        ligumcena=_skaitlis(pirmais.get("Planota_ligumcena")),
        dalas=dalas,
        vienads_termins=len(termini) == 1,
    )


def atbalsta_iemesls(iepirkums: Iepirkums) -> str | None:
    """P7: iemesls, kāpēc termiņus neaprēķina, vai None, ja likums un procedūras veids der."""
    if iepirkums.likums not in ATBALSTITIE_LIKUMI:
        return (f"Iepirkums regulēts ar \"{iepirkums.likums}\". Programma aprēķina termiņus "
                "tikai Publisko iepirkumu likuma un Sabiedrisko pakalpojumu sniedzēju "
                "iepirkumu likuma iepirkumiem.")
    if iepirkums.procedura in NAV_PROCEDURA:
        return (f"\"{iepirkums.procedura}\" nav iepirkuma procedūra, kurai likums nosaka "
                "jautājumu vai sūdzību termiņus.")
    return None


def _meklesanas_url(resursa_id: str, iepirkuma_id: int) -> str:
    parametri = {"resource_id": resursa_id, "filters": json.dumps({"Iepirkuma_ID": iepirkuma_id}),
                 "limit": 1000}
    return f"{API}datastore_search?{urlencode(parametri, quote_via=quote)}"


def iegut_iepirkumu(teksts: str, ielade: Ielade = http_ielade) -> Iepirkums:
    """P1 + P2: no EIS saites vai ID nolasa un apvieno iepirkuma datus (jaunākais gads pirmais)."""
    iepirkuma_id = iegut_id(teksts)
    for _gads, resursa_id in resursi_pa_gadiem(ielade):
        ieraksti = ielade(_meklesanas_url(resursa_id, iepirkuma_id))["result"]["records"]
        if ieraksti:
            return apvienot(ieraksti)
    raise EisKluda(f"Iepirkums ar ID {iepirkuma_id} atvērtajos datos nav atrasts.")
