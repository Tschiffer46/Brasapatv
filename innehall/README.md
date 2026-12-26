# Årets händelser i Tevebrate

Här finns två listor. **[`v2/`](v2)** är den som gäller från bygge 19 av appen: längre texter, foton, och
svenska, spanska och baskiska. Den byggs av ett skript ur appens eget repo och ändras inte för hand här.
[`handelser.json`](handelser.json) läses av bygge 13 till 18 och ligger kvar för dem. Resten av sidan
handlar om den.

Appen Tevebrate visar årets händelser på en tavla under nyårsfesten. Texterna ligger i
**[`handelser.json`](handelser.json)**. Ändras filen här får tv:n och telefonen den nya listan
inom ungefär tjugo minuter, utan en ny version av appen.

Apparna läser filen på just den här adressen, från grenen `main`. Byter repot namn eller görs
det privat slutar uppdateringarna att komma, och apparna fortsätter med den lista de har.

## Ändra något

1. Öppna [`handelser.json`](handelser.json) och tryck på pennan.
2. Ändra texten, eller kopiera en hel rad och skriv om den.
3. **Höj `version` högst upp med ett.** Annars tar ingen tv emot listan.
4. Tryck på *Commit changes*.

Under *Actions* syns efter någon minut om allt stämmer. Är något fel står det vilken rad det
gäller. En trasig lista stör ingen: apparna fortsätter med den de har.

## En händelse

```json
{"month": 7, "kind": "Bohuslän", "region": "vast", "figure": "solglas", "title": "Soligast i Sverige", "text": "Nordkoster vann …", "source": "svt.se/nyheter/lokalt/vast"}
```

| Fält | Vad |
|---|---|
| `month` | 1 till 12. Raderna ligger i månadsordning |
| `kind` | Läses ihop med månaden: "Sport i februari". Högst 20 tecken |
| `region` | Bara för det som mest rör en landsdel, annars utelämnas det |
| `figure` | Bilden bredvid texten. Namnen står överst i [`kontroll.py`](kontroll.py). En okänd blir en stjärna |
| `title` | Högst 34 tecken |
| `text` | Högst 150 tecken, med punkt |
| `source` | Var det är kontrollerat. Visas inte i appen |

Landsdelar: `skane`, `smaland`, `gotland`, `vast`, `ost`, `stockholm`, `malardalen`, `varmland`,
`dalarna`, `mitt`, `norr`.

`memorial` är de som lämnat oss under året, i den ordning de gick bort.

## Så skriver vi

- Allt är kontrollerat mot en säker källa, helst två.
- Texterna är våra egna, inte avskrivna.
- Krig, olyckor och brott är utelämnade med flit. Det är en fest.
- Minnena säger vad någon gjorde i livet, inget om hur de dog.
- Listan är öppen för alla att läsa, så inga privatpersoner.

`python3 kontroll.py` gör samma kontroll på en egen dator.
