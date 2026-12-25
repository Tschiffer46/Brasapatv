#!/usr/bin/env python3
"""Checks handelser.json the way the app reads it, before anybody's TV does.

    python3 kontroll.py [the list as it was before]
"""
import json, sys

FIGURES = set("""ankare ballonger bil biljett bock bocker boll bona bro brollop buss curling dalahast denar disco dorr eiffel
fackla fagel fallskarm fartyg filmrulle fjaril flagga fluga fraga glassko glob gris halsduk hjarta hogtalare
honung hornflagga hund isbit kapp kasse kassett katt kittel klappa kontroll krans krona kronanorge kudde
kupol lampa lurar mane martini medalj mikrofon mobil mynt not nummerlapp pall palm papegoja pilot pokal
popcorn prickar puck radio raket ratt ribba ringar rosett ryggsack rymdhjalm simglas sirius skepp skidor
skiva sko snacka snoflinga sol solglas spark stjarna stovlar tag tarta tavla teleskop termometer torn trasig
troja ubat urna val visselpipa yxa""".split())
REGIONS = {"skane", "smaland", "gotland", "vast", "ost", "stockholm", "malardalen", "varmland", "dalarna", "mitt", "norr"}
MONTHS = "januari februari mars april maj juni juli augusti september oktober november december".split()

wrong, worth = [], []


def words(row, key, limit, where):
    text = row.get(key)
    if not isinstance(text, str) or not text.strip():
        wrong.append(f"{where}: {key} saknas")
    elif len(text) > limit:
        wrong.append(f"{where}: {key} är {len(text)} tecken, högst {limit} får plats")
    elif "\n" in text:
        wrong.append(f"{where}: {key} har en radbrytning")


def check(now, before=None):
    if type(now.get("version")) is not int or type(now.get("year")) is not int:
        return wrong.append("version och year ska vara heltal utan citattecken")
    events, memorial = now.get("events") or [], now.get("memorial") or []
    if len(events) < 10:
        wrong.append(f"bara {len(events)} händelser: appen tar inte emot en lista med färre än tio")
    for n, e in enumerate(events, 1):
        where = f"händelse {n}, {e.get('title', 'utan rubrik')}"
        if type(e.get("month")) is not int or not 1 <= e["month"] <= 12:
            wrong.append(f"{where}: month ska vara 1 till 12")
        words(e, "kind", 20, where)
        words(e, "title", 34, where)
        words(e, "text", 150, where)
        words(e, "source", 500, where)
        if e.get("text") and e["text"][-1] not in ".!?":
            wrong.append(f"{where}: texten slutar utan punkt")
        if "region" in e and e["region"] not in REGIONS:
            wrong.append(f"{where}: landsdelen {e['region']} finns inte")
        if e.get("figure") not in FIGURES:
            worth.append(f"{where}: figuren {e.get('figure')} finns inte i appen, så det blir en stjärna")
    for a, b in zip(events, events[1:]):
        where = f"{a.get('title')} och {b.get('title')}"
        if isinstance(a.get("month"), int) and isinstance(b.get("month"), int) and a["month"] > b["month"]:
            wrong.append(f"{where}: ligger inte i månadsordning")
        if a.get("kind") == b.get("kind"):
            worth.append(f"{where}: båda är {a.get('kind')}, blanda gärna")
    for m in memorial:
        where = f"minnet av {m.get('name', 'någon utan namn')}"
        words(m, "name", 34, where)
        words(m, "text", 150, where)
        words(m, "source", 500, where)
        if type(m.get("born")) is not int or type(m.get("died")) is not int or not m["born"] < m["died"]:
            wrong.append(f"{where}: born och died ska vara årtal")
        elif m["died"] != now["year"]:
            wrong.append(f"{where}: gick bort {m['died']}, men listan är för {now['year']}")
    missing = [MONTHS[k - 1] for k in range(1, 13) if not any(e.get("month") == k and "region" not in e for e in events)]
    if missing:
        worth.append("inget som gäller hela landet i " + ", ".join(missing))
    if before and {k: v for k, v in before.items() if k != "version"} != {k: v for k, v in now.items() if k != "version"} and now["version"] <= before["version"]:
        wrong.append(f"version måste höjas till {before['version'] + 1}, annars tar ingen tv emot listan")


def main():
    try:
        now = json.load(open("handelser.json", encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"FEL  Filen går inte att läsa vid rad {e.lineno}. Oftast saknas ett komma eller ett citattecken på raden före.")
        return 1
    before = None
    if len(sys.argv) > 1:
        try:
            before = json.load(open(sys.argv[1], encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            pass        # the first list, or a broken one that is being mended
    check(now, before)
    for w in worth:
        print("obs ", w)
    for w in wrong:
        print("FEL ", w)
    print(f"{len(now.get('events') or [])} händelser och {len(now.get('memorial') or [])} minnen, version {now.get('version')}: " + ("något behöver rättas." if wrong else "allt stämmer."))
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
