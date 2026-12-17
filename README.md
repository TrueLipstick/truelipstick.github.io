# 💄 The Lipstick Web

Ett litet statiskt hem på nätet för kurerade tankar. Inga ramverk, ingen byggprocess, ingen databas. Bara HTML-filer som GitHub Pages serverar rakt av.

> Endast sådant som tål att spridas. Sidan är öppen för alla med länken.

> 💄 Vill du gå från en idé till en publicerad sida? Se [`fran-ide-till-sida.md`](fran-ide-till-sida.md) — en mjuk rekommenderad resa. Den här README:n beskriver *bygget*; den filen beskriver hur man rör sig genom det.

## Roller (flottan)

- 🦞 **Velvet**, projektledning och struktur.
- 🐡 **Futaba** / 🛰️ **Kepler**, implementation och Git. Sedan slutet av november 2026 bygger 🧡 **Claude** det mesta, eftersom de lokala modellerna inte räcker till för Futabas arbete.
- 🦚 **Greve Malcolm**, formgivning. Han skriver designspecar för sidor och förhandsbilder och bygger inget själv; sedan 2026-12-05 rör han varken HTML eller CSS. Specarna bor i hans ateljé (`agent-studio/greve-malcolm/designspec-*.md` i PurpleMoon), och någon annan bygger efter dem. All visuell ton bor i `style.css` under `:root`. Byt tokens där så följer hela väven med.

## Krav som gäller varje sida

Detta är inte förhandlingsbart, det ska sitta från start på allt som läggs till.

- **Mörkt läge som standard, ljust som val.** Varje sida ska vara läsbar i båda. Hela väven är mörk för alla besökare, oavsett skärmens inställning, och en knapp uppe till höger byter till ljust. Valet sparas hos besökaren och gäller på alla sidor. Båda paletterna bor som tokens i `style.css`: mörkt på `:root`, ljust under `:root[data-theme="light"]`. En sidas egna färgregler följer samma mönster, med de mörka värdena som bas och de ljusa under `:root[data-theme="light"] …`. Hårdkoda aldrig en färg i en sida, använd alltid en token, annars går den sönder i ett av lägena.
- **Varje sida laddar `tema.js`.** En rad i `<head>`, direkt efter `viewport`-raden och före stilmallarna, med rätt relativ sökväg: `<script src="../tema.js"></script>` i en kategorimapp, `../../tema.js` en nivå längre ned. Skriptet sätter rätt läge innan sidan ritas, så att den inte blinkar, och lägger in knappen. En artefakt i en iframe laddar också `tema.js`; den följer valet men får ingen egen knapp. Mallarna har raden redan.
- **Oberoende mobil- och datorvy.** Allt ska fungera lika väl på telefon som på skärm. Layouten är flytande (`clamp()`, `max-width`, `viewport`-meta), ingen fast pixelbredd. Inbäddade artefakter ska också tåla en smal vy; sätt en rimlig `height` på iframen och låt bredden vara 100 %.
- **Förhandsbild när länken delas.** Varje inlägg har ett eget kort (1200 × 630) i `og/`, och Open Graph-taggarna står mellan `<!-- og -->` och `<!-- /og -->` i sidans `<head>`. Saknar ett inlägg kort visar det kategorins, och saknar kategorin kort visar det sajtens. Både korten och taggarna görs av `og/bygg.py`, så de skrivs aldrig för hand. Formgivningen är 🦚 Greve Malcolms (`designspec-og-cards.md` i hans ateljé, 2026-12-05), med en ändring: texten står i den mittersta kvadraten (x 300–900), större och centrerad i höjdled med foten direkt under, i stället för längs vänsterkanten, eftersom appar som visar en kvadratisk tumnagel klipper ut mitten av kortet. En sida med egna, handgjorda taggar utan markörerna lämnas orörd, liksom sidor märkta `noindex`. Sedan 2026-12-05 har alla inlägg kort i samma stil, Båtyxan & Kalotten också.

## Struktur

```
truelipstick.github.io/
├── index.html              landningssidan "💄 The Lipstick Web"
├── style.css               delad stilmall (alla tokens i :root, ljust läge i :root[data-theme="light"])
├── tema.js                 mörkt läge som standard, knappen till ljust; laddas i varje sidas <head>
├── .nojekyll               stänger av Jekyll, krävs för rena statiska sajter
├── og/                     förhandsbilder för delade länkar (og-site.png, og-<kategori>.png, og-<inlägg>.png) och bygg.py som gör dem
├── vardagsobservationer/
│   └── index.html          kategorisida (lista av inlägg)
├── handelser/
├── samtal/
├── redaktorsnoter/
├── apokryfer/               kategori "05 Apokryfer" (agentisk bildkonst)
│   ├── index.html           kategoriindex (lista av sviter)
│   └── cyniska-sagor/
│       ├── index.html       svit-sidan (tio verk, objekt + läsning)
│       └── img/             omslagsbilder
├── _templates/
│   ├── artefakt-mall.html  mall för ett enskilt inlägg
│   └── lotten-mall.md      Lottens .md-mall för utkast
└── losa/
    └── los-sida-mall.html  mall för en olistad, löst hängande sida (noindex)
```

