#!/usr/bin/env python3
"""Validate data/*.json and embed it into viz/template.html -> viz/carter-explorer.html.

Run from anywhere:  python3 tools/build_viz.py
The output is a single self-contained HTML file (works from file://, no server needed;
the map tab needs network access for Leaflet + OpenStreetMap tiles).
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
        return json.load(f)


def validate(sources, lineage, timeline):
    errors = []
    sids = {s["id"] for s in sources["sources"]}
    pids = {p["id"] for p in lineage["people"]}
    for item in lineage["people"] + timeline["events"]:
        for s in item["sources"]:
            if s not in sids:
                errors.append(f"{item['id']}: unknown source {s}")
        if not item["sources"]:
            errors.append(f"{item['id']}: no sources cited")
    for e in timeline["events"]:
        for p in e["people"]:
            if p not in pids:
                errors.append(f"{e['id']}: unknown person {p}")
        if e["place"] not in timeline["places"]:
            errors.append(f"{e['id']}: unknown place {e['place']}")
    for link in lineage["links"]:
        for end in (link["from"], link["to"]):
            if end not in pids:
                errors.append(f"link {link}: unknown person {end}")
    for s in sources["sources"]:
        if s.get("local") and not os.path.exists(os.path.join(ROOT, s["local"])):
            errors.append(f"{s['id']}: local file missing {s['local']}")
    return errors


def main():
    sources, lineage, timeline = load("sources.json"), load("lineage.json"), load("timeline.json")
    errors = validate(sources, lineage, timeline)
    if errors:
        print("Validation errors:\n  " + "\n  ".join(errors))
        sys.exit(1)
    data = json.dumps({"sources": sources, "lineage": lineage, "timeline": timeline}, ensure_ascii=False)
    data = data.replace("</", "<\\/")  # keep </script> out of the inline JSON
    with open(os.path.join(ROOT, "viz", "template.html"), encoding="utf-8") as f:
        html = f.read()
    out = os.path.join(ROOT, "viz", "carter-explorer.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html.replace("/*DATA*/", data, 1))
    print(f"OK: {len(lineage['people'])} people, {len(timeline['events'])} events, "
          f"{len(sources['sources'])} sources -> {os.path.relpath(out, ROOT)}")


if __name__ == "__main__":
    main()
