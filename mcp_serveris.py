"""MCP serveris: trīs rīki, ar kuriem Claude nolasa tos pašus datus, ko rāda lapa.

Protokols: MCP "Streamable HTTP" bez sesijām – viens JSON-RPC pieprasījums, viena JSON atbilde.
Rīki datus tikai lasa: tie izsauc vienīgi funkcijas no vaicajumi.py.
"""
from datetime import date, timedelta
from typing import NamedTuple

from sqlalchemy.orm import Session

from aprekins import JAUTAJUMS, SUDZIBA
from datubaze import Iepirkums
from formats import NEDELAS_DIENAS, cik_atlicis, ir_beidzies
from noteikumi import SUDZIBAS
from vaicajumi import atrast_iepirkumu, meklet, tuvakie_termini

PROTOKOLI = ("2025-11-25", "2025-06-18", "2025-03-26")
RINDU_LIMITS = 50
MAX_DIENAS = 365
VEIDI = {SUDZIBA: "iesnieguma termiņš IUB par iepirkuma dokumentu prasībām (aprēķināts)",
         JAUTAJUMS: "orientējošais datums jautājumiem pasūtītājam"}
ATRUNA = "Aprēķins ir informatīvs un nav juridisks atzinums."

NORADES = (
    "Publisko iepirkumu termiņi no termini.savadigan.lv: līdz kuram datumam var iesniegt iesniegumu "
    "(sūdzību) IUB par iepirkuma dokumentu prasībām un kad ieteicams uzdot jautājumu pasūtītājam. Datumus nerēķini pats, ņem tos no rīkiem. Ja rīks neko neatrod, pasaki to."
)
TIKAI_LASA = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}

RIKI = [
    {
        "name": "meklet_iepirkumu",
        "title": "Meklēt iepirkumu",
        "description": (
            "Atrod iepirkumus sarakstā pēc nosaukuma, pasūtītāja vai procedūras un parāda to EIS ID un piedāvājumu "
            "iesniegšanas termiņu. Lieto, kad jautā, kuri iepirkumi ir sarakstā, vai kad iepirkums nosaukts vārdos "
            "un nav zināms EIS ID. Bez parametriem atgriež visus iepirkumus."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "teksts": {"type": "string", "maxLength": 200,
                           "description": "Viens vai daži vārdi no nosaukuma vai pasūtītāja, piemēram, elektroenerģija"},
                "procedura": {"type": "string", "enum": list(SUDZIBAS), "description": "Tikai šīs procedūras iepirkumi"},
                "tikai_aktualie": {"type": "boolean", "default": False,
                                   "description": "Tikai iepirkumi, kuru iesniegšanas termiņš vēl nav beidzies"},
            },
            "additionalProperties": False,
        },
        "annotations": TIKAI_LASA,
    },
    {
        "name": "iepirkuma_termini",
        "title": "Iepirkuma termiņi",
        "description": (
            "Viena iepirkuma visi termiņi ar likuma normu un aprēķina pamatojumu: iesniegums (sūdzība) IUB, "
            "pasūtītāja atbilde, orientējošais datums jautājumiem, piedāvājumu iesniegšana. Lieto, kad jautā par konkrētu iepirkumu: līdz "
            "kuram datumam var sūdzēties vai jautāt un kāpēc. Vajadzīgs EIS ID; ja tas nav zināms, vispirms lieto "
            "meklet_iepirkumu."),
        "inputSchema": {
            "type": "object",
            "properties": {"eis_id": {"type": "integer", "minimum": 1,
                                      "description": "Iepirkuma ID no EIS saites beigām, piemēram, 186942"}},
            "required": ["eis_id"],
            "additionalProperties": False,
        },
        "annotations": TIKAI_LASA,
    },
    {
        "name": "tuvakie_termini",
        "title": "Tuvākie termiņi",
        "description": (
            "Iesniegumu (sūdzību) IUB un jautājumu termiņi, kas beidzas no šodienas līdz norādītajam dienu skaitam, agrākie pirmie. "
            "Lieto, kad jautā, kas jāpaspēj drīzumā, šonedēļ vai tuvākajās dienās, par visiem iepirkumiem kopā."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "dienas": {"type": "integer", "minimum": 0, "maximum": MAX_DIENAS, "default": 14,
                           "description": "Cik dienas uz priekšu skatīties; 0 ir tikai šodiena"},
                "veids": {"type": "string", "enum": list(VEIDI),
                          "description": "Tikai iesniegumu IUB (sudziba) vai tikai jautājumu (jautajums) termiņi"},
            },
            "additionalProperties": False,
        },
        "annotations": TIKAI_LASA,
    },
]


