# Uzvedņu žurnāls

MI rīks: Claude Code (VS Code). Kodu, testus un aprakstu melnrakstus rakstīja MI aģents. Es izvēlējos tēmu un risinājumu, pieņēmu lēmumus, apstiprināju katru soli pirms tā izpildes un pārbaudīju rezultātu lapā un Claude sarunās.

Uzvednes ir citētas tā, kā tās uzrakstīju.

## Kā strādāju

Katrā solī bija viena un tā pati kārtība:

1. MI piedāvā nākamo soli un nosauc, kas jāizlemj man.
2. Es apstiprinu, precizēju vai noraidu.
3. MI vispirms uzraksta testus, tad kodu, un parāda rezultātu.
4. Es pārbaudu, un tikai tad tiek veidots commit un publicēta lapa.

## Svarīgākās uzvednes pa posmiem

### 1. Tēma un pieteikums (28.11.2026.)

> Kā tev liekas, saskaņā ar šo uzdevumu - vai es varēšu ierakstīt, kura ir pēdējā diena lai iesniegtu sūdzību šajā atklātajā konkursā un iedotu saiti uz EIS ?

> bet tur ir jābūt iesniegšanas termiņam un jābūt pazīmei, vai tas ir atklāts konkurss, vai kas cits. Un no tā var izrēķināt termiņus līdz kuram datumam var uzdot jautājumus un līdz kuram iesniegt sūdzību IUB

**Rezultāts:** tēma un datu avots. MI data.gov.lv datos atrada gan procedūru, gan iesniegšanas termiņu.

### 2. Aprēķina pamats (15.12.2026.)

> neko negaidam uz citiem darbiem. Veidojam noslēguma uzdevumu šodien

> jā, iekomitē plānu un sāc ar U0

> jā, sāc U2 ar šiem testiem

**Rezultāts:** svētku dienas, dienu skaitīšana atpakaļ un EIS datu nolasīšana, 45 testi.

### 3. Jaunās prasības un plāns (16.12.2026.)

> Par noslēguma darbu runajot - Nosleguma_darba_prasibas.docx

**Rezultāts:** MI salīdzināja prasības ar paveikto: komandrindas programma neder, vajag tīmekļa lapu, datubāzi un MCP serveri. Tēmu un aprēķina moduļus saglabājām, plānu uzrakstījām no jauna.

> Piekrītu plānam un 04.12., izveido W0 commit un sāc W1

**Mans lēmums:** ieteicamo jautāšanas dienu skaitīt no pārceltā atbildes datuma (sk. 1. kļūdu).

### 4. Publicēšana

> bet man ir hostings areait - ar to nepietiek ?

> paskaties mapē C:\Projects\SavadiGan kā mēs piegādājam lietas uz hostingu. Taisīsim šajā adresē savadigan.lv

**Rezultāts:** MI ieteiktā Render vietā izmantojam manu hostingu. Vispirms publicējām mazu izmēģinājuma lietotni ar vienu MCP rīku un pārbaudījām, vai Claude tai var pieslēgties. Tikai tad būvējām īsto.

> Kad kaut kas radīsies lapā ?

**Rezultāts:** publicēšanu pārcēlām uz priekšu, un servera problēmas atklājās divas dienas agrāk, nekā bija plānots.

### 5. Lapa un teksti

> 4 sūdzības un 2 jautājumi - tas ir domāts termiņš 4 konkursiem iesniegt sūdzības un 2 uzdot jautājumus ?

> Pārfrāzē kaut kā - lai neizklausās, ka ir vēlme sūdzēties. Šis ir domāts, ka, ja interesē konkurss, lai nepalaist garām termiņu, ja sūdzēties ir nepieciešams

**Rezultāts:** neitrāli termiņu nosaukumi, kas nemudina sūdzēties.

> Izvērtē šo, kas būtu lietderīgs

(Pievienoju sarakstu ar lapas uzlabojumu ieteikumiem.)

**Rezultāts:** MI ieteikumus salīdzināja ar to, kā lapa strādā, un sadalīja: ko darīt, ko darīt citādi un ko nedarīt. Izvēlējos virsrakstu "Publisko iepirkumu termiņi". "Sūdzības" vietā tagad ir "iesniegums IUB", kā to sauc likums, un katram datumam ir atzīme, no kurienes tas ņemts. Atteicāmies no "Dati atjaunoti", jo lapa datus ar EIS nesinhronizē.

### 6. MCP serveris

> Jā, sāc W9, es ievadu paroli

**Rezultāts:** trīs lasīšanas rīki. Pārbaudei Claude uzdevu pieteikuma jautājumus. Atbildi par tuvākajām 14 dienām salīdzinājām ar datubāzi pa rindai: sakrita visi 33 termiņi.

## MI kļūdas

### 1. Nepareizs datums pieteikuma testa gadījumā

- **Kas bija nepareizi:** ar MI sagatavotajā pieteikumā termiņam 18.12.2026. ieteicamā jautāšanas diena bija 07.12. Piecas darbdienas pēc tās beidzas 14.12., bet pasūtītājam jāatbild līdz 12.12. Jautājums būtu uzdots par vēlu.
- **Kā pamanīja:** plānojot aprēķinu, MI izrēķināja to pašu gadījumu arī uz priekšu, un datumi nesakrita.
- **Kā izlaboja:** izlēmu skaitīt no pārceltā atbildes datuma (11.12.), un sanāk 04.12. Gadījums ir testā `test_7_gadijums_atbilde_brivdiena`.

