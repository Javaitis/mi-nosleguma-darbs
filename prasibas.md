# Prasības – lēmumi par atvērtajiem jautājumiem

Papildina tēmas pieteikumu (v1.0, 28.11.2026.), sadaļas 6 (prasības P1–P8) un 7 (atvērtie jautājumi).
Lēmumi pieņemti 15.12.2026., precizēti 16.12.2026. pēc noslēguma darba prasībām (O1–O7) un saskaņotā pieteikuma T1.

**Izmaiņas 16.12.2026.:** komandrindas programmas vietā – tīmekļa lietotne ar MCP serveri; atbalstītas tikai trīs PIL procedūras (L5, 4. sadaļa); precizēta ieteicamā jautāšanas diena (L1).

## 1. Lēmumi

| Nr. | Jautājums | Lēmums | Ietekme uz programmu |
|---|---|---|---|
| L1 | Ko rādīt kā "pēdējo dienu jautājumam", ja likums prasa jautāt "laikus" | Rādīt **abus datumus**: pasūtītāja pēdējo atbildes dienu (piem., −6 dienas) un **ieteicamo pēdējo jautāšanas dienu** (−5 darbdienas no atbildes dienas). Ja atbildes diena pārcelta uz darbdienu (L2), skaita **no pārceltā datuma**: termiņš 18.12.2026. → atbilde 12.12. (sestdiena) → 11.12. → jautājums līdz **04.12.2026.** (nevis 07.12., kā pieteikuma 7. testa gadījumā) | P4: divi rezultāta lauki |
| L2 | Aprēķinātais datums, skaitot atpakaļ, iekrīt brīvdienā vai svētku dienā | **Pārcelt uz iepriekšējo darbdienu** un brīdināt, ka aprēķinātais datums ir brīvdiena | Pamatojumā redzams gan aprēķinātais, gan pārceltais datums |
| L3 | Kā skaitīt "ne vēlāk kā N dienas pirms termiņa beigām" | **Termiņa datums − N** kalendāra dienas (18.12.2026. − 7 = 11.12.2026.) | Kalendāra dienām vienkārša atņemšana; darbdienām – N darbdienas atpakaļ no termiņa datuma |
| L4 | Saīsināti termiņi, ja datos nav pazīmes | Saīsinātu termiņu steidzamības dēļ norāda **lietotājs** | Lapas formā atzīme "saīsināts termiņš" |
| L5 | Kuri likumi un procedūras | **Tikai PIL**: atklāts konkurss, slēgts konkurss, konkursa procedūra ar sarunām | Noteikumu tabula 4. sadaļā; pārējiem iepirkumiem – iemesls, kāpēc termiņus nerēķina |
| L6 | Likuma redakcija | **Tikai pārbaudītās redakcijas** (17.12.2026. pārbaudīta arī redakcija līdz 31.12.2027., normas nemainās); ja piedāvājumu termiņš ir pēc redakcijas beigu datuma, programma brīdina, ka noteikumi var būt mainījušies | Noteikumu tabulā lauks "spēkā līdz" |

## 2. Precizētās prasības

- **P3** (sūdzība IUB) un **P4** (jautājumi) – visām trim atbalstītajām procedūrām.
- **P7** – lietotne neaprēķina un skaidri pasaka iemeslu, ja likums nav PIL vai procedūra nav 4. sadaļas tabulā.
- **P9 (jauna)** – privātums: programma nerāda un nesaglabā pasūtītāja kontaktpersonas datus (lauks `Pasutitaja_kontaktpersona` satur vārdu un e-pastu); testu datos šis lauks tiek izdzēsts.
- **P10 (jauna)** – iepirkumam ar daļām (vairākas rindas) programma pārbauda, ka visām daļām ir vienāds piedāvājumu termiņš; ja nav, rāda termiņus pa daļām.

## 3. Atvērtie dati – pārbaude 15.12.2026.

- Datu kopa "Izsludinātie iepirkumi (e-konkursi)", katram gadam atsevišķs resurss; 2026. gada resurss `f2a08974-d59a-4d83-92f2-4194cb2bd97d` atjaunots 14.12.2026.
- `datastore_search` ar filtru `{"Iepirkuma_ID": 186942}` darbojas: 4 rindas (4 daļas), atklāts konkurss, PIL, termiņš 18.12.2026. 09:00.
- Datumi formātā `DD.MM.YYYY`; `Planota_ligumcena` bieži ir tukšs → līgumcenu nevar droši izmantot (L4: jautāt).
- 2026. gada dati pēc likuma un procedūras (unikālie iepirkumi):

| Likums | Procedūra | Skaits |
|---|---|---|
| PIL | Atklāts konkurss | 6650 |
| PIL | Mazie iepirkumi | 4413 |
| PIL | Apspriede ar piegādātājiem | 3105 |
| PIL | 2.pielikumā minēto pakalpojumu iepirkumi | 528 |
| PIL | Sarunu procedūra | 490 |
| PIL | Neregulēts iepirkums | 376 |
| PIL | Slēgts konkurss | 332 |
| PIL | Metu konkurss | 28 |
| PIL | Konkursa procedūra ar sarunām | 17 |
| PIL | Konkursa dialogs | 8 |
| SPSIL | Neregulēts iepirkums | 1149 |
| SPSIL | Atklāts konkurss | 256 |
| SPSIL | Slēgts konkurss | 148 |
| SPSIL | Apspriede ar piegādātājiem | 143 |
| SPSIL | Sarunu procedūra, publicējot dalības uzaicinājumu | 36 |
| SPSIL | Sarunu procedūra | 22 |
| SPSIL | Sarunu procedūra, nepublicējot dalības uzaicinājumu | 2 |
| ADIL | dažādas | 44 |
| PPPL | 2.pielikumā minēto pakalpojumu iepirkumi | 1 |

## 4. Noteikumu tabula

PIL normas no tēmas pieteikuma 5. sadaļas (redakcija 09.06.2026.–31.12.2026.; redakcijā 01.01.2027.–31.12.2027. 36. un 68. pants nemainās).

| Procedūra datos | Sūdzība IUB par dokumentiem | Atbilde uz jautājumiem |
|---|---|---|
| Atklāts konkurss | 7 dienas pirms, 68.(3) 1. p. | 5 darbd. laikā, ne vēlāk kā 6 dienas pirms, 36.(2) |
| Slēgts konkurss | 4 darbdienas pirms, 68.(3) 2.–3. p. | 5 darbd. laikā, ne vēlāk kā 6 dienas pirms, 36.(2) |
| Konkursa procedūra ar sarunām | 4 darbdienas pirms, 68.(3) 2.–3. p. | 5 darbd. laikā, ne vēlāk kā 6 dienas pirms, 36.(2) |
| Saīsināts termiņš (steidzamība) | nemainās | 3 darbd. laikā, ne vēlāk kā 4 dienas pirms, 36.(2) |

Netiek atbalstīti: SPSIL, ADIL un PPPL iepirkumi, mazie iepirkumi (9. pants), 2. pielikuma pakalpojumi (10. pants), sarunu procedūra, metu konkurss, konkursa dialogs, apspriede ar piegādātājiem, neregulēts iepirkums.
