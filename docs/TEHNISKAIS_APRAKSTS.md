# Tehniskais apraksts

Tīmekļa lietotne ar MCP serveri. Tā no piedāvājumu iesniegšanas termiņa izrēķina, kad iepirkumā ieteicams uzdot jautājumus un līdz kurai dienai, ja nepieciešams, var iesniegt iesniegumu (sūdzību) IUB par iepirkuma dokumentu prasībām.

## Uzbūve

```mermaid
flowchart LR
    C[Cilvēks, pārlūks] -->|https| L[Lapa<br>app.py]
    A[Claude] -->|https, MCP| M[MCP serveris /mcp<br>mcp_serveris.py]
    subgraph H [Area IT hostings, viena Python lietotne]
        L --> V[vaicajumi.py<br>datu lasīšana]
        M --> V
        L -->|pievieno, labo, dzēš| D
        V --> D[(MariaDB<br>iepirkumi, termini)]
    end
    L -->|jauns iepirkums| E[data.gov.lv]
```

Lapa un MCP rīki datus lasa ar vienām un tām pašām funkcijām failā `vaicajumi.py`. Tāpēc abu atbildes sakrīt.

| Daļa | Tehnoloģija |
|---|---|
| Lapa un MCP serveris | Python 3.13, Flask 3.1 |
| Datubāze | MariaDB 11.4 serverī, SQLite datorā un testos; piekļuve ar SQLAlchemy 2.1 |
| Izvietošana | Area IT hostings (cPanel, LiteSpeed), https |
| Datu avots | data.gov.lv CKAN API, `datastore_search` |

## Datubāze

```mermaid
erDiagram
    iepirkumi ||--o{ termini : "iepirkuma_id"
    iepirkumi {
        int id PK
        int eis_id UK
        string id_numurs
        string nosaukums
        string pasutitajs
        string procedura
        date iesniegsanas_datums
        string iesniegsanas_laiks
        bool saisinats
        string eis_saite
        string eis_termins
    }
    termini {
        int id PK
        int iepirkuma_id FK
        string veids
        date datums
        string norma
        text pamatojums
        text bridinajums
    }
```

- Vienam iepirkumam ir trīs termiņi ar veidu `sudziba`, `atbilde` un `jautajums`. Viena veida termiņš iepirkumam var būt tikai viens.
- Mainot datumu, procedūru vai pazīmi "saīsināts termiņš", termiņi tiek pārrēķināti un saglabāti tajā pašā darbībā.
- `eis_termins` glabā termiņu, kāds bija EIS datos. Ja datums labots ar roku, lapa un MCP rīks to pasaka.
- Dzēšot iepirkumu, tiek dzēsti arī tā termiņi (`ON DELETE CASCADE`). Termiņu bez iepirkuma datubāze nepieņem.

## Termiņu aprēķins

Noteikumi ir dati failā `noteikumi.py`, aprēķins ir `aprekins.py`. Mainoties likumam, jālabo tikai noteikumu fails.

| Procedūra | Iesniegums IUB par dokumentu prasībām | Pasūtītāja atbilde |
|---|---|---|
| Atklāts konkurss | 7 dienas pirms termiņa, PIL 68.(3) 1. p. | 5 darbdienu laikā, ne vēlāk kā 6 dienas pirms termiņa, PIL 36.(2) |
| Slēgts konkurss, konkursa procedūra ar sarunām | 4 darbdienas pirms termiņa, PIL 68.(3) 2. un 3. p. | tas pats |
| Termiņš saīsināts steidzamības dēļ | nemainās | 3 darbdienu laikā, ne vēlāk kā 4 dienas pirms termiņa |

1. **Iesniegums IUB:** no iesniegšanas datuma atskaita dienas vai darbdienas.
2. **Atbilde:** no iesniegšanas datuma atskaita 6 (vai 4) dienas.
3. **Jautājumi:** no atbildes dienas atskaita 5 (vai 3) darbdienas. Likums prasa tikai jautāt laikus, tāpēc šis datums ir orientējošs.

Ja, skaitot kalendāra dienas, datums iekrīt brīvdienā, to pārceļ uz iepriekšējo darbdienu un parāda brīdinājumu. Svētku dienas, arī Lieldienas, aprēķina `svetki.py`.

Piemērs: atklāts konkurss, termiņš 18.12.2026. Iesniegums līdz 11.12. Atbilde līdz 12.12., bet tā ir sestdiena, tātad 11.12. Jautājumiem orientējoši 04.12.

