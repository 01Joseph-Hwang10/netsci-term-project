#!/usr/bin/env python3
"""
Generate the 24-slide, self-contained term-project deck with deckcraft-cli.

Design: tweakcn "Claude" theme colors (measured in-browser), dark warm
palette, real photos from Unsplash, diagrams + data figures.

Numbers are injected from results/*.json at generation time.

Run with: /opt/homebrew/Caskroom/miniforge/base/envs/netsci/bin/python scripts/make_deck_v2.py
Writes: deck/final-deck.pptx (+ deck/deck.cmds)
"""

import json
import os
import subprocess

STATS = json.load(open("results/stats.json", encoding="utf-8"))
VAL = json.load(open("results/validation.json", encoding="utf-8"))
NULL = json.load(open("results/null_model.json", encoding="utf-8"))

CMD_PATH = "deck/deck.cmds"
OUT_PPTX = "deck/final-deck.pptx"
FIGS = "assets/figures"
PHOTOS = "assets/photos"

# Claude theme (tweakcn) — measured hex values
BG = "#262624"
PANEL = "#1B1B19"
TEXT = "#C3C0B6"
TEXT_DIM = "#8A877D"
ACCENT = "#D97757"   # terracotta
VIOLET = "#9C87F5"
GREEN = "#81B29A"
YELLOW = "#E0A458"
TEAL = "#6FB3A0"
BLUE = "#8AB4F8"
PRIMARY = ACCENT
GREY = "#6E6B63"

W, H = 960, 540


def q(v, d=3):
    return f"{v:.{d}f}"


def rect(x, y, w, h, color, radius=False):
    """Insert a filled rectangle: insert + fill in one command-pair string."""
    preset = "roundRect" if radius else "rect"
    ins = f'shape.insert={{"preset":"{preset}","rect":[{x},{y},{w},{h}]}}'
    fill = f'shape.fill={{"color":"{color}"}}'
    return ins + "\n" + fill


BODY_FONT = "Avenir"
HEAD_FONT = "Avenir Next"


def textbox(x, y, w, h, text, color=TEXT, font=BODY_FONT):
    """Insert a text box; text pre-colored and set in the given family."""
    ins = f'insert.textBox={{"rect":[{x},{y},{w},{h}],"text":"{text}"}}'
    return (
        ins
        + "\n" + f'format.font={{"family":"{font}"}}'
        + "\n" + f'format.color={{"color":"{color}"}}'
    )


def picture(path, x, y, w, h):
    return f'insert.picture={{"path":"{path}","rect":[{x},{y},{w},{h}]}}'


def slide(title=""):
    return f'slide.new={{"layout":"blank","title":"{title}"}}'


def set_bg():
    """Set the real slide background (design.background), theme BG."""
    return f'''design.background={{"color":"{BG}","all":false}}'''


commands: list[str] = []
add = commands.append

add('file.new={"size":[960,540],"blank":true}')
# Theme fonts: Avenir Next for headings, Avenir for body
add('design.fonts={"major":"Avenir Next","minor":"Avenir"}')


