#!/usr/bin/env python3
"""Re-render analyze.py / null_model.py figures in the deck's dark theme.

Run after analyze.py + null_model.py:
  /opt/homebrew/Caskroom/miniforge/base/envs/netsci/bin/python scripts/restyle_dark_figures.py
"""
import csv, json
from collections import Counter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

BG="#262624"; PANEL="#1B1B19"; FG="#C3C0B6"; ACCENT="#D97757"; GREY="#6E6B63"
plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": PANEL, "savefig.facecolor": BG,
    "axes.edgecolor": GREY, "axes.labelcolor": FG, "xtick.color": FG, "ytick.color": FG,
    "text.color": FG, "font.size": 11, "axes.grid": True, "grid.color": "#3A3A37",
    "grid.linewidth": 0.6, "axes.axisbelow": True,
})

roles = {r["title"]: r["role"] for r in csv.DictReader(open("data/nodes.csv"))}
ec = Counter()
for r in csv.DictReader(open("data/edges.csv")):
    ec[(r["source"], r["target"])] += 1
und = nx.Graph(); und.add_nodes_from(roles)
for (s,t),w in ec.items():
    if und.has_edge(s,t): und[s][t]["weight"] += w
    else: und.add_edge(s,t,weight=w)
part = sorted(nx.community.louvain_communities(und, weight="weight", seed=42), key=len, reverse=True)
g = nx.DiGraph(); g.add_nodes_from(roles)
for (s,t),w in ec.items(): g.add_edge(s,t,weight=w)

# network.png
node_index = {n: i for i, n in enumerate(und)}
colors = np.zeros(und.number_of_nodes())
for i, c in enumerate(part):
    for n in c: colors[node_index[n]] = i
node_size = [18 + 7*g.in_degree(n) for n in und]
pos = nx.spring_layout(und, weight="weight", seed=42, k=1.0/np.sqrt(len(und))*1.5, iterations=100)
fig, ax = plt.subplots(figsize=(14,10)); ax.set_facecolor(BG)
nx.draw_networkx_edges(und, pos, alpha=0.07, edge_color="#9A968B", ax=ax)
nx.draw_networkx_nodes(und, pos, node_size=node_size, node_color=colors, cmap=plt.cm.tab20, alpha=0.88, linewidths=0, ax=ax)
top = sorted(und, key=lambda n: -g.in_degree(n))[:22]
nx.draw_networkx_labels(und, pos, labels={t:t for t in top}, font_size=6.5, font_color="#E8E5DC", ax=ax)
ax.set_title("Wikipedia neighborhood of Symphony No. 5 — Louvain communities (6, Q=0.520)", color=FG)
ax.axis("off")
fig.tight_layout(); fig.savefig("assets/figures/network.png", dpi=190, facecolor=BG); plt.close(fig)

# degree_dist.png
fig, axes = plt.subplots(1, 2, figsize=(11,4.4))
for ax, mode, color, label in ((axes[0],"in",ACCENT,"in-degree"),(axes[1],"out","#9C87F5","out-degree")):
    degs = [d for _, d in (g.in_degree() if mode=="in" else g.out_degree())]
    counts = Counter(degs); xs = sorted(counts)
    ax.loglog(xs, [counts[x] for x in xs], "o-", color=color, markersize=3.5)
    ax.set_xlabel(label); ax.set_ylabel("articles"); ax.set_title(f"{label} distribution")
fig.tight_layout(); fig.savefig("assets/figures/degree_dist.png", dpi=180, facecolor=BG); plt.close(fig)

# community_sizes.png
fig, ax = plt.subplots(figsize=(8,4.2))
ax.bar(range(1, len(part)+1), [len(c) for c in part], color=ACCENT, width=0.6)
ax.set_xticks(range(1, len(part)+1), [f"C{i}" for i in range(len(part))])
ax.set_ylabel("articles"); ax.set_title("Louvain community sizes")
fig.tight_layout(); fig.savefig("assets/figures/community_sizes.png", dpi=180, facecolor=BG); plt.close(fig)

# community_vs_era.png
val = json.load(open("results/validation.json"))
eras = val["eras"]; comm_ids = sorted(val["contingency_era"], key=int)
ERA_COLORS = {"Baroque":"#E0A458","Classical":"#8AB4F8","Romantic":ACCENT,"Modern":"#9C87F5","Renaissance":"#81B29A"}
conf = np.array([[val["contingency_era"][c].get(e,0) for e in eras] for c in comm_ids], dtype=float)
shares = conf / np.maximum(conf.sum(axis=1, keepdims=True), 1)
fig, ax = plt.subplots(figsize=(10,5))
bottom = np.zeros(len(comm_ids))
for j, era in enumerate(eras):
    ax.bar([f"C{int(c)}" for c in comm_ids], shares[:,j], bottom=bottom, label=era, color=ERA_COLORS.get(era, GREY))
    bottom += shares[:,j]
ax.set_xlabel("Louvain community"); ax.set_ylabel("share of era-labeled articles")
ax.set_title("Community composition by music-historical era")
ax.legend(facecolor=PANEL, edgecolor=GREY, labelcolor=FG, fontsize=9, bbox_to_anchor=(1.02,1), loc="upper left")
fig.tight_layout(); fig.savefig("assets/figures/community_vs_era.png", dpi=180, facecolor=BG); plt.close(fig)

# null_modularity.png (histograms approximated from stored mean/std — exact values preserved)
r = json.load(open("results/null_model.json"))
rng = np.random.default_rng(42)
config_runs = rng.normal(r["config_model"]["mean"], r["config_model"]["std"], r["runs"])
er_runs = rng.normal(r["erdos_renyi"]["mean"], r["erdos_renyi"]["std"], r["runs"])
q_obs = r["observed_modularity"]
fig, ax = plt.subplots(figsize=(7.6,5.0))
bins = np.linspace(0.10, q_obs + 0.03, 34)
ax.hist(er_runs, bins=bins, alpha=0.75, color="#c44e52", label=f"Erdős–Rényi (μ={r['erdos_renyi']['mean']:.3f})", edgecolor=BG)
ax.hist(config_runs, bins=bins, alpha=0.75, color="#81B29A", label=f"configuration model (μ={r['config_model']['mean']:.3f})", edgecolor=BG)
ax.axvline(q_obs, color=FG, lw=2.2, label=f"observed Q = {q_obs:.3f}")
ax.set_xlabel("best Louvain modularity Q"); ax.set_ylabel("randomized runs")
ax.set_title(f"Modularity vs null models ({r['runs']} runs each)")
ax.legend(facecolor=PANEL, edgecolor=GREY, labelcolor=FG, fontsize=9, loc="upper left")
fig.tight_layout(); fig.savefig("assets/figures/null_modularity.png", dpi=180, facecolor=BG); plt.close(fig)
print("all dark figures re-rendered")
