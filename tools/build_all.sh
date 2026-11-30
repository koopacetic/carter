#!/usr/bin/env sh
# Regenerate everything derived from data/: validated explorer, Markdown docs, and exports.
set -e
cd "$(dirname "$0")/.."
python3 -I tools/build_viz.py
python3 -I tools/build_docs.py
python3 -I tools/export_lineage.py
