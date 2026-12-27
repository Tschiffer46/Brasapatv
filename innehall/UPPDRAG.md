# Uppdrag till en nyhetsagent

Så här startar du en agent från telefonen:

1. Öppna **claude.ai/code** och starta en ny session.
2. Välj repot **Tschiffer46/Brasapatv**, och en miljö med full nätverksåtkomst. Med begränsat nätverk kan agenten varken
   läsa källorna eller hämta foton.
3. Klistra in ett av uppdragen nedan.
4. När agenten är klar finns en pull request. Läs igenom den och slå ihop den, så är nyheterna på tavlan
   inom ungefär tjugo minuter.

Flera kan köra samtidigt, en för varje land. Samma uppdrag går att ge igen: agenten bygger vidare på det som
redan står.

## Ett land

Byt ut land och språk: Danmark och `da`, Norge och `nb`, Finland och `fi`.

> Skriv årets händelser för **Norge**, på norska (`nb`), till nyårstavlan i Tevebrate. Följ CLAUDE.md. Målet är
> minst 30 händelser och 5 minnen från Norge, med något i varje månad och något från varje del av landet, och
> med foto där det finns ett med fri licens. Börja med de största och de roligaste, och lämna en pull request
> så snart de första tio är klara. Fortsätt sedan i samma pull request.

## Ett engelsktalande land

Engelskan börjar med det som angår hela världen. När ett land har fått fem egna händelser går det att välja i
telefonen. Storbritannien är `gb`, Irland `ie` och USA `us`.

> Skriv årets händelser för **Storbritannien**, på engelska (`en`), till nyårstavlan i Tevebrate. Följ CLAUDE.md.
> Målet är minst 30 händelser och 5 minnen, med något i varje månad och något från England, Skottland, Wales och
> Nordirland. Lämna en pull request så snart de första tio är klara, och fortsätt i den.

## Mer från hela världen

> Lägg till fler händelser från hela världen i `handelser/varlden.json` till nyårstavlan i Tevebrate, med ord på
> alla sju språken. Följ CLAUDE.md. Tio till räcker, helst från världsdelar och ämnen som saknas i listan i dag.

## De sista dagarna

> Gå igenom vad som hänt sedan den senaste händelsen i december, för alla länder som finns i `handelser/`. Lägg till det
> som hör hemma på nyårstavlan i Tevebrate, och rätta det som har hunnit bli fel. Följ CLAUDE.md.

## Läsa igenom

> Läs igenom `ord/fi.json` som en van redaktör med finska som modersmål. Rätta det som låter översatt, och stavning
> och böjning. Ändra inga fakta. Följ CLAUDE.md.
