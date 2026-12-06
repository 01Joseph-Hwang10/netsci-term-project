
	Do Hyperlinks Know
	Music History?
	Community detection in the Wikipedia neighborhood of Beethoven's Fifth
	Network Science · Term Project · Fall 2026

	Why this network?
	Wikipedia is a mind made of links.
	Music historians organize it by eras, composers, and forms — but the links were written by thousands of independent editors, with no taxonomy in hand.
	So a question hides in the wiring: if we only look at who links to whom, does music history reappear on its own?
	Our seed is the most canonical artifact we could find: Symphony No. 5 (Beethoven) — the four-note motif that opens the door to composers, instruments, performers, and even Disney.

	Can the link structure of Wikipedia alone recover the structure of music history?
	What we get to use:
	• article titles
	• hyperlink directions
	• nothing else
	What we test against:
	• musicological era labels
	• article-type labels
	• both from Wikipedia categories, not from us

	Building the network
	MediaWiki Action API, two hops out from the seed. The raw pool explodes — 47,933 pages — so we keep only pages that at least 8 different neighborhood articles link to (K = 8),
	and we remove citation plumbing (ISBN, DOI, OCLC, Wayback Machine...) that cites machinery, not music. Result: 1,427 articles, 20,506 directed edges.

	What one edge means
	An edge A → B exists when article A's body links to article B.
	Direction matters: the seed links out to 250 articles, but only about 60 of them link back (reciprocity 0.20).
	We kept only links between articles that both survived the K = 8 filter — every edge is inside the neighborhood.
	Duplicated links in one article (same target twice) are counted once.
	1,427 nodes · 20,506 directed edges · density 0.010

	The whole network (Requirement 1)
	One figure, six colors.
	Color = Louvain community.
	Size = in-degree.
	Six clusters, visibly separated —
	not a hairball. The structure
	claim starts here.

	The network has clear hubs
	Top in-degree:
	1. Beethoven (121)
	2. Symphony No. 5 (111)
	3. Symphony No. 6 (78)
	4. Mozart (72)
	5. IMSLP (70)
	Average in-degree is 14.4 — hubs are 8-30x above average.
	Both degree distributions follow a heavy tail: a few articles collect most links.
	This is the shape every null model has to respect before we can claim anything else.

	A small world with real neighborhoods
	Clustering C
	0.364
	vs 0.010 for Erdős–Rényi at this density — 36x higher
	Average path
	2.56
	ER expectation 2.73 — equally small
	Reciprocity
	0.20
	only 1 in 5 links is two-way
	Components
	1 weak · 1,190 strong
	connected as a whole; directed flow is one-way dominated
	High clustering + short paths = the classic small-world signature: local worlds, globally reachable.

	Four clicks, end to end
	Diameter
	4
	longest shortest path: 20th-century classical music → Franz Liszt → Allegro non troppo → Destino → 7 Wise Dwarfs — the far corner is a 1941 Disney short
	Center
	the seed
	radius 2 — Symphony No. 5 sits within 2 clicks of every article; it is the unique center of its own neighborhood
	Distribution
	median 3
	96% of article pairs are ≤ 3 clicks apart; only 4% need the full 4. Mean 2.56.
	Navigable core
	238 · 17%
	articles that reach each other following arrows alone (giant strong component); its directed diameter is 5 — the rest flows one way
	Short paths everywhere, the seed at the exact center — but direction still decides who can reach whom.

	How we found communities (Requirement 2 methods)
	Modularity Q measures how much more within-community linking a network has than a configuration model would give the same degrees — the fraction of edges that stay inside communities minus what pure chance would give.
	Louvain finds partitions greedily: move nodes where Q rises fastest, collapse, repeat. Fast enough for millions of nodes — and it is what NetworkX ships.
	The formula, and the number it gives us:
	We run Louvain on the undirected projection (standard practice),
	seed fixed at 42, resolution 1.0.
	Modularity — the quantity Louvain maximizes:

	Six communities, Q = 0.520
	C0 · 412
	Classical core
	seed, Mozart, Haydn, Bach, New Grove, sonata form
	C1 · 272
	20th-century performers
	Stokowski, Bernstein, Karajan, Stravinsky
	C2 · 260
	Romantic composers
	Beethoven, Brahms, Schubert, Wagner, Liszt
	C3 · 230
	Fantasia / reception
	Rite of Spring, Nutcracker, Mickey Mouse
	C4 · 188
	Instruments
	bassoon, timpani, oboe, orchestra
	C5 · 65
	Press & reference
	NYT, Oxford UP, musicology

	What each community is made of
	The clusters have distinct jobs:
	• C2 is almost pure composers
	• C3 is almost pure media
	• C4 is instruments
	• C1 mixes performers + institutions
	Labeled 627/1,427 articles (44%) from Wikipedia categories.

	And the eras land where history says
	Era labels per community:
	• C2: 71% Romantic
	• C1: 80% Modern
	• C0: 56% Classical
	Era purity 0.69 · NMI 0.30 · ARI 0.34
	against textbook periodization.

	Does era alignment exceed chance?
	1,000 label permutations  |  Fixed graph, fixed Louvain partition, 627 labeled articles.
	Purity: observed vs. random labels
	Observed
	69.2%
	Random mean
	39.6%
	+29.6 percentage points
	Shuffle era labels only; preserve era counts and the original community assignments.
	Agreement metrics
	Metric
	Observed
	Null mean
	Purity
	0.6922
	0.3963
	NMI
	0.3030
	0.0122
	ARI
	0.3360
	0.0001
	p = 0.000999
	All three metrics: 0 / 1,000 null scores reached observed.
	Conditional on the original partition and the 44% of articles with era labels.

	Beethoven is split in two — and history agrees
	The composer page sits with the Romantics (C2).
	His Fifth — our seed — sits with the Classical core (C0).
	Musicology has said this for a century: Beethoven the bridge, early works Classical, the 'heroic' middle opening the Romantic door.
	We did not put him there. The links did.

	Does the Beethoven split persist?
	50 random seeds  |  Same weighted graph and resolution = 1.0.
	Community count across runs
	6 communities: 45 / 50     ·     5 communities: 5 / 50
	Partition agreement
	Mean pairwise ARI = 0.785
	Q range: 0.5172–0.5261
	Mean era purity: 67.4% (range: 63.2–71.1%)
	Beethoven split
	50 / 50
	Biography and Symphony No. 5 remain in separate communities in every tested run.
	Stable across tested random seeds, not necessarily across resolution or crawl settings.

	The cluster music history doesn't have a name for
	C3 binds The Rite of Spring, The Nutcracker, and Beethoven's Fifth through one fact: Disney used them in Fantasia (1940).
	Mickey Mouse is 2 hops from Beethoven — Mickey → Fantasia (1940) → Beethoven: the wiring makes them neighbors.
	No musicological taxonomy contains this cluster. Links record cultural reception, and reception is real structure.

	Popularity is not importance
	PageRank weighs who links to you, not just how many.
	Most articles sit near the diagonal.
	The outliers are the story:
	• above: linked by the right pages
	• below: raw link counts overstate them

	Three articles the links elevate
	Gustav Nottebohm
	in-degree 3 → 4.4x expected PageRank
	Beethoven's own sketch-study scholar. Linked from the seed and from the scholarship around it — an authority link, not a popular one.
	Morse code
	in-degree 5 → 3.8x expected PageRank
	The seed's famous 'fate' motif reading. WWII 'V for Victory' ties Beethoven, the SOE, and Churchill into one rerouted link web.
	Symphony No. 7 (Beethoven)
	in-degree 18 → PR/in ratio 2x the No. 9's
	Linked by every sibling symphony plus conductors — the Beethoven cycle acts as a PageRank family subsidy.

	But is it just the hubs? (Requirement 3)
	High-degree articles look clustered in any network. We break the wiring and keep the degrees to find out.

	The communities survive the wrecking ball
	Observed Q = 0.520
	Configuration model (100 runs):
	0.140 ± 0.002
	z = 200
	Erdős–Rényi (100 runs):
	0.174 ± 0.003
	z = 133
	The observed value is far outside every null — not an accident of hub degrees.

	The result survives weight matching
	100 trials per null model  |  All graphs use unweighted undirected edges.
	Modularity Q — matched unweighted comparison
	Observed
	0.5126
	Configuration
	0.1403
	Erdős–Rényi
	0.1745
	Original weighted Q = 0.5201
	Unweighted Q = 0.5126  ·  5 communities
	Null diagnostics
	z = 186.32 / 129.93
	p = 0.009901 (both)
	Original edge overlap
	15.25% retained
	184,060 swaps per trial; every node degree preserved.
	No null trial reached observed Q. Edge overlap is a diagnostic, not proof of mixing.

	What the links get wrong
	Baroque vanishes: only 24 era-labeled articles, no Baroque community.
	C5 is noise — press and identifiers that link everywhere.
	Era purity 0.69 means 31% of labeled articles sit in the 'wrong' era cluster.
	Why that is honest, not failure:
	• Wikipedia's Baroque coverage is thinner than its Romantic coverage
	• reception (C3) legitimately outweighs era for some works
	• a 44% label coverage bounds every purity number we quote
	A negative result, clearly explained, still counts (per the assignment).

	The crawl at a glance
	251
	articles crawled (seed + 250 one-hop)
	47,933
	raw two-hop pages discovered
	K = 8
	in-link threshold that defines the neighborhood
	1,427 / 20,506
	final nodes / directed edges
	100 × 2
	null-model runs (configuration + Erdős–Rényi)
	MediaWiki API only — no HTML scraping; User-Agent, maxlag and 0.6 s delays throughout.

	Known limitations
	Two hops out is one neighborhood
	links into the seed (other articles pointing at it) were not crawled; a full undirected neighborhood could differ
	K = 8 is a choice
	stable at K = 7–9 (1,069–2,069 nodes), but it defines the network's size
	Louvain on undirected projection
	directed community detection exists but is less standard; direction is analyzed via reciprocity instead
	Weak ground truth
	category labels are Wikipedia's own taxonomy; purity/NMI inherit its biases (44% coverage)
	One seed
	a different seed samples a different slice of the link graph; Q and clusters are local, not global

	What we learned
	Structure is real
	Q = 0.520, z ≈ 200 against degree-preserving nulls — community structure is not a degree artifact
	History leaks into wiring
	Romantic cluster (purity 0.71), Classical core, the Beethoven split — all recovered without labels
	Wiring also records reception
	the Fantasia cluster is invisible to musicological taxonomies but obvious in links
	Popularity ≠ importance
	PageRank and in-degree disagree; the disagreements (Nottebohm, Morse code) are the interesting articles
	The method travels
	same pipeline applies to any seed: a disease gene, a subway line, a philosopher

	Do hyperlinks know music history?
	Partially — and the parts they get wrong are the parts history forgot to name.
	Questions welcome.

	Appendix — numbers behind the slides
	Community sizes (Louvain, seed 42).
	Largest C0 = 412; smallest C5 = 65.
	Full stats: results/stats.json
	Validation: results/validation.json
	Null runs: results/null_model.json
	In/out degree histograms (log-log).
	In-tail max 121 (Beethoven);
	out-tail max 327 (list-like reference pages).