# ============================================================ S1 TITLE
add(slide("Do Hyperlinks Know Music History?"))
add(set_bg())
add(picture(f"{PHOTOS}/orchestra-dark.jpg", 500, 55, 460, 307))  # AR preserved (1.5)
add(rect(480, 0, 14, H, ACCENT))
add(textbox(40, 120, 420, 60, "Do Hyperlinks Know\\nMusic History?", font=HEAD_FONT))
add('format.size={"size":36}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
add(textbox(40, 250, 420, 90,
    "Community detection in the Wikipedia neighborhood of Beethoven's Fifth\\n\\n"
    "Network Science · Term Project · Fall 2026"))
add('format.size={"size":14}')
add('format.color={"color":"' + TEXT + '"}')

# ============================================================ S2 MOTIVATION
add(slide("Why this network?"))
add(set_bg())
add(picture(f"{PHOTOS}/beethoven-bust.jpg", 80, 95, 270, 405))  # AR preserved (0.67)
add(textbox(40, 56, 500, 30, "Why this network?", font=HEAD_FONT))
add('format.size={"size":28}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
add(textbox(470, 110, 450, 380,
    "Wikipedia is a mind made of links.\\n\\n"
    "Music historians organize it by eras, composers, and forms — but the links were written by thousands of independent editors, with no taxonomy in hand.\\n\\n"
    "So a question hides in the wiring: if we only look at who links to whom, does music history reappear on its own?\\n\\n"
    "Our seed is the most canonical artifact we could find: Symphony No. 5 (Beethoven) — the four-note motif that opens the door to composers, instruments, performers, and even Disney."))
add('format.size={"size":13.5}')

# ============================================================ S3 QUESTION
add(slide("The question"))
add(set_bg())
add(rect(40, 90, 880, 120, PANEL))
add(textbox(60, 118, 840, 70,
    "Can the link structure of Wikipedia alone recover the structure of music history?"))
add('format.size={"size":22}')
add('format.color={"color":"' + ACCENT + '"}')
add(textbox(40, 240, 420, 240,
    "What we get to use:\\n\\n• article titles\\n• hyperlink directions\\n• nothing else"))
add(textbox(500, 240, 420, 240,
    "What we test against:\\n\\n• musicological era labels\\n• article-type labels\\n• both from Wikipedia categories, not from us"))
add('format.size={"size":13.5}')

# ============================================================ S4 CRAWL PIPELINE
add(slide("Building the network"))
add(set_bg())
add(textbox(40, 50, 600, 30, "Building the network", font=HEAD_FONT))
add('format.size={"size":28}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
add(picture(f"{FIGS}/fig_crawl_pipeline.png", 259, 95, 442, 260))  # AR preserved (1.7)
add(textbox(40, 380, 880, 130,
    "MediaWiki Action API, two hops out from the seed. The raw pool explodes — 47,933 pages — so we keep only pages that at least 8 different neighborhood articles link to (K = 8),\\n"
    "and we remove citation plumbing (ISBN, DOI, OCLC, Wayback Machine...) that cites machinery, not music. Result: 1,427 articles, 20,506 directed edges."))
add('format.size={"size":12.5}')

# ============================================================ S5 DATA DEFINITIONS
add(slide("What one edge means"))
add(set_bg())
add(textbox(40, 50, 700, 30, "What one edge means", font=HEAD_FONT))
add('format.size={"size":28}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
add(textbox(40, 110, 430, 380,
    "An edge A → B exists when article A's body links to article B.\\n\\n"
    "Direction matters: the seed links out to 250 articles, but only about 60 of them link back (reciprocity 0.20).\\n\\n"
    "We kept only links between articles that both survived the K = 8 filter — every edge is inside the neighborhood.\\n\\n"
    "Duplicated links in one article (same target twice) are counted once."))
add(picture(f"{PHOTOS}/sheet-music.jpg", 560, 105, 213, 280))  # AR preserved (0.76)
add(textbox(500, 400, 420, 60,
    "1,427 nodes · 20,506 directed edges · density 0.010"))
add('format.size={"size":13}')

# ============================================================ S6 VISUALIZE
add(slide("The whole network (Requirement 1)"))
add(set_bg())
add(textbox(40, 40, 700, 30, "The whole network (Requirement 1)", font=HEAD_FONT))
add('format.size={"size":26}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
add(picture(f"{FIGS}/network.png", 300, 88, 574, 410))  # AR preserved (1.4)
add(textbox(30, 110, 185, 350,
    "One figure, six colors.\\n\\n"
    "Color = Louvain community.\\n"
    "Size = in-degree.\\n\\n"
    "Six clusters, visibly separated —\\n"
    "not a hairball. The structure\\nclaim starts here."))
add('format.size={"size":12}')

# ============================================================ S7 HUBS
add(slide("The network has clear hubs"))
add(set_bg())
add(textbox(40, 40, 700, 30, "The network has clear hubs", font=HEAD_FONT))
add('format.size={"size":26}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
add(picture(f"{FIGS}/fig_degree_rank.png", 40, 95, 600, 240))
add(textbox(660, 95, 270, 400,
    "Top in-degree:\\n\\n1. Beethoven (121)\\n2. Symphony No. 5 (111)\\n3. Symphony No. 6 (78)\\n4. Mozart (72)\\n5. IMSLP (70)\\n\\n"
    "Average in-degree is "
    + q(STATS["avg_in_degree"], 1)
    + " — hubs are 8-30x above average."))
add(textbox(40, 350, 600, 150,
    "Both degree distributions follow a heavy tail: a few articles collect most links.\\n"
    "This is the shape every null model has to respect before we can claim anything else."))
add('format.size={"size":12.5}')

# ============================================================ S8 SMALL WORLD
add(slide("A small world with real neighborhoods"))
add(set_bg())
add(textbox(40, 40, 860, 30, "A small world with real neighborhoods", font=HEAD_FONT))
add('format.size={"size":26}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
metrics = [
    ("Clustering C", q(STATS["clustering_undirected"], 3), "vs 0.010 for Erdős–Rényi at this density — 36x higher"),
    ("Average path", q(STATS["avg_shortest_path_undirected_largest"], 2), "ER expectation 2.73 — equally small"),
    ("Reciprocity", q(STATS["reciprocity"], 2), "only 1 in 5 links is two-way"),
    ("Components", "1 weak · 1,190 strong", "connected as a whole; directed flow is one-way dominated"),
]
y = 110
for name, value, note in metrics:
    add(rect(40, y, 880, 84, PANEL))
    add(textbox(60, y + 10, 200, 60, name, font=HEAD_FONT))
    add('format.size={"size":15}')
    add('format.color={"color":"' + ACCENT + '"}')
    add('format.bold=true')
    add(textbox(270, y + 10, 180, 60, value))
    add('format.size={"size":20}')
    add(textbox(460, y + 14, 440, 64, note))
    add('format.size={"size":12}')
    y += 96
add(textbox(40, 505, 880, 30,
    "High clustering + short paths = the classic small-world signature: local worlds, globally reachable."))
add('format.size={"size":12.5}')

# ============================================================ S9 METHOD
add(slide("How we found communities"))
add(set_bg())
add(textbox(40, 40, 860, 30, "How we found communities (Requirement 2 methods)", font=HEAD_FONT))
add('format.size={"size":24}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
add(textbox(40, 100, 540, 260,
    "Modularity Q measures how much more within-community linking a network has than a configuration model would give the same degrees — the fraction of edges that stay inside communities minus what pure chance would give.\\n\\n"
    "Louvain finds partitions greedily: move nodes where Q rises fastest, collapse, repeat. Fast enough for millions of nodes — and it is what NetworkX ships."))
add(textbox(40, 400, 540, 40, "The formula, and the number it gives us:", font=HEAD_FONT))
add(picture(f"{PHOTOS}/piano-keys.jpg", 620, 100, 195, 260))  # AR preserved (0.75)
add(textbox(520, 380, 400, 110,
    "We run Louvain on the undirected projection (standard practice),\\nseed fixed at 42, resolution 1.0."))
add('format.size={"size":12.5}')

# ============================================================ S10 COMMUNITIES RESULT
add(slide("Six communities, Q = " + q(STATS["modularity_louvain"])))
add(set_bg())
add(textbox(40, 40, 860, 30, "Six communities, Q = " + q(STATS["modularity_louvain"]), font=HEAD_FONT))
add('format.size={"size":26}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
rows = [
    ("C0 · 412", "Classical core", "seed, Mozart, Haydn, Bach, New Grove, sonata form", PRIMARY),
    ("C1 · 272", "20th-century performers", "Stokowski, Bernstein, Karajan, Stravinsky", VIOLET),
    ("C2 · 260", "Romantic composers", "Beethoven, Brahms, Schubert, Wagner, Liszt", GREEN),
    ("C3 · 230", "Fantasia / reception", "Rite of Spring, Nutcracker, Mickey Mouse", YELLOW),
    ("C4 · 188", "Instruments", "bassoon, timpani, oboe, orchestra", TEAL),
    ("C5 · 65", "Press & reference", "NYT, Oxford UP, musicology", GREY),
]
y = 105
for tag, name, members, color in rows:
    add(rect(40, y, 880, 62, PANEL))
    add(rect(40, y, 8, 62, color))
    add(textbox(64, y + 8, 90, 46, tag, font=HEAD_FONT))
    add('format.size={"size":14}')
    add('format.color={"color":"' + color + '"}')
    add('format.bold=true')
    add(textbox(170, y + 8, 220, 46, name, font=HEAD_FONT))
    add('format.size={"size":14}')
    add(textbox(400, y + 10, 500, 46, members))
    add('format.size={"size":12}')
    y += 70

# ============================================================ S11 COMMUNITY COMPOSITION
add(slide("What each community is made of"))
add(set_bg())
add(textbox(40, 40, 860, 30, "What each community is made of", font=HEAD_FONT))
add('format.size={"size":26}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
add(picture(f"{FIGS}/fig_community_type.png", 60, 90, 560, 306))
add(textbox(640, 100, 290, 390,
    "The clusters have distinct jobs:\\n\\n"
    "• C2 is almost pure composers\\n"
    "• C3 is almost pure media\\n"
    "• C4 is instruments\\n"
    "• C1 mixes performers + institutions\\n\\n"
    "Labeled 627/1,427 articles (44%) from Wikipedia categories."))
add('format.size={"size":12.5}')

# ============================================================ S12 ERA COMPOSITION
add(slide("And the eras land where history says"))
add(set_bg())
add(textbox(40, 40, 860, 30, "And the eras land where history says", font=HEAD_FONT))
add('format.size={"size":26}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
add(picture(f"{FIGS}/fig_era_timeline.png", 60, 90, 560, 295))
add(textbox(640, 100, 290, 390,
    "Era labels per community:\\n\\n"
    "• C2: 71% Romantic\\n"
    "• C1: 80% Modern\\n"
    "• C0: 56% Classical\\n\\n"
    "Era purity 0.69 · NMI 0.30 · ARI 0.34\\n"
    "against textbook periodization."))
add('format.size={"size":12.5}')

# ============================================================ S13 BEETHOVEN SPLIT
add(slide("Beethoven is split in two"))
add(set_bg())
add(textbox(40, 40, 860, 30, "Beethoven is split in two — and history agrees", font=HEAD_FONT))
add('format.size={"size":24}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
add(picture(f"{FIGS}/fig_ego_seed.png", 40, 90, 520, 350))
add(textbox(580, 100, 350, 400,
    "The composer page sits with the Romantics (C2).\\n\\n"
    "His Fifth — our seed — sits with the Classical core (C0).\\n\\n"
    "Musicology has said this for a century: Beethoven the bridge, early works Classical, the 'heroic' middle opening the Romantic door.\\n\\n"
    "We did not put him there. The links did."))
add('format.size={"size":13}')

# ============================================================ S14 FANTASIA
add(slide("The cluster music history doesn't have a name for"))
add(set_bg())
add(textbox(40, 40, 860, 30, "The cluster music history doesn't have a name for", font=HEAD_FONT))
add('format.size={"size":24}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
add(picture(f"{PHOTOS}/conductor.jpg", 40, 95, 380, 253))
add(textbox(450, 100, 470, 400,
    "C3 binds The Rite of Spring, The Nutcracker, and Beethoven's Fifth through one fact: Disney used them in Fantasia (1940).\\n\\n"
    "Mickey Mouse is 3 hops from Beethoven — but the wiring makes them neighbors.\\n\\n"
    "No musicological taxonomy contains this cluster. Links record cultural reception, and reception is real structure."))
add('format.size={"size":13}')

# ============================================================ S15 PAGERANK
add(slide("Popularity is not importance"))
add(set_bg())
add(textbox(40, 40, 860, 30, "Popularity is not importance", font=HEAD_FONT))
add('format.size={"size":26}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
add(picture(f"{FIGS}/fig_pagerank_indegree.png", 40, 90, 600, 393))
add(textbox(660, 100, 270, 400,
    "PageRank weighs who links to you, not just how many.\\n\\n"
    "Most articles sit near the diagonal.\\n\\n"
    "The outliers are the story:\\n\\n"
    "• above: linked by the right pages\\n"
    "• below: raw link counts overstate them"))
add('format.size={"size":12.5}')

# ============================================================ S16 PR CASE STUDIES
add(slide("Three articles the links elevate"))
add(set_bg())
add(textbox(40, 40, 860, 30, "Three articles the links elevate", font=HEAD_FONT))
add('format.size={"size":26}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
cases = [
    ("Gustav Nottebohm", "in-degree 3 → 4.4x expected PageRank",
     "Beethoven's own sketch-study scholar. Linked from the seed and from the scholarship around it — an authority link, not a popular one."),
    ("Morse code", "in-degree 5 → 3.8x expected PageRank",
     "The seed's famous 'fate' motif reading. WWII 'V for Victory' ties Beethoven, the SOE, and Churchill into one rerouted link web."),
    ("Symphony No. 7 (Beethoven)", "in-degree 18 → PR/in ratio 2x the No. 9's",
     "Linked by every sibling symphony plus conductors — the Beethoven cycle acts as a PageRank family subsidy."),
]
y = 100
for title, metric, body in cases:
    add(rect(40, y, 880, 118, PANEL))
    add(rect(40, y, 8, 118, VIOLET))
    add(textbox(64, y + 8, 380, 40, title, font=HEAD_FONT))
    add('format.size={"size":15}')
    add('format.bold=true')
    add(textbox(64, y + 48, 380, 60, metric))
    add('format.size={"size":12}')
    add('format.color={"color":"' + ACCENT + '"}')
    add(textbox(470, y + 10, 430, 100, body))
    add('format.size={"size":12}')
    y += 130

# ============================================================ S17 NULL MODELS IDEA
add(slide("But is it just the hubs? (Requirement 3)"))
add(set_bg())
add(textbox(40, 40, 860, 30, "But is it just the hubs? (Requirement 3)", font=HEAD_FONT))
add('format.size={"size":24}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
add(picture(f"{FIGS}/fig_null_diagram.png", 40, 95, 880, 424))
add(textbox(40, 500, 880, 30,
    "High-degree articles look clustered in any network. We break the wiring and keep the degrees to find out."))
add('format.size={"size":12.5}')

# ============================================================ S18 NULL RESULT
add(slide("The communities survive the wrecking ball"))
add(set_bg())
add(textbox(40, 40, 860, 30, "The communities survive the wrecking ball", font=HEAD_FONT))
add('format.size={"size":26}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
add(picture(f"{FIGS}/null_modularity.png", 40, 90, 600, 393))
add(textbox(660, 100, 270, 400,
    "Observed Q = " + q(NULL["observed_modularity"]) + "\\n\\n"
    "Configuration model (100 runs):\\n"
    + q(NULL["config_model"]["mean"]) + " ± " + q(NULL["config_model"]["std"], 3)
    + "\\nz = " + f"{NULL['config_model']['z']:.0f}" + "\\n\\n"
    "Erdős–Rényi (100 runs):\\n"
    + q(NULL["erdos_renyi"]["mean"]) + " ± " + q(NULL["erdos_renyi"]["std"], 3)
    + "\\nz = " + f"{NULL['erdos_renyi']['z']:.0f}" + "\\n\\n"
    "The observed value is far outside every null — not an accident of hub degrees."))
add('format.size={"size":12}')

# ============================================================ S19 NEGATIVE SPACE
add(slide("What the links get wrong"))
add(set_bg())
add(textbox(40, 40, 860, 30, "What the links get wrong", font=HEAD_FONT))
add('format.size={"size":26}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
add(textbox(40, 100, 440, 400,
    "Baroque vanishes: only 24 era-labeled articles, no Baroque community.\\n\\n"
    "C5 is noise — press and identifiers that link everywhere.\\n\\n"
    "Era purity 0.69 means 31% of labeled articles sit in the 'wrong' era cluster."))
add(textbox(520, 100, 400, 400,
    "Why that is honest, not failure:\\n\\n"
    "• Wikipedia's Baroque coverage is thinner than its Romantic coverage\\n"
    "• reception (C3) legitimately outweighs era for some works\\n"
    "• a 44% label coverage bounds every purity number we quote\\n\\n"
    "A negative result, clearly explained, still counts (per the assignment)."))
add('format.size={"size":13}')

# ============================================================ S20 CRAWL NUMBERS
add(slide("The crawl at a glance"))
add(set_bg())
add(textbox(40, 40, 860, 30, "The crawl at a glance", font=HEAD_FONT))
add('format.size={"size":26}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
crawls = [
    ("251", "articles crawled (seed + 250 one-hop)"),
    ("47,933", "raw two-hop pages discovered"),
    ("K = 8", "in-link threshold that defines the neighborhood"),
    ("1,427 / 20,506", "final nodes / directed edges"),
    ("100 × 2", "null-model runs (configuration + Erdős–Rényi)"),
]
y = 105
for big, small in crawls:
    add(rect(40, y, 880, 66, PANEL))
    add(textbox(70, y + 8, 220, 50, big, font=HEAD_FONT))
    add('format.size={"size":24}')
    add('format.color={"color":"' + ACCENT + '"}')
    add('format.bold=true')
    add(textbox(320, y + 16, 580, 40, small))
    add('format.size={"size":13.5}')
    y += 78
add(textbox(40, 505, 880, 30,
    "MediaWiki API only — no HTML scraping; User-Agent, maxlag and 0.6 s delays throughout."))
add('format.size={"size":12}')

# ============================================================ S21 METHOD LIMITS
add(slide("Known limitations"))
add(set_bg())
add(textbox(40, 40, 860, 30, "Known limitations", font=HEAD_FONT))
add('format.size={"size":26}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
limits = [
    ("Two hops out is one neighborhood", "links into the seed (other articles pointing at it) were not crawled; a full undirected neighborhood could differ"),
    ("K = 8 is a choice", "stable at K = 7–9 (1,069–2,069 nodes), but it defines the network's size"),
    ("Louvain on undirected projection", "directed community detection exists but is less standard; direction is analyzed via reciprocity instead"),
    ("Weak ground truth", "category labels are Wikipedia's own taxonomy; purity/NMI inherit its biases (44% coverage)"),
    ("One seed", "a different seed samples a different slice of the link graph; Q and clusters are local, not global"),
]
y = 100
for title, body in limits:
    add(rect(40, y, 880, 74, PANEL))
    add(textbox(64, y + 8, 380, 60, title, font=HEAD_FONT))
    add('format.size={"size":14}')
    add('format.color={"color":"' + YELLOW + '"}')
    add('format.bold=true')
    add(textbox(470, y + 10, 430, 60, body))
    add('format.size={"size":11.5}')
    y += 82

# ============================================================ S22 TAKEAWAYS
add(slide("What we learned"))
add(set_bg())
add(textbox(40, 40, 860, 30, "What we learned", font=HEAD_FONT))
add('format.size={"size":26}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
lessons = [
    ("Structure is real", "Q = " + q(NULL["observed_modularity"]) + ", z ≈ 200 against degree-preserving nulls — community structure is not a degree artifact"),
    ("History leaks into wiring", "Romantic cluster (purity 0.71), Classical core, the Beethoven split — all recovered without labels"),
    ("Wiring also records reception", "the Fantasia cluster is invisible to musicological taxonomies but obvious in links"),
    ("Popularity ≠ importance", "PageRank and in-degree disagree; the disagreements (Nottebohm, Morse code) are the interesting articles"),
    ("The method travels", "same pipeline applies to any seed: a disease gene, a subway line, a philosopher"),
]
y = 100
for title, body in lessons:
    add(rect(40, y, 880, 74, PANEL))
    add(rect(40, y, 8, 74, GREEN))
    add(textbox(64, y + 8, 300, 60, title, font=HEAD_FONT))
    add('format.size={"size":14.5}')
    add('format.color={"color":"' + GREEN + '"}')
    add('format.bold=true')
    add(textbox(390, y + 10, 510, 60, body))
    add('format.size={"size":12}')
    y += 82

# ============================================================ S23 THANKS
add(slide("Thank you"))
add(set_bg())
add(picture(f"{PHOTOS}/orchestra-mono.jpg", 0, 0, W, H))
add(rect(0, 180, W, 180, PANEL))
add(textbox(60, 210, 840, 50, "Do hyperlinks know music history?", font=HEAD_FONT))
add('format.size={"size":28}')
add('format.color={"color":"' + ACCENT + '"}')
add(textbox(60, 270, 840, 60,
    "Partially — and the parts they get wrong are the parts history forgot to name.\\n\\nQuestions welcome."))
add('format.size={"size":15}')

# ============================================================ S24 APPENDIX
add(slide("Appendix"))
add(set_bg())
add(textbox(40, 40, 860, 30, "Appendix — numbers behind the slides", font=HEAD_FONT))
add('format.size={"size":24}')
add('format.color={"color":"' + ACCENT + '"}')
add('format.bold=true')
add(picture(f"{FIGS}/community_sizes.png", 40, 90, 440, 220))
add(picture(f"{FIGS}/degree_dist.png", 500, 90, 440, 176))
add(textbox(40, 330, 440, 180,
    "Community sizes (Louvain, seed 42).\\nLargest C0 = 412; smallest C5 = 65.\\n\\nFull stats: results/stats.json\\nValidation: results/validation.json\\nNull runs: results/null_model.json"))
add('format.size={"size":11.5}')
add(textbox(500, 280, 440, 230,
    "In/out degree histograms (log-log).\\nIn-tail max 121 (Beethoven);\\nout-tail max 327 (list-like reference pages)."))
add('format.size={"size":11.5}')

add('file.save={"path":"' + OUT_PPTX + '","format":"pptx"}')

os.makedirs("deck", exist_ok=True)
with open(CMD_PATH, "w", encoding="utf-8") as handle:
    handle.write("\n".join(commands) + "\n")
print(f"wrote {CMD_PATH} ({len(commands)} commands)")

result = subprocess.run(
    ["deckcraft-cli", "run", "--cmd-file", CMD_PATH],
    capture_output=True, text=True, timeout=600,
)
tail = (result.stdout or "").strip().splitlines()[-6:]
print("\n".join(tail))
if result.returncode != 0:
    print((result.stderr or "")[-1500:])
    raise SystemExit(f"deckcraft-cli failed: exit {result.returncode}")
print(f"OK -> {OUT_PPTX}")

# ============================================================
# Post-process: inject native OMML math (Equation) into the saved PPTX.
# deckcraft-cli has no equation command, so we add real PowerPoint math
# (m:oMath) XML directly — editable in PowerPoint's equation editor.
# ============================================================
import re
import zipfile
import shutil as _shutil

OMML_MODULARITY = (
    '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
    '<m:r><m:rPr><m:sty m:val="p"/></m:rPr><a:rPr lang="en-US" sz="1600" b="1">'
    '<a:solidFill><a:srgbClr val="D97757"/></a:solidFill></a:rPr><m:t>Q=</m:t></m:r>'
    # Q = sum over communities c of [ l_c/m - (d_c/2m)^2 ]
    '<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/></m:naryPr>'
    '<m:sub><m:r><a:rPr lang="en-US" sz="1400"/><m:t>c</m:t></m:r></m:sub>'
    '<m:sup><m:r><a:rPr lang="en-US" sz="1400"/><m:t/></m:r></m:sup>'
    '<m:e><m:d><m:dPr><m:begChr m:val="["/><m:endChr m:val="]"/></m:dPr><m:e>'
    '<m:f><m:num><m:sSub><m:e><m:r><a:rPr lang="en-US" sz="1400"/><m:t>l</m:t></m:r></m:e>'
    '<m:sub><m:r><a:rPr lang="en-US" sz="1400"/><m:t>c</m:t></m:r></m:sub></m:sSub></m:num>'
    '<m:den><m:r><a:rPr lang="en-US" sz="1400"/><m:t>m</m:t></m:r></m:den></m:f>'
    '<m:r><a:rPr lang="en-US" sz="1400"><a:solidFill><a:srgbClr val="C3C0B6"/></a:solidFill></a:rPr><m:t>−</m:t></m:r>'
    '<m:sSup><m:e><m:d><m:dPr><m:begChr m:val="("/><m:endChr m:val=")"/></m:dPr><m:e>'
    '<m:f><m:num><m:sSub><m:e><m:r><a:rPr lang="en-US" sz="1400"/><m:t>d</m:t></m:r></m:e>'
    '<m:sub><m:r><a:rPr lang="en-US" sz="1400"/><m:t>c</m:t></m:r></m:sub></m:sSub></m:num>'
    '<m:den><m:r><a:rPr lang="en-US" sz="1400"/><m:t>2m</m:t></m:r></m:den></m:f>'
    '</m:e></m:d></m:e><m:sup><m:r><a:rPr lang="en-US" sz="1400"/><m:t>2</m:t></m:r></m:sup></m:sSup>'
    '</m:e></m:d></m:e></m:nary></m:oMath>'
)


def inject_omml(pptx_path: str) -> None:
    """Insert the modularity equation as a native equation box on the method slide.

    The method slide is the one containing the sentinel text
    'The formula, and the number it gives us'. We append an <p:graphicFrame>-free inline
    shape: a text box whose body holds <m:oMath> inside <a:p>.
    """
    from lxml import etree

    ns_p = "http://schemas.openxmlformats.org/presentationml/2006/main"
    ns_a = "http://schemas.openxmlformats.org/drawingml/2006/main"
    ns_m = "http://schemas.openxmlformats.org/officeDocument/2006/math"

    tmp = pptx_path + ".tmp"
    with zipfile.ZipFile(pptx_path) as zin:
        items = zin.infolist()
        data = {i.filename: zin.read(i.filename) for i in items}

    target = None
    for name in list(data):
        m = re.match(r"ppt/slides/slide(\d+)\.xml$", name)
        if not m:
            continue
        xml = data[name].decode("utf-8")
        if "The formula, and the number it gives us" in xml:
            target = name
            break
    if target is None:
        print("OMML: sentinel slide not found; skipped")
        return

    root = etree.fromstring(data[target])
    sp_tree = root.find(f"{{{ns_p}}}cSld/{{{ns_p}}}spTree")

    # find the sentinel shape to get its id counter and position below it
    spTree_ns = f"{{{ns_p}}}sp"
    max_id = 0
    sentinel_off_y = 200
    for sp in sp_tree.iter(f"{{{ns_p}}}sp"):
        cNvPr = sp.find(f".//{{{ns_p}}}nvSpPr/{{{ns_p}}}cNvPr")
        if cNvPr is not None:
            try:
                max_id = max(max_id, int(cNvPr.get("id")))
            except (TypeError, ValueError):
                pass
        # sentinel y position
        txt = "".join(t.text or "" for t in sp.iter(f"{{{ns_a}}}t"))
        if "The formula, and the number it gives us" in txt:
            off = sp.find(f".//{{{ns_a}}}off")
            if off is not None:
                sentinel_off_y = int(off.get("y"))
    # pictures may carry ids too
    for pic in sp_tree.iter(f"{{{ns_p}}}pic"):
        cNvPr = pic.find(f".//{{{ns_p}}}nvPicPr/{{{ns_p}}}cNvPr")
        if cNvPr is not None:
            try:
                max_id = max(max_id, int(cNvPr.get("id")))
            except (TypeError, ValueError):
                pass

    # caption above the formula
    cap_xml = (
        f'<p:sp xmlns:p="{ns_p}" xmlns:a="{ns_a}">'
        f'<p:nvSpPr><p:cNvPr id="{max_id + 1}" name="Formula Caption"/>'
        f'<p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="730000" y="{sentinel_off_y + 420000}"/>'
        f'<a:ext cx="4600000" cy="420000"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
        f'<p:txBody><a:bodyPr wrap="square"/><a:lstStyle/><a:p><a:r>'
        f'<a:rPr lang="en-US" sz="1200"><a:solidFill><a:srgbClr val="C3C0B6"/></a:solidFill></a:rPr>'
        f'<a:t>Modularity — the quantity Louvain maximizes:</a:t></a:r></a:p></p:txBody></p:sp>'
    )
    math_sp_xml = (
        f'<p:sp xmlns:p="{ns_p}" xmlns:a="{ns_a}" xmlns:m="{ns_m}">'
        f'<p:nvSpPr><p:cNvPr id="{max_id + 2}" name="Modularity Equation"/>'
        f'<p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="680000" y="{sentinel_off_y + 900000}"/>'
        f'<a:ext cx="4600000" cy="800000"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
        f'<p:txBody><a:bodyPr wrap="square"/><a:lstStyle/>'
        f'<a:p><a:r><a:rPr lang="en-US" sz="1600"/></a:r>'
        f'<m:oMathPara><m:oMathParaPr><m:jc m:val="center"/></m:oMathParaPr>'
        + OMML_MODULARITY +
        '</m:oMathPara></a:p></p:txBody></p:sp>'
    )

    sp_tree.append(etree.fromstring(cap_xml))
    sp_tree.append(etree.fromstring(math_sp_xml))
    data[target] = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)

    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in items:
            zout.writestr(info, data[info.filename])
    _shutil.move(tmp, pptx_path)
    print(f"OMML: native equation injected into {target}")


inject_omml(OUT_PPTX)
