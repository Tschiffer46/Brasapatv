# Så fungerar appen

Två appar i samma projekt: `Brasa` på tv:n och `BrasaTelefon` på telefonen. I App Store
Connect är de en app med två plattformar, så en inbjudan i TestFlight räcker för båda.

```mermaid
flowchart LR
  tel["Telefonen<br/>tema, texter, namn"] -- "hemmets wifi, låst med tv:ns kod" --> tv["Tv:n"]
  film["Film utan ord"] --> tv
  spar["Spåret: var varje ord hamnar<br/>och hur det är belyst"] --> tv
  tv --> bild["Bilden på tv:n"]
```

## Orden

Filmen har tomma mössor och en tom banderoll. Till varje film hör ett **spår**
(`.spar`) som för var och en av filmens rutor säger tre saker om varje mössa och om
banderollen: ett rutnät som visar var tyget är, hur elden lyser på det, och vad som är
skymt av händer och näsor. Tv:n ritar texten som broderi och lägger den på med samma
räknesätt som när filmen gjordes. Mot en film med inbakade namn skiljer det i snitt
fyra steg av 255.

| Del | Var |
|---|---|
| Vad telefonen bestämmer, och tvätten av det som kommer över nätet | `ios/Shared/Show.swift` |
| Vad som visas vid en viss tidpunkt, nedräkningen | `ios/Shared/Midnight.swift` |
| Läser spåret | `ios/Shared/LabelTrack.swift` |
| Broderar en text | `ios/Shared/LabelPainter.swift` |
| Ritar film och ord, samma på tv och telefon | `ios/Shared/StageRenderer.swift`, `Stage.metal` |
| Förbindelsen | `ios/Shared/Link.swift`, `ios/Brasa/LinkServer.swift`, `ios/Telefon/LinkClient.swift` |

## Förbindelsen

Tv:n syns på det egna nätet under sitt eget namn. Telefonen hittar den själv, och
användaren skriver koden på fyra siffror som tv:n visar. Tv:n ställer
en fråga som bara den som kan koden kan svara rätt på; själva koden skickas aldrig. Vid
fel svar säger tv:n det och inget mer. Efter tio fel på en minut
släpper tv:n inte in någon förrän minuten har gått.

Ingen server är inblandad och inget lämnar hemmet. Fyra siffror räcker mot en granne på
samma nät, men inte mot någon som spelar in trafiken och räknar i lugn och ro. Det som
står på spel är texten på en banderoll. Innan appen får egna bilder behövs en längre
nyckel.

Tv:n sparar det senaste. Den behöver inte telefonen för att visa brasan eller räkna ner.

## Tolvslaget

Temat nyår har tre filmer: nissarna i partyhattar och, vid midnatt, en där de jublar.

| När | Vad som syns |
|---|---|
| Nyårsafton | Den egna texten, och tid kvar i tio sekunder varje halvminut |
| Sista minuten | "42 sekunder kvar" |
| Sista tio | Stora siffror |
| Tolv | Jubel, fyrverkeri och konfetti i fem minuter, texten för efter tolvslaget |
| Första veckan i januari | Texten för efter tolvslaget |

Tv:ns egen klocka bestämmer. Knappen *Prova tolvslaget* i telefonen spelar upp alltihop
på en minut, så att det går att se före kvällen då det gäller.

## Filmerna

| Fil | Till |
|---|---|
| `jul-4k.mp4`, `nyar-4k.mp4`, `jubel-4k.mp4` | Apple TV 4K (HEVC, tio bitar) |
| `…-1080.mp4` | Apple TV HD och tv i 1080p (H.264) |
| `jul.spar`, `nyar.spar`, `jubel.spar` | Orden |

De ska ligga i `ios/Film/` och är för stora för git. Små provfilmer på två sekunder finns
i `tests/film`; `scripts/test-films.sh` lägger dem på plats, och `scripts/check-films.sh`
stoppar ett riktigt bygge som råkat få dem.

## Prova utan Mac

- `scripts/test.sh` kör logiken på Linux: varje sekund av nyårsafton, trasiga
  meddelanden, trasiga spår.
- Jobbet *Simulator* på GitHub bygger båda apparna, startar en tv och en telefon i
  simulatorer, låter telefonen ansluta med fel och rätt kod och sparar skärmbilder.
