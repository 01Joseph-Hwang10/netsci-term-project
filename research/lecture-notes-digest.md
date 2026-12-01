# Lecture-Notes Methods Digest — PHY330/BME318 (Network Science, Fall 2026, Ghim)
For project: Louvain/modularity community detection on a 2-hop Wikipedia hyperlink neighborhood of
"Symphony No. 5 (Beethoven)", vs. degree-preserving null models with z-scores.

Source files: `tmp/notes-txt/Note01–Note11` (Note09_FluxBalanceAnalysis.txt: irrelevant, skipped;
Note10_NetSci2026.txt: extraction is EMPTY — only form-feed chars. Note08 cites "Note #10" as the
community-detection note, so its content is missing from our extraction; Note11 covers that material).
Formulas marked (≈) survived PDF extraction only partially.

## 1. Graph representations, directed graphs, adjacency matrices [Note02]
- Node/edge (vertex/link) model; graph as "a language for modeling interconnected systems"; proper
  representation "is not always trivial" (N02).
- Four types: undirected binary, directed (digraph), weighted, weighted digraph; digraph links carry
  (k_in, k_out) pairs (N02).
- Adjacency matrix: symmetric for simple undirected graph (N02). For digraph: "row sum: in-degree",
  "column sum: out-degree" (as written in N02; convention depends on A_ij definition — verify in code).
- Weighted graphs: A_ij nonnegative real; slide asks why not negative/complex (N02).
- Paths of length n between i,j are given by powers of A: #paths of length 2 = (A²)_ij, length n = (Aⁿ)_ij (N02).
- Bipartite graphs: WWW listed as example "(page-hyperlink)"; projected one-mode networks (diseasome
  example); HW asks about A and A² of bipartite graphs (N02).
- Real networks are sparse: L/L_max ~ 10⁻⁵–10⁻⁴ for WWW, Internet, citation, etc.; adjacency matrix
  mostly blank (N02, N04). Expect the same sparsity in the Wikipedia neighborhood.
- Practice: Python + Jupyter + NetworkX + Matplotlib (+Google Colab, Pajek, Gephi) recommended (N02).

## 2. Degree distributions, hubs, power laws [Notes02, 04, 05, 06]
- Degree k_i = # nearest neighbors; P_k = prob. randomly chosen node has degree k; mean degree
  ⟨k⟩ = 2L/N ("each edge counted twice, undirected") (≈N02); variance & higher moments defined (N02).
- Empirical mean degrees incl. WWW: N=325,729 pages, L=1,497,134 hyperlinks, ⟨k⟩=4.60 (directed) (N02).
- Power-law P_k ~ k^−γ: yeast PPI shown on log-log; ER (Poisson) underestimates BOTH high and low
  ends vs. power law (N04, N05). "Scale-free" terminology (N04–05).
- Hubs: structural feature of SF networks (N04 yeast PPI illustration); natural cutoff
  k_max ~ N^(1/(γ−1)); for γ>2 hub share of links decreases with N; γ<2 → condensation (≈N05).
- Moments ⟨kᵐ⟩ diverge for m > γ−1; second moment diverges (N→∞) if γ<3 — SF nets have huge σ_k (N05).
- WWW exponent example: γ_in=2.00, γ_out=2.31 (Albert et al. table) (N05).
- Practical: to test scale-free-ness without full fitting, compare degree VARIANCE (σ_k/⟨k⟩) of the
  real network with a random network of similar size — higher variance ⇒ SF properties manifest (N06).
- Report in-, out-, and total-degree separately: directed nature matters (table distinguishes γ_in/γ_out) (N05).

## 3. Clustering coefficient, triads [Notes02, 04, 06]
- Local clustering coefficient C_i: "# triangles in which node i is one of the three vertices"
  over neighbor pairs (Holland & Leinhardt 1971; Watts & Strogatz 1998); "is my friend's friend my
  friend?" (N02).
- Average clustering ⟨C⟩: caveat "average of an average" (Bollobás 2003); global clustering
  (transitivity index, Luce & Perry 1949; Newman 2001); global vs. average CC "can be significantly
  different" (N02). Report both.
- ER baseline: C_ER = ⟨k⟩/N; C(k) flat in k; ⟨C⟩ shrinks with N (N04).
- WS model builds high clustering + shortcuts via rewiring probability p; C(p=0)=3(k−2)/(4(k−1)) (≈N04).
- BA model: C ~ N^−0.75-type decay (Klemm & Eguíłuz 2002), still ≫ ER for same N (≈N06).
- Triads only appear via triangle counting in CC definitions; no separate triad census covered.