Pie katra datuma ir atzīme: **Publicēts EIS**, **Aprēķināts** vai **Orientējoši**. Piedāvājumu termiņam ņem vērā arī pulksteņa laiku: plkst. 10:00 statuss mainās uz "termiņš beidzies".

## MCP serveris

Adrese: `https://termini.savadigan.lv/mcp`, pieteikšanās nav vajadzīga.

| Rīks | Ievade | Atbilde |
|---|---|---|
| `meklet_iepirkumu` | `teksts`, `procedura`, `tikai_aktualie` (neviens nav obligāts) | Iepirkumi ar EIS ID, pasūtītāju, procedūru un iesniegšanas termiņu |
| `iepirkuma_termini` | `eis_id` | Visi termiņi ar likuma normu, aprēķinu, brīdinājumiem un saiti uz lapu |
| `tuvakie_termini` | `dienas` (0–365, parasti 14), `veids` | Jautājumu un iesniegumu termiņi no šodienas, agrākie pirmie |

- **Tikai lasa.** Rīki izsauc vienīgi lasīšanas funkcijas, un tiem ir pazīme `readOnlyHint`.
- **Apraksts pasaka, kad rīku lietot.** Pēc tā Claude izvēlas, kuru izsaukt.
- **Ja nekā nav,** rīks atbild "Nekas nav atrasts", nevis atgriež tukšumu.
- **Nederīgs parametrs** dod kļūdu ar paskaidrojumu, un Claude var mēģināt vēlreiz.

### No jautājuma līdz atbildei

```mermaid
sequenceDiagram
    participant L as Lietotājs
    participant C as Claude
    participant M as /mcp
    participant D as Datubāze
    C->>M: initialize, tools/list
    M-->>C: trīs rīki ar aprakstiem
    L->>C: Līdz kuram datumam var iesniegt iesniegumu IUB par 187634?
    C->>M: tools/call iepirkuma_termini, eis_id 187634
    M->>D: SELECT pēc eis_id
    D-->>M: iepirkums un trīs termiņi
    M-->>C: teksts ar datumiem, normu un aprēķinu
    C-->>L: atbilde savos vārdos
```

Serveris izmanto MCP pārvades veidu "Streamable HTTP" bez sesijām: viens JSON-RPC pieprasījums, viena JSON atbilde. Tas der parastam hostingam, kur nav pastāvīgi atvērtu savienojumu. Protokols ir uzrakstīts tieši lietotnē, jo oficiālā Python bibliotēka veidota ASGI serverim, bet hostings lieto WSGI. Darbība pārbaudīta ar oficiālo MCP klientu Node.js valodai un ar Claude.

## Datu pārbaude

Pārbaudes notiek serverī. Nederīgus datus nesaglabā, un forma parāda iemeslu.

| Ievade | Ko noraida |
|---|---|
| EIS saite | Sveša adrese, iepirkums jau ir sarakstā, nav atvērtajos datos, nav iesniegšanas termiņa, cits likums vai procedūra |
| Iesniegšanas datums | Tukšs, neesošs (30. februāris), gads ārpus robežām |
| Laiks | Nav formātā 10:00 |
| Nosaukums, pasūtītājs | Tukšs vai pārāk garš |

## Drošība

- Datubāzes adrese, sesijas atslēga un administratora parole ir tikai servera vides mainīgajos. Repozitorijā to nav.
- Skatīt var visi, mainīt tikai pēc pieteikšanās. Formām ir CSRF zīme, sīkdatne ir `Secure`, `HttpOnly` un `SameSite=Lax`.
- Pēc piecām nepareizām parolēm ir 15 minūšu pauze.
- Vaicājumi ir parametrizēti, un veidnes ievadīto tekstu attēlo droši. Satura drošības politika (CSP) ļauj ielādēt tikai šīs lapas failus.
- No data.gov.lv netiek nolasīts un saglabāts kontaktpersonas lauks.

## Palaišana savā datorā

Sk. [README](../README.md). Vides mainīgie:

| Mainīgais | Nozīme | Ja nav iestatīts |
|---|---|---|
| `DATUBAZES_URL` | Datubāzes adrese, piemēram, `mysql+pymysql://lietotajs:parole@localhost/datubaze?charset=utf8mb4` | vietējs SQLite fails |
| `ADMIN_PAROLE` | Parole datu maiņai | datus mainīt nevar |
| `ADMIN_LIETOTAJS` | Lietotājvārds | `admin` |
| `SECRET_KEY` | Sesijas sīkdatnes paraksts | jauns pēc katras palaišanas |

