"""Datubāze: iepirkumi un to termiņi (1:N).

Serverī MariaDB/MySQL (vides mainīgais DATUBAZES_URL), datorā un testos SQLite.
"""
import os
from datetime import date

from sqlalchemy import Date, Engine, ForeignKey, String, Text, UniqueConstraint, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

from aprekins import ATZIMES, NOSAUKUMI, SUDZIBA, aprekinat, redakcijas_bridinajums
from noteikumi import PIL, PIL_SAITE

VIETEJA_DATUBAZE = "sqlite:///vietejie_dati.db"

Sesija = Session


class Pamats(DeclarativeBase):
    pass


class Iepirkums(Pamats):
    __tablename__ = "iepirkumi"

    id: Mapped[int] = mapped_column(primary_key=True)
    eis_id: Mapped[int] = mapped_column(unique=True)
    id_numurs: Mapped[str] = mapped_column(String(200))
    nosaukums: Mapped[str] = mapped_column(String(1000))
    pasutitajs: Mapped[str] = mapped_column(String(500))
    procedura: Mapped[str] = mapped_column(String(100))
    iesniegsanas_datums: Mapped[date] = mapped_column(Date, index=True)
    iesniegsanas_laiks: Mapped[str] = mapped_column(String(5), default="")
    saisinats: Mapped[bool] = mapped_column(default=False)
    eis_saite: Mapped[str] = mapped_column(String(300))
    # Termiņš, kāds bija EIS datos ("2027-01-11 10:00"); pēc tā redz, vai datums labots ar roku
    eis_termins: Mapped[str | None] = mapped_column(String(16), default=None)

    # Dzēšot iepirkumu, tiek dzēsti arī tā termiņi.
    termini: Mapped[list["IepirkumaTermins"]] = relationship(
        back_populates="iepirkums", cascade="all, delete-orphan", order_by="IepirkumaTermins.id")

    def parrekinat(self) -> None:
        """Izrēķina termiņus no pašreizējiem datiem; jāizsauc pēc katras datu maiņas."""
        esosie = self.pec_veida
        for a in aprekinat(PIL, self.procedura, self.iesniegsanas_datums, bool(self.saisinats)):
            termins = esosie.get(a.veids)
            if termins is None:
                termins = IepirkumaTermins(veids=a.veids)
                self.termini.append(termins)
            termins.datums = a.datums
            termins.norma = a.norma
            termins.pamatojums = a.pamatojums
            termins.bridinajums = a.bridinajums

    @property
    def pec_veida(self) -> dict[str, "IepirkumaTermins"]:
        return {t.veids: t for t in self.termini}

    @property
    def iesniegsana(self) -> str:
        return f"{self.iesniegsanas_datums.isoformat()} {self.iesniegsanas_laiks or ''}".strip()

    @property
    def ir_labots(self) -> bool:
        """Vai iesniegšanas termiņš atšķiras no EIS publicētā."""
        return self.eis_termins is not None and self.eis_termins != self.iesniegsana

    @property
    def eis_termins_teksts(self) -> str:
        """EIS publicētais termiņš latviski: "11.01.2027. plkst. 10:00"."""
        datums, _, laiks = (self.eis_termins or "").partition(" ")
        if not datums:
            return ""
        return f"{date.fromisoformat(datums):%d.%m.%Y}." + (f" plkst. {laiks}" if laiks else "")

    @property
    def redakcijas_bridinajums(self) -> str | None:
        return redakcijas_bridinajums(self.iesniegsanas_datums)


class IepirkumaTermins(Pamats):
    __tablename__ = "termini"
    __table_args__ = (UniqueConstraint("iepirkuma_id", "veids"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    iepirkuma_id: Mapped[int] = mapped_column(ForeignKey("iepirkumi.id", ondelete="CASCADE"))
    veids: Mapped[str] = mapped_column(String(20))
    datums: Mapped[date] = mapped_column(Date, index=True)
    norma: Mapped[str] = mapped_column(String(200))
    pamatojums: Mapped[str] = mapped_column(Text)
    bridinajums: Mapped[str] = mapped_column(Text, default="")

    iepirkums: Mapped[Iepirkums] = relationship(back_populates="termini")

    @property
    def nosaukums(self) -> str:
        return NOSAUKUMI[self.veids]

    @property
    def atzime(self) -> str:
        return ATZIMES[self.veids]

    @property
    def normas_saite(self) -> str:
        return f"{PIL_SAITE}#{'p68' if self.veids == SUDZIBA else 'p36'}"


def pieslegt(adrese: str | None = None) -> Engine:
    adrese = adrese or os.environ.get("DATUBAZES_URL") or VIETEJA_DATUBAZE
    # pool_pre_ping: hostings aizver dīkstāvē esošus savienojumus, tos atjauno pirms vaicājuma
    dzinejs = create_engine(adrese, pool_pre_ping=True)
    if dzinejs.dialect.name == "sqlite":
        @event.listens_for(dzinejs, "connect")
        def ieslegt_saites(savienojums, _):
            savienojums.execute("PRAGMA foreign_keys=ON")  # SQLite pēc noklusējuma tās nepārbauda
    return dzinejs


def izveidot_tabulas(dzinejs: Engine) -> None:
    """Izveido trūkstošās tabulas; esošos datus nemaina."""
    Pamats.metadata.create_all(dzinejs)