### 2. Kods neparedzēja iepirkumus bez termiņa

- **Kas bija nepareizi:** `eis.py` pieņēma, ka iesniegšanas termiņš ir vienmēr. Testi gāja cauri, jo testa dati bija tikai pilnīgi iepirkumi.
- **Kā pamanīja:** atlasot īstus sākumdatus, programma apstājās ar kļūdu. 111 iepirkumiem šajās procedūrās termiņa datos nebija.
- **Kā izlaboja:** tagad lietotne pasaka, ka termiņa nav. Pievienoti divi testi.

### 3. Nepareizs secinājums par serveri

- **Kas bija nepareizi:** MI pieslēdzās vecajam serverim, ieraudzīja atzīmi "suspended" un ieteica man pārbaudīt rēķinus un rakstīt atbalstam.
- **Kā pamanīja:** es apakšdomēnu cPanel izveidoju bez problēmām, bet MI to serverī neredzēja. Salīdzinot IP adreses, izrādījās, ka vietnes jau ir pārceltas uz citu serveri.
- **Kā izlaboja:** pieslēgšanās pareizajam serverim. Atbalstam rakstīt nevajadzēja.

### 4. Pēc publicēšanas lapa rādīja 404

- **Kas bija nepareizi:** MI lietotnes un Python vides mapēm uzlika pārāk stingras tiesības, un tīmekļa serveris tās neredzēja.
- **Kā pamanīja:** atvēru lapu un ieraudzīju "404 Not Found". Arī MI pārbaude rādīja to pašu, lai gan pati lietotne serverī atbildēja.
- **Kā izlaboja:** mapju tiesības `755`. Prasība ierakstīta tehniskajā aprakstā.

### 5. Maldinošs teksts lapā

- **Kas bija nepareizi:** uzraksts "4 sūdzības, 2 jautājumi" izklausījās tā, it kā sūdzības jau būtu iesniegtas.
- **Kā pamanīja:** apskatīju publicēto lapu un nesapratu, ko skaitlis nozīmē. Testi šādu kļūdu atrast nevar.
- **Kā izlaboja:** tagad ir "Iesniegumam IUB: 4 iepirkumi", "Jautājumiem: 2 iepirkumi".

### 6. MCP rīks būtu atbildējis nepilnīgi

- **Kas bija nepareizi:** rīks vienā atbildē rādīja līdz 20 rindām, bet jautājumam par 14 dienām bija 33.
- **Kā pamanīja:** pirms publicēšanas MI rīku izmēģināja ar pieteikuma jautājumiem un īstajiem datiem.
- **Kā izlaboja:** ierobežojums ir 50 rindas, un, ja to pārsniedz, rīks to pasaka.

### 7. Statuss neņēma vērā pulksteņa laiku

- **Kas bija nepareizi:** iepirkumam ar termiņu plkst. 9:00 lapa visu dienu rakstīja "šodien", lai gan pēc deviņiem iesniegt vairs nevar. Arī ielīmēta EIS saite meklēšanā neko neatrada.
- **Kā pamanīja:** abas vietas atklāja ieteikumu saraksts, ko iedevu izvērtēt. MI tās pārbaudīja lapā, un kļūdas apstiprinājās.
- **Kā izlaboja:** statuss mainās termiņa brīdī, un EIS saite atver iepirkumu. Abiem ir testi.

## Izmantotie avoti un paraugi

- Lektora paraugs [plaukts-noliktava](https://github.com/Protagors/plaukts-noliktava): aprakstu uzbūve, parole vides mainīgajā `ADMIN_PAROLE`, pauze pēc piecām nepareizām parolēm, meklēšana bez garumzīmēm.
- [unslop](https://github.com/heydamir/unslop), autors Damir Sokolovsky (@heydamir), licence CC BY 4.0: kontrolsaraksts lapas izskata pārskatīšanai.
- [Publisko iepirkumu likums](https://likumi.lv/ta/id/287760-publisko-iepirkumu-likums), 36. un 68. pants.
- [data.gov.lv](https://data.gov.lv/dati/lv/dataset/izsludinato-iepirkumu-datu-grupa), "Izsludinātie iepirkumi (e-konkursi)", CC0.

## Secinājumi

- Interesantākais man bija tas, ka Claude var papildināt pats: ar prasmēm, spraudņiem un, kā šajā darbā, ar savu MCP serveri. Tad tas atbild pēc maniem datiem, nevis no atmiņas.
- MCP serveri varētu piedāvāt arī kā maksas pakalpojumu: klients to pievieno savam Claude, bet dati, aprēķini un piekļuves kontrole paliek manā serverī. Šai lietotnei tam vēl trūkst klientu kontu, pieteikšanās konektoram un automātiskas datu atjaunošanas no EIS.
- Testi pārbauda tikai to, kas tajos ierakstīts. Trūkstošos termiņus atrada īstie dati, bet neskaidro tekstu pamanīju pats, skatoties lapu.
- Riskantāko daļu ir vērts izmēģināt pirmo. Vispirms publicēju mazu izmēģinājumu un pārliecinājos, ka Claude tam var pieslēgties.
- MI secinājumam vajag pierādījumu. MI apgalvoja, ka hostinga konts ir apturēts, bet cPanel viss strādāja.