class Tagad(NamedTuple):
    diena: date
    pulkstenis: str  # "09:05"


class RikaKluda(ValueError):
    """Nederīgs rīka parametrs; Claude saņem iemeslu un var izsaukt rīku vēlreiz."""


class RpcKluda(Exception):
    def __init__(self, kods: int, teksts: str):
        super().__init__(teksts)
        self.kods = kods


# --- Rīki ---------------------------------------------------------------------------------------

def _skaitlis(vertiba, lauks: str, no: int, lidz: int | None = None) -> int:
    if isinstance(vertiba, bool) or not isinstance(vertiba, int) or vertiba < no or (lidz and vertiba > lidz):
        raise RikaKluda(f"Parametram {lauks} jābūt veselam skaitlim no {no}{f' līdz {lidz}' if lidz else ''}.")
    return vertiba


def _izvele(vertiba, lauks: str, atlautie) -> str:
    if vertiba in (None, ""):
        return ""
    if vertiba not in atlautie:
        raise RikaKluda(f"Parametram {lauks} jābūt vienam no: {', '.join(atlautie)}.")
    return vertiba


def _diena(diena: date, tagad: Tagad, laiks: str = "", pagajis: str = "termiņš beidzies") -> str:
    plkst = f" plkst. {laiks}" if laiks else ""
    atlicis = cik_atlicis(diena, tagad.diena, laiks, tagad.pulkstenis, pagajis)
    return f"{diena:%d.%m.%Y}.{plkst} ({NEDELAS_DIENAS[diena.weekday()]}, {atlicis})"


def _iesniegsana(i: Iepirkums, tagad: Tagad) -> str:
    return _diena(i.iesniegsanas_datums, tagad, i.iesniegsanas_laiks)


def _saisinajums(skaits: int) -> list[str]:
    return [f"Parādīti pirmie {RINDU_LIMITS} no {skaits}. Precizē meklēšanu."] if skaits > RINDU_LIMITS else []


def riks_meklet(p: dict, sesija: Session, tagad: Tagad, _adrese: str) -> str:
    teksts = p.get("teksts") or ""
    if not isinstance(teksts, str):
        raise RikaKluda("Parametram teksts jābūt tekstam.")
    procedura = _izvele(p.get("procedura"), "procedura", list(SUDZIBAS))
    atrastie = meklet(sesija, teksts[:200], procedura)
    if p.get("tikai_aktualie"):
        atrastie = [i for i in atrastie
                    if not ir_beidzies(i.iesniegsanas_datums, tagad.diena, i.iesniegsanas_laiks, tagad.pulkstenis)]
    if not atrastie:
        return "Nekas nav atrasts: sarakstā nav iepirkuma, kas atbilst šiem nosacījumiem."
    rindas = [f"Atrasti iepirkumi: {len(atrastie)}."]
    rindas += [f"- EIS {i.eis_id}: {i.nosaukums} | {i.pasutitajs} | {i.procedura} | "
               f"piedāvājumi līdz {_iesniegsana(i, tagad)}" for i in atrastie[:RINDU_LIMITS]]
    return "\n".join(rindas + _saisinajums(len(atrastie)))


def riks_termini(p: dict, sesija: Session, tagad: Tagad, adrese: str) -> str:
    eis_id = _skaitlis(p.get("eis_id"), "eis_id", 1)
    i = atrast_iepirkumu(sesija, eis_id)
    if i is None:
        return f"Nekas nav atrasts: sarakstā nav iepirkuma ar EIS ID {eis_id}."
    rindas = [f"{i.nosaukums} (EIS {i.eis_id})", f"Pasūtītājs: {i.pasutitajs}. Procedūra: {i.procedura}.",
              f"Piedāvājumu iesniegšanas termiņš: {_iesniegsana(i, tagad)}. "
              + (f"Labots ar roku; EIS datos bija {i.eis_termins_teksts}." if i.ir_labots else "Publicēts EIS.")]
    for t in i.termini:
        pagajis = "orientējošais datums pagājis" if t.veids == JAUTAJUMS else "termiņš beidzies"
        rindas.append(f"- {t.nosaukums}: {_diena(t.datums, tagad, pagajis=pagajis)}. {t.atzime}. "
                      f"Norma: {t.norma}. Aprēķins: {t.pamatojums}"
                      + (f" Uzmanību: {t.bridinajums}" if t.bridinajums else ""))
    if i.redakcijas_bridinajums:
        rindas.append(f"Uzmanību: {i.redakcijas_bridinajums}")
    return "\n".join(rindas + [f"Lapa: {adrese}iepirkums/{i.eis_id}", ATRUNA])


