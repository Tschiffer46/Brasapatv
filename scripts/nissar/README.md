# Banderollen och nissarna

En stickad banderoll över eldstaden och tio små nissar som gör hyss på hällen. De
ersätter strumporna (`../strumpor`) och de fem tomtarna (`../tomtar`), som är kvar
här för den som vill ha tillbaka dem.

Repot är publikt. Namnen och banderollens text ligger därför i `nissar.txt` (ett namn
per rad, från vänster till höger) och `banderoll.txt`, båda i `.gitignore`. I skripten
heter nissarna `N0` till `N9`, från vänster. `N9` sitter på paketet till höger.

| Steg | Skript |
|---|---|
| Banderollens stickning, text och två bananer i luva | `banntex.py` (läser `../strumpor/textures.py`) |
| Banderollen i 3D med snöre, klämmor och bollar | `banner.py pct spp ut` |
| Luvor, brätten med namn, tröjor och ärmar | `nissetex.py` (läser `../tomtar/tomtetex.py`) |
| Grundställningar: stå, sitta, dingla | `poser.py` |
| **Vem som gör vad och när** | `choreo.py`: `half_a` och `half_b`, ett varv var |
| Vilka ställningar som behövs | `need.py a` (alla) eller `need.py a 7.1 14.4` (bara de sekunderna) |
| En nisse i en ställning, en bild per ställning | `nisse.py`, körs för alla med `rend.sh a` |
| Banderoll, nissar, skuggor, snöbollar och snarkningar i en ruta | `nissar.py` |
| Filmen i fyra delar, två i taget | `queue4.sh a`, `render4.py` |
| Delarna till 4K och 1080p | `finish4.sh a` eller `finish4.sh a b` |
| Kontroll av rutor, skarvar och loopen | `check4.py mapp antal-varv` |

## Så fungerar det

Varje nisse är en docka med leder: huvud, händer, fötter och kropp. `choreo.py` säger
hur lederna ska stå vid varje tidpunkt. Ställningen byts 12 gånger per sekund, som i
stop motion, medan hopp och förflyttning går i filmens 24. Samma ställning renderas
bara en gång. Därför räcker drygt tusen bilder till ett varv, i stället för 19 600.

`half_a` och `half_b` börjar och slutar i exakt samma ställning. De går alltså att
spela var för sig eller efter varandra utan att skarven syns.

## Hyssen

| Varv | Vad som händer |
|---|---|
| a | Vinkar till soffan. Handskakning. Snöboll över den som duckar. Någon somnar och kittlas med en kvist tills nysningen kommer. Snöboll rakt ner på grannen. Stulen polkagris, jakt och försoning. Alla dansar Små grodorna. |
| b | Tre high five. En nisse med fjärrkontroll startar och pausar de andras dans, och knuffar till en fryst dansare. Ett paket med en snöboll i. Alla sitter och gungar. Någon smyger sig på den som sover. Alla vinkar, en efter en. |

## Mappar

Skripten kördes i en tillfällig mapp med `tool/` (filmen) och `st/` (3D och texturer),
och de sökvägarna står kvar. `nissar.py`, `render4.py`, `check4.py`, `queue4.sh` och
`finish4.sh` låg i `tool/`, resten i `st/`. De behöver mellanfilerna från `../video`
(`r/seq.npy` och bakgrunden).