Ja Windows drošības politika bloķē SQLAlchemy `.pyd` failus, uzstādi variantu tīrā Python: iestati `DISABLE_SQLALCHEMY_CEXT=1` un palaid `pip install --no-binary sqlalchemy SQLAlchemy==2.1.10`.

## Izvietošana

Der hostings ar cPanel rīku "Setup Python App" un MySQL vai MariaDB.

1. Izveido apakšdomēnu un ieslēdz tam https pāradresāciju.
2. Izveido datubāzi un tās lietotāju.
3. Sadaļā **Setup Python App** izveido lietotni: Python 3.13, startup file `passenger_wsgi.py`, entry point `application`.
4. Pievieno vides mainīgos `DATUBAZES_URL`, `SECRET_KEY` un `ADMIN_PAROLE`.
5. Augšupielādē projekta failus lietotnes mapē. `passenger_wsgi.py` jāaugšupielādē **pēc** 3. soļa, jo hostings to pārraksta ar savu paraugu.
6. Lietotnes un virtuālās vides mapēm jābūt ar tiesībām `755`, citādi serveris atbild ar 404.
7. Lietotnes vidē palaid `pip install -r requirements.txt` un `python pievienot_sakumdatus.py`.
8. Spied **Restart** un pārbaudi lapu un `/mcp`.

Jaunai versijai augšupielādē failus un pārstartē lietotni. Ja mainījušies noteikumi vai tabulu lauki, pirms pārstartēšanas izveido datubāzes kopiju un palaid `python atjaunot_datubazi.py`.

## Faili

| Fails | Saturs |
|---|---|
| `app.py`, `veidnes/`, `static/` | Lapas skati, formas, izskats |
| `mcp_serveris.py` | MCP protokols un trīs rīki |
| `vaicajumi.py` | Datu lasīšana lapai un MCP rīkiem |
| `datubaze.py` | Tabulas un termiņu pārrēķins |
| `noteikumi.py`, `aprekins.py`, `termini.py`, `svetki.py` | Likuma noteikumi, aprēķins, dienu skaitīšana, svētku dienas |
| `eis.py` | Iepirkuma nolasīšana no data.gov.lv |
| `parbaude.py`, `pieteiksanas.py` | Formas pārbaude, pieteikšanās un CSRF |
| `docs/prezentacija.html` | Prezentācija; lapā pieejama adresē `/prezentacija` |
| `formats.py` | Datumi un skaitļi latviski |
| `pievienot_sakumdatus.py`, `sakumdati/` | 28 īsti iepirkumi sākumam |
| `atjaunot_datubazi.py` | Pievieno trūkstošo lauku esošai datubāzei un pārrēķina termiņus |
| `testi/` | 117 automātiskie testi |

## Ierobežojumi

- **Dati neatjaunojas paši.** Ja pasūtītājs EIS pagarina termiņu, lapā tas jāizlabo ar roku.
- **Tikai trīs procedūras un viens likums.** Pārējiem iepirkumiem lietotne pasaka, ka tos neatbalsta.
- **Likuma redakcija.** Noteikumi pārbaudīti pašreizējā redakcijā un redakcijā, kas ir spēkā no 01.01.2027. līdz 31.12.2027. (36. un 68. panta teksts abās ir vienāds). Vēlākiem termiņiem ir brīdinājums.
- **Pārceltās darbdienas.** Ministru kabineta pārceltās darbdienas `svetki.py` jāievada ar roku. Saraksts ir tukšs: 2027. gadā darbdienas nav pārceltas, bet 2026. gada pārcelšana (MK rīkojums Nr. 330) saista tikai valsts budžeta iestādes un uz termiņiem pēc 11.07.2026. neattiecas.
- **Divposmu procedūras.** Ja iesniegums ir par atlases prasībām, jāskaita no pieteikumu termiņa, bet atvērtajos datos ir viens datums. Lapa par to brīdina.
- **Daļas ar dažādiem termiņiem.** Aprēķinā ņem agrāko, un pievienojot par to ir paziņojums.
- **Pieteikšanās pauze** katrā servera procesā tiek skaitīta atsevišķi, tāpēc var iestāties vēlāk nekā pēc piecām kļūdām. Vajag garu paroli.
- **Viens konts** un nav izmaiņu vēstures.
- **MCP rīks** vienā atbildē rāda līdz 50 rindām.
