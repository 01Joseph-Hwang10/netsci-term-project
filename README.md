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
| `deck/final-deck.pptx` | **Final slide deck (29 slides, 12-minute presentation)** — the deliverable; the last slide is the filled Contributions table |
| `deck/contributions-slide.pptx` | standalone copy of the filled Contributions slide (the announcement's separate-file fallback) |
| `materials/` | assignment brief, questions list, roadmap, seed survey |
| `lecture-notes/` | course notes (input material) |


## The question

> Can the link structure of Wikipedia alone recover the structure of music
> history? No era labels, no composer lists — only who links to whom.

Slides answer it with: crawl pipeline → network measures (small world: C = 0.364,
36× ER; ⟨d⟩ = 2.56; diameter 4 with the seed at the exact center) → six Louvain
communities → validation against category labels → null-model significance →
interpretation and limitations.

## Data summary

- **1,427 articles** · **20,506 directed edges** (density 0.010, reciprocity 0.20)
- Undirected diameter 4 · radius 2 · median geodesic 3 · giant strong core 238 nodes (17%)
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
