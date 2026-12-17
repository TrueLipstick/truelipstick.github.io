# 💄 Från idé till sida — en rekommenderad resa

Det här är ingen lag. Det är en väg som finns när du vill ha en — ett förslag att luta dig mot från det att en idé dyker upp till att en snygg sida ligger live. Följ den löst, hoppa över steg, vänd på ordningen. Den finns till för att ta bort friktion, inte lägga till den.

För agenterna som läser detta vid sessionsstart: så här ser resan ut som Lotten gärna kan göra, och här är var ni kommer in. När hon är luddig om hur en text ska bli en sida — det här är kartan att erbjuda, inte tvinga på.

## 🌱 Det börjar med en idé

En tanke, en text, ett utdrag ur ett samtal, en tidslinje du vill visa. Den kan komma i vilken form som helst:

- **Som råtext** — något du skrivit, eller vill att en agent hjälper dig forma.
- **Som en halvfärdig `.md`** — text du redan börjat strukturera.
- **Som en halvfärdig `.html`** — en sida du redan börjat bygga.

Alla tre är giltiga ingångar. Det finns ingen "rätt" startpunkt. Resan möter dig där du är.

## 📝 Om du börjar i Markdown

Det bekvämaste sättet att börja från text är en `.md` med ett litet YAML-block överst, mellan två `---`-rader. Inte för att det är obligatoriskt — utan för att det låter en agent veta hur texten ska behandlas utan att du behöver förklara:

```yaml
---
titel: Not i marginalen
slug: not-i-marginalen
typ: vardagsobservationer
datum: 2026-06-15
design: nej
---
```

- `titel:` — rubriken som visas.
- `slug:` — filnamnet, i ASCII, gemener, bindestreck. (Svenska tecken bara i synlig text, aldrig i filnamn.)
- `typ:` — vilken kategori, eller `losa` för en olistad sida.
- `datum:` — ÅÅÅÅ-MM-DD.
- `design:` — `ja` eller `nej`. Det enda fältet som faktiskt styr något: om texten ska ta designspåret.

Saknas blocket är det ingen katastrof — det betyder bara att någon får fråga dig om kategori och slug. Front matter är genvägen som gör att ingen behöver fråga.

## 🎨 Med eller utan formgivning

Här delar sig vägen, och valet är `design`-fältet:

- **Utan formgivning (`design: nej`) — standardspåret.** Texten kläs i den befintliga mallen och paletten. Inget nytt formspråk behövs, och det går snabbt. De allra flesta texter hör hemma här.
- **Med formgivning (`design: ja`) — när texten har visuell ambition.** En tidslinje, en egen layout, en bärande bild. Då kommer 🦚 Greve Malcolm in och skriver en kort formgivningsspec först: vilken mall, vilka tokens, eventuell accent inom paletten. Bara då. Specen är hans hela leverans; han rör inte sidan själv, utan någon annan bygger efter den. Designspåret är för texter som *behöver* det, inte en uppgradering man tar för säkerhets skull.

Är du osäker — välj `nej`. Det går alltid att lyfta en text till designspåret senare om den visar sig vilja ha mer.

## 🔧 Från underlag till sida

När underlaget finns — `.md` eller halvfärdig `.html` — blir det en färdig sida. I praktiken brukar det se ut så här, men det är ett *typiskt* förlopp, inte en rollindelning hugget i sten:

- En `.md` **renderas till `.html`** och brödtexten lindas in i sidmallen med `style.css`. Output är vanlig statisk HTML som committas som en helt vanlig fil. 🐡 Futaba gör oftast det här jobbet.
- En halvfärdig `.html` **putsas färdig** mot samma mall och tokens.
- Sidan **placeras i rätt mapp** och länkas in från kategorisidan, med en rad under rubriken som säger vad inlägget är (README § Lägg till ett inlägg, steg 3) — eller lämnas olänkad om det är en `losa`-sida. 🛰️ Kepler äger repo, commits och Pages-publicering, så det här landar oftast hos henne.
- Sidan **får sin förhandsbild**, kortet som syns när länken delas. `og/bygg.py` ritar det ur rubriken och datumet i kategorilistan och skriver taggarna i sidan (README § Lägg till ett inlägg, steg 4). En `losa`-sida får inget kort.
- 🦞 Velvet håller ihop det hela när flera steg är inblandade, så inget tappas mellan händerna.

Vem som gör vad är mindre viktigt än att det blir gjort. Om du själv vill skriva HTML direkt och hoppa över renderingen — gör det. Vägen är till för dig, inte tvärtom.

## ✅ Det som alltid ska med

Två steg ur listan ovan är inte valfria för ett listat inlägg, hur vägen dit än har sett ut. De glöms lätt, och det märks först när någon delar länken.