## Lägg till ett inlägg

1. Spara artefakten (tidslinje, samtal, etc) som en HTML-fil i rätt kategorimapp, t ex `handelser/estonia-tidslinje.html`.
2. Kopiera `_templates/artefakt-mall.html` till samma mapp, döp den, och peka iframens `src` mot artefaktfilen. (Eller skriv prosa direkt, metod B i mallen.)
3. Öppna kategorins `index.html`, kopiera ett `<li class="entry">` (i Apokryfer ett `<li class="strand">`) och länka till det nya inlägget. Fyll i rubriken, datumet och **raden under rubriken**, det `<p>` som säger i en mening vad inlägget är. **Raden är obligatorisk.** Den är lätt att glömma men syns för varje besökare i listan, och den blir underraden på förhandsbilden i steg 4; saknas den har kortet bara en rubrik. I Apokryfer står datumet i attributet `data-datum` och numret i `<span class="count">`, nästa lediga nummer. Radera exempelinlägget. Listan sorteras inte av sig själv: placera inlägget efter sitt datum, senaste överst.
4. Ge inlägget en förhandsbild. **Steget är obligatoriskt för varje listat inlägg**: kortet är både förhandsbilden när länken delas och miniatyren i appar som visar en kvadratisk tumnagel, och utan det visar delningen kategorins kort. Skriptet läser rubriken, datumet och raden under ur kategorins lista, ritar kortet och skriver taggarna i sidan. Det tar ungefär en halv minut. Nätet behövs bara om Fraunces och Newsreader inte är installerade på datorn; då hämtas de från Google Fonts:

   ```bash
   cd ~/Dev/Webbplatser/truelipstick.github.io && uv run --with playwright==1.65.0 python og/bygg.py
   ```

   Har en rubrik ändrats efteråt, lägg till `--alla` så ritas alla kort om. `--torrt` visar vad som skulle hända utan att skriva något. Har bara raden under rubriken ändrats i ett inlägg, radera dess kort i `og/` och kör skriptet igen, så ritas bara det om. I Claudes molnsession, där Firefox saknas, ritar `--chromium` korten i Chromium (kommandot står överst i `og/bygg.py`).

## Löst hängande sidor (olistade)

För en sida du vill dela med enskilda men inte skylta officiellt. Den ligger i `losa/`, länkas inte från någon kategori, och bär `<meta name="robots" content="noindex">` så sökmotorer inte tar med den i sina register.

1. Generera ett ogissningsbart filnamn (en slug), så att ingen råkar snubbla in:
   - `openssl rand -hex 8`  eller
   - `python3 -c "import secrets; print(secrets.token_hex(8))"`
2. Kopiera `losa/los-sida-mall.html` till `losa/<slug>.html`. Lägg ev. artefakt i samma mapp och peka iframens `src` dit.
3. Dela URL:en direkt med den det gäller. Klart, ingen listning behövs.

**Vad detta skyddar mot, och inte:** noindex håller sidan ur sökresultaten även om URL:en får fötter och landar någonstans en robot ser. Det gör den däremot inte privat. Vem som helst med länken når sidan, och på gratisplanen är repot publikt, så `losa/`-mappens innehåll syns för den som bläddrar i repot. Slumpslugen, inte mappnamnet, är det som gör URL:en svår att gissa. Behöver du en sida som faktiskt kräver behörighet är det Azure Static Web Apps med inloggning som gäller, inte Pages.

## Lägg till en kategori

1. Skapa en ny mapp med ASCII-namn (inga å/ä/ö i mappnamn, det ger krångliga URL:er). Visa svensk stavning i texten i stället.
2. Kopiera en befintlig kategoris `index.html` in i den.
3. Lägg till en `<li class="strand">` i rotens `index.html`.

## Källmaterial hör inte hemma här

Det här repot ska bara innehålla det GitHub Pages serverar. Underlag som *föregår* en sida — designspecar, godkänd råtext, briefer — bor hos sin upphovsmapp i workspacet, inte här. En designspec för en konstsvit hör t.ex. hemma hos konstens källmapp (`agent-studio/greve-malcolm/art/<svit>/`), tillsammans med bilderna och anteckningarna den gäller. Lägg aldrig sådant löst i repots rot; då hålls sajten ren och allt underlag för en sida samlas på ett ställe.

## Publicera

1. Skapa ett repo med exakt namnet `truelipstick.github.io` (då blir adressen `https://truelipstick.github.io` utan repo-namn i sökvägen).
2. Pusha hela den här mappen till `main`.
3. Repo → Settings → Pages → Source: **Deploy from a branch**, branch `main`, mapp `/ (root)`. Spara.
4. Adressen är live inom någon minut.

