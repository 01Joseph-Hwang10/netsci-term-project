# Do Hyperlinks Know Music History?

**English presentation script — Final deck · 29 slides**

Aligned to `deck/final-deck.pptx`. Supersedes *Revision 7 · 26 slides* (Kim Seongbeom, 2026-12-06): the three additional validation experiments are now in the deck, and every slide number below follows the final deck.

**What changed from Revision 7:**

- **Slide 14 (new)** — Era-label permutation test (1,000 permutations, p = 0.000999).
- **Slide 16 (new)** — Louvain stability across 50 random seeds (Beethoven split 50/50).
- **Slide 20** — Requirement 3 setup (was v7 slide 18).
- **Slide 22 (new)** — Weight-matched unweighted null comparison (z = 186.32 / 129.93). This resolves the weight-consistency question flagged in Revision 7.
- v7 slide 14 → 15, v7 15 → 17, v7 16–19 → 18–21, v7 20 → 23, v7 21–26 → 24–29.

Read the script aloud; the Q&A and verification notes at the end are reference only, not part of the spoken script.

---

## Slides

### 01 | Do Hyperlinks Know Music History?

Welcome. Our project asks whether Wikipedia hyperlinks alone can recover aspects of music history. We study the network around Beethoven's Fifth Symphony.

### 02 | Why this network?

Music history is conventionally organized by periods, composers, and musical forms. Wikipedia is instead organized through hyperlinks created by editors. Beethoven's Fifth Symphony offers a starting point connecting composers, performers, instruments, and popular culture.

### 03 | Research question

Our question is whether the link structure of Wikipedia alone can recover the structure of music history. We use article titles and directed hyperlinks to build the network; era and article-type labels are not used by the algorithm. We compare the communities with Wikipedia-derived labels afterward.

### 04 | Building the network

We began with Beethoven's Fifth Symphony and 250 direct neighbors. Crawling their outgoing links revealed 47,933 additional two-hop candidates. We retained two-hop candidates with at least eight incoming references and excluded citation infrastructure — ISBN, DOI, OCLC, Wayback Machine — machinery that cites, not music. That leaves 1,427 nodes and 20,506 directed edges. Outgoing links were collected only from the seed and first-hop pages.

### 05 | What one edge means

An edge from A to B means that A's body links to B; the reverse is not assumed. K equals eight is a practical cutoff, not a proven optimum. The seed has 111 reciprocal links out of 248 retained outgoing links — a 44.8 percent return rate. Network-wide reciprocity is about 20 percent, and directed density is about 0.010.

### 06 | The whole network (Requirement 1)

This is the full network — one figure, six colors, addressing the first requirement. Node size reflects in-degree and color indicates the six Louvain communities. We use a weighted undirected projection with weight one for one-way links and two for reciprocal links. The observed modularity is 0.520. Six clusters, visibly separated — not a hairball. The structure claim starts here.

### 07 | The network has clear hubs

The network has clear hubs. Beethoven leads in-degree with 121 incoming links, followed by the seed itself with 111, Symphony No. 6 with 78, Mozart with 72, and IMSLP with 70. The average in-degree is 14.4, so these hubs sit eight to thirty times above average. Both degree distributions follow a heavy tail: a few articles collect most links, and only 248 nodes have positive out-degree — the remaining zeros are omitted from the chart. A formal power-law fit is still future work. This is the shape every null model has to respect before we can claim anything else.

### 08 | A small world with real neighborhoods

The network shows the classic small-world signature. The weighted clustering coefficient is 0.364, twenty times higher than the 0.018 estimated for an Erdős–Rényi graph on this projection. The average undirected shortest path is 2.56, essentially as small as the ER estimate of 2.23. Reciprocity is about 20 percent: only one link in five is two-way. All nodes are connected as one weak component, but there are 1,190 strongly connected components, so directed flow is dominated by one-way links. High clustering plus short paths: local worlds, globally reachable.

### 09 | Four hops, end to end