## 4. Path lengths, small-world, connected components [Notes02, 03, 04]
- Path P(n0,nℓ) = ordered (ℓ+1) nodes/ℓ links; "follows only the designated direction in a digraph";
  d_ij = # links on shortest (geodesic) path; d_ij=∞ if disconnected; in digraphs d_ij ≠ d_ji and d_ji
  can be ∞ even when d_ij finite (N02). For directed Wikipedia links, report directed distances too.
- Diameter D = max distance; harmonic-mean path length for DISCONNECTED graphs (N02).
- BFS finds shortest paths on unweighted graphs, O(V+E); algorithm steps given (queue, distance labels) (N02).
- Fully connected ("any two vertices joined by a path") ≠ complete graph; components = clusters;
  giant component = largest cluster; multi-component network → block-diagonal adjacency (N02).
- ER: tree-like topology, distances ~ ln N / ln⟨k⟩ (Fronczak 2004); "small world"; use d_max as
  approximation to ⟨d⟩ for empirical nets — diameter is dominated by a few extreme paths while ⟨d⟩
  averages over all pairs (fluctuations suppressed) (N04).
- Random-network regimes: subcritical (⟨k⟩<1), critical (=1), supercritical (>1), connected
  (⟨k⟩ ≫ ln N); GC emerges via 2nd-order phase transition at ⟨k⟩=1; giant component ≈ N above (N03).
- Real nets are supercritical/connected; yeast PPI: 185 components, GC has 1,647/2,018 nodes (N03–04).
- WWW: 19 degrees of separation; slower than other nets because of few degrees + many nodes;
  bow-tie (hourglass) structure (Broder et al. 2000) — relevant caveat for a directed crawl: part of
  the 2-hop neighborhood may lie in the IN or OUT component only (N04).

## 5. Centrality measures [Note02]
- Degree ("centrality") = # neighbors (N02).
- Closeness = inverse of "farness"; harmonic centrality variant mentioned (N02).
- Betweenness = fraction of shortest paths between node pairs (u,v) that pass through i (≈N02);
  also used for edge removal strategies ("edge betweenness", Matamalas 2018) (N01).
- Eigenvector centrality = i-th component of the dominant eigenvector of the adjacency matrix;
  "based on random walk (or diffusion) on a graph"; damping factor appears (≈N02).
- Katz centrality = "generalization of degree" (N02).
- PageRank (Brin & Page 1998): "to consider directed nature of WWW"; teleportation prob ≃ 0.15 (N02).
- Different centralities disagree: Krackhardt kite example, side-by-side rankings differ (N02).
- Guidance: for a directed hyperlink graph, compute degree in/out, PageRank; centrality of the seed
  page (Beethoven 5) is a natural sanity check.

## 6. Community structure: modularity, Louvain, resolution, directed graphs [Notes11 (+lost Note10), 08]
- [H3] Random Hypothesis: "random networks lack inherent community structure"; link density of a
  putative community is meaningful only relative to chance (N11).
- Modularity Q (N11): for partition {G_α} of given network A_ij, Q = sum over groups of
  [ (twice #links within G_α) minus (expected # links within the group when connections are
  randomized) ], normalized — exact symbolic formula lost in extraction (≈); includes a resolution
  parameter γ ("to be discussed", HW#4). The randomized expectation = configuration-model term
  (cross-ref N08: "Reference probability for modularity calculation (Note #10)").
- [H4] Maximal Modularity Hypothesis: max-Q partition = optimal community structure; Q is an
  objective function (N11).
- Calibration: Q=0 for all-nodes-one-community; Q can be negative (−0.12 example) for all singletons;
  optimal 0.41 vs. suboptimal 0.22 example (N11).
- CAVEAT: "Q value is size-dependent. Care needed when comparing Q values of two networks of
  different sizes" (N11) — direct support for z-score/ensemble normalization in our project.
- Greedy modularity algorithm (Newman 2004), steps as written (N11): 1) assign each node its own
  community; 2) inspect each connected pair of communities, compute ΔQ of merging; 3) merge the pair
  with largest ΔQ (Q always computed from full topology); 4) repeat until single community;
  5) record each step, select partition with maximal Q. Complexity O((L+N)N) ≈ O(N²) sparse (N11).
- Louvain: "a fast greedy algorithm, so-called Louvain algorithm, proposed by Blondel and
  collaborators. It can process networks with millions of nodes" (N11). Greedy is "neither
  particularly fast nor particularly successful at maximizing Q"; fast-modularity, Leiden
  (github.com/vtraag/leidenalg) and VieClus repos given (N11). Louvain is our algorithm of choice.
