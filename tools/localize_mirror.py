#!/usr/bin/env python3
"""Rewrite links inside the mirrored Berkeley edition so it can be browsed offline.

Absolute (https://christchurch1735.org/robert-king-carter-papers/...) and root-relative
(/robert-king-carter-papers/...) links become relative paths. Links to pages that were not
mirrored are left pointing at the live site. Safe to run repeatedly.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIRROR = os.path.join(ROOT, "sources", "carter-papers-berkeley")
PAT = re.compile(r'(href|src)="(?:https?://christchurch1735\.org)?/robert-king-carter-papers/([^"#?]*)([^"]*)"')

changed = 0
for dirpath, _, files in os.walk(MIRROR):
    for name in files:
        if not name.endswith(".html"):
            continue
        path = os.path.join(dirpath, name)
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()

        def fix(m):
            target = m.group(2) or "index.html"
            local = os.path.join(MIRROR, target)
            if not os.path.exists(local):
                return f'{m.group(1)}="https://christchurch1735.org/robert-king-carter-papers/{m.group(2)}{m.group(3)}"'
            return f'{m.group(1)}="{os.path.relpath(local, dirpath)}{m.group(3)}"'

        new = PAT.sub(fix, text)
        if new != text:
            with open(path, "w", encoding="utf-8") as f:
                f.write(new)
            changed += 1
print(f"rewrote links in {changed} files")