1. **Raden under rubriken i kategorilistan.** Datum, rubrik och en mening om vad inlägget är, överst i kategorins `index.html` (README § Lägg till ett inlägg, steg 3). Raden syns för varje besökare i listan, och den blir underraden på förhandsbilden.
2. **Förhandsbilden och miniatyren vid delning.** Inläggets eget kort i `og/`, ritat av `og/bygg.py`, och Open Graph-taggarna i sidan (steg 4). Kortet är bilden som syns när länken delas, och dess mittkvadrat är miniatyren i appar som visar en kvadratisk tumnagel. Ändras raden under rubriken efteråt ska kortet ritas om.

En `losa`-sida har varken listrad eller kort; där gäller i stället `noindex`.

## 🔒 Den gyllene regeln (den här är inte mjuk)

En sak är inte ett förslag. Allt formspråk, färger och typsnitt, bor i `style.css`: mörkt läge på `:root`, för det är vad alla besökare möter först, och ljust läge under `:root[data-theme="light"]`. Varje sida laddar `tema.js` i `<head>`, och det är det som minns besökarens val och lägger in knappen som byter till ljust. Hårdkoda **aldrig** en färg eller ett typsnitt i en enskild sida; använd alltid en token. Varje sida ska fungera i både mörkt och ljust läge, och i både mobil- och datorvy. Det är krav, för annars går sidan sönder i ett av lägena utan att någon märker det förrän det är för sent.

Det är den enda hårda regeln i hela resan. Resten är väg.

## 👁️ Den enda grinden

Innan något publiceras: du ser förhandsvisningen och säger ja. Inget pushas utan ditt godkännande. Det är inte byråkrati — det är den punkt där resan lämnar dina händer och blir offentlig, och den punkten är din.

**Men grinden går åt båda håll.** Lämna aldrig godkänt arbete ocommittat utan att fråga. När något är klart och du är nöjd ska den som hjälper dig *erbjuda* att committa och pusha allt som hör ihop — inte bara den specifika uppgiften, utan även README, PLAN och annat som uppdaterats i farten. Du säger ja eller nej; men frågan ska alltid komma. Annars blir godkänt arbete liggande lokalt och dammar i ett hörn, vilket är raka motsatsen till vad den här sidan finns för.

## 🚀 Och så är den live

Push till `main`. Pages serverar från `main`, mappen `/ (root)`, och adressen `https://truelipstick.github.io` är uppdaterad inom någon minut.

Pushen gör du själv, i en terminal. Repot har en pushspärr som frågar om du är säker (skriv `ja`) och som nekar program och agenter utan terminal. Det är grinden ovan, i maskinform: den som hjälper dig committar och ber dig pusha.

## 📱 Från telefonen

Du behöver inte datorn. Med 🧡 Claude i en molnsession (claude.ai eller Claude-appen) går hela resan från idé till live från soffan, och grinden är densamma: inget blir offentligt förrän du har tryckt. Så publicerades *Telefonen har koll* 2026-12-17.

1. **Berätta vad som ska upp**, gärna med texten inklistrad. Claude kopplar in sajtens repo till sessionen och bygger sidan efter samma regler som här ovan, med listraden och förhandsbilden.
2. **Titta på förhandsbilderna** som Claude skickar: sidan i mobilvy i mörkt och ljust läge, och kortet som syns när länken delas. Be om ändringar tills du är nöjd.
3. **Öppna förslaget.** Claude lägger sidan på en egen gren och ger dig en länk till ett förslag (pull request) på GitHub. Öppna den i GitHub-appen eller webbläsaren, inloggad som TrueLipstick.
4. **Tryck Merge pull request, sedan Confirm merge.** Det är din sammanslagning som publicerar. Står förslaget som utkast, tryck först Ready for review, eller be Claude göra det.
5. **Vänta en minut eller två.** Vakten och Pages kör som efter en vanlig push, och sidan ligger live. Claude når inte den publicerade sajten från molnet, så den sista titten är din.

Pushspärren ligger bara på datorn och berörs inte: Claude pushar aldrig till `main`, bara till sin egen gren.

## 🧭 Småsaker värda att minnas

- **ASCII i fil- och mappnamn.** Svenska tecken bara i synlig text.
- **En rad per stycke i `.md`.** Ingen hårdbrytning mitt i en mening — renderare hanterar ensamma radbrytningar olika.
- **Olistat är inte privat.** En `losa`-sida får `noindex` och hålls ur sökresultaten, men vem som helst med länken når den ändå. Slumpslugen i filnamnet är det som gör URL:en svår att gissa, inte att den är olänkad.

---

> *🐦‍⬛ Hugin — en väg att gå, inte en lag att lyda. Bygget självt står i `README.md`; det här är bara hur man rör sig genom det.*
> *Ursprungligt råmaterial av 🧡 Claude, Back Pocket Sophomaniac.*
