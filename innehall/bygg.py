#!/usr/bin/env python3
"""Puts the events together: one finished file for each language, in v2.

What happened is written once, in handelser/ with a file for each country, and
the words in ord/ with a file for each language. So one can write about Norway
while somebody else writes about Finland, and neither is in the other's way.
Everything is checked here, so that a mistake is found by us and not by
somebody's television.

  python3 bygg.py           checks, and writes v2
  python3 bygg.py --kolla   checks, and that v2 is what the sources say
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
# Kept in step with YearEvent in the app, which skips whatever is longer.
TITLE, TEXT, KIND = 36, 280, 34
# The app takes nothing smaller than this for a list, and nothing larger.
FEWEST, LARGEST = 10, 500_000
# A country can be chosen in a language that has at least so many events from it.
OWN = 5
# What a file is about when an event does not say more.
ABOUT = {"varlden": [], "norden": ["se", "no", "dk", "fi"]}
FREE = re.compile(r"^(CC0|CC BY(-SA)? \d\.\d( [a-z]{2})?|Public domain|OGL 3|Free use|Attribution)$")

wrong, worth = [], []


def read(*name):
    path = os.path.join(HERE, *name)

    def once(pairs):
        seen = {}
        for k, v in pairs:
            check(k not in seen, f"{'/'.join(name)}: {k} står två gånger")
            seen[k] = v
        return seen
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f, object_pairs_hook=once)
    except json.JSONDecodeError as e:
        sys.exit(f"{'/'.join(name)} går inte att läsa vid rad {e.lineno}. Oftast saknas ett komma eller ett citattecken på raden före.")


def check(ok, what):
    if not ok:
        wrong.append(what)


def stems(folder):
    return sorted(f[:-5] for f in os.listdir(os.path.join(HERE, folder)) if f.endswith(".json"))


def known(tree):
    return {p["id"] for p in tree} | {i for p in tree for i in known(p.get("parts", []))}


def country(place):
    return place.split("/")[0]


def meet(a, b):
    """One is a part of the other: the same rule as in the app."""
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def facts(where):
    """Everything that has happened, each with the file it is from."""
    events, people = {}, {}
    figures = set(open(os.path.join(HERE, "figurer.txt"), encoding="utf-8").read().split())
    # The world first, then the neighbours, then the countries.
    for file in sorted(stems("handelser"), key=lambda f: (f != "varlden", f != "norden", f)):
        check(file in ABOUT or file in where, f"handelser/{file}.json: landet finns inte i platser.json")
        part = read("handelser", f"{file}.json")
        for kind, all in (("events", events), ("people", people)):
            last = 0
            for id, e in part.get(kind, {}).items():
                here = f"handelser/{file}.json: {id}"
                check(re.fullmatch(r"[a-z0-9-]+", id), f"{here}: bara små bokstäver a till z, siffror och streck")
                check(id not in events and id not in people, f"{here}: finns redan i en annan fil")
                month = e.get("month")
                if type(month) is not int or not 1 <= month <= 12:
                    wrong.append(f"{here}: month ska vara 1 till 12")
                    continue
                check(month >= last, f"{here}: listan ska ligga i månadsordning")
                last = month
                check(e.get("source"), f"{here}: saknar källa")
                places = e.get("places", ABOUT.get(file, [file]))
                check(all_known(places, where), f"{here}: platsen finns inte i platser.json: {places}")
                check(file in ABOUT or any(country(p) == file for p in places), f"{here}: hör till en annan fil")
                if kind == "events":
                    check(e.get("figure") in figures, f"{here}: figuren {e.get('figure')} finns inte i figurer.txt")
                else:
                    check(type(e.get("born")) is int and type(e.get("died")) is int and e["born"] < e["died"], f"{here}: born och died ska vara årtal")
                picture(e.get("photo"), here)
                all[id] = {**e, "places": places, "file": file}
    return events, people


def all_known(places, where):
    return all(p in where for p in places)


def picture(p, here):
    if p is None:
        return
    check(p.get("by") and p.get("link", "").startswith("https://") and FREE.match(p.get("licence", "")), f"{here}: fotots namn, licens eller länk saknas")
    path = os.path.join(HERE, "v2", "foto", p.get("file", ""))
    ok = os.path.isfile(path) and os.path.getsize(path) < 400_000
    if ok:
        with open(path, "rb") as f:
            ok = f.read(2) == b"\xff\xd8"
    check(ok, f"{here}: fotot v2/foto/{p.get('file')} saknas, är större än 400 kB eller är inte en jpeg")


def places(tree, language, news):
    """What there is to choose from: the parts something has happened in. The
    towns of the others are the country's, so that whoever is there gets that."""
    out, towns = [], []
    for p in tree:
        if not any(meet(p["id"], n) and n.startswith(p["id"]) for n in news):
            towns += p.get("towns", []) + [t for q in p.get("parts", []) for t in q.get("towns", [])]
            continue
        name = lambda key: p[key] if isinstance(p[key], str) else p[key].get(language, p[key]["en"])
        here = {"id": p["id"], "name": name("name")}
        if "whole" in p:
            here["whole"] = name("whole")
        parts, more = places(p.get("parts", []), language, news)
        if p.get("towns", []) + more:
            here["towns"] = p.get("towns", []) + more
        if parts:
            here["parts"] = parts
        out.append(here)
    return out, towns