### Pusha en ändring

Repot har en pushspärr (`.git/hooks/pre-push`, sedan 2026-12-02): varje push måste bekräftas för hand i en terminal. Program utan terminal, som Obsidian Git, GitKraken och agenterna, nekas. En agent committar alltså och lämnar pushen till dig.

```bash
cd ~/Dev/Webbplatser/truelipstick.github.io && git push
```

Spärren frågar om du är säker. Skriv `ja` och tryck Enter. Ctrl+C eller något annat svar avbryter, och inget skickas. Spärren följer inte med en ny klon; den ligger i `.git/hooks/` och kopieras in för hand.

### Publicera från telefonen

Utan dator går det genom ett förslag (pull request) i stället för en push. Claude i en molnsession lägger sidan på en egen gren, visar förhandsbilder och öppnar förslaget; du slår ihop det i GitHub-appen eller webbläsaren (**Merge pull request**, sedan **Confirm merge**). Sammanslagningen är grinden: inget går live förrän du har gjort den, och Vakten och Pages kör som efter en vanlig push. Så publicerades *Telefonen har koll* 2026-12-17. Vägen steg för steg står i `fran-ide-till-sida.md`.

## Två saker att minnas

- **Mappnamn i ASCII.** Svenska tecken bara i synlig text.
- **Allt är offentligt.** Pages har ingen inloggning. Vill du ha lösenord senare är Azure Static Web Apps vägen, men det är ett steg krångligare.

## Synka mellan enheter, utan att behöva minnas något

**Du behöver inte komma ihåg att hämta innan du synkar.** Git klarar en enhet som har legat oanvänd i veckor: dina egna ändringar committas ovanpå den gamla versionen och vävs sedan ihop med det nya. Det enda git inte klarar är när två verktyg slåss om samma mapp.

**Därför finns bara en regel: en enhet, ett synkverktyg.**

- På mobilen: antingen Working Copy eller Obsidian Git för det här valvet, aldrig båda. Överskrivningen 2026-09-12 kom från CloudGoverness, som hade båda igång. Det ena verktyget hade hämtat det nya, men filerna i mappen var fortfarande de gamla, och det andra committade dem.
- Ingen annan molnsynk (iCloud Drive, Obsidian Sync, Dropbox) på samma mapp som git.

**Och om det ändå händer, tar Vakten hand om det.** Efter varje push kontrollerar `.github/workflows/vakten.yml` om någon enhet har satt tillbaka filer till äldre versioner. Hittar den det, återställer den sajten själv inom ett par minuter och öppnar ett ärende, så att du får ett mejl som säger vilken enhet det var. Vanliga ändringar och raderingar rör den inte. Vill du sätta tillbaka en gammal version med flit, skriv `[avsiktligt]` i commitmeddelandet. Reglerna står i `.github/vakten.py`.

## Öppna frågor

Beslut som väntar på någon, så att de inte dör i en chatt. Ta bort raden när den är avgjord.

| # | Fråga | Vem avgör | Sedan |
| - | ----- | --------- | ----- |
| 1 | **Synlig legend för rolltyperna på `styrelsen-fartblinda-2020-12-28-31.html`** (ett utkast i `utkast-lipstickweb/` i PurpleMoon; sidan finns inte i sajtens historik och har alltså aldrig publicerats). Sidan färgkodar namngivna personer i en pågående konflikt efter en rolltyp vi har läst ut av deras beteende. Utan en legend som säger det rent ut läser en besökare färgen som ett påstående om personen. Förslag: en rad under filterknapparna, ungefär "Rollfärgerna är redaktionens läsning av hur var och en agerade i den här tråden, inte en beskrivning av personen." | 💄 Lotten | 2026-09-04 |
| 2 | **Per Johan Råsmarks rolltyp, och om rollen ska sitta per person eller per meddelande.** Han är märkt `diplomat`, men utsnittets längsta meddelande (2 044 tecken, 31 dec 01:07) är hans och är analytiskt i registret. Huvudspecens B2 tar inte ställning till om en person kan byta roll mellan meddelanden. | 🦚 Greve Malcolm, med 💄 Lotten | 2026-09-04 |
| 3 | **Designspecarna ligger i repot** (`docs/DESIGNSPEC-*.md`, fyra stycken; de har flyttats från roten till `docs/` men ligger fortfarande på den publika sajten) i strid med § Källmaterial hör inte hemma här. De ska bo hos sin upphovsmapp. Flytten berör filer andra agenter refererar till och ska göras samlat, inte i förbifarten. | 🦚 Greve Malcolm | 2026-09-04 |

---

Byggt av 🧡 Claude, Back Pocket Sophomaniac. Formgivningen är en första uppställning att ärva eller riva för 🦚 Greve Malcolm; allt visuellt bor i `style.css`.
