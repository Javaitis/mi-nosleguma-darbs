# Izstrādes plāns

Programma: Python 3.12, tikai standarta bibliotēka (`urllib`, `json`, `datetime`, `unittest`), izņemot MI funkciju (U7).
Izstrāde ar Claude Code pa soļiem; katrs solis – atsevišķs commit, testi pirms koda (vispirms testi, kas krīt, tad kods).
Prasības: T1 (P1–P8) un [prasibas.md](prasibas.md) (L1–L6, P9–P10).

## Soļi

| Solis | Saturs | Faili | Testi (piemēri) | Prasības |
|---|---|---|---|---|
| U0 | Projekta karkass: mapju struktūra, testu palaišana (`python -m unittest`), `.gitignore` | `testi/`, `README.md` | 1 tukšs tests palaižas | – |
| U1 | Latvijas svētku dienas: fiksētās dienas, Lieldienu aprēķins, pārceltās brīvdienas; darbdienas pārbaude | `svetki.py`, `testi/test_svetki.py` | Lieldienas 2026, 2027; 4. maijs sestdienā → pārceltā brīvdiena; 24.–26.12., 31.12.; parasta darbdiena | P5 |
| U2 | Termiņu skaitīšana atpakaļ: N kalendāra dienas (L3), N darbdienas, pārcelšana uz iepriekšējo darbdienu (L2); izlaisto dienu saraksts pamatojumam | `termini.py`, `testi/test_termini.py` | 18.12.2026 − 7 = 11.12.2026; gadu mija 04.01.2027; 08.01.2027 − 7 = 01.01. → pārcelts uz 31.12.? (pēc svētku saraksta); Lieldienas | L2, L3, P5, P6 |
| U3 | Noteikumi kā dati: likums × procedūra → sūdzības un atbildes termiņš, dienu veids, norma, redakcijas "spēkā līdz" | `noteikumi.py`, `testi/test_noteikumi.py` | katrai tabulas rindai atrodams noteikums; neatbalstīta procedūra → nav noteikuma | P3, P4, L5, L6 |
| U4 | Aprēķins: noteikums + termiņš → rezultāts ar pamatojumu (norma, sākuma datums, dienu veids, izlaistās dienas, brīdinājumi, atruna) | `aprekins.py`, `testi/test_aprekins.py` | T1 testa gadījumi 1–4; abi jautājumu datumi (L1); brīdinājums par redakciju (L6) | P3, P4, P6, P8, L1, L6 |
| U5 | EIS dati: ID no saites, `datastore_search`, gada resursa izvēle, daļu apvienošana, kontaktpersonas izdzēšana, neatbalstītie gadījumi | `eis.py`, `testi/test_eis.py`, `testi/dati/*.json` | nederīga saite → kļūda; 186942 → 1 iepirkums ar 4 daļām; daļām atšķirīgi termiņi; ADIL / "Apspriede" → atteikums | P1, P2, P7, P9, P10 |
| U6 | Komandrinda: ievade (saite vai ID), jautājums lietotājam šaubu gadījumā (L4), izvade latviski | `main.py`, `testi/test_main.py` | izvades formāts; L4 jautājums ar iepriekš dotu atbildi | P1, P6, L4 |
| U7 | MI funkcija: Claude API vienkāršā valodā izskaidro aprēķinu (no gatavā pamatojuma, nevis rēķina pats); API atslēga no vides mainīgā; bez atslēgas programma strādā bez skaidrojuma | `mi_skaidrojums.py`, `testi/test_mi.py` | bez atslēgas → nav kļūdas; uzvednē nav kontaktpersonas datu; iepirkuma teksts uzvednē norobežots (uzvedņu injekcija) | kursa prasība: integrēta MI funkcija |
| U8 | Testēšana un izvietošana: GitHub Actions palaiž testus pie katra push; README ar lietošanu un piemēriem | `.github/workflows/testi.yml`, `README.md` | Actions zaļš | kursa 11. tēma |
| U9 | Noslēgums: koda pārskatīšana ar MI, labojumi, prezentācija | `prezentacija/` | visi testi zaļi | kursa 12. tēma |

## Atkarības un secība

- U1 → U2 → U4; U3 → U4; U4 + U5 → U6 → U7 → U8 → U9.
- **U3 sākams tikai pēc tam, kad autors apstiprinājis noteikumu tabulu** ([prasibas.md](prasibas.md), 4. sadaļa). U0–U2 var darīt pirms tam.
- Svētku dienu saraksts (U1) un pārceltās darbdienas jāpārbauda autoram pēc likuma "Par svētku, atceres un atzīmējamām dienām" un MK rīkojumiem par darbdienu pārcelšanu (2026.–2027. g.).

## Darba noteikumi

- Katru soli saskaņo autors; pēc soļa – testu skaits un commit.
- Likuma normas kodā tikai no apstiprinātās noteikumu tabulas, katrai – atsauce uz pantu.
- Testu dati bez personas datiem (P9).
- MI funkcijai (U7) API atslēga netiek glabāta repozitorijā.
