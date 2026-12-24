# Plan: från julbrasa till app för tv och telefon

Skriven 24 december 2026.

## Först: en enkel version till nyårsafton

| Med | Inte med |
|---|---|
| Tv-app som visar scenen | AI |
| iPhone-app: välj tema, skriv banderollen, namnge nissarna | Egna bilder |
| Ändringen syns på tv:n direkt | Konton och köp |

Nissarna renderas i förväg **utan** namn, och tv:n skriver dit namnen. Då blir de lika
fina som i filmen, och det svåraste i planen (att rita allt i realtid) kan vänta.

Beslutat 24 december:

| Fråga | Svar |
|---|---|
| Vem ska ha den? | Jag och vänner, via TestFlight |
| Teman | Jul och nyår vid samma brasa, med nedräkning till tolvslaget |
| Nät | Telefon och tv på samma wifi, ingen server |
| Modeller | Även äldre: Apple TV från 2015 (tvOS 16), iPhone från 6s (iOS 15) |

Apple granskar appen innan vänner kan bjudas in, och det kan gå långsammare under
helgerna. Den behöver därför skickas in senast den 28 december.

Hur den är byggd: [appen.md](appen.md).

Resten av dokumentet är planen på längre sikt.

Två appar delar samma scenmotor. Telefonen är verkstaden och tv:n är scenen. Det
avgörande steget är att tv:n ritar figurer och banderoll själv. I dag är allt inbakat i
en film, och då kan ingen annan än vi ändra något.

## Så fungerar det

```mermaid
flowchart LR
  tel["Telefonen<br/>tema, text, namn, hyss, egna bilder"] -- scenen --> srv["Server inom EU<br/>parar ihop, sparar, säger till"]
  srv -- ändringen --> tv["Tv:n<br/>spelar bakgrunden, ritar figurer och text"]
  tv -. "QR-kod första gången" .-> tel
  srv <--> ai["AI-tjänst, etapp 4"]
```

Tv:n visar en QR-kod första gången. Telefonen läser den, och sedan hör de ihop. Inget
konto behövs. Vi använder en egen server i stället för iCloud, eftersom tv:n ofta är
inloggad på någon annans Apple-konto än telefonen.

En scen består av tre lager:

1. **Bakgrunden:** en film i 4K utan pynt, hämtas en gång per tema.
2. **Figurerna:** dockor med leder. Hyssen är rörelser som alla figurer kan göra.
3. **Texterna:** skrivs på mössor och banderoll i tv:n.

Scenen blir då en liten textfil plus eventuella bilder. Telefonen visar den med samma kod.

**Största risken** är att garn och eldsken ser enklare ut när tv:n ritar i realtid.
Därför kommer det först. Reservvägen är att figurerna renderas i förväg utan namn, som
i dagens film, och att tv:n bara lägger på texten.

## Teman

| Tema | Bakgrund | Figurer | Hyss |
|---|---|---|---|
| Jul | Brasan | Tomtenissar | Snöbollar, polkagrisstöld, dans |
| Födelsedag | Dukat bord med tårta | Nissar i partyhattar | Blåser ut ljusen, smyger åt sig tårta, konfetti |
| Student | Trädgård med björkris | Figurer i studentmössa | Kastar mössan, sjunger, åker flak |
| Midsommar | Äng med midsommarstång | Figurer med blomsterkrans | Små grodorna, tar sista jordgubben |

## Etapper

| Etapp | Vi bygger | Ska vara sant innan nästa börjar | Mål |
|---|---|---|---|
| 1. Motorn | Tv:n ritar julscenen själv | Lika fin som filmen | |
| 2. Telefonen | iPhone-app, QR-kod och server, tema jul | En ändring syns på tv:n inom 5 sekunder | |
| 3. Teman och butik | Födelsedag, student, midsommar, egna bilder, köp | Två familjer klarar sig själva | Maj 2027 |
| 4. AI | Beskriv festen och få ett förslag, egna bakgrunder | Filtret stoppar det olämpliga | Julen 2027 |

## AI och egna bilder

- **En mening blir en scen.** AI:n väljer bland delar som redan finns, så resultatet går alltid att visa.
- **En idé blir en bakgrund.** En bildmodell målar en stillbild som användaren godkänner först.
- Nyckeln ligger på servern, aldrig i appen.
- En bild på en person skickas inte till AI:n utan ett tydligt ja. Bilder sparas inom EU och raderas med scenen.
- [Apples regler](https://developer.apple.com/app-store/review/guidelines/) kräver filter, rapportering, spärr och kontaktuppgifter i appar där användare skapar innehåll med AI.

## Öppet

- Ett privat repo och ett namn på produkten kommer den 25 december. Till dess byggs den här.
- Köp per tema eller prenumeration? Förslag: köp per tema, och aldrig reklam.
- Eldklippets licens är inte kontrollerad för en app som säljs. Säkrast är att filma en egen eld.
