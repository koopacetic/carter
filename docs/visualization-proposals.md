# Ways to show and open up these documents (beyond a download folder)

Ordered roughly by value for effort. Items 1–4 are built in `viz/carter-explorer.html`; the rest are proposals. Every option keeps citations attached: each node, event, parcel or passage links back to a `data/sources.json` id, which links to both the local copy and the online original.

## Built in this project

1. **Cited lineage tree** (Lineage tab). Seven generations, with columns for the Corotoman line, the Cleve/Walker line, the hypothetical Byrd–Farley–Corbin line, and siblings and spouses. The line style encodes confidence: documented, reported, conflicting, hypothesis. Rebecca's ancestors are outlined, and clicking a person opens their sources and events.
2. **Filterable timeline** (Timeline tab). An overview strip covering 1640–1870, with King Carter's and Rebecca's lifespans as bands. You can filter events by category (land, business, politics, enslavement, estate, building, family), by person, or by text.
3. **Place map** (Map tab). Leaflet and OpenStreetMap markers for Corotoman, Christ Church, Shirley, Williamsburg, Nanzatico, the Occoquan and Brent Town tracts, Edgewood, Sweet Springs and other sites. Marker size reflects how many events happened there.
4. **Source browser** (Sources tab). A searchable catalog filtered by kind and access. It shows which people and events each document supports, so weakly supported claims stand out.

## Proposed next steps

5. **Corotoman chain-of-title diagram.** A Sankey or swimlane chart of who held Corotoman from 1652 to 1863, with each handoff labelled by its instrument (will, inheritance, division, guardianship, sale). Each handoff links to the deed or will. This is the clearest single picture of how King Carter's land reached Rebecca.
6. **Northern Neck land-patent map.** Import the Library of Virginia *Northern Neck Grants* index entries for grantee "Carter," 1702–1732, and the children's names, geocode them to county or watercourse, and animate accumulation by year. Pair it with the two agency periods (1702–11, 1722–32) to show how office drove acquisition. Where plats survive, georeference them over modern terrain in QGIS or MapLibre.
7. **Annotated document reader.** A side-by-side viewer with the page image (the archive.org JSTOR PDFs) on one side and the transcription on the other. Highlight named people, places, acreages and sums of money, and link each highlight to the lineage and timeline. Tools: IIIF with Mirador, or Recogito for manual annotation; spaCy for first-pass entity extraction on the Berkeley transcriptions.
8. **Full-text search over the corpus.** Index the roughly 1,500 Berkeley letter and diary pages, the VMHB will and inventory, the Red Book and the archive.org texts with Pagefind or Lunr so the static site stays serverless. Facet by year, correspondent and document type.
9. **Correspondence network.** Build a graph from the letter index (`indexltrs.html`) of King Carter's correspondents: London merchants, Fairfax trustees, overseers and family. Show it as a force-directed graph or chord diagram filtered by year, to show his business network over time.
10. **Enslaved community register.** Turn the 1733 inventory list [BERK-SLAVES; VMHB-1898-INV1] and the 1806 Edward Carter inventory [GMU-EDWARD1806] into a structured, searchable table: name, quarter or plantation, appraisal, family groupings. Then link it to the Enslaved.org / Journal of Slavery and Data Preservation formats. This puts people listed as property at the centre rather than in a footnote, and is the part of the collection most useful to descendants.
11. **Wealth-and-acreage chart across generations.** Compare King Carter (at least 295,000 acres, 734 enslaved people), John (about 52,000 acres), and Charles of Shirley (13,000+ acres in 13 counties, at least 710 enslaved people). The chart shows how the fortune was split among heirs. Cite each figure to its estate document.
12. **Story map / scrollytelling page.** A guided narrative ("From the King's house to the orphaned heiress") that steps through the map and timeline at the same time. Good for sharing with family members or a historical society.
13. **Graph database export.** Publish people, places, events and documents as a Neo4j, RDF or Wikidata-aligned dataset, for example by matching Wikidata items for Robert Carter I and Charles Hill Carter. Also export GEDCOM so the lineage can be loaded into genealogy software with its source citations attached.
14. **Evidence-confidence dashboard.** A matrix of claims against sources, showing which facts rest only on genealogy websites. This turns open-questions.md into a work queue that shrinks as originals are consulted.

## Practical notes

- All views read the same three JSON files, so a correction made once appears everywhere. Run `python3 tools/build_viz.py` and `python3 tools/build_docs.py` after editing `data/`.
- Keep scans and transcriptions in `sources/` with their archive.org or JSTOR identifiers. The early JSTOR items (before 1923) are public domain. Encyclopedia Virginia, the Red Book and Wikipedia copies are for personal research; link rather than republish them.