def riks_tuvakie(p: dict, sesija: Session, tagad: Tagad, _adrese: str) -> str:
    dienas = _skaitlis(p.get("dienas", 14), "dienas", 0, MAX_DIENAS)
    veids = _izvele(p.get("veids"), "veids", list(VEIDI))
    termini = [t for t in tuvakie_termini(sesija, tagad.diena, dienas) if not veids or t.veids == veids]
    periods = f"no {tagad.diena:%d.%m.%Y}. līdz {tagad.diena + timedelta(days=dienas):%d.%m.%Y}."
    if not termini:
        return f"Nekas nav atrasts: {periods} nebeidzas neviens šāds termiņš."
    rindas = [f"Termiņi {periods} Kopā: {len(termini)}."]
    rindas += [f"- {_diena(t.datums, tagad)}: {VEIDI[t.veids]} | EIS {t.iepirkums.eis_id}: "
               f"{t.iepirkums.nosaukums} | {t.iepirkums.pasutitajs}" for t in termini[:RINDU_LIMITS]]
    return "\n".join(rindas + _saisinajums(len(termini)) + [ATRUNA])


FUNKCIJAS = {"meklet_iepirkumu": riks_meklet, "iepirkuma_termini": riks_termini, "tuvakie_termini": riks_tuvakie}


# --- Protokols ----------------------------------------------------------------------------------

def _izsaukt(parametri: dict, sesija: Session, tagad: Tagad, adrese: str) -> dict:
    funkcija = FUNKCIJAS.get(parametri.get("name"))
    if funkcija is None:
        raise RpcKluda(-32602, "Nezināms rīks")
    argumenti = parametri.get("arguments") or {}
    if not isinstance(argumenti, dict):
        raise RpcKluda(-32602, "Nederīgi rīka parametri")
    try:
        teksts, kluda = funkcija(argumenti, sesija, tagad, adrese), False
    except RikaKluda as k:
        teksts, kluda = str(k), True
    return {"content": [{"type": "text", "text": teksts}], "isError": kluda}


def _izpildit(metode: str, parametri: dict, sesija: Session, tagad: Tagad, adrese: str) -> dict:
    if metode == "initialize":
        versija = parametri.get("protocolVersion")
        return {"protocolVersion": versija if versija in PROTOKOLI else PROTOKOLI[0],
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "iepirkumu-termini", "title": "Iepirkumu termiņi", "version": "1.0.0"},
                "instructions": NORADES}
    if metode == "ping":
        return {}
    if metode == "tools/list":
        return {"tools": RIKI}
    if metode == "tools/call":
        return _izsaukt(parametri, sesija, tagad, adrese)
    raise RpcKluda(-32601, "Nezināma metode")


def apstradat(zina, sesija: Session, sodien: date, adrese: str, pulkstenis: str = "") -> tuple[dict | None, int]:
    """Apstrādā vienu JSON-RPC ziņojumu; atgriež (atbilde vai None, HTTP statuss)."""
    def kluda(id_, kods, teksts, statuss=200):
        return {"jsonrpc": "2.0", "id": id_, "error": {"code": kods, "message": teksts}}, statuss

    if zina is None:
        return kluda(None, -32700, "Nederīgs JSON", 400)
    if not isinstance(zina, dict) or zina.get("jsonrpc") != "2.0":
        return kluda(None, -32600, "Nederīgs pieprasījums", 400)
    if "method" not in zina or "id" not in zina:
        return None, 202  # paziņojums: atbilde nav vajadzīga
    parametri = zina.get("params") or {}
    if not isinstance(parametri, dict):
        return kluda(zina["id"], -32602, "Nederīgi parametri")
    try:
        rezultats = _izpildit(zina["method"], parametri, sesija, Tagad(sodien, pulkstenis), adrese)
    except RpcKluda as k:
        return kluda(zina["id"], k.kods, str(k))
    return {"jsonrpc": "2.0", "id": zina["id"], "result": rezultats}, 200
