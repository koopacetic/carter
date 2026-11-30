#!/usr/bin/env python3
"""Generate docs/timeline.md, docs/lineage.md and docs/bibliography.md from data/*.json.

Run from anywhere:  python3 tools/build_docs.py
Hand-written docs (research-report.md, open-questions.md, visualization-proposals.md) are not touched.
"""
import json
import os
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")


def load(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
        return json.load(f)


sources, lineage, timeline = load("sources.json"), load("lineage.json"), load("timeline.json")
S = {s["id"]: s for s in sources["sources"]}
P = {p["id"]: p for p in lineage["people"]}


def href(s):
    """Relative link from docs/ to the local copy (works on GitHub Pages), else the online original."""
    if s.get("local"):
        return "../" + quote(s["local"])
    return s.get("url") or ""


def cite(ids):
    """Each id links straight to the document; the superscript links to its full bibliography entry."""
    out = []
    for i in ids:
        h = href(S[i])
        label = f"[{i}]({h})" if h else i
        out.append(f"{label}<sup>[ref](bibliography.md#{i.lower()})</sup>")
    return ", ".join(out)


def cell(text):
    return str(text or "").replace("|", "\\|").replace("\n", " ")


def write(name, lines):
    with open(os.path.join(DOCS, name), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


# timeline.md
out = ["# Timeline: Robert \"King\" Carter to Rebecca Parke Farley Carter, 1652–1863", "",
       "_Generated from `data/timeline.json` by `tools/build_docs.py`; do not edit by hand._", "",
       "Click a source id to open that document (the local copy in `sources/`, or the online original when no copy is held); the small *ref* link goes to its full citation. "
       "Confidence: **documented** = scholarly/reference source or primary document; **reported** = compiled genealogy or catalog excerpt only; "
       "**conflicting** = sources disagree; **hypothesis** = this project's inference.", "",
       "| Date | Category | Event | Place | Confidence | Sources |", "|---|---|---|---|---|---|"]
for e in sorted(timeline["events"], key=lambda e: e["year"]):
    ev = f"**{cell(e['title'])}.** {cell(e['text'])}"
    out.append(f"| {cell(e['date'])} | {e['category']} | {ev} | {cell(timeline['places'][e['place']]['name'])} | {e['confidence']} | {cite(e['sources'])} |")
write("timeline.md", out)

# lineage.md
out = ["# Lineage: Robert \"King\" Carter → Rebecca Parke Farley Carter", "",
       "_Generated from `data/lineage.json` by `tools/build_docs.py`; do not edit by hand._", "",
       "## Line of descent", "",
       "```",
       "Gen 1  John Carter (immigrant, c.1613–1669/70) = Sarah Ludlow",
       "Gen 2  Robert \"King\" Carter (c.1663–1732)",
       "         = (1) Judith Armistead ─────────────┐        = (2) Elizabeth Landon Willis ──┐",
       "Gen 3  John Carter, Secretary (1695/96–1742)  │        Charles Carter of Cleve (1707–64)",
       "         = Elizabeth Hill of Shirley          │          = Mary Walker",
       "Gen 4  Charles (Hill) Carter (1732–1806) ═══ m. mid-1750s ═══ Mary Walker Carter (1736/37–70)",
       "       [first cousins — both grandchildren of King Carter]",
       "Gen 5  George Carter of Corotoman (1761–88) = Lelia Skipwith (1767–1837; later Mrs St. George Tucker)",
       "Gen 6  Dr. Charles Carter of Corotoman (1786–1825) = Elizabeth Farley [Corbin?]   |  sister: Mary Walker \"Polly\" Carter",
       "                                                                                  |  (1788–1862) = Joseph C. Cabell",
       "Gen 7  Rebecca Parke Farley Carter, \"Parke\" (c.1816/18 – c.1839), d. unmarried; Corotoman → aunt Polly Cabell",
       "```", "",
       "Rebecca is King Carter's great-great-great-granddaughter twice over: through his son John (Secretary) and through his son Charles of Cleve, whose daughter Mary Walker Carter married her cousin Charles. "
       "A third, **hypothetical** path runs through her mother: John Carter → Elizabeth Hill Carter Byrd → Elizabeth Hill Byrd Farley → Rebecca Parke Farley Corbin → [mother] → Rebecca. See [open-questions.md](open-questions.md).", "",
       "## People", "",
       "| Gen | Person | Dates | Line | Summary | Confidence | Sources |", "|---|---|---|---|---|---|---|"]
for p in sorted(lineage["people"], key=lambda p: (p["gen"], p["line"])):
    out.append(f"| {p['gen']} | **{cell(p['name'])}** | {cell(p['born'] or '?')} – {cell(p['died'] or '?')} | {p['line']} | {cell(p['summary'])} | {p['confidence']} | {cite(p['sources'])} |")
out += ["", "## Relationships", "", "| From | Relationship | To | Date | Confidence |", "|---|---|---|---|---|"]
for link in lineage["links"]:
    rel = "parent of" if link["type"] == "parent" else "married"
    out.append(f"| {cell(P[link['from']]['name'])} | {rel} | {cell(P[link['to']]['name'])} | {cell(link.get('date', ''))} | {link['confidence']} |")
write("lineage.md", out)

# bibliography.md
cited = {}
for x in lineage["people"] + timeline["events"]:
    for s in x["sources"]:
        cited.setdefault(s, []).append(x.get("name") or f"{x['date']} {x['title']}")
groups = [("primary", "Primary sources (contemporary documents and transcriptions)"),
          ("secondary", "Secondary and reference sources"),
          ("genealogy", "Compiled genealogies and user-contributed trees (verify before relying on them)")]
out = ["# Bibliography and source catalog", "",
       "_Generated from `data/sources.json` by `tools/build_docs.py`; do not edit by hand._", "",
       f"Retrieved {sources['retrieved']}. **Access:** downloaded = a copy is in `sources/`; link-only = not downloadable (in copyright, lending-only or offline); "
       "blocked = the site refused automated download, so the details come from catalog or search-engine excerpts and should be checked in a browser.", ""]
for kind, heading in groups:
    out += [f"## {heading}", ""]
    for s in sources["sources"]:
        if s["kind"] != kind:
            continue
        out.append(f'<a id="{s["id"].lower()}"></a>')
        out.append(f"**{s['id']}** — {s['citation']}  ")
        if s.get("local") and s["access"] == "downloaded":
            bits = [f"access: [downloaded ↓](../{quote(s['local'])})"]
        else:
            bits = [f"access: {s['access']}"]
        if s.get("local"):
            bits.append(f"local: [`{s['local']}`](../{quote(s['local'])})")
        if s.get("url"):
            bits.append(f"online: <{s['url']}>")
        out.append(" · ".join(bits) + "  ")
        if s.get("note"):
            out.append(f"_Note:_ {s['note']}  ")
        out.append(f"_Cited by:_ {'; '.join(cited.get(s['id'], [])) or 'further reading'}")
        out.append("")
write("bibliography.md", out)
print("wrote docs/timeline.md, docs/lineage.md, docs/bibliography.md")