def spread(events, views):
    """January to December. Within a month the world and the country take turns,
    and two headings alike do not come after each other in any of the views,
    since it then looks like the same page."""
    done = []
    for month in range(1, 13):
        files = {}
        for e in events:
            if e["month"] == month:
                files.setdefault(e["file"], []).append(e)
        order = {f: n for n, f in enumerate(files)}
        rows = sorted((e for f in files.values() for e in f), key=lambda e: ((files[e["file"]].index(e) + .5) / len(files[e["file"]]), order[e["file"]]))

        def alike(rows):
            n = 0
            for v in views:
                shown = [e["kind"] for e in rows if v is None or not e["places"] or any(meet(p, v) for p in e["places"])]
                n += sum(a == b for a, b in zip(shown, shown[1:]))
            return n
        now = alike(rows)
        while now:
            # The move that helps the most, the shortest one first.
            best = min(((alike(rows[:i] + rows[i + 1:][:j] + [rows[i]] + rows[i + 1:][j:]), abs(i - j), i, j)
                        for i in range(len(rows)) for j in range(len(rows)) if i != j), default=None)
            if best is None or best[0] >= now:
                break
            now, _, i, j = best
            row = rows.pop(i)
            rows.insert(j, row)
        if now:
            worth.append(f"två rubriker lika i rad i månad {month}: ge någon en egen label")
        done += rows
    return done


