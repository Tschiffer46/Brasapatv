# Göra en ny version

Namn och texter skrivs i telefonen, så ett ändrat namn kräver ingen ny film och inget nytt
bygge. En ny version behövs när koden, nissarnas hyss eller filmerna ändras.

## Nya filmer

Se [scripts/tv/README.md](../scripts/tv/README.md). Titta på rutor ur varje fjärdedel med
`filmtitt.py` innan filmen klipps ihop, och på skarvarna efteråt.

De färdiga filmerna ska ligga i `ios/Film/`: `jul`, `nyar` och `jubel`, var och en som
`-4k.mp4`, `-1080.mp4` och `.spar`. De är för stora för git och finns inte i repot.

## Skicka till TestFlight

1. Prova logiken och filmernas spår: `scripts/test.sh`.
2. Vänta tills *Simulator* är grön på GitHub, och titta på bilderna därifrån.
3. Bygg tv-appen och iPhone-appen var för sig. Byggnumret räknas upp av sig självt.

   ```bash
   EAS_NO_VCS=1 npx eas-cli build -p ios --profile production --non-interactive --no-wait
   ```

   ```bash
   EAS_NO_VCS=1 npx eas-cli build -p ios --profile telefon --non-interactive --no-wait
   ```

   Apparna har samma id hos Apple, och Expo använder en signeringsprofil åt gången. Rätt
   profil (tvOS eller iOS) måste därför väljas i Expo före varje bygge.

4. Kontrollera och skicka. Skriptet väntar på bygget, ser att det är rätt app med rätt filmer
   och lämnar det till Apple. Med `--check` sist skickas inget.

   ```bash
   scripts/testflight/ship.sh production <byggets id>
   ```

   ```bash
   scripts/testflight/ship.sh telefon <byggets id>
   ```

5. Apple brukar vara klart inom en kvart. Ägarens egna apparater uppdateras då av sig själva,
   så skicka inte något mitt under en kväll när brasan används.
6. Vännernas grupp kräver Apples granskning. Texterna finns i [testflight.md](testflight.md).

Bygget slutar fungera efter 90 dagar.

## Den första versionen

Bygge 5 till 9 hade namnen inbakade i filmen. De skripten ligger kvar i `scripts/nissar`,
`scripts/tomtar`, `scripts/strumpor` och `scripts/video`.
