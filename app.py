"""Tīmekļa lapa: iepirkumu saraksts un viena iepirkuma termiņi."""
from datetime import date

from flask import Flask, g, render_template, request

from datubaze import Sesija, izveidot_tabulas, pieslegt
from noteikumi import SUDZIBAS
from vaicajumi import atrast_iepirkumu, meklet, sodiena, tuvakie_termini

TUVAKAS_DIENAS = 14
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


def izveidot_lietotni(dzinejs=None, sodien=sodiena) -> Flask:
    """`dzinejs` un `sodien` testos tiek aizstāti ar testa datubāzi un fiksētu datumu."""
    app = Flask(__name__, template_folder="veidnes")
    dzinejs = dzinejs or pieslegt()
    izveidot_tabulas(dzinejs)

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
        atbilde.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'"
        atbilde.headers["X-Content-Type-Options"] = "nosniff"
        atbilde.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return atbilde

    app.add_template_filter(lambda d: f"{d:%d.%m.%Y}.", "datums")
    app.add_template_filter(lambda d: NEDELAS_DIENAS[d.weekday()], "nedelas_diena")
    app.add_template_filter(lambda d: MENESI[d.month - 1], "menesis")
    app.add_template_filter(lambda d: cik_atlicis(d, sodien()), "atlicis")

    @app.context_processor
    def kopigie_dati():
        return {"sodien": sodien(), "proceduras": list(SUDZIBAS)}

    @app.get("/")
    def saraksts():
        teksts = request.args.get("q", "").strip()[:200]
        procedura = request.args.get("procedura", "")
        if procedura not in SUDZIBAS:
            procedura = ""
        iepirkumi = meklet(g.sesija, teksts, procedura)
        aktualie = [i for i in iepirkumi if i.iesniegsanas_datums >= sodien()]
        beigusies = [i for i in reversed(iepirkumi) if i.iesniegsanas_datums < sodien()]
        return render_template(
            "saraksts.html", iepirkumi=aktualie + beigusies, q=teksts, procedura=procedura,
            tuvakie=tuvakie_termini(g.sesija, sodien(), TUVAKAS_DIENAS), tuvakas_dienas=TUVAKAS_DIENAS)

    @app.get("/iepirkums/<int:eis_id>")
    def iepirkums(eis_id: int):
        atrastais = atrast_iepirkumu(g.sesija, eis_id)
        if atrastais is None:
            return render_template("kluda.html", virsraksts="Iepirkums nav atrasts",
                                   teksts=f"Sarakstā nav iepirkuma ar EIS ID {eis_id}."), 404
        return render_template("iepirkums.html", i=atrastais,
                               termini=sorted(atrastais.termini, key=lambda t: t.datums))

    @app.errorhandler(404)
    def nav_lapas(_kluda):
        return render_template("kluda.html", virsraksts="Lapa nav atrasta",
                               teksts="Šādas adreses nav. Pārbaudi saiti vai atver sarakstu."), 404

    return app


if __name__ == "__main__":
    izveidot_lietotni().run(host="127.0.0.1", port=5000)