def build(language, events, people, tree):
    words = read("ord", f"{language}.json")
    months, kinds, home = words["months"], words["kinds"], words["home"]

    def line(id, title, text):
        here = f"ord/{language}.json: {id}"
        for w, limit in ((title, TITLE), (text, TEXT)):
            check(0 < len(w) <= limit, f"{here}: {len(w)} tecken, högst {limit}")
            check(w == " ".join(w.split()), f"{here}: ett blanktecken för mycket")
        check(re.search(r"[.!?”»]$", text), f"{here}: texten slutar utan punkt")

    def row(e, *keys):
        photo = {"photo": {k: e["photo"][k] for k in ("file", "by", "year", "licence", "link") if k in e["photo"]}} if e.get("photo") else {}
        return {k: e[k] for k in keys} | photo

    happened, missed = [], []
    for id, w in words.get("events", {}).items():
        if id not in events:
            check(False, f"ord/{language}.json: {id} finns inte i handelser/")
            continue
        e = events[id]
        line(id, w.get("title", ""), w.get("text", ""))
        check(w.get("label") or e.get("sort") in kinds, f"{id}: sorten {e.get('sort')} finns inte i kinds")
        kind = words["heading"].format(w.get("label") or kinds.get(e.get("sort"), ""), months[e["month"] - 1])
        check(len(kind) <= KIND, f"ord/{language}.json: {id}: överskriften \"{kind}\" är för lång")
        happened.append({"id": id, "kind": kind, "title": w.get("title"), "text": w.get("text"), **row(e, "month", "sort", "places", "figure", "file")})
    for id, w in words.get("people", {}).items():
        if id not in people:
            check(False, f"ord/{language}.json: {id} finns inte i handelser/")
            continue
        m = people[id]
        name = w.get("name") or m["name"]
        line(id, name, w.get("text", ""))
        missed.append({"id": id, "name": name, "text": w.get("text"), **row(m, "month", "places", "born", "died")})

    # As they are in the sources, and not as they happen to be in the words.
    first = {id: n for n, id in enumerate([*events, *people])}
    happened.sort(key=lambda e: first[e["id"]])
    missed.sort(key=lambda m: (m["month"], first[m["id"]]))
    if len(happened) < FEWEST:
        check(False, f"{language}: bara {len(happened)} händelser. Appen tar inte emot färre än {FEWEST}")

    own = {}
    for e in happened:
        if e["file"] not in ABOUT:
            own.setdefault(e["file"], []).append(e)
    chosen = [p["id"] for p in tree if len(own.get(p["id"], [])) >= OWN or p["id"] == home]
    news = [p for e in happened for p in e["places"] if country(p) in chosen] + chosen
    offered, _ = places([p for p in tree if p["id"] in chosen], language, news)
    rows = []
    for e in spread(happened, [None] + chosen):
        e.pop("file")
        rows.append(e)
    empty = [m for m in range(1, 13) if not any(e["month"] == m for e in rows)]
    if empty:
        worth.append(f"{language}: inget i {', '.join(months[m - 1] for m in empty)}")
    return {"format": 2, "version": 0, "year": YEAR, "language": language, "kinds": kinds, "places": offered, "events": rows, "people": missed}


def written(d):
    """A line for each event, so that a change can be read in the history."""
    text = json.dumps({**d, "events": ["@e"], "people": ["@m"]}, ensure_ascii=False)
    for mark, rows in (("@e", d["events"]), ("@m", d["people"])):
        text = text.replace(f'"{mark}"', "\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n")
    return text + "\n"


def main():
    global YEAR
    look = "--kolla" in sys.argv
    tree = read("platser.json")
    YEAR = read("ar.json")["year"]
    events, people = facts(known(tree))
    done = {l: build(l, events, people, tree) for l in stems("ord")} if not wrong else {}
    for w in worth:
        print("obs ", w)
    for l, d in done.items():
        check(len(written(d).encode()) < LARGEST, f"{l}: listan är för stor för appen")
    if not wrong:
        for l, d in done.items():
            path = os.path.join(HERE, "v2", f"{l}.json")
            old = None
            if os.path.exists(path):
                with open(path, encoding="utf-8") as f:
                    old = json.load(f)
            # Goes up by itself whenever something is changed: a TV only takes
            # a list with a higher number than the one it has.
            same = old is not None and {**old, "version": 0} == d
            d["version"] = old["version"] if same else (old["version"] if old else 0) + 1
            if look:
                check(same, f"v2/{l}.json stämmer inte med källorna. Kör python3 bygg.py och ta med filen")
            elif not same:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(written(d))
            offered = ", ".join(p["name"] for p in d["places"]) or "bara världen"
            print(f"{l}: {len(d['events'])} händelser, {len(d['people'])} minnen, {sum('photo' in x for x in d['events'] + d['people'])} foton, version {d['version']}{'' if same else ' (ny)'}. Att välja på: {offered}")
    if wrong:
        for w in wrong:
            print("FEL ", w, file=sys.stderr)
        sys.exit(f"{len(wrong)} fel att rätta. " + ("" if look else "v2 är som förut."))


main()
