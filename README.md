# Iepirkuma jautājumu un sūdzību termiņu kalkulators (EIS)

Noslēguma darbs kursā **„Mākslīgā intelekta pamati (MI programmatūras izstrādē)”**.
Autors: Ivars Javaitis.

> **Statuss:** prasības precizētas ([prasibas.md](prasibas.md)). Kods vēl nav izstrādāts.

## Problēma

Publiskā iepirkuma dalībniekam ir divi kritiski termiņi pirms piedāvājuma iesniegšanas:

1. līdz kuram var **uzdot jautājumus** pasūtītājam;
2. līdz kuram var **iesniegt sūdzību Iepirkumu uzraudzības birojam (IUB)** par iepirkuma dokumentiem.

EIS šos termiņus kā atsevišķus datumus nepublicē. Tie jāizrēķina no piedāvājumu
iesniegšanas termiņa pēc Publisko iepirkumu likuma (PIL). Noteikumi atšķiras pēc
procedūras veida: dažos skaita kalendāra dienas, citos darbdienas.

## Ko programma darīs

```text
EIS saite → iepirkuma ID → atvērtie dati (data.gov.lv)
          → procedūras veids + iesniegšanas termiņš
          → PIL noteikumi → pēdējā diena jautājumiem un sūdzībai + pamatojums
```

Piemērs: atklāts konkurss ar iesniegšanas termiņu 18.12.2026, sūdzība IUB
(PIL 68. panta 3. daļas 1. punkts: ne vēlāk kā 7 dienas pirms termiņa beigām) jāiesniedz līdz **11.12.2026**.

## Datu avots

- [data.gov.lv – „Izsludinātie iepirkumi (e-konkursi)”](https://data.gov.lv/dati/lv/dataset/izsludinato-iepirkumu-datu-grupa)
  (VDAA, atjauno katru dienu, licence CC0)
- CKAN API `datastore_search`, filtrs pēc `Iepirkuma_ID`
- Likums: [Publisko iepirkumu likums](https://likumi.lv/ta/id/287760-publisko-iepirkumu-likums)
  (36. panta 2. daļa, 9. panta 6. daļa, 68. panta 3. daļa)

## Plānotā struktūra

| Fails | Saturs |
|---|---|
| `svetki.py` | Latvijas svētku dienas, Lieldienu aprēķins |
| `noteikumi.py` | PIL termiņu noteikumi kā dati (procedūra → dienas, dienu veids, norma) |
| `termini.py` | termiņu aprēķins (kalendāra dienas / darbdienas atpakaļ) |
| `eis.py` | EIS saite → ID → dati no data.gov.lv |
| `main.py` | komandrinda |
| `testi.py` | testi ar `assert` (bez tīkla, ar saglabātiem datiem) |

## Testu palaišana

```bash
python -m unittest discover -s testi -v
```

Izstrādes plāns: [izstrades_plans.md](izstrades_plans.md).

## Izstrādes secība

1. Atklāts konkurss, sūdzības termiņš
2. Jautājumu termiņi
3. Pārējās procedūras
4. MI funkcija (Claude API izskaidro aprēķinu)

## Atruna

Aprēķins ir informatīvs un nav juridisks atzinums. Termiņi vienmēr jāpārbauda
iepirkuma dokumentos un likuma aktuālajā redakcijā.