To go beyond the mean shortest path, our teammate computed exact breadth-first-search distances. The undirected diameter is four hops, and the radius is two: Beethoven's Fifth Symphony is the unique center of its own neighborhood. The mean distance is 2.56 and the median is three; about 96 percent of distinct node pairs are within three hops. One longest shortest path connects twentieth-century classical music to a 1941 Disney short through Liszt, Allegro non troppo, and Destino. In the directed network, only 238 articles — about 17 percent — belong to the largest strongly connected component, whose directed diameter is five. These undirected hops are not literal clicks, and the two-hop sampling design already bounds the undirected diameter by four.

### 10 | How we found communities (Requirement 2 methods)

Modularity measures excess internal connectivity relative to a degree-based reference: Q equals the sum over communities of the fraction of edges that stay inside, minus what a configuration model with the same degrees would give. We apply Louvain, which alternates local node moves and aggregation, with resolution beta equal to one and random seed 42. The weighted undirected network yields six communities and modularity 0.520. No era labels are used. The formula follows Lecture Note 11, slide 2, in its weighted adaptation.

### 11 | Six communities, Q = 0.520

The six communities contain 412, 272, 260, 230, 188, and 65 articles. Their themes are assigned after examining representative members: a Classical core around the seed, Mozart, Haydn, and Bach; twentieth-century performers including Stokowski, Bernstein, and Karajan; Romantic composers from Beethoven to Wagner and Liszt; the Fantasia reception cluster; instruments; and press-and-reference infrastructure.

### 12 | What each community is made of

Community composition differs by article type. C2 is almost pure composers — 61 percent. C3 is almost pure media — 86 percent. C4 is instruments at 64 percent, and C1 mixes performers and institutions. We labeled 627 of 1,427 articles, about 44 percent, from Wikipedia categories. These are descriptive labels, not inputs to community detection.

### 13 | And the eras land where history says

We compare community membership with conventional musical eras using Wikipedia-derived labels. Among labeled articles, C2 is 71 percent Romantic, C1 is 80 percent Modern, and C0 is 56 percent Classical. Overall era purity is 0.69, NMI is 0.30, and ARI is 0.34 against textbook periodization. Labels cover 627 of 1,427 articles, so alignment is partial — and that raises the next question: is this alignment more than chance?

### 14 | Does era alignment exceed chance?

To answer that, our teammate ran a label permutation test. We keep the graph and the Louvain partition fixed, and shuffle only the era labels across the 627 labeled articles, preserving each era's count. We repeat this 1,000 times. The observed purity of 69.2 percent far exceeds the random mean of 39.6 percent — a gap of about 30 percentage points. The same holds for NMI, 0.3030 against a null mean of 0.0122, and ARI, 0.3360 against 0.0001. None of the 1,000 random draws reached the observed value on any metric, so all three metrics give p equal to 0.000999. The alignment clearly exceeds chance — conditional on the original partition and the 44 percent of articles with labels.

### 15 | Beethoven is split in two — and history agrees

The radial figure shows the seed's 250 direct out-links, colored by community — the neighborhood is not one topic. The composer's biography page sits with the Romantics in C2. His Fifth — our seed — sits with the Classical core, C0. Musicology has said this for a century: Beethoven the bridge, with early works Classical and the heroic middle period opening the door to Romanticism. We did not put him there. The links did.

### 16 | Does the Beethoven split persist?

Louvain depends on random seed, so we repeated the full analysis with 50 seeds, keeping the same weighted graph and resolution one. Six communities appeared in 45 of 50 runs and five communities in the other five. Partition agreement is high — the mean pairwise ARI across all 1,225 partition pairs is 0.785 — and modularity stays in a narrow band from 0.5172 to 0.5261, with mean era purity 67.4 percent. Most importantly, the Beethoven split holds in 50 of 50 runs: the biography and the Fifth remain in separate communities every time. The result is stable across the seeds we tested — not necessarily across resolution or crawl settings.

