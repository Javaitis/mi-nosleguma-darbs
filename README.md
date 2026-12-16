# Iepirkumu termiņi

**Lapa:** https://termini.savadigan.lv · **MCP serveris:** `https://termini.savadigan.lv/mcp`

EIS publicē tikai piedāvājumu iesniegšanas termiņu. Šī lietotne no tā izrēķina vēl trīs datumus, lai piegādātājs, kuru iepirkums interesē, tos nepalaistu garām:

- orientējošo datumu jautājumiem pasūtītājam;
- pasūtītāja atbildes robeždatumu;
- termiņu iesniegumam (sūdzībai) Iepirkumu uzraudzības birojam (IUB) par iepirkuma dokumentu prasībām, ja tāds ir nepieciešams.

Katram datumam ir likuma norma un aprēķina gaita. Cilvēks datus redz lapā, bet Claude tos nolasa caur MCP serveri. Abi izmanto vienu un to pašu datubāzi.

- [Tehniskais apraksts](docs/TEHNISKAIS_APRAKSTS.md)
- [Lietotāja pamācība](docs/LIETOTAJA_PAMACIBA.md)
- [Uzvedņu žurnāls](uzvednes.md)
- [Prezentācija](https://termini.savadigan.lv/prezentacija), fails [docs/prezentacija.html](docs/prezentacija.html)
- [Prasības un lēmumi](prasibas.md), [izstrādes plāns](izstrades_plans.md)

## Palaišana savā datorā

Vajag Python 3.12 vai jaunāku. Bez iestatījumiem lietotne izmanto vietēju SQLite datubāzi.

```powershell
python -m venv .venv
.venv\Scripts\activate              # macOS un Linux: source .venv/bin/activate
pip install -r requirements.txt
python pievienot_sakumdatus.py      # 28 īsti iepirkumi no data.gov.lv
$env:ADMIN_PAROLE = "sava-parole"   # vajadzīga tikai datu maiņai
python app.py                       # http://127.0.0.1:5000
```

Lietotājvārds ir `admin`. macOS un Linux paroli iestata ar `export ADMIN_PAROLE=sava-parole`.

## Testi

```powershell
python -m unittest discover -s testi -t .
```

117 testi. Tiem nevajag ne tīklu, ne datubāzes serveri.

## Dati un atruna

Iepirkumu dati ir no [data.gov.lv datu kopas „Izsludinātie iepirkumi”](https://data.gov.lv/dati/lv/dataset/izsludinato-iepirkumu-datu-grupa) (CC0), bez kontaktpersonu datiem.

Aprēķins ir informatīvs un nav juridisks atzinums. Termiņus vienmēr pārbaudi iepirkuma dokumentos un [Publisko iepirkumu likuma](https://likumi.lv/ta/id/287760-publisko-iepirkumu-likums) aktuālajā redakcijā.

Noslēguma darbs kursā „Mākslīgā intelekta pamati (MI programmatūras izstrādē)”. Autors: Ivars Javaitis.
