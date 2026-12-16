# Lietotāja pamācība

Lapa https://termini.savadigan.lv palīdz nepalaist garām termiņus iepirkumā, kas tevi interesē. Tā strādā datorā un telefonā. Skatīšanai konts nav vajadzīgs.

## Atrast iepirkumu

1. Laukā **Meklēt iepirkumu** ieraksti vārdus no nosaukuma, pasūtītāju, iepirkuma numuru vai EIS ID. Garumzīmes un lielie burti nav svarīgi.
2. Ja vajag, izvēlies procedūru un spied **Meklēt** vai Enter.
3. Spied uz nosaukuma, lai atvērtu iepirkumu.

Vari ielīmēt arī EIS saiti: ja iepirkums ir sarakstā, tas atvērsies uzreiz. **Notīrīt filtru** un **Rādīt visus** atjauno pilno sarakstu.

## Apskatīt tuvākos termiņus

1. Zem meklēšanas ir tuvākā diena ar termiņiem un blakus nākamās dienas.
2. Spied **Rādīt visas 14 dienas**, lai redzētu pilnu sarakstu.

Krāsa rāda veidu: zils ir datums jautājumiem, sarkans ir termiņš iesniegumam IUB.

## Saprast iepirkuma termiņus

| Termiņš | Ko tas nozīmē tev |
|---|---|
| Orientējošais datums jautājumiem | Ja jautā līdz šai dienai, pasūtītājam pietiek laika atbildēt. Likumā šāda datuma nav |
| Pasūtītāja atbildes robeždatums | Ja jautājums uzdots laikus, atbildei jābūt vēlākais šajā dienā |
| Iesnieguma termiņš IUB | Ja nepieciešams iesniegums (sūdzība) par iepirkuma dokumentu prasībām, tas jāiesniedz līdz šai dienai. Par procedūras rezultātiem ir citi termiņi |
| Piedāvājumu iesniegšanas termiņš | Datums un laiks no EIS |

Atzīme pie datuma rāda, no kurienes tas ņemts: **Publicēts EIS**, **Aprēķināts** vai **Orientējoši**. Zem tā ir aprēķins un saite uz likuma normu. Dzeltenā laukā ir brīdinājums, piemēram, ka datums pārcelts no brīvdienas. Pirms rīkojies, spied **Pārbaudīt iepirkumu EIS** un pārbaudi, vai termiņš nav mainīts.

## Pievienot iepirkumu

1. Spied **Pieteikties**, piesakies un tad spied **Pievienot iepirkumu**.
2. Spied **Meklēt iepirkumus EIS**. Jaunā cilnē atver vajadzīgo iepirkumu un nokopē tā adresi. Tā izskatās šādi: `https://www.eis.gov.lv/EKEIS/Supplier/Procurement/187634`.
3. Ielīmē adresi laukā un spied **Pievienot**. Pārējo lapa nolasa pati.
4. Ja dokumentos rakstīts, ka termiņš saīsināts steidzamības dēļ, pirms pievienošanas to atzīmē.

## Labot vai dzēst

1. Piesakies, atver iepirkumu un spied **Labot**.
2. Izmaini laukus un spied **Saglabāt**. Termiņi pārrēķinās uzreiz.
3. Lai dzēstu, lapas apakšā atver **Dzēst šo iepirkumu** un spied **Dzēst iepirkumu**. To nevar atsaukt, bet iepirkumu var pievienot no jauna.

Beigās spied **Iziet**.

## Pievienot MCP serveri Claude

Pēc tam par termiņiem var jautāt Claude.

**Personīgais konts**

1. Atver https://claude.ai/customize/connectors.
2. Spied **+ Add** → **Add custom connector**.
3. Ievadi `https://termini.savadigan.lv/mcp` un spied **Continue**.
4. Nosaukums: `Iepirkumu termiņi`. Pieteikšanās veids: **No sign-in**. Spied **Add**.

**Uzņēmuma konts (Team, Enterprise).** Savienotāju vispirms pievieno organizācijas īpašnieks: https://claude.ai/admin-settings/connectors → **Add** → **Custom** → **Web**. Pēc tam katrs savā savienotāju lapā spied **Connect**.

**Jautāt**

1. Sāc jaunu sarunu, spied **+** → **Connectors** un ieslēdz `Iepirkumu termiņi`.
2. Uzdod jautājumu. Ja Claude prasa atļauju lietot rīku, atļauj; rīki datus tikai lasa.

Jautājumu piemēri:

- Līdz kuram datumam var uzdot jautājumus iepirkumā 187634?
- Kādi termiņi beidzas tuvāko 14 dienu laikā?
- Kuri slēgtie konkursi ir sarakstā?

## Ja kaut kas nestrādā

| Ko redzi | Ko darīt |
|---|---|
| Nevar nolasīt iepirkuma ID | Nokopē visu EIS adresi līdz ciparam beigās vai ieraksti tikai ID |
| Šis iepirkums jau ir sarakstā | Atrodi to ar meklēšanu pēc ID |
| Iepirkums atvērtajos datos nav atrasts | Pārbaudi ID. Ja iepirkums ir tikko izsludināts, pamēģini nākamajā dienā |
| Nav piedāvājumu iesniegšanas termiņa | Atvērtajos datos datuma nav, tāpēc termiņus nevar izrēķināt |
| Procedūra netiek atbalstīta | Lapa rēķina tikai atklātam konkursam, slēgtam konkursam un konkursa procedūrai ar sarunām |
| Neizdevās savienoties ar data.gov.lv | Pamēģini pēc brīža |
| Pārāk daudz mēģinājumu | Pagaidi 15 minūtes |
| Forma ir novecojusi | Atver formu no jauna un ievadi datus vēlreiz |
| Claude neredz rīkus | Pārbaudi, vai savienotājs sarunā ir ieslēgts. Ja ir, atvieno to (**Disconnect**) un pievieno vēlreiz |
| Claude atbild bez rīka | Pieraksti jautājumā "izmanto Iepirkumu termiņi" |

Aprēķins ir informatīvs un nav juridisks atzinums.
