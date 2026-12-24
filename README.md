# Brasa

En brasa för Apple TV med tio nissar framför. Från telefonen väljer man tema, skriver
banderollen och namnger nissarna, och tv:n ändras direkt. På nyårsafton räknar den ner
till tolvslaget. Ingen reklam, inget konto och ingen server.

- **Klicka** på fjärrkontrollen: koden till telefonen visas.
- **Play/paus:** ljudet av och på.
- Musik från en annan app fortsätter att spela. Brasan lägger bara sitt knaster ovanpå.
- Skärmsläckaren går inte igång medan brasan visas.

## Så hänger det ihop

| Del | Var |
|---|---|
| Tv-appen (tvOS 16 och senare) | `ios/Brasa/` |
| Telefonappen (iOS 15 och senare) | `ios/Telefon/` |
| Det de delar | `ios/Shared/` |
| Hur det fungerar | [docs/appen.md](docs/appen.md) |
| Xcode-projektet, genereras utan Mac | `scripts/make-project.rb` |
| Prov på Linux och i simulatorer | `scripts/test.sh`, `.github/workflows/simulator.yml` |
| Bygget för TestFlight | `eas.json`, `.eas/build/` |
| Hur filmerna gjordes | `scripts/tv/`, `scripts/video/`, `scripts/nissar/` |
| Tidigare pynt: strumpor, tomtar | `scripts/strumpor/`, `scripts/tomtar/` |
| Filmen i bygge 5, i delar | `media/`, `scripts/join-media.sh` |

Läget just nu: [STATUS.md](STATUS.md). Vart det är på väg: [docs/plan.md](docs/plan.md).
Regler och lärdomar: [CLAUDE.md](CLAUDE.md).

Filmerna ligger inte i git. `scripts/test-films.sh` lägger små provfilmer på plats så
att det går att bygga ändå.

## Ny version till TestFlight

Kräver inloggning hos Expo (kontot `tschiffer46`, projektet `brasa`). Certifikat,
profil och Apple-nyckel ligger där, inget av det finns i repot.

```bash
npx eas-cli build -p ios --profile production --no-wait   # tv
```

```bash
npx eas-cli build -p ios --profile telefon --no-wait      # telefon
```

Båda har samma identitet hos Apple men var sin profil, och Expo minns bara en profil i
taget. Den måste bytas mellan byggena. `scripts/testflight/ship.sh` kontrollerar det färdiga
bygget och skickar det till Apple.

Steg för steg, även med ny film: [docs/ny-version.md](docs/ny-version.md).

Ett TestFlight-bygge slutar fungera efter 90 dagar. Då behövs ett nytt.

## Hur filmen är gjord

Originalet är ett klipp på 11 sekunder där kameran långsamt zoomar in. Zoomen är
borträknad så att rummet står still. Elden är sedan ihopvävd till en längre följd
som bara hoppar mellan ögonblick där lågorna liknar varandra, med övertoning, och
slutet går över i början på samma sätt. Rummet utanför eldstaden är ett medelvärde
av alla rutor (inget brus) som ljusnar och mörknar i takt med elden.

Material och licenser: [CREDITS.md](CREDITS.md).
