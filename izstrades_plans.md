# Izstrādes plāns

Tīmekļa lietotne ar MCP serveri: iepirkuma jautājumu un sūdzību termiņi (EIS).
Plāns pārstrādāts 16.12.2026. pēc noslēguma darba prasībām (O1–O7, V1–V10) un saskaņotā pieteikuma T1.
Iepriekšējais plāns (komandrinda, U0–U9) ir Git vēsturē.

Iesniegšana un aizstāvēšana: **21.12.2026.**

## Risinājums

```text
                    ┌──────────── https://termini.savadigan.lv ────────────┐
Cilvēks  ─ pārlūks ─┤ /      lapa: saraksts, iepirkums, forma              │
                    │                          ├─ vaicajumi.py ─ datubāze  │
Claude   ─ MCP ─────┤ /mcp   3 rīki, tikai lasa                            │
                    └──────────────────────────────────────────────────────┘
Jauns iepirkums: EIS saite → eis.py → data.gov.lv → aprekins.py → datubāze
```

- **Viens datu avots.** Lapa un MCP rīki lasa datus ar vienām un tām pašām funkcijām, tāpēc atbildes sakrīt.
- **Tehnoloģijas:** Python 3.13, Flask, SQLAlchemy; serverī MariaDB (MySQL), datorā un testos SQLite.
- **Izvietošana:** Area IT hostings, piegāde ar GitHub Actions.

## Datubāze

| Tabula | Lauki |
|---|---|
| `iepirkumi` | `id`, `eis_id` (unikāls), `id_numurs`, `nosaukums`, `pasutitajs`, `procedura`, `iesniegsanas_datums`, `iesniegsanas_laiks`, `saisinats`, `eis_saite` |
| `termini` | `id`, `iepirkuma_id` → `iepirkumi.id`, `veids`, `datums`, `norma`, `pamatojums`, `bridinajums` |

- Saite 1:N. Dzēšot iepirkumu, tiek dzēsti arī tā termiņi.
- Termiņa veidi: sūdzība IUB; pasūtītāja pēdējā atbildes diena; ieteicamā pēdējā jautāšanas diena.
- Mainot iesniegšanas datumu, procedūru vai pazīmi "saīsināts termiņš", termiņi tiek pārrēķināti.

## Atbalstītās procedūras

Tikai Publisko iepirkumu likums (PIL), normas no T1 (28.11.2026.) 5. sadaļas.

| Procedūra | Sūdzība IUB | Atbilde uz jautājumiem |
|---|---|---|
| Atklāts konkurss | 7 dienas pirms, 68.(3) 1. p. | 5 darbdienu laikā, ne vēlāk kā 6 dienas pirms, 36.(2) |
| Slēgts konkurss | 4 darbdienas pirms, 68.(3) 2.–3. p. | tas pats |
| Konkursa procedūra ar sarunām | 4 darbdienas pirms, 68.(3) 2.–3. p. | tas pats |
| Saīsināts termiņš (steidzamība) | nemainās | 3 darbdienu laikā, ne vēlāk kā 4 dienas pirms, 36.(2) |

Pārējām procedūrām un likumiem lietotne termiņus nerēķina un pasaka iemeslu.

## Soļi

Katrs solis: vispirms testi, tad kods, pārbaude, autora apstiprinājums, viens commit.

