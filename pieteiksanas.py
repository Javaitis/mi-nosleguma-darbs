"""Pieteikšanās datu maiņai: viens konts, parole tikai servera vides mainīgajā ADMIN_PAROLE."""
import hmac
import os
import secrets
import time
from functools import wraps

from flask import abort, redirect, request, session, url_for

MEGINAJUMI = 5
PAUZE_SEKUNDES = 15 * 60

_neveiksmes: dict[str, list[float]] = {}  # IP adrese → neveiksmīgo mēģinājumu laiki


def ieslegta() -> bool:
    return bool(os.environ.get("ADMIN_PAROLE"))


def _sakrit(ievadits: str, pareizais: str) -> bool:
    # compare_digest salīdzina vienādā laikā, tāpēc pēc atbildes ātruma paroli nevar minēt
    return hmac.compare_digest(ievadits.encode(), pareizais.encode())


def blokets(adrese: str) -> bool:
    robeza = time.monotonic() - PAUZE_SEKUNDES
    _neveiksmes[adrese] = [t for t in _neveiksmes.get(adrese, []) if t > robeza]
    return len(_neveiksmes[adrese]) >= MEGINAJUMI


def pieteikt(lietotajs: str, parole: str, adrese: str) -> bool:
    if not ieslegta() or blokets(adrese):
        return False
    pareizi = (_sakrit(lietotajs, os.environ.get("ADMIN_LIETOTAJS", "admin"))
               & _sakrit(parole, os.environ["ADMIN_PAROLE"]))
    if not pareizi:
        _neveiksmes[adrese].append(time.monotonic())
        return False
    _neveiksmes.pop(adrese, None)
    talak = session.get("talak")
    session.clear()
    session["pieteicies"] = True
    if talak:
        session["talak"] = talak
    return True


def vajag_pieteikties(skats):
    @wraps(skats)
    def ietverts(*args, **kwargs):
        if not session.get("pieteicies"):
            if request.method == "GET":
                session["talak"] = request.path
            return redirect(url_for("pieteikties"))
        return skats(*args, **kwargs)
    return ietverts


def csrf_zime() -> str:
    """Slepena zīme formā: cita vietne to nezina, tāpēc nevar iesniegt formu lietotāja vārdā."""
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    return session["csrf"]


def parbaudit_csrf() -> None:
    # /mcp nelieto sīkdatnes un datus tikai lasa, tāpēc zīme tur nav vajadzīga
    if request.method == "POST" and request.endpoint != "mcp":
        zime = session.get("csrf", "")
        if not zime or not _sakrit(request.form.get("csrf", ""), zime):
            abort(400)
