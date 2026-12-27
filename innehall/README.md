# Årets händelser i Tevebrate

Appen Tevebrate visar på nyårsfesten en tavla med det som hänt under året. Listorna ligger här, en för
varje språk. När de ändras på grenen `main` får tv:n och telefonen dem inom ungefär tjugo minuter, utan en
ny version av appen.

| Del | Vad | Vem ändrar |
|---|---|---|
| [`handelser/`](handelser) | Fakta, en fil för varje land: månad, sort, figur, källa och foto. `varlden.json` är det som angår alla, `norden.json` det som angår de fyra länderna | Du, eller en agent |
| [`ord/`](ord) | Rubrik och text, en fil för varje språk | Du, eller en agent |
| [`platser.json`](platser.json) | Länder och deras delar, med namn på alla språk och orter så att *Använd min plats* hittar rätt | Sällan |
| [`v2/`](v2) | Det färdiga, som apparna hämtar, och fotona | Bara `bygg.py` |

En händelse finns bara på de språk där den har en text. Därför kan ett språk växa för sig, och en
händelse som inte är översatt lämnar inget hål.

## Låta en agent skriva

[`UPPDRAG.md`](UPPDRAG.md) har färdiga uppdrag att klistra in. Reglerna står i
[`CLAUDE.md`](../CLAUDE.md), som agenten läser själv. En agent per land kan arbeta samtidigt utan att
störa de andra: var och en har sitt lands fil i `handelser/` och sitt språks fil i `ord/`.

Agenten lämnar en pull request. **Inget syns på någons tv förrän den är sammanslagen med `main`.**

## Ändra något själv

1. Öppna språkets fil i `ord/`, tryck på pennan och ändra texten.
2. Kör `python3 bygg.py`, eller be en agent göra det. Det kontrollerar allt och skriver `v2/`.

Skriptet höjer listans nummer av sig självt, och ingen tv tar emot en lista med samma eller lägre nummer än den
den har. Är något fel säger det vad, och skriver inget. Samma kontroll körs under *Actions*. En trasig lista
stör ändå ingen: apparna behåller den de har.

## Det som apparna räknar med

- Adressen `innehall/v2/<språk>.json` på grenen `main`, i ett publikt repo som heter Brasapatv. Byter repot namn
  eller görs det privat slutar uppdateringarna att komma.
- Rubriken har högst 36 tecken, texten 280 och överskriften ("Sport i januari") 34.
- Minst tio händelser i listan.
- Bara de språk appen har: `sv`, `en`, `da`, `nb`, `fi`, `es`, `eu`. Ett nytt språk behöver en ny version av
  appen. Ett nytt land behöver det inte.

`handelser.json` och `kontroll.py` här i mappen är den gamla listan, för bygge 13 till 18 av appen. De ändras
inte längre.