| Solis | Saturs | Faili | Pārbaude | Prasība |
|---|---|---|---|---|
| W0 | Jaunais plāns; `prasibas.md` saskaņota ar T1 | `izstrades_plans.md`, `prasibas.md` | autors izlasījis | O6 |
| W1 | Noteikumi kā dati: trīs procedūras un saīsinātais termiņš | `noteikumi.py` | katrai rindai ir norma; neatbalstīta procedūra → nav noteikuma | – |
| W2 | Aprēķins: noteikums + datums → trīs termiņi ar pamatojumu | `aprekins.py` | T1 gadījumi 1–7: gadu mija, Lieldienas, Ziemassvētki | – |
| W3 | Datubāze: divas tabulas, saglabāšana ar pārrēķinu, vaicājumi | `datubaze.py`, `vaicajumi.py` | datuma maiņa maina termiņus; dzēšana dzēš abās tabulās | O2 |
| W4 | Lapa: saraksts ar meklēšanu un atlasi, iepirkuma skats; der telefonam. Komandrinda `main.py` tiek izņemta | `app.py`, `veidnes/`, `static/` | skati atveras; meklēšana atrod | O1 |
| W5 | Forma: pievienošana no EIS saites, labošana, dzēšana; pieteikšanās; datu pārbaude serverī | `app.py`, `veidnes/` | noraida: nederīgu saiti, dublikātu, neatbalstītu procedūru, nederīgu datumu | O1, O3, O7 |
| W6 | Sākumdati: vismaz 15 iepirkumi no atvērtajiem datiem, termiņi pēc 21.12.2026. | `sakumdati/` | ≥ 15 ieraksti, visas trīs procedūras, nav kontaktpersonu | O2, O7 |
| W7 | Testi un piegāde: GitHub Actions | `.github/workflows/` | testi zaļi; piegāde palaižama tikai ar roku | O5, O6 |
| W8 | Publicēšana: MySQL datubāze, vides mainīgie, sākumdati serverī | – | pievieno ierakstu, pārstartē lietotni, ieraksts ir redzams | O2, O5 |
| W9 | MCP serveris: `meklet_iepirkumu`, `iepirkuma_termini`, `tuvakie_termini` | `mcp_serveris.py` | oficiālais MCP klients; nekas nav atrasts → rīks to pasaka | O4 |
| W10 | Pārbaude ar Claude: T2 tabula, 5 ekrānuzņēmumi | `docs/ekranuznemumi/` | atbildes sakrīt ar lapu, arī pēc datu maiņas | O4, V3, V4 |
| W11 | Tehniskais apraksts, lietotāja pamācība, README, uzvedņu žurnāls | `docs/`, `README.md`, `uzvednes.md` | autors izlasījis; ≥ 3 īstas MI kļūdas | V5–V7 |
| W12 | Prezentācija (6–12 slaidi), tabula T3, ZIP arhīvs | `docs/` | V1–V10 pilns saraksts | V8–V10 |
| W13 | Aizstāvēšanas mēģinājums: viena neliela izmaiņa, atbildes uz jautājumu piemēriem | – | izmaiņa publicēta 25 minūtēs | aizstāvēšana |

## Kalendārs

| Diena | Soļi | Kontrolpunkts |
|---|---|---|
| 16.12. | W0–W2 | K1: T1 apstiprināts |
| 17.12. | W3–W5 | K2: lapa darbojas datorā |
| 18.12. | W6–W8 (tajā pašā dienā jāiesniedz PD6) | lapa publicēta |
| 19.12. | W9–W10 | K3: Claude atbild pēc lapas datiem |
| 20.12. | W11–W13 | viss gatavs iesniegšanai |
| 21.12. | iesniegšana, aizstāvēšana | K4: iesniegti V1–V10 |

Ja laika pietrūkst, vispirms atmetam to, kas nav obligāts: dzēšanu lapā un dizaina uzlabojumus. O1–O7 nemainās.

## Drošība

- Paroles un atslēgas ir tikai servera vides mainīgajos un GitHub noslēpumos. Repozitorijs un tā darbplūsmu žurnāli ir publiski.
- Piegādei ir atsevišķa SSH atslēga, ko pēc vērtējuma atsauc.
- Datus maina tikai pēc pieteikšanās; testa paroli lektoram nosūta personīgi.
- MCP rīki datus tikai lasa.
- Kontaktpersonu dati no EIS netiek nolasīti.

## Autora lēmumi

| Nr. | Jautājums | Statuss |
|---|---|---|
| J1 | No kura datuma skaitīt ieteicamo pēdējo jautāšanas dienu, ja atbildes termiņš iekrīt brīvdienā? | Izlemts 16.12.2026.: no **pārceltā** datuma (sk. `prasibas.md`, L1) |
| J2 | Vai 2026. un 2027. gadā ir ar MK rīkojumu pārceltas darbdienas, kas jāievada `svetki.py`? | Jāpārbauda likumi.lv pirms W6 |
