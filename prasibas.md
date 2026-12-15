# Prasības – lēmumi par atvērtajiem jautājumiem

Papildina tēmas pieteikumu T1 (v1.0, 28.11.2026.), sadaļas 6 (prasības P1–P8) un 7 (atvērtie jautājumi).
Lēmumi pieņemti 15.12.2026.

## 1. Lēmumi

| Nr. | Jautājums | Lēmums | Ietekme uz programmu |
|---|---|---|---|
| L1 | Ko rādīt kā "pēdējo dienu jautājumam", ja likums prasa jautāt "laikus" | Rādīt **abus datumus**: pasūtītāja pēdējo atbildes dienu (piem., −6 dienas) un **ieteicamo pēdējo jautāšanas dienu** (atbildes termiņš − atbildes darbdienu skaits, piem., −5 darbdienas), ar paskaidrojumu par atšķirību | P4: divi rezultāta lauki |
| L2 | Aprēķinātais datums, skaitot atpakaļ, iekrīt brīvdienā vai svētku dienā | **Pārcelt uz iepriekšējo darbdienu** un brīdināt, ka aprēķinātais datums ir brīvdiena | Pamatojumā redzams gan aprēķinātais, gan pārceltais datums |
| L3 | Kā skaitīt "ne vēlāk kā N dienas pirms termiņa beigām" | **Termiņa datums − N** kalendāra dienas (18.12.2026. − 7 = 11.12.2026.) | Kalendāra dienām vienkārša atņemšana; darbdienām – N darbdienas atpakaļ no termiņa datuma |
| L4 | Saīsināti termiņi un 9./10. panta iepirkumi, ja datos nav pazīmes | **Noteikt pēc atvērtajiem datiem**; ja trūkst pazīmes (piem., saīsināts termiņš, līgumcena), **jautāt lietotājam** | Komandrindā jautājums ar atbildi jā/nē; testos – parametrs |
| L5 | Kuri likumi | **PIL un SPSIL** (Sabiedrisko pakalpojumu sniedzēju iepirkumu likums) | Noteikumu tabula pa likumiem; SPSIL normas – sk. 4. sadaļu |
| L6 | Likuma redakcija | **Tikai pašreizējā redakcija**; ja piedāvājumu termiņš ir pēc redakcijas beigu datuma, programma brīdina, ka noteikumi var būt mainījušies | Noteikumu tabulā lauks "spēkā līdz" |

## 2. Precizētās prasības

- **P3** (sūdzība IUB) un **P4** (jautājumi) – visām atbalstītajām procedūrām no 3. sadaļas, ne tikai atklātam konkursam.
- **P7** – programma neaprēķina un skaidri pasaka iemeslu, ja: likums nav PIL vai SPSIL (piem., Aizsardzības un drošības jomas iepirkumu likums, Publiskās un privātās partnerības likums); procedūra nav atbalstīta; tā nav iepirkuma procedūra (piem., "Apspriede ar piegādātājiem", "Neregulēts iepirkums").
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

## 4. Noteikumu tabula – jāapstiprina

PIL normas no T1 5. sadaļas (redakcija 09.06.2026.–31.12.2026.). Ar **?** atzīmētās rindas un visas SPSIL normas jāapstiprina autoram pēc likuma teksta.

| Likums | Procedūra datos | Sūdzība IUB par dokumentiem | Atbilde uz jautājumiem |
|---|---|---|---|
| PIL | Atklāts konkurss | 7 dienas pirms, 68.(3) 1. p. | 5 darbd., ne vēlāk kā 6 dienas pirms, 36.(2) |
| PIL | Slēgts konkurss | 4 darbdienas pirms, 68.(3) 2.–3. p. | 5 darbd. / 6 dienas, 36.(2) |
| PIL | Konkursa procedūra ar sarunām | 4 darbdienas pirms, 68.(3) | 5 darbd. / 6 dienas, 36.(2) |
| PIL | Konkursa dialogs | 4 darbdienas pirms, 68.(3) | **?** |
| PIL | Metu konkurss | 7 dienas pirms, 68.(3) 4. p. | **?** |
| PIL | Mazie iepirkumi (9. p.) | **?** (sūdzība IUB par 9. panta iepirkumu nav paredzēta?) | 3 darbd., ne vēlāk kā 4 dienas pirms, 9.(6) |
| PIL | 2.pielikumā minēto pakalpojumu iepirkumi (10. p.) | 2 darbdienas pirms, 68.(3) 5. p. | **?** |
| PIL | Sarunu procedūra | **?** neatbalstīt? | **?** |
| SPSIL | Atklāts konkurss | **?** | **?** |
| SPSIL | Slēgts konkurss | **?** | **?** |
| SPSIL | Sarunu procedūra, publicējot dalības uzaicinājumu | **?** | **?** |
| PIL, SPSIL | Apspriede ar piegādātājiem, Neregulēts iepirkums | neaprēķina (P7) | neaprēķina (P7) |
| PIL | Saīsināts termiņš (steidzamība) | – | 3 darbd., ne vēlāk kā 4 dienas pirms, 36.(2) |