### 17 | The cluster music history doesn't have a name for

The Fantasia cluster illustrates cultural reception. The Rite of Spring and the Nutcracker appear in Fantasia 1940, while Beethoven's Fifth appears in Fantasia 2000. C3 contains 197 media articles out of 230. Mickey Mouse is two hops from Beethoven: Mickey links to Fantasia 1940, which links back to the Fifth — the wiring makes them neighbors. No musicological taxonomy contains this cluster. Links record cultural reception, and reception is real structure.

### 18 | Popularity is not importance

This figure compares in-degree with PageRank, a measure of structural centrality. The dashed line is PageRank proportional to in-degree — the benchmark, not a fitted trend. Above it means higher PageRank than the link-count benchmark; below it means lower. Most articles sit near the diagonal. The highlighted examples are illustrative cases, not statistically identified outliers. One caveat: 1,179 of 1,427 pages are dangling nodes with no out-links, and their rank mass is redistributed uniformly — a mild bias toward pages linked from active hubs.

### 19 | Three articles the links elevate

Nottebohm studied Beethoven's compositional sketches and has only three incoming links, yet his PageRank is 4.4 times the benchmark — an authority link, not a popular one; one scholarly journal supplies 77 percent of its link-driven inflow. Morse code connects the Fifth's fate motif with the wartime V-for-Victory campaign; its ratio is 3.8, and one source contributes 71 percent of its inflow. Finally, Symphony No. 7 sits at 0.90 times the benchmark while the Ninth sits at 0.43: the Ninth has 2.5 times the links but only 1.19 times the PageRank — sibling symphonies and conductors act as a family subsidy. These examples illustrate scholarly, historical, and structural connections without establishing causation.

### 20 | But is it just the hubs? (Requirement 3)

High-degree articles look clustered in almost any network, so the visible structure could be a degree artifact. To test whether random wiring alone explains the communities, we compare the network with two null models. The degree-preserving configuration-style rewiring retains each node's degree, controlling for hubs. The Erdős–Rényi model retains only the number of nodes and edges, controlling for size and density. For each model we generate 100 graphs, run Louvain on each, and compare the modularity distribution with the observed value using a histogram and a z-score.

### 21 | The communities survive the wrecking ball

The observed modularity is 0.520, far outside both null distributions. Each model was run 100 times. The degree-preserving baseline averages 0.140, the Erdős–Rényi baseline 0.174. The z-score — the observed value minus the null mean, divided by the null standard deviation — is about 200 and 133 respectively. This is evidence of stronger community structure under the implemented baselines: not an accident of hub degrees.

### 22 | The result survives weight matching

One fair objection remained: the original weighted network gives reciprocal links weight two, while the null models were effectively unweighted. So our teammate reran the entire comparison with all graphs on equal footing — unweighted, 1,427 nodes, 18,406 edges, 100 trials per model. The observed unweighted modularity is 0.5126, with five communities. Configuration averages 0.1403 and Erdős–Rényi 0.1745, giving z-scores of 186 and 130 and p equal to 0.009901 for both: no null trial reached the observed value. Each configuration trial applied 184,060 successful double-edge swaps, and every node degree was preserved. The conclusion does not depend on how we treated weights — though edge overlap, 15 percent, remains a diagnostic, not proof of complete mixing.

### 23 | What the links get wrong

Our results also reveal limits. Only 24 articles carry Baroque labels, and no community is dominated by Baroque — possibly reflecting our Beethoven-centered sample. C5 is press and reference infrastructure: semantic noise for era reconstruction, though not necessarily random structure. Era purity is 0.69 — 434 of 627 labeled articles match their community's dominant era; the remaining 193 are not necessarily misclassified, since cultural reception, as in C3, is another legitimate dimension. This is a negative result, clearly explained — and it still counts.

### 24 | The crawl at a glance