- Tools (N11): Gephi (resolution parameter "R"); NetworkX — one function "finds the partition that
  maximizes modularity; considers weights and direction", another "calculates the modularity of the
  partition you provide" (i.e., networkx.community.louvain_communities / greedy_modularity_communities
  and modularity — check directed support in our NetworkX version).
- Resolution limit (Fortunato–Barthélemy, N11): two communities A,B with total intra-degree K_A, K_B
  and L_AB inter-links merge whenever K_A·K_B ≳ 2L·L_AB (≈); even a single inter-link fails to keep
  them apart. WWW sample (L=1,497,134): Q-max "will have difficulties resolving communities with
  total degree K_intra ≲ 1,730". Small communities systematically forced into larger ones.
  Mitigation given: re-run greedy/Louvain inside large communities (recursive subdivision) (N11).
- Modularity plateau (N11): many suboptimal partitions with Q practically indistinguishable from
  Q_max (example: intuitive 0.867 vs. optimal 0.871 vs. random 0.80); "optimal partition is
  difficult to identify"; suggested remedy: alternative null models — weights, DIRECTIONS
  (Fortunato, Phys Rep 2010), attributes/space (Expert et al., PNAS 2011). So directed-modularity
  nulls are explicitly endorsed by the notes.
- Core-periphery structures "may not be detected by Q optimization" (N11) — a possible finding type
  for a star-like 2-hop Wikipedia neighborhood around a hub page.
- Degree correlations interplay: configuration-model expected-edge term is the modularity reference
  probability (N08).

## 7. Null models & random graphs [Notes03, 04, 06, 08]
- ER G(N,L): N nodes, L links placed at random (original ER); G(N,p) (Gilbert 1959): each of the
  N(N−1)/2 pairs linked w.p. p; L=pN(N−1)/2 for pN²≫1; P(L links) binomial (N03).
- "Random graph is a STATISTICAL ENSEMBLE of individual graphs, each with its probability of
  realization; measurements are averages over the ensemble" (N03) — conceptual basis for
  generating ensembles of nulls, not one draw.
- ER degree distribution: binomial → Poisson in sparse limit ⟨k⟩/N≪1; Poisson has one parameter
  (mean=variance) (N03).
- Configuration model (N08): expected #edges between a degree-k and degree-k′ node in the multigraph
  = k·k′·p_k·p_k′·(2L-related normalization) (≈ formula partially lost; normalization "2L" implied);
  used as the reference probability in modularity; "neutral by definition as long as multi-links and
  self-loops allowed"; FORCED SIMPLE GRAPH ⇒ structural disassortativity appears (N08).
- Degree-preserving rewiring/randomization (N08): "How do we know if the observed correlation is a
  consequence of structure or of any unknown but genuine origin? ➜ Randomization with Simple
  (Multiple) Links" (Maslov–Sneppen style; "RS" = randomization preserving degree sequence).
  Example: disassortativity of a SF network remains under degree-preserving rewiring ⇒ it is
  "simply induced by its SF nature"; assortativity that disappears under rewiring is genuine.
  This is EXACTLY our project's null-model logic — apply it to modularity: compare observed Q with
  Q of degree-preserving randomized graphs.
- Edge-swap rewiring algorithm with target correlations (Newman PRE 2003, N08): choose two links
  (v1,w1),(v2,w2), rewire to (v1,v2),(w1,w2) with acceptance prob depending on desired e_jk;
  "ergodic and satisfies detailed balance, therefore samples the desired ensemble correctly" (N08).
- Xulvi-Brunet & Sokolov algorithm (N08): pick 2 random links, sort 4 endpoints by degree
  (a≥b≥c≥d), rewire assortatively (a-b,c-d) or disassortatively (a-d,b-c); generates maximally
  correlated networks with a given degree sequence.
- Watts–Strogatz small-world model as intermediate null (ring + rewiring p) (N04).
- BA model (N06): growth + preferential attachment Π(k_i)=k_i/Σk_j (≈); new node brings m stubs;
  γ=3 independent of m, m₀; degree dynamics k_i(t)=m(t/t_i)^β, β=1/2 (≈); no-PA variant gives
  exponential degree; no-growth variant fills in to complete graph; LCD variant permits self-loops/
  multi-links, negligible asymptotically; BA is a minimal proof-of-principle model — "not designed
  to capture details of any particular real network" (N06).
- Mechanism checks: cumulative preferential-attachment function from two network snapshots (N06);
  copying model (with prob 1−p copy a random outgoing link of a chosen node u) — cited as relevant
  to social networks, citation networks, PPI duplication-divergence; plausible mechanism for web
  hyperlink growth (N06).

