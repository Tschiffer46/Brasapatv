# Tomtarna

Fem stickade tomtar framför brasan, renderade i Blender och inlagda i filmen ruta
för ruta, ovanpå strumporna. Namnen läses ur `tomtar.txt` (ett per rad, från vänster
till höger). Den filen ligger i `.gitignore` eftersom repot är publikt, och filmen i
repot är den **utan** strumpor och tomtar.

| Steg | Skript |
|---|---|
| Luvor, brätten med namn och tröjor som texturer | `tomtetex.py` (läser `../strumpor/textures.py`) |
| Gemensamma hjälpfunktioner ur strumpornas scen till `kit.py` | `make-kit.py` |
| En tomte i taget i 3D, en bild per ljuskälla och rörlig del | `gnome.py i=0..4 out=gnf` (paketet `bpy`) |
| Skugga på hällen, ljus och lager i en ruta | `gput.py` |
| Rörelserna: vinkar, hoppar, grillar, nickar till, dinglar med benen | `tomtar.py` |
| Hela filmen i fyra delar | `render3.py` |

Alla rörelser börjar och slutar inne i loopen, eller upprepas ett helt antal gånger i
den. Annars syns ett hopp där filmen börjar om.

Skripten bygger på mellanfilerna från `../video` och `../strumpor` och kördes i samma
tillfälliga mapp.