To summarize our data collection: we crawled 251 Wikipedia articles and discovered 47,933 two-hop candidates. The K-equals-eight threshold yielded 1,427 nodes and 20,506 directed edges. We ran 100 simulations for each of two null models. The crawl used the MediaWiki API only, with a proper User-Agent, maxlag, and a 0.6-second delay throughout.

### 25 | Known limitations

Our analysis is limited to a two-hop neighborhood around one seed. Incoming links to the seed were not independently crawled, so a full undirected neighborhood could differ. K equals eight is a practical choice, not a proven optimum — node counts are stable at K 7 to 9, though that range alone does not establish community stability. Louvain runs on an undirected projection; direction is analyzed through reciprocity instead. Wikipedia-derived era labels cover only 44 percent of articles, and purity inherits their biases. And with one seed, our Q and clusters are local, not global.

### 26 | What we learned

Wikipedia hyperlinks partially recover musical history. Observed modularity exceeds both randomized baselines — weighted and weight-matched — so community structure is not a degree artifact. The Romantic-dominant cluster, the Classical core, and the Beethoven split emerge without era labels, and the split survives every seed we tested. The Fantasia cluster reveals cultural reception beyond chronology. PageRank and in-degree measure different things, as Nottebohm and Morse code show. And the pipeline travels: the same method applies to any seed — a disease gene, a subway line, a philosopher.

### 27 | Do hyperlinks know music history?

So, do hyperlinks know music history? Partially — and the parts they get wrong are the parts history forgot to name. Thank you for listening. Questions welcome.

### 28 | Appendix — numbers behind the slides

The appendix keeps the community-size and degree-frequency distributions. C0 is the largest community with 412 articles; C5 the smallest with 65. The maximum in-degree is 121 and the maximum out-degree is 327. The linked files contain the full statistics, label validation, and null-model summaries.

### 29 | Contributions

This closing slide documents Team 6's individual contributions — who led each work item, from data cleaning to the null model, figures, and writing. Every member's name appears at least once as a lead. Please double-check the table matches reality before submission.

---

## Q&A and verification notes

Reference only — not part of the spoken script. These notes distinguish the reported results from open validation questions.

### Slide 09 | Four hops, end to end

Source: PR #1, commit c35b8f9, `results/distances.json` (https://github.com/01Joseph-Hwang10/netsci-term-project/pull/1). Ordered distinct-pair counts: 36,812 at 1 hop; 895,604 at 2; 1,019,422 at 3; 83,064 at 4 (total 2,034,902). Excluded 1,427 self-pairs; 95.92% within 3 hops. Mean 2.56452 without self-pairs; PR mean 2.56272 includes self-pairs, both round to 2.56. Radius 2 and unique center: Symphony No. 5 (Beethoven); GSCC size 238, directed diameter 5. With seed s and all retained nodes within two undirected hops, d(i,j) ≤ d(i,s) + d(s,j) ≤ 4 — the diameter is constrained by sample design, not independent evidence of a global small world. GSCC size is also affected by the unobserved outgoing links of two-hop targets.

### Slide 14 | Does era alignment exceed chance?

Source: `scripts/era_permutation_test.py`, `results/era_permutation_test.json`. Fixed weighted graph and original Louvain partition (seed 42); 627 era-labeled nodes; era counts preserved; 1,000 permutations. Purity 0.692185 vs null mean 0.396327 (z = 28.18); NMI 0.302979 vs 0.012230 (z = 78.01); ARI 0.335966 vs 0.000057 (z = 94.81); p = 0.000999 for all three, with 0/1,000 null scores reaching observed. Results are conditional on the original partition and 44% label coverage; no inference about Wikipedia-wide alignment.

### Slide 16 | Does the Beethoven split persist?

Source: `scripts/louvain_stability.py`, `results/louvain_stability.json`. Weighted graph and resolution 1.0 fixed; seeds 0–49; 1,225 partition pairs. Mean modularity 0.522455, range 0.517231–0.526129; mean pairwise ARI 0.784555; mean ARI vs. original 0.776744; mean era purity 0.674003, range 0.631579–0.711324. Six communities 45/50, five communities 5/50; Beethoven split 50/50. Caveats: exact community assignments can vary by seed, and stability was not tested across resolution or crawl settings.

