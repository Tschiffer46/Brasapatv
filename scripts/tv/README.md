# Filmerna utan ord, och spåren till dem

Så här blir en film som tv:n kan skriva namn i. Stegen körs i en arbetsmapp (`$WORK`) med
de renderade rummen från `scripts/video` och `scripts/nissar`; de går inte att köra
direkt härifrån.

| Steg | Skript |
|---|---|
| Mönster till stickningen med tomma mössor: jul och nyår | `blanktex.py`, `nytex.py` |
| Banderollen utan text, och ett rutnät som visar var tyget är | `banntex2.py`, `banner2.py` |
| Koreografin. `half_c` är jublet vid tolvslaget | `choreo.py`, `need.py` |
| Varje nisse i varje pose, med läget för mössans kant | `nisse2.py` (jul), `nisse3.py` (nyår), `rend2.sh` |
| En ruta film, och hur varje ord ligger, belyses och skyms | `tv.py` |
| Hela varv, en fjärdedel i taget | `rendtv.py`, `filmko.sh` |
| Klistra ihop till 4K och 1080p, packa spåret | `klipp.sh`, `track.py` |
| Telefonens stillbilder, och provfilmerna i `tests/film` | `still.py`, `provfilm.py` |
| Samma räknesätt som tv:n, i Python, för att kontrollera ett spår | `paint.py` |
| Titta på färdiga rutor med påhittade namn insydda | `filmtitt.py` |
| Mäta skillnaden mellan rutorna runt en skarv | `fog.py` |

`track.py` skriver det som `ios/Shared/LabelTrack.swift` läser. Ändra dem tillsammans och
kör `scripts/test.sh <spår> <rådata>`.
