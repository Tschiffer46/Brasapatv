# Julstrumporna

Stickade strumpor med namn, renderade i Blender och inlagda i filmen ruta för ruta.
Filmen i det här repot är den **utan** strumpor. Namnen finns inte här eftersom
repot är publikt: de läses ur `names.txt`, ett namn per rad i den ordning de ska
hänga, och den filen ligger i `.gitignore`.

| Steg | Skript |
|---|---|
| Mönster, garn och broderade namn som texturer | `textures.py` |
| Strumporna i 3D på spiselkanten, en bild per ljuskälla (rum och eld) | `scene.py` (paketet `bpy`) |
| Blenders bilder till numpy (OpenCV-paketet läser inte EXR) | `exr2npy.py` |
| Skugga, ljus och lågornas sken över kanten i en ruta | `look.py` |
| Samma sak för varje ruta, där skenet följer lågorna bakom strumpan | `stock.py` |
| Hela filmen i fyra delar | `render2.py` |

Skripten bygger på mellanfilerna från `../video` och kördes i samma tillfälliga
mapp. Antalet strumpor är tio (`n` i `scene.py`), och mönstren står i listan `D`
i `textures.py`. Typsnittet är Pacifico (SIL Open Font License).
