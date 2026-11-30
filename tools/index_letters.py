#!/usr/bin/env python3
"""Parse the Berkeley edition's letter index into data/carter-letters-index.csv.

Columns: title, kind (letter/diary/document), from, to, date_text, year, file_original, file_modern, url_modern.
Source: sources/carter-papers-berkeley/indexltrs.html (BERK in data/sources.json).
"""
import csv
import html
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sources", "carter-papers-berkeley", "indexltrs.html")
OUT = os.path.join(ROOT, "data", "carter-letters-index.csv")
BASE = "https://christchurch1735.org/robert-king-carter-papers/"

with open(SRC, encoding="utf-8") as f:
    text = f.read()

rows = []


def local(p):
    """Project-relative path if the page was mirrored, else empty."""
    path = f"sources/carter-papers-berkeley/{p}"
    return path if p and os.path.exists(os.path.join(ROOT, path)) else ""


# each entry: description text, <br>, then one or two links, ended by <br><br>
for block in re.split(r"<br>\s*<br>", text):
    links = re.findall(r'<a href="([^"]+)">([^<]+)</a>', block)
    files = [(h, label) for h, label in links if "html/" in h]
    if not files:
        continue
    desc = block[: block.find("<a ")]
    desc = html.unescape(re.sub(r"<[^>]+>", " ", desc))
    desc = re.sub(r"\s+", " ", desc).strip()
    if not desc or len(desc) > 300:
        continue

    def rel(h):
        return re.sub(r"^((https://christchurch1735\.org)?/robert-king-carter-papers/)?", "", h)

    orig = next((rel(h) for h, label in files if "Original" in label), "")
    mod = next((rel(h) for h, label in files if "Modern" in label), "")
    m = re.match(r"(Letter|Diary|.*?) ?(?:from (.+?) )?to (.+?), (.+)$", desc)
    sender = recipient = ""
    if m and desc.startswith("Letter"):
        sender, recipient = (m.group(2) or "").strip(), m.group(3).strip()
    kind = "letter" if desc.startswith("Letter") else ("diary" if "iary" in desc else "document")
    date_text = desc.rsplit(", ", 1)[-1] if ", " in desc else ""
    year = re.search(r"(1[67]\d\d)", desc)
    rows.append({
        "title": desc, "kind": kind, "from": sender, "to": recipient,
        "date_text": date_text, "year": year.group(1) if year else "",
        "file_original": local(orig),
        "file_modern": local(mod),
        "url_modern": mod and BASE + mod,
    })

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(f"{len(rows)} entries -> {os.path.relpath(OUT, ROOT)}")
