# Brasa

En julbrasa för Apple TV. Ingen reklam, inget konto, inget nät: filmen och ljudet
ligger i appen. Öppna appen, så brinner det tills du stänger den.

- **Klicka** eller tryck **play/paus** på fjärrkontrollen: ljudet av och på (valet sparas).
- Musik från en annan app fortsätter att spela. Brasan lägger bara sitt knaster ovanpå.
- Skärmsläckaren går inte igång medan brasan visas.

## Så hänger det ihop

| Del | Var |
|---|---|
| Appen (SwiftUI, tvOS 16 och senare) | `ios/Brasa/` |
| Xcode-projektet, genereras utan Mac | `scripts/make-project.rb` |
| Ikon och toppbild, ritas ur en bildruta | `scripts/make-assets.py` |
| 4K-filmen i delar (GitHubs gräns är 100 MB), sätts ihop vid bygget | `media/`, `scripts/join-media.sh` |
| Så gjordes filmen | `scripts/video/` |
| Julstrumporna med namn (ingår inte i filmen här) | `scripts/strumpor/` |
| Tomtarna med namn på luvorna (ingår inte i filmen här) | `scripts/tomtar/` |
| Banderollen och de tio nissarna (ingår inte i filmen här) | `scripts/nissar/` |
| Vänta på bygget, kontrollera filmen, skicka till Apple | `scripts/testflight/ship.sh` |
| Bygget för TestFlight | `eas.json`, `.eas/build/brasa-tvos.yml` |
| Provkörning i simulator med skärmbilder | `.github/workflows/simulator.yml` |

Läget just nu: [STATUS.md](STATUS.md). Vart det är på väg: [docs/plan.md](docs/plan.md).
Regler och lärdomar: [CLAUDE.md](CLAUDE.md).

Kör `scripts/join-media.sh` före `make-project.rb` eller Xcode, annars saknas 4K-filmen.

Appen har `brasa-4k.mp4` (HEVC, 10 bitar) för Apple TV 4K och `brasa-1080.mp4`
(H.264) för Apple TV HD och 1080p-tv. Den väljer själv.

## Ny version till TestFlight

Kräver inloggning hos Expo (kontot `tschiffer46`, projektet `brasa`). Certifikat,
profil och Apple-nyckel ligger där, inget av det finns i repot.

```bash
npx eas-cli build -p ios --profile production --auto-submit
```

Steg för steg, även med ny film: [docs/ny-version.md](docs/ny-version.md).

Ett TestFlight-bygge slutar fungera efter 90 dagar. Då behövs ett nytt.

## Hur filmen är gjord

Originalet är ett klipp på 11 sekunder där kameran långsamt zoomar in. Zoomen är
borträknad så att rummet står still. Elden är sedan ihopvävd till en längre följd
som bara hoppar mellan ögonblick där lågorna liknar varandra, med övertoning, och
slutet går över i början på samma sätt. Rummet utanför eldstaden är ett medelvärde
av alla rutor (inget brus) som ljusnar och mörknar i takt med elden.

Material och licenser: [CREDITS.md](CREDITS.md).
