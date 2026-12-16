"""Tīmekļa lapa: iepirkumu saraksts, viena iepirkuma termiņi, forma datu maiņai."""
import base64
import hashlib
import os
import re
import secrets
from datetime import timedelta
from pathlib import Path

from flask import Flask, abort, flash, g, jsonify, redirect, render_template, request, session, url_for
from sqlalchemy.exc import IntegrityError

import mcp_serveris
import pieteiksanas
from aprekins import JAUTAJUMS
from datubaze import Iepirkums, Sesija, izveidot_tabulas, pieslegt
from eis import EisKluda, http_ielade, iegut_id, iegut_iepirkumu
from formats import MENESI, NEDELAS_DIENAS, cik_atlicis, ir_beidzies, skaits
from noteikumi import PIL_SAITE, SUDZIBAS, neatbalsta_iemesls
from parbaude import parbaudit_labojumu
from vaicajumi import atrast_iepirkumu, meklet, pulkstenis, sodiena, tuvakie_termini

TUVAKAS_DIENAS = 14
PREZENTACIJA = Path(__file__).parent / "docs" / "prezentacija.html"
EIS_IEPIRKUMI = "https://www.eis.gov.lv/EKEIS/Supplier"  # izsludināto iepirkumu saraksts


def izveidot_lietotni(dzinejs=None, sodien=sodiena, ielade=http_ielade, cikos=pulkstenis) -> Flask:
    """Testos parametrus aizstāj ar testa datubāzi, datumu, EIS datiem un pulksteņa laiku."""
    app = Flask(__name__, template_folder="veidnes")
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        SESSION_COOKIE_SECURE=True, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=64 * 1024)
    dzinejs = dzinejs or pieslegt()
    izveidot_tabulas(dzinejs)

    app.before_request(pieteiksanas.parbaudit_csrf)

    @app.before_request
    def atvert_sesiju():
        g.sesija = Sesija(dzinejs)

    @app.teardown_request
    def aizvert_sesiju(_kluda):
        sesija = g.pop("sesija", None)
        if sesija is not None:
            sesija.close()

    @app.after_request
    def drosibas_galvenes(atbilde):
        atbilde.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'")
        atbilde.headers["X-Content-Type-Options"] = "nosniff"
        atbilde.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return atbilde

    app.add_template_filter(lambda d: f"{d:%d.%m.%Y}.", "datums")
    app.add_template_filter(lambda d: NEDELAS_DIENAS[d.weekday()], "nedelas_diena")
    app.add_template_filter(lambda d: MENESI[d.month - 1], "menesis")
    app.add_template_filter(lambda d, laiks="", pagajis="termiņš beidzies":
                            cik_atlicis(d, sodien(), laiks, cikos(), pagajis), "atlicis")
    app.add_template_filter(
        lambda t: cik_atlicis(t.datums, sodien(), pagajis="orientējošais datums pagājis"
                              if t.veids == JAUTAJUMS else "termiņš beidzies"), "termina_statuss")
    app.add_template_filter(lambda i: beidzies(i), "beidzies")

    app.add_template_filter(skaits, "skaits")
    app.add_template_filter(
        lambda n: ("Atrasts " if skaits(n, "1", "2").endswith(" 1") else "Atrasti ")
        + skaits(n, "iepirkums", "iepirkumi"), "atrasti")

    @app.context_processor
    def kopigie_dati():
        return {"sodien": sodien(), "rit": sodien() + timedelta(days=1), "pil_saite": PIL_SAITE, "proceduras": list(SUDZIBAS), "eis_iepirkumi": EIS_IEPIRKUMI,
                "pieteicies": session.get("pieteicies", False), "csrf_zime": pieteiksanas.csrf_zime}

    def beidzies(i: Iepirkums) -> bool:
        return ir_beidzies(i.iesniegsanas_datums, sodien(), i.iesniegsanas_laiks, cikos())

    def iepirkums_vai_404(eis_id: int) -> Iepirkums:
        atrastais = atrast_iepirkumu(g.sesija, eis_id)
        if atrastais is None:
            abort(404, f"Sarakstā nav iepirkuma ar EIS ID {eis_id}.")
        return atrastais

    @app.get("/")
    def saraksts():
        teksts = request.args.get("q", "").strip()[:300]
        meklets_eis = None
        if teksts.lower().startswith(("http://", "https://")):  # ielīmēta EIS saite
            try:
                meklets_eis = iegut_id(teksts)
            except EisKluda:
                pass
            if meklets_eis and atrast_iepirkumu(g.sesija, meklets_eis):
                return redirect(url_for("iepirkums", eis_id=meklets_eis))
        procedura = request.args.get("procedura", "")
        if procedura not in SUDZIBAS:
            procedura = ""
        iepirkumi = meklet(g.sesija, teksts, procedura)
        aktualie = [i for i in iepirkumi if not beidzies(i)]
        beigusies = [i for i in reversed(iepirkumi) if beidzies(i)]
        return render_template(
            "saraksts.html", iepirkumi=aktualie + beigusies, q=teksts, procedura=procedura,
            eis_adrese=f"{EIS_IEPIRKUMI}/Procurement/{meklets_eis}" if meklets_eis else EIS_IEPIRKUMI,
            tuvakie=tuvakie_termini(g.sesija, sodien(), TUVAKAS_DIENAS), tuvakas_dienas=TUVAKAS_DIENAS)

    @app.get("/iepirkums/<int:eis_id>")
    def iepirkums(eis_id: int):
        atrastais = iepirkums_vai_404(eis_id)
        return render_template("iepirkums.html", i=atrastais,
                               termini=sorted(atrastais.termini, key=lambda t: t.datums))

    def pievienot_no_eis(ievade: str, saisinats: bool) -> Iepirkums:
        """Nolasa iepirkumu no atvērtajiem datiem un saglabā; kļūdas gadījumā EisKluda ar iemeslu."""
        if atrast_iepirkumu(g.sesija, iegut_id(ievade)):
            raise EisKluda("Šis iepirkums jau ir sarakstā.")
        try:
            dati = iegut_iepirkumu(ievade, ielade)
        except (OSError, ValueError):  # nav savienojuma vai atbilde nav JSON
            raise EisKluda("Neizdevās savienoties ar data.gov.lv. Pamēģini pēc brīža.") from None
        iemesls = neatbalsta_iemesls(dati.likums, dati.procedura)
        if iemesls:
            raise EisKluda(iemesls)
        jauns = Iepirkums(
            eis_id=dati.id, id_numurs=dati.id_numurs, nosaukums=dati.nosaukums,
            pasutitajs=dati.pasutitajs, procedura=dati.procedura, iesniegsanas_datums=dati.termins,
            iesniegsanas_laiks=dati.termina_laiks[:5], saisinats=saisinats,
            eis_saite=f"{EIS_IEPIRKUMI}/Procurement/{dati.id}")
        jauns.eis_termins = jauns.iesniegsana
        jauns.parrekinat()
        g.sesija.add(jauns)
        try:
            g.sesija.commit()
        except IntegrityError:  # to pašu iepirkumu tajā pašā brīdī pievienoja cits pieprasījums
            g.sesija.rollback()
            raise EisKluda("Šis iepirkums jau ir sarakstā.") from None
        if not dati.vienads_termins:
            flash("Iepirkuma daļām ir atšķirīgi termiņi. Aprēķinā izmantots agrākais; pārbaudi EIS.")
        return jauns

    @app.route("/pievienot", methods=["GET", "POST"])
    @pieteiksanas.vajag_pieteikties
    def pievienot():
        ievade, saisinats, kluda = "", False, None
        if request.method == "POST":
            ievade = request.form.get("saite", "").strip()
            saisinats = request.form.get("saisinats") == "1"
            try:
                jauns = pievienot_no_eis(ievade, saisinats)
            except EisKluda as k:
                kluda = str(k)
            else:
                flash("Iepirkums pievienots, termiņi izrēķināti.")
                return redirect(url_for("iepirkums", eis_id=jauns.eis_id))
        return render_template("pievienot.html", ievade=ievade, saisinats=saisinats,
                               kluda=kluda), 422 if kluda else 200

    @app.route("/iepirkums/<int:eis_id>/labot", methods=["GET", "POST"])
    @pieteiksanas.vajag_pieteikties
    def labot(eis_id: int):
        i = iepirkums_vai_404(eis_id)
        vertibas = {"nosaukums": i.nosaukums, "pasutitajs": i.pasutitajs, "procedura": i.procedura,
                    "iesniegsanas_datums": i.iesniegsanas_datums.isoformat(),
                    "iesniegsanas_laiks": i.iesniegsanas_laiks, "saisinats": "1" if i.saisinats else ""}
        kludas = {}
        if request.method == "POST":
            dati, kludas = parbaudit_labojumu(request.form, sodien())
            if not kludas:
                for lauks, vertiba in dati.items():
                    setattr(i, lauks, vertiba)
                i.parrekinat()
                g.sesija.commit()
                flash("Izmaiņas saglabātas, termiņi pārrēķināti.")
                return redirect(url_for("iepirkums", eis_id=eis_id))
            vertibas = request.form  # rāda ievadīto, lai nav jāraksta no jauna
        return render_template("labot.html", i=i, v=vertibas, kludas=kludas), 422 if kludas else 200

    @app.post("/iepirkums/<int:eis_id>/dzest")
    @pieteiksanas.vajag_pieteikties
    def dzest(eis_id: int):
        i = iepirkums_vai_404(eis_id)
        g.sesija.delete(i)
        g.sesija.commit()
        flash(f"Iepirkums {eis_id} un tā termiņi izdzēsti.")
        return redirect(url_for("saraksts"))

    @app.route("/pieteikties", methods=["GET", "POST"])
    def pieteikties():
        kluda = None
        if request.method == "POST":
            adrese = request.remote_addr or ""
            if pieteiksanas.pieteikt(request.form.get("lietotajs", ""), request.form.get("parole", ""), adrese):
                return redirect(session.pop("talak", None) or url_for("saraksts"))
            kluda = ("Pārāk daudz mēģinājumu. Pamēģini pēc 15 minūtēm." if pieteiksanas.blokets(adrese)
                     else "Lietotājvārds vai parole nav pareiza.")
        return render_template("pieteikties.html", kluda=kluda,
                               ieslegta=pieteiksanas.ieslegta()), 401 if kluda else 200

    @app.post("/iziet")
    def iziet():
        session.clear()
        return redirect(url_for("saraksts"))

    @app.get("/prezentacija")
    def prezentacija():
        """Prezentācija ir viens fails ar iekļautu stilu un skriptu; atļauts tikai šis skripts."""
        html = PREZENTACIJA.read_text(encoding="utf-8")
        skripts = re.search(r"<script>(.*?)</script>", html, re.S).group(1)
        zime = base64.b64encode(hashlib.sha256(skripts.encode()).digest()).decode()
        politika = (f"default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'sha256-{zime}'; "
                    "frame-ancestors 'none'; base-uri 'none'")
        return html, {"Content-Security-Policy": politika}

    @app.post("/mcp")
    def mcp():
        """MCP serveris: Claude sūta JSON-RPC ziņojumus, atbildes nāk no tās pašas datubāzes."""
        atbilde, statuss = mcp_serveris.apstradat(
            request.get_json(silent=True), g.sesija, sodien(), request.url_root, cikos())
        return ("", statuss) if atbilde is None else (jsonify(atbilde), statuss)

    @app.errorhandler(404)
    def nav_atrasts(kluda):
        savs = str(kluda.description).startswith("Sarakstā nav")
        return render_template(
            "kluda.html", virsraksts="Iepirkums nav atrasts" if savs else "Lapa nav atrasta",
            teksts=kluda.description if savs else "Šādas adreses nav. Pārbaudi saiti vai atver sarakstu."), 404

    @app.errorhandler(400)
    def novecojusi_forma(_kluda):
        return render_template("kluda.html", virsraksts="Forma ir novecojusi",
                               teksts="Dati nav saglabāti. Atver formu no jauna un pamēģini vēlreiz."), 400

    return app


if __name__ == "__main__":
    lietotne = izveidot_lietotni()
    lietotne.config["SESSION_COOKIE_SECURE"] = False  # datorā lapa darbojas ar http
    lietotne.run(host="127.0.0.1", port=5000)
