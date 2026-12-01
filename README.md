# Do Hyperlinks Know Music History?

**Community detection in the Wikipedia neighborhood of Beethoven's Fifth**
*Network Science · Term Project · Fall 2026*

Two-hop hyperlink crawl from [Symphony No. 5 (Beethoven)](https://en.wikipedia.org/wiki/Symphony_No._5_(Beethoven)),
Louvain community detection, comparison against music-historical ground truth,
and significance testing against null models.

**Headline result**: the link structure alone recovers part of music history —
a Romantic-composer cluster (era purity 0.71), the Classical core, instruments,
and a Disney-*Fantasia* reception cluster that no musicological taxonomy has a
name for. Louvain modularity Q = 0.520 vs 0.140 ± 0.002 for degree-preserving
nulls (z ≈ 200, 100 runs).

## Repository layout

| Path | What it is |
|---|---|
| `deck/final-deck.pptx` | **Final slide deck (24 slides, 12-minute presentation)** — the deliverable |
| `deck/final-deck.pdf` | same deck as PDF (copy in `report/` too) |
| `deck/deck.cmds` | deckcraft-cli command script that builds the deck (reproducible) |
| `deck/final-deck-outline.md` | full text outline of every slide |
| `deck/final-deck.gif` | one-frame-per-slide preview GIF |
| `report/final-deck.pdf` | PDF export of the deck |
| `report/pages/` | rendered PNG of each slide |
| `assets/figures/` | all analysis figures (dark-theme PNGs) |
| `assets/photos/` | photos from Unsplash used in the deck |
| `assets/graphics/` | vector-editable exports (SVG / .vectorcraft / .figcraft) |
| `data/` | edge list, node list, category labels, build report |
| `results/` | computed statistics (stats, validation, null model, PageRank, communities) |
| `research/` | lecture-notes method digest + music-history ground-truth research |
| `scripts/` | full pipeline (crawl → build → label → analyze → null → validate → deck) |
| `materials/` | assignment brief, questions list, roadmap, seed survey |
| `lecture-notes/` | course notes (input material) |

## Pipeline (reproduce everything)

```bash
PY=/opt/homebrew/Caskroom/miniforge/base/envs/netsci/bin/python   # conda env: netsci

# 1. crawl: seed + two hops via MediaWiki API (resumable; ~1 h with rate limiting)
python3 scripts/crawl.py "Symphony No. 5 (Beethoven)"

# 2. build edge list (K=8 in-link threshold, citation plumbing removed)
python3 scripts/build_edgelist.py --min-indegree 8

# 3. fetch Wikipedia categories for every node (weak ground truth)
python3 scripts/fetch_categories.py

# 4. label nodes with (era, type) from categories
python3 scripts/label_nodes.py

# 5. core analysis: measures + Louvain + figures
$PY scripts/analyze.py

# 6. extra theme-matched figures (PageRank scatter, funnel, diagrams...)
$PY scripts/make_figures_extra.py
$PY scripts/restyle_dark_figures.py   # re-render base figures in deck theme

# 7. null models: 100 × configuration model + Erdős–Rényi
$PY scripts/null_model.py --runs 100

# 8. validate communities against music-history labels
$PY scripts/validate_communities.py

# 9. build the slide deck (numbers injected from results/*.json)
$PY scripts/make_deck.py
```

Steps 5–9 are deterministic (Louvain seed 42). Step 1 is resumable — interrupted
runs pick up from `tmp/crawl_raw.jsonl`.

## The question

> Can the link structure of Wikipedia alone recover the structure of music
> history? No era labels, no composer lists — only who links to whom.

Slides answer it with: crawl pipeline → network measures (small world: C = 0.364,
36× ER; ⟨d⟩ = 2.56) → six Louvain communities → validation against category
labels → null-model significance → interpretation and limitations.

## Data summary

- **1,427 articles** · **20,506 directed edges** (density 0.010, reciprocity 0.20)
- Six communities: Classical core (412), 20th-century performers (272),
  Romantic composers (260), *Fantasia*/reception (230), instruments (188),
  press & reference (65)
- Era purity 0.69 · NMI 0.30 · ARI 0.34 (44% label coverage)

## Credits

- Data: English Wikipedia via the [MediaWiki Action API](https://www.mediawiki.org/wiki/API:Main_page)
- Photos: [Unsplash](https://unsplash.com) (free-to-use license)
- Theme: [tweakcn](https://tweakcn.com) "Claude" palette (Avenir Next / Avenir)
- Tools: NetworkX, python-louvain, matplotlib, deckcraft-cli, pdfcraft-cli,
  ego-browser, [context-mode](https://ctx.lebo.sh)
