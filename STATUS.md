# Läget

Uppdaterad 25 december 2026.

Appen är ute för intern test i TestFlight. Den är inte släppt i App Store.

| Bygge | Vad som är nytt | Läge |
|---|---|---|
| 5 | Brasan i 4K med ljud | Ersatt |
| 6 | Julstrumpor med namn | Ersatt |
| 7 | Fem tomtar framför strumporna | Ersatt, går ut 23 mars 2027 |
| 8 | Banderoll och tio nissar i stället för strumporna | Ersatt, går ut 24 mars 2027 |
| 9 | Ett andra varv med nya hyss, 163 sekunder i stället för 82 | Ersatt, går att välja under tidigare versioner till 24 mars 2027 |
| 11 (tv) | Jul och nyår utan inbakade namn, styrs från telefonen, nedräkning till tolvslaget | **Ute för intern test** |
| 12 (iPhone) | Första telefonappen: tema, banderoll, namn och Prova tolvslaget | **Ute för intern test** |

Filmerna i bygge 6 till 9 har namn på privatpersoner och finns därför inte här. Filmen
i repot är brasan utan pynt, samma som i bygge 5.

## Kontrollerat i bygge 9

- 3922 rutor av 3922. Hoppet där loopen börjar om är 2,78, att jämföra med 2,72 mellan två vanliga rutor. Skarven mellan varven är också 2,78.
- Båda filmerna i det färdiga bygget är desamma som de som räknades ut.
- Bilder ur varje scen är granskade för hand. Hela filmen är inte sedd i realtid på en tv.

## Kontrollerat i nyårsversionen (tv och iPhone)

- Förbindelsen, på en Mac i GitHub Actions: rätt kod, fel kod (besked på 0,1 sekunder),
  ändringar åt båda hållen, tv:n stängs och kommer tillbaka, tio fel på en minut.
- Nedräkningen, sekund för sekund genom hela nyårsafton.
- Texten på mössorna mot kvällens film: i snitt 3,7 av 255 i skillnad.
- Båda apparna tillsammans i simulator: första start, ihopkoppling, byte till nyår, fel
  kod, nedräkning, tolvslag och tillbaka. På Apple TV 4K med iPhone 16 (system 18) och på
  Apple TV HD från 2015 med iPhone 8 (system 16).
- De tre filmerna utan namn: rutor ur varje fjärdedel, skarven där de börjar om och
  appens läsning av textspåret, ruta för ruta. Jul och nyår är 163 sekunder, jublet 82.
  Tillsammans 1,1 GB. De ligger inte i git.

Tv-appen låg på hemskärmen efter en omstart i två körningar av tre. Provfilmerna är två
sekunder långa och blev tjugotusen bitar i spelaren. Med högst sexhundra bitar har det
inte hänt igen, men någon annan bekräftelse på orsaken finns inte.

Inte kontrollerat än: en riktig Apple TV, en riktig iPhone, iOS 15 och hela filmerna
inne i appen.

## Närmast

1. En enkel tv-app och iPhone-app till nyårsafton, se [docs/appen.md](docs/appen.md).
   Bygge 11 (Apple TV) och 12 (iPhone) är ute för intern test. Vännerna får dem efter
   Apples granskning, som ska beställas senast den 28 december.
2. Namn på produkten och ett privat repo, 25 december.
3. Kontrollera eldklippets licens innan något säljs.