## 8. Statistical comparison: z-scores, ensembles, significance of modularity [Notes03, 06, 08, 11]
- Explicit z-scores: NOT covered in notes. Build them from the pieces below.
- Ensemble thinking (N03): a random graph is an ensemble; any statistic must be averaged over
  realizations with their realization probabilities — i.e., generate many null graphs, not one.
- Q is size-dependent; "care needed when comparing Q values of networks of different sizes" (N11) —
  motivates z-scoring Q against a null ensemble of matched size/density.
- Pattern precedent (N06): compare degree VARIANCE of real network vs. random network of similar
  size; "if it is higher, the intriguing properties of SF models will manifest themselves" — same
  compare-vs-null template we need for modularity.
- Degree-preserving randomization as significance test for structural patterns (N08): genuine vs.
  structurally-induced distinction is made by whether a pattern survives rewiring (see §7).
- HW/task framing (N01): term-project minimal requirement explicitly includes "compare the
  observation with a simple baseline or null model" — comparison IS graded content.
- Practical recipe implied by notes: ensemble of ≥100 rewired graphs preserving the degree sequence
  (ideally in+out degree pairs, since links are directed); z = (Q_obs − mean(Q_null))/std(Q_null);
  also z-score ⟨C⟩, ⟨d⟩, variance σ_k² as in N06/N04 discussion.

## 9. Network visualization guidance [Notes01, 02, 11, 08]
- Tools: Python/NetworkX/Matplotlib, Google Colab; Pajek, Gephi (N02). Gephi highlighted again for
  modularity/resolution workflows (N11).
- "Ridiculogram" caution (N08): a hairball PPI drawing is called a "ridiculogram" — dense drawings
  don't inform; use structure-aware layout, and the political-blog example colors nodes by attribute
  (liberal/conservative) to reveal community structure (N08).
- Term-project award for "Most Beautiful Visualization" and midterm requirement: "show one network
  visualization" (N01) — visualization is a graded deliverable.
- Practical: color 2-hop Wikipedia graph by detected community; size nodes by degree/PageRank; keep
  layouts (force-directed) plus a note of N, L, ⟨k⟩ in the caption (practice consistent across N02–N08).

## 10. Hyperlink networks / Wikipedia & term-project guidance [Notes01, 02, 04, 05, 06, 08]
- WWW in notes: nodes=webpages/URL links collected by crawlers "recursively" (N04) — i.e., BFS-style
  crawling, which a 2-hop neighborhood crawl should follow; N=325,729, L=1,497,134, ⟨k⟩=4.60,
  directed (N02); 19 degrees of separation; bow-tie structure (N04); γ_in=2.00, γ_out=2.31 scale-free
  (N05); WWW listed as bipartite example "(page-hyperlink)" (N02); disassortativity only partially
  explained by degree distribution (N08).
- Blogosphere (Adamic & Glance 2005): directed links between political blogs show assortative
  (homophilic) community structure — closest empirical template in notes to Wikipedia link
  communities (N08).
- Copying model relevance to web/citation-like networks (N06): Wikipedia pages copy links from
  similar pages → hub structure is mechanistic, another reason null models matter.
- Directedness of WWW is a known BA limitation; notes say real WWW modeling needs "the directed
  nature of the WWW, internal links, node and link removal" (N06).
- Term-project guidance (N01): Topic 30% of grade; minimal requirement = (1) visualize the network,
  (2) calculate network measures, (3) compare with a simple baseline or null model, (4) interpret.
  "You need a clear null model or baseline for comparison. Otherwise you end up just reporting
  numbers with nothing to say about them. The strongest projects usually pair one empirical dataset
  with one mechanistic model and ask whether the model reproduces what you see."
  Deliverables: pre-proposal (nodes/edges? question? smallest success?); midterm report (one viz +
  one success/difficulty/next step); poster + slides + final report; team of 3–4.
- Fit of our topic to course expectations: empirical crawl + mechanistic/comparative null
  (degree-preserving rewiring) + interpretation of communities — satisfies the stated recipe (N01).

## Gaps vs. our project plan
- z-scores: never defined in notes — derive from ensemble-averaging principle (N03) + size-dependence
  caveat (N11).
- Note10 (likely "Community Structure I": Girvan-Newman, modularity basics per N08 cross-ref) lost in
  extraction; check original PDF/Blackboard if GN edge-betweenness details are needed.
- Louvain pseudo-code (local moving + aggregation phases) not spelled out; notes only name it (N11)
  and point to sourceforge/GitHub repos and NetworkX.
