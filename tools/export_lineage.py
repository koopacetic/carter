#!/usr/bin/env python3
"""Export the lineage, timeline and sources to standard formats in exports/.

  exports/carter-lineage.ged          GEDCOM 5.5.1 (UTF-8): individuals, families, events, sources
  exports/lineage-people.csv          one row per person
  exports/lineage-relationships.csv   one row per parent/spouse link
  exports/timeline-events.csv         one row per dated event
  exports/sources.csv                 the citation catalog

Every fact keeps its source ids. In GEDCOM each source becomes a SOUR record; citations carry QUAY
(certainty): documented=3, reported=2, conflicting=1, hypothesis=0. Timeline events (land, business,
office, enslavement, estate, building) are attached to the people involved as EVEN records with PLAC
and MAP coordinates, so the activity record travels with the tree.
"""
import csv
import datetime
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "exports")
os.makedirs(OUT, exist_ok=True)


def load(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
        return json.load(f)


sources, lineage, timeline = load("sources.json"), load("lineage.json"), load("timeline.json")
S = {s["id"]: s for s in sources["sources"]}
P = {p["id"]: p for p in lineage["people"]}
QUAY = {"documented": 3, "reported": 2, "conflicting": 1, "hypothesis": 0}
MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
MONTH_NAMES = {m.lower(): i for i, m in enumerate(
    "jan feb mar apr may jun jul aug sep oct nov dec".split())}


def ged_date(text):
    """Best-effort conversion of the free-text dates used in data/ to GEDCOM date syntax."""
    if not text:
        return None
    t = text.strip()
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", t)
    if m:
        return f"{int(m.group(3))} {MONTHS[int(m.group(2)) - 1]} {m.group(1)}"
    m = re.fullmatch(r"(\d{4})-(\d{2})", t)
    if m:
        return f"{MONTHS[int(m.group(2)) - 1]} {m.group(1)}"
    m = re.fullmatch(r"(\d{1,2}) ([A-Za-z]{3})[a-z]*\.? (\d{4})", t)
    if m and m.group(2).lower() in MONTH_NAMES:
        return f"{int(m.group(1))} {MONTHS[MONTH_NAMES[m.group(2).lower()]]} {m.group(3)}"
    m = re.fullmatch(r"([A-Za-z]{3})[a-z]*\.? (\d{4})", t)
    if m and m.group(1).lower() in MONTH_NAMES:
        return f"{MONTHS[MONTH_NAMES[m.group(1).lower()]]} {m.group(2)}"
    m = re.fullmatch(r"(\d{4})", t)
    if m:
        return t
    m = re.fullmatch(r"(\d{4})/(\d{2})", t)  # dual (Old Style/New Style) year
    if m:
        return t
    m = re.fullmatch(r"(?:c\.|ca\.|about|by)\s*(\d{4})(?:/\d{2})?", t)
    if m:
        return ("BEF " if t.startswith("by") else "ABT ") + m.group(1)
    m = re.fullmatch(r"(?:c\.\s*)?(\d{4})\s*[–-]\s*(\d{4})", t)
    if m:
        return f"BET {m.group(1)} AND {m.group(2)}"
    t = t.replace("(", "[").replace(")", "]")
    return f"({t})"  # GEDCOM date phrase: keeps the original wording


class Ged:
    def __init__(self):
        self.lines = []

    def add(self, level, tag, value=None):
        if value is None or value == "":
            self.lines.append(f"{level} {tag}")
            return
        parts = str(value).split("\n")
        for i, part in enumerate(parts):
            # GEDCOM line limit: split long text with CONC
            chunks = [part[j:j + 200] for j in range(0, max(len(part), 1), 200)] or [""]
            self.lines.append(f"{level} {tag if i == 0 else 'CONT'} {chunks[0]}" if i == 0 else f"{level + 1} CONT {chunks[0]}")
            for c in chunks[1:]:
                self.lines.append(f"{level + 1} CONC {c}")

    def cite(self, level, ids, confidence):
        for sid in ids:
            self.add(level, "SOUR", f"@S{sid}@")
            self.add(level + 1, "QUAY", QUAY.get(confidence, 2))


def xref(pid):
    return "@I" + re.sub(r"[^A-Za-z0-9]", "", pid) + "@"


def sid(s):
    return re.sub(r"[^A-Za-z0-9]", "", s)


# ---- families: one per parent pair, plus spouse-only couples ----
parents_of = {}
for link in lineage["links"]:
    if link["type"] == "parent":
        parents_of.setdefault(link["to"], []).append(link)
fams = {}


def fam_for(a, b=None):
    key = tuple(sorted(x for x in (a, b) if x))
    if key not in fams:
        fams[key] = {"members": key, "children": [], "marriage": None, "conf": "documented", "notes": []}
    return fams[key]


for link in lineage["links"]:
    if link["type"] == "spouse":
        f = fam_for(link["from"], link["to"])
        f["marriage"] = link
for child, links in parents_of.items():
    ps = [l["from"] for l in links]
    f = fam_for(*ps[:2])
    worst = min((l["confidence"] for l in links), key=lambda c: QUAY[c])
    f["children"].append((child, worst))
for i, f in enumerate(fams.values(), 1):
    f["id"] = f"@F{i}@"

g = Ged()
g.add(0, "HEAD")
g.add(1, "SOUR", "CARTER_RESEARCH")
g.add(2, "NAME", "Carter research collection (data/lineage.json)")
g.add(1, "DATE", datetime.date.today().strftime("%d %b %Y").upper())
g.add(1, "GEDC")
g.add(2, "VERS", "5.5.1")
g.add(2, "FORM", "LINEAGE-LINKED")
g.add(1, "CHAR", "UTF-8")
g.add(1, "NOTE", "Robert 'King' Carter (c.1663-1732) to Rebecca Parke Farley Carter (c.1816/18-c.1839). "
      "QUAY: 3=documented, 2=reported (compiled genealogy/catalog excerpt), 1=conflicting, 0=hypothesis. "
      "Links marked hypothesis are this project's inference, not a source's statement.")

for p in lineage["people"]:
    g.add(0, xref(p["id"]), "INDI")
    nick = re.search(r'"([^"]+)"', p["name"])
    surname = p["surname"].strip("[]?")
    name = f"{p['given']} /{surname}/" + (f" {p['suffix']}" if p.get("suffix") and p["suffix"] != "Dr." else "")
    g.add(1, "NAME", name)
    g.add(2, "GIVN", p["given"])
    g.add(2, "SURN", surname)
    if p.get("suffix") == "Dr.":
        g.add(2, "NPFX", "Dr.")
    elif p.get("suffix"):
        g.add(2, "NSFX", p["suffix"])
    if nick:
        g.add(2, "NICK", nick.group(1))
    if p["surname"].startswith("["):
        g.add(2, "NOTE", "Maiden surname uncertain: Farley or Corbin (hypothesis). See docs/open-questions.md.")
    if p.get("married_surname"):
        g.add(1, "NAME", f"{p['given']} /{p['married_surname']}/")
        g.add(2, "TYPE", "married")
    g.add(1, "SEX", p.get("sex", "U"))
    for tag, val in (("BIRT", p.get("born")), ("DEAT", p.get("died"))):
        if val:
            g.add(1, tag)
            g.add(2, "DATE", ged_date(val.split(" (")[0]))
            if "(" in val:
                g.add(2, "NOTE", val)
    for e in timeline["events"]:
        if p["id"] not in e["people"]:
            continue
        g.add(1, "EVEN", e["title"])
        g.add(2, "TYPE", e["category"].capitalize())
        g.add(2, "DATE", ged_date(e["date"]))
        pl = timeline["places"][e["place"]]
        g.add(2, "PLAC", pl["name"])
        g.add(3, "MAP")
        g.add(4, "LATI", ("N" if pl["lat"] >= 0 else "S") + f"{abs(pl['lat']):.3f}")
        g.add(4, "LONG", ("E" if pl["lon"] >= 0 else "W") + f"{abs(pl['lon']):.3f}")
        if e["text"]:
            g.add(2, "NOTE", e["text"])
        g.cite(2, [sid(x) for x in e["sources"]], e["confidence"])
    g.add(1, "NOTE", f"{p['summary']}\nConfidence: {p['confidence']}. Line: {p['line']}. Project id: {p['id']}.")
    g.cite(1, [sid(x) for x in p["sources"]], p["confidence"])
    for f in fams.values():
        if p["id"] in f["members"]:
            g.add(1, "FAMS", f["id"])
        if any(c == p["id"] for c, _ in f["children"]):
            g.add(1, "FAMC", f["id"])
            conf = next(cf for c, cf in f["children"] if c == p["id"])
            if conf == "hypothesis":
                g.add(2, "NOTE", "Parentage is a HYPOTHESIS of this project, not stated by any source. See docs/open-questions.md.")
            g.add(2, "PEDI", "birth")

for f in fams.values():
    g.add(0, f["id"], "FAM")
    for m in f["members"]:
        g.add(1, "HUSB" if P[m].get("sex") == "M" else "WIFE", xref(m))
    for c, _ in f["children"]:
        g.add(1, "CHIL", xref(c))
    if f["marriage"]:
        g.add(1, "MARR")
        if f["marriage"].get("date"):
            g.add(2, "DATE", ged_date(f["marriage"]["date"]))
        g.add(2, "NOTE", f"Confidence: {f['marriage']['confidence']}")

for s in sources["sources"]:
    g.add(0, f"@S{sid(s['id'])}@", "SOUR")
    g.add(1, "TITL", s["title"])
    if s.get("author"):
        g.add(1, "AUTH", s["author"])
    g.add(1, "PUBL", " ".join(x for x in (s.get("publisher") or "", s.get("date") or "") if x))
    g.add(1, "ABBR", s["id"])
    note = s["citation"] + f"\nKind: {s['kind']}. Access: {s['access']}."
    if s.get("local"):
        note += f"\nLocal copy: {s['local']}"
    if s.get("note"):
        note += f"\n{s['note']}"
    g.add(1, "NOTE", note)
    if s.get("url"):
        g.add(1, "WWW", s["url"])  # 5.5.1 allows WWW on ADDR structures; widely accepted on SOUR by importers
g.add(0, "TRLR")

with open(os.path.join(OUT, "carter-lineage.ged"), "w", encoding="utf-8", newline="\r\n") as f:
    f.write("\n".join(g.lines) + "\n")


# ---- CSV exports ----
def urls(ids):
    return " ; ".join(S[i].get("url") or "" for i in ids)


def write_csv(name, fields, rows):
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


write_csv("lineage-people.csv",
          ["id", "name", "given", "surname", "married_surname", "sex", "born", "died", "generation", "line", "confidence", "father_id", "mother_id",
           "spouse_ids", "summary", "source_ids", "source_urls"],
          [{"id": p["id"], "name": p["name"], "given": p["given"], "surname": p["surname"], "married_surname": p.get("married_surname", ""), "sex": p.get("sex", ""), "born": p.get("born") or "",
            "died": p.get("died") or "", "generation": p["gen"], "line": p["line"], "confidence": p["confidence"],
            "father_id": next((l["from"] for l in parents_of.get(p["id"], []) if P[l["from"]].get("sex") == "M"), ""),
            "mother_id": next((l["from"] for l in parents_of.get(p["id"], []) if P[l["from"]].get("sex") == "F"), ""),
            "spouse_ids": ";".join(l["to"] if l["from"] == p["id"] else l["from"] for l in lineage["links"]
                                   if l["type"] == "spouse" and p["id"] in (l["from"], l["to"])),
            "summary": p["summary"], "source_ids": ";".join(p["sources"]), "source_urls": urls(p["sources"])}
           for p in lineage["people"]])
write_csv("lineage-relationships.csv",
          ["from_id", "from_name", "relationship", "to_id", "to_name", "date", "confidence"],
          [{"from_id": l["from"], "from_name": P[l["from"]]["name"],
            "relationship": "parent_of" if l["type"] == "parent" else "spouse_of",
            "to_id": l["to"], "to_name": P[l["to"]]["name"], "date": l.get("date", ""),
            "confidence": l["confidence"]} for l in lineage["links"]])
write_csv("timeline-events.csv",
          ["id", "year", "date", "category", "title", "text", "place", "lat", "lon", "people", "confidence",
           "source_ids", "source_urls"],
          [{"id": e["id"], "year": e["year"], "date": e["date"], "category": e["category"], "title": e["title"],
            "text": e["text"], "place": timeline["places"][e["place"]]["name"],
            "lat": timeline["places"][e["place"]]["lat"], "lon": timeline["places"][e["place"]]["lon"],
            "people": ";".join(e["people"]), "confidence": e["confidence"],
            "source_ids": ";".join(e["sources"]), "source_urls": urls(e["sources"])} for e in timeline["events"]])
write_csv("sources.csv",
          ["id", "kind", "access", "title", "author", "publisher", "date", "citation", "url", "local_file", "note"],
          [{"id": s["id"], "kind": s["kind"], "access": s["access"], "title": s["title"],
            "author": s.get("author") or "", "publisher": s.get("publisher") or "", "date": s.get("date") or "",
            "citation": s["citation"], "url": s.get("url") or "", "local_file": s.get("local") or "",
            "note": s.get("note") or ""} for s in sources["sources"]])

# ---- timeline file formats ----
def place(e):
    return timeline["places"][e["place"]]


def src_list(ids):
    return [{"id": i, "citation": S[i]["citation"], "url": S[i].get("url") or "", "local_file": S[i].get("local") or ""} for i in ids]


events = sorted(timeline["events"], key=lambda e: e["year"])
full = [{**e, "place_name": place(e)["name"], "lat": place(e)["lat"], "lon": place(e)["lon"],
         "people_names": [P[p]["name"] for p in e["people"]], "sources_full": src_list(e["sources"])} for e in events]
with open(os.path.join(OUT, "timeline-events.json"), "w", encoding="utf-8") as f:
    json.dump({"title": "Robert 'King' Carter to Rebecca Parke Farley Carter, 1652-1863",
               "categories": timeline["categories"], "events": full}, f, indent=1, ensure_ascii=False)

# GeoJSON (QGIS, Leaflet, Mapbox, geojson.io)
with open(os.path.join(OUT, "timeline-events.geojson"), "w", encoding="utf-8") as f:
    json.dump({"type": "FeatureCollection", "features": [
        {"type": "Feature", "geometry": {"type": "Point", "coordinates": [x["lon"], x["lat"]]},
         "properties": {k: x[k] for k in ("id", "year", "date", "category", "title", "text", "place_name", "confidence")}
         | {"people": "; ".join(x["people_names"]), "sources": "; ".join(e["sources"])}}
        for x, e in zip(full, events)]}, f, indent=1, ensure_ascii=False)

# KML (Google Earth): one placemark per event, with a TimeStamp so the time slider works
def kesc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


kml = ['<?xml version="1.0" encoding="UTF-8"?>', '<kml xmlns="http://www.opengis.net/kml/2.2"><Document>',
       "<name>Carter timeline, 1652-1863</name>"]
for x in full:
    cites = "<br/>".join(f'{kesc(s["id"])}: {kesc(s["citation"])}' for s in x["sources_full"])
    kml.append(f"<Placemark><name>{kesc(x['date'])}: {kesc(x['title'])}</name>"
               f"<TimeStamp><when>{int(x['year'])}</when></TimeStamp>"
               f"<description><![CDATA[<p>{x['text']}</p><p><b>Place:</b> {x['place_name']}<br/><b>Confidence:</b> {x['confidence']}</p><p><b>Sources</b><br/>{cites}</p>]]></description>"
               f"<Point><coordinates>{x['lon']},{x['lat']},0</coordinates></Point></Placemark>")
kml.append("</Document></kml>")
with open(os.path.join(OUT, "timeline-events.kml"), "w", encoding="utf-8") as f:
    f.write("\n".join(kml))

# Knight Lab TimelineJS JSON (https://timeline.knightlab.com) - load via its embed generator or JS API
tjs = {"title": {"text": {"headline": "From Robert \"King\" Carter to Rebecca Parke Farley Carter",
                          "text": "Land, business, office and inheritance, 1652-1863. Every slide lists its sources."}},
       "events": []}
for x in full:
    y = int(x["year"])
    m = re.match(r"(\d{1,2}) ([A-Za-z]{3})[a-z]*\.? (\d{4})$", x["date"])
    start = {"year": y}
    if m and m.group(2).lower() in MONTH_NAMES:
        start = {"year": int(m.group(3)), "month": MONTH_NAMES[m.group(2).lower()] + 1, "day": int(m.group(1))}
    cites = "<br>".join(f'<a href="{s["url"]}">{s["id"]}</a>' if s["url"] else s["id"] for s in x["sources_full"])
    tjs["events"].append({"start_date": start, "display_date": x["date"], "group": x["category"],
                          "text": {"headline": x["title"],
                                   "text": f"<p>{x['text']}</p><p><i>{x['place_name']} · {x['confidence']}</i></p><p>Sources: {cites}</p>"},
                          "unique_id": x["id"]})
with open(os.path.join(OUT, "timeline-timelinejs.json"), "w", encoding="utf-8") as f:
    json.dump(tjs, f, indent=1, ensure_ascii=False)

print(f"exports: carter-lineage.ged ({len(lineage['people'])} INDI, {len(fams)} FAM, {len(sources['sources'])} SOUR), "
      "lineage-people.csv, lineage-relationships.csv, timeline-events.{csv,json,geojson,kml}, timeline-timelinejs.json, sources.csv")
