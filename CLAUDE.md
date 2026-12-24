# Att arbeta i det här repot

En brasa för Apple TV: en film i 4K som går runt hela kvällen, och två ljud. En
iPhone-app väljer tema och skriver namnen. Läs [STATUS.md](STATUS.md) för läget,
[docs/appen.md](docs/appen.md) för hur apparna är byggda, [docs/ny-version.md](docs/ny-version.md) för hur en
ny version görs och [docs/plan.md](docs/plan.md) för vart det är på väg.

Thomas äger appen. Han har ingen lokal klon och arbetar från telefonen, så allt som
kräver en dator görs i molnet. Dokument och commits är på svenska, kod och kommentarer
på engelska.

## Regler

- **Repot är publikt.** Inga namn på personer, ingen banderolltext och ingen film med
  namn, varken i filer, commits eller PR-texter. `nissar.txt`, `banderoll.txt`,
  `tomtar.txt` och `names.txt` ligger i `.gitignore`.
- **Apparna pratar bara med varandra, på det egna nätet.** Ingen server, inga konton,
  ingen reklam, ingen statistik.
- **Inga hemligheter här.** Certifikat och Apple-nyckel ligger hos Expo.
- **Titta på bilden.** En film kan klara alla mätningar och ändå se fel ut. Granska
  rutor ur varje scen innan hela filmen körs, och skarven efteråt.
- **Kontrollera filmen i det färdiga bygget**, inte bara i mappen. `ship.sh` gör det.

## Sådant som har ställt till det

- **Fler än två filmdelar samtidigt tar slut på minnet.** Fyra åt gången på 16 GB
  dödade ffmpeg mitt i. Kör två.
- **Filer över 100 MB nekas av GitHub.** Därför ligger 4K-filmen i delar i `media/`.
- **Skarven i loopen.** Alla rörelser måste sluta där de börjar. `choreo.py a`
  stoppar om någon nisse inte gör det. Eldens sista ruta tonas över i den första.
- **Bygget läser den lokala mappen.** Med `EAS_NO_VCS=1` skickas det som ligger där,
  även sådant som inte är committat.
- **Skärmsläckaren.** Systemet nollställer spärren när appen lämnas, så den sätts om
  varje gång appen blir aktiv.
- **En nisse är bredare än avståndet till grannen känns.** Brättet är 181 punkter och
  avståndet 214. Ett steg inåt vid en handskakning räckte för att täcka ett namn.
- **Händer försvinner bakom brättet** om de inte är minst 1,4 enheter ut från kroppen.
- **TestFlight slutar fungera efter 90 dagar.** Då behövs ett nytt bygge.
- **Fel kod som nyckel i TLS ger tystnad på telefonen.** Nätverkslagret försöker om i
  det oändliga utan att säga varför. Därför frågar tv:n efter koden med ett eget
  meddelande (`Link.swift`), och `scripts/test-link.sh` provar det.
- **Ett grönt simulatorprov kan ha tittat på hemskärmen.** Provet måste kontrollera att
  appen lever, och någon måste titta på bilderna.
- **`defaults` ser inte appens inställningar på tvOS.** Läs plistfilen i stället.
- **En skriptfil med samma namn som en modul skymmer den.** `tool/look.py` stoppade
  hela filmen.
