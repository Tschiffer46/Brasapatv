# Göra en ny version

## Byta namn eller text

Allt på bilden är inbakat i filmen. Ett ändrat namn kräver alltså en ny film.

1. Skriv namnen i `nissar.txt` och texten i `banderoll.txt`.
2. Kör `nissetex.py` och `banntex.py`. **Titta på texturerna** och läs varje namn bokstav för bokstav.
3. `banner.py 100 24 bnf` för banderollen.
4. `need.py a` och `rend.sh a` för nissarna. Ändra i `choreo.py` först om hyssen ska bli andra.
5. `nissar.py full 14.4` ger en hel ruta, `nissar.py strip 7 14.4 29` en remsa att granska. Titta innan hela filmen körs.
6. `queue4.sh a`, `finish4.sh a`, `check4.py r4/a 1`.

Tider på en dator med fyra kärnor och 16 GB minne: ungefär 1,8 sekunder per ställning
och en knapp halvtimme för filmens fyra delar.

## Skicka till TestFlight

1. Lägg filmerna i `ios/Brasa/` som `brasa-4k.mp4` och `brasa-1080.mp4`.
2. Dela 4K-filmen, eftersom GitHub säger nej till filer över 100 MB, och skriv ny kontrollsumma:

   ```bash
   rm media/brasa-4k.mp4.part*
   split -b 48000000 -d -a1 ios/Brasa/brasa-4k.mp4 media/brasa-4k.mp4.part
   sha256sum ios/Brasa/brasa-4k.mp4 > media/brasa-4k.sha256
   ```

3. Bygg. Byggnumret räknas upp av sig självt.

   ```bash
   EAS_NO_VCS=1 npx eas-cli build -p ios --profile production --non-interactive --no-wait
   ```

4. Skicka. Skriptet väntar på bygget, kontrollerar att rätt film ligger i appen och lämnar den till Apple.

   ```bash
   scripts/testflight/ship.sh <byggets id> <mappen med filmerna>
   ```

5. Apple brukar vara klart inom en kvart. Sedan syns *Uppdatera* i TestFlight på tv:n.

En film med riktiga namn görs i en kopia av repot som inte pushas.