### Slide 20 | But is it just the hubs?

The observed undirected projection has 1,427 nodes and 18,406 edges, total weight 20,506. `scripts/null_model.py` uses `nx.double_edge_swap` (10M attempts with fallbacks to 2M and M); NetworkX does not transfer weights to newly created edges. ER uses `nx.gnm_random_graph` with unit weights. All Louvain calls use weight="weight" and seed 42. In the original weighted experiment this was a weight mismatch — resolved by the matched unweighted rerun on Slide 22.

### Slide 21 | The communities survive the wrecking ball

Source: `results/null_model.json`, `scripts/null_model.py`; histogram from `assets/figures/null_modularity.png`, recolored only. Exact observed Q = 0.5200680381681411; configuration mean = 0.1401538268968089, population SD = 0.001896472320313753, max = 0.14540188158695022, z = 200.32678948273764; ER mean = 0.17436458241693462, population SD = 0.00259921429867744, max = 0.18062005431735814, z = 133.00306016595513. z = (Q_obs − μ) / σ, not a Gaussian-tail p-value; no raw per-run Q values saved in that JSON. These are the original weighted results, retained for history — see Slide 22 for the matched comparison.

### Slide 22 | The result survives weight matching

Source: `scripts/null_model_unweighted.py`, `results/null_model_unweighted.json`. All graphs unweighted: 1,427 nodes, 18,406 edges; 100 trials per model. Observed unweighted Q = 0.512639 (5 communities) vs original weighted Q = 0.520068 (6 communities). Configuration mean 0.140322, z = 186.32; ER mean 0.174500, z = 129.93; p = 0.009901 for both. 184,060 successful swaps per configuration trial; degree preservation and edge overlap checked; mean original-edge overlap 15.25%. Edge overlap is a diagnostic, not proof of full mixing. The original weighted null was not modified.

### Slide 23 | What the links get wrong

65/1,427 = 4.56%. "Semantic noise" is a task-specific interpretation, not a measured structural property. Era-label coverage is 627/1,427 (44%). Purity = 434/627 = 0.692185; Baroque count 24; C3 media 197/230. No inference about Wikipedia-wide coverage.

### Slide 25 | Known limitations

The K = 7–9 node-count range (1,069–2,069 nodes) is retained from the original deck and does not by itself establish community stability; seed-level stability is now covered on Slide 16, but resolution and crawl sensitivity remain untested. Directed community detection exists but is less standard; reciprocity preserves directional information in a separate measure. A different seed may produce different results — Q and clusters are local, not global.

### Slide 26 | What we learned

Conclusions are local to the sampled network; high modularity does not establish semantic validity. "Popularity vs importance" refers to link counts vs PageRank within this network, not actual public popularity or historical importance. Transfer to other seeds is a proposed application, not a demonstrated result.

### Slide 27 | Do hyperlinks know music history?

The closing sentence is rhetorical; findings remain specific to the sampled neighborhood.

## Open checks before final submission

Resolved since Revision 7: null-model weight matching (Slide 22), statistical test of era alignment (Slide 14), Louvain seed stability (Slide 16).

Still open:

1. Configuration-model mixing conditions and saved per-trial Q values (edge overlap alone does not guarantee randomization).
2. Clustering-coefficient vs ER comparison conditions (Slide 8 figures are descriptive estimates).
3. Louvain stability across resolution and crawl settings (Slide 16 covers seeds only).
4. PageRank dangling-node bias and outlier selection criteria (Slides 18–19).
5. K-threshold sensitivity as a stability claim (Slide 25).
6. Formal power-law fit and goodness-of-fit for the degree distributions (Slides 7–8, 28).

Distance-analysis source: https://github.com/01Joseph-Hwang10/netsci-term-project/pull/1
