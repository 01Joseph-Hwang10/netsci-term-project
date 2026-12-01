#!/usr/bin/env python3
"""
Additional figures for the expanded deck (theme-matched, Claude palette).

Produces, in assets/figures/:
  fig_pagerank_indegree.png   PageRank vs in-degree scatter (labeled outliers)
  fig_degree_rank.png         rank-order degree distribution (log-log, in & out)
  fig_kcore_ego.png           seed ego network (1-hop, colored by community)
  fig_community_type.png      stacked bar: community x node type
  fig_era_timeline.png        composer count by era per community (grouped bars)
  fig_fantasia_ego.png        C3 Fantasia cluster ego sketch
  fig_crawl_pipeline.png      crawl/filter funnel diagram (drawn, not data)

Run with: /opt/homebrew/Caskroom/miniforge/base/envs/netsci/bin/python scripts/make_figures_extra.py
"""

import csv
import json
from collections import Counter, defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
import numpy as np

# Claude palette (tweakcn "Claude" theme, measured in-browser)
BG = "#262624"
FG = "#C3C0B6"
PRIMARY = "#D97757"
MUTED = "#1B1B19"
ACCENT = "#9C87F5"   # chart-2 violet
BLUE = "#8AB4F8"
GREEN = "#81B29A"
YELLOW = "#E0A458"
TEAL = "#6FB3A0"
PINK = "#D4889E"
GREY = "#6E6B63"

COMMUNITY_COLORS = [PRIMARY, ACCENT, GREEN, YELLOW, TEAL, GREY]

FIGS = "assets/figures"

plt.rcParams.update({
    "figure.facecolor": BG,
    "axes.facecolor": BG,
    "savefig.facecolor": BG,
    "axes.edgecolor": GREY,
    "axes.labelcolor": FG,
    "xtick.color": FG,
    "ytick.color": FG,
    "text.color": FG,
    "font.size": 11,
    "axes.grid": True,
    "grid.color": "#3A3A37",
    "grid.linewidth": 0.6,
    "axes.axisbelow": True,
})


def load_graph() -> tuple[nx.DiGraph, dict[int, list[str]], dict[str, dict]]:
    roles = {r["title"]: r["role"] for r in csv.DictReader(open("data/nodes.csv"))}
    ec: Counter = Counter()
    for r in csv.DictReader(open("data/edges.csv")):
        ec[(r["source"], r["target"])] += 1
    g = nx.DiGraph()
    g.add_nodes_from(roles)
    for (s, t), w in ec.items():
        g.add_edge(s, t, weight=w)
    und = nx.Graph()
    und.add_nodes_from(roles)
    for (s, t), w in ec.items():
        if und.has_edge(s, t):
            und[s][t]["weight"] += w
        else:
            und.add_edge(s, t, weight=w)
    part = sorted(nx.community.louvain_communities(und, weight="weight", seed=42), key=len, reverse=True)
    comm_of = {}
    for i, c in enumerate(part):
        for n in c:
            comm_of[n] = i
    labels = {r["title"]: r for r in csv.DictReader(open("data/labels.csv"))}
    return g, comm_of, labels


def style_legend(ax) -> None:
    ax.legend(facecolor=MUTED, edgecolor=GREY, labelcolor=FG, fontsize=9)


def fig_pagerank_indegree(g: nx.DiGraph, comm_of) -> None:
    pr = nx.pagerank(g, alpha=0.85, weight="weight")
    indeg = dict(g.in_degree())
    fig, ax = plt.subplots(figsize=(9.5, 6.2))
    xs = np.array([indeg[n] for n in g])
    ys = np.array([pr[n] for n in g])
    cs = [COMMUNITY_COLORS[comm_of[n]] for n in g]
    ax.scatter(xs, ys, s=14, c=cs, alpha=0.55, linewidths=0)
    # guide line: y ~ x / sum(deg) expectation
    total = xs.sum()
    order = np.argsort(xs)
    ax.plot(xs[order], xs[order] / total * ys.sum() * 1.0, "--", color=GREY, lw=1.2,
            label="proportional to in-degree (guide)")
    # label interesting points
    interesting = {
        "Ludwig van Beethoven": (8, 6),
        "Symphony No. 5 (Beethoven)": (-30, 10),
        "Symphony No. 6 (Beethoven)": (8, 8),
        "Wolfgang Amadeus Mozart": (8, -14),
        "Leopold Stokowski": (8, 6),
        "The Rite of Spring": (6, 10),
        "International Music Score Library Project": (-160, 14),
        "Chicago Symphony Orchestra": (8, -16),
        "Johann Sebastian Bach": (10, 4),
        "Fantasia (1940 film)": (10, 6),
    }
    for name, (dx, dy) in interesting.items():
        if name in g:
            ax.annotate(name, (indeg[name], pr[name]), xytext=(dx, dy),
                        textcoords="offset points", fontsize=8.5, color=FG,
                        arrowprops=dict(arrowstyle="-", color=GREY, lw=0.7))
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("in-degree (log)")
    ax.set_ylabel("PageRank (log)")
    ax.set_title("Popularity vs. structural importance — they disagree")
    handles = [mpatches.Patch(color=COMMUNITY_COLORS[i], label=f"C{i}") for i in range(6)]
    handles.append(plt.Line2D([0], [0], color=GREY, ls="--", label="guide"))
    ax.legend(handles=handles, facecolor=MUTED, edgecolor=GREY, labelcolor=FG, fontsize=8.5, loc="lower right")
    fig.tight_layout()
    fig.savefig(f"{FIGS}/fig_pagerank_indegree.png", dpi=180)
    plt.close(fig)


def fig_degree_rank(g: nx.DiGraph) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
    for ax, (mode, color, label) in zip(axes, [
        ("in", PRIMARY, "in-degree"),
        ("out", ACCENT, "out-degree"),
    ]):
        degs = sorted((d for _, d in (g.in_degree() if mode == "in" else g.out_degree())), reverse=True)
        ax.loglog(range(1, len(degs) + 1), degs, color=color, lw=1.8)
        ax.set_xlabel("rank")
        ax.set_ylabel(label)
        ax.set_title(f"{label}: heavy tail, few hubs")
        # annotate knee
        ax.axhline(degs[9], color=GREY, ls=":", lw=1)
        ax.annotate(f"top 10 > {degs[9]}", (len(degs) * 0.35, degs[9]), fontsize=8.5,
                    color=FG, va="bottom")
    fig.tight_layout()
    fig.savefig(f"{FIGS}/fig_degree_rank.png", dpi=180)
    plt.close(fig)


def fig_ego_seed(g: nx.DiGraph, comm_of) -> None:
    seed = "Symphony No. 5 (Beethoven)"
    neighbors = list(g.successors(seed))
    sub = nx.DiGraph()
    sub.add_edge(seed, "__label__")
    sub.remove_node("__label__")
    for n in neighbors:
        sub.add_edge(seed, n)
    pos = nx.spring_layout(sub, seed=7, k=0.9)
    fig, ax = plt.subplots(figsize=(9.5, 6.4))
    sizes = [18 + 2.2 * g.in_degree(n) for n in sub]
    colors = [COMMUNITY_COLORS[comm_of[n]] for n in sub]
    nx.draw_networkx_edges(sub, pos, alpha=0.25, edge_color=GREY, arrows=False, ax=ax)
    nx.draw_networkx_nodes(sub, pos, node_size=[3000 if n == seed else s for n, s in zip(sub, sizes)],
                           node_color=[PRIMARY if n == seed else c for n, c in zip(sub, colors)],
                           alpha=0.9, linewidths=0.4, edgecolors=BG, ax=ax)
    big = sorted(neighbors, key=lambda n: -g.in_degree(n))[:12]
    nx.draw_networkx_labels(sub, pos, labels={n: n for n in big}, font_size=7.5, font_color=FG, ax=ax)
    ax.set_title(f"The seed's 250 direct out-links, colored by community — "
                 f"the neighborhood is not one topic")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(f"{FIGS}/fig_ego_seed.png", dpi=180)
    plt.close(fig)


def fig_community_type(labels: dict, comm_of) -> None:
    types = ["composer", "musician", "work", "instrument", "theory", "institution", "media", "other"]
    type_colors = {
        "composer": PRIMARY, "musician": ACCENT, "work": GREEN, "instrument": YELLOW,
        "theory": TEAL, "institution": BLUE, "media": PINK, "other": GREY,
    }
    counts = defaultdict(Counter)
    for title, row in labels.items():
        c = comm_of.get(title)
        if c is not None:
            counts[c][row["type"]] += 1
    comm_ids = sorted(counts)
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    bottom = np.zeros(len(comm_ids))
    for t in types:
        vals = np.array([counts[c][t] for c in comm_ids], dtype=float)
        ax.bar([f"C{c}" for c in comm_ids], vals, bottom=bottom, label=t,
               color=type_colors[t], width=0.62)
        bottom += vals
    ax.set_ylabel("articles")
    ax.set_title("What each community is made of (Wikipedia category labels)")
    style_legend(ax)
    ax.legend(ncols=4, fontsize=8.5, loc="upper right")
    fig.tight_layout()
    fig.savefig(f"{FIGS}/fig_community_type.png", dpi=180)
    plt.close(fig)


def fig_era_per_community(labels: dict, comm_of) -> None:
    eras = ["Baroque", "Classical", "Romantic", "Modern"]
    era_colors = {"Baroque": YELLOW, "Classical": BLUE, "Romantic": PRIMARY, "Modern": ACCENT}
    counts = defaultdict(Counter)
    for title, row in labels.items():
        c = comm_of.get(title)
        if c is not None and row["era"] in eras:
            counts[c][row["era"]] += 1
    comm_ids = sorted(counts)
    x = np.arange(len(comm_ids))
    width = 0.2
    fig, ax = plt.subplots(figsize=(9.5, 5.0))
    for i, era in enumerate(eras):
        vals = [counts[c][era] for c in comm_ids]
        ax.bar(x + (i - 1.5) * width, vals, width, label=era, color=era_colors[era])
    ax.set_xticks(x, [f"C{c}" for c in comm_ids])
    ax.set_ylabel("era-labeled articles")
    ax.set_title("Era composition of each community — C2 is the Romantic cluster")
    ax.legend(facecolor=MUTED, edgecolor=GREY, labelcolor=FG, fontsize=9)
    fig.tight_layout()
    fig.savefig(f"{FIGS}/fig_era_timeline.png", dpi=180)
    plt.close(fig)


def fig_funnel() -> None:
    stages = [
        ("Seed: Symphony No. 5 (Beethoven)", "1 article", 1),
        ("Hop 1: out-links of the seed", "250 articles", 250),
        ("Hop 2: their out-links", "47,933 raw pages", 47933),
        ("Filter: linked by ≥ 8 pages (K = 8)", "keeps the meaningful core", 1427),
        ("Remove citation plumbing (ISBN, DOI...)", "final network", 1427),
    ]
    fig, ax = plt.subplots(figsize=(9.5, 5.6))
    ax.axis("off")
    ymax = np.log10(60000)
    for i, (label, detail, n) in enumerate(stages):
        y = ymax - i * (ymax / 4.6) - 0.35
        width = 0.28 + 0.62 * (np.log10(max(n, 10)) / ymax)
        color = [PRIMARY, ACCENT, GREY, GREEN, TEAL][i]
        ax.barh(y, width, height=0.52, color=color, alpha=0.92)
        ax.text(width + 0.03, y, label, fontsize=11.5, va="center", color=FG, fontweight="bold")
        ax.text(width + 0.03, y - 0.24, detail, fontsize=9.5, va="center", color=GREY)
    ax.set_xlim(0, 1.65)
    ax.set_ylim(-0.3, ymax + 0.4)
    ax.set_title("From one article to a 1,427-node network — two hops and two filters")
    fig.tight_layout()
    fig.savefig(f"{FIGS}/fig_crawl_pipeline.png", dpi=180)
    plt.close(fig)


def fig_null_diagram() -> None:
    """Small schematic: what each null keeps vs destroys."""
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    ax.axis("off")
    cols = [
        ("Real network", "communities ✓\nhubs ✓\nweights ✓", PRIMARY),
        ("Configuration model", "degree sequence fixed\nwiring randomized", GREEN),
        ("Erdős–Rényi", "only N and M fixed\neverything random", GREY),
    ]
    for i, (title, body, color) in enumerate(cols):
        x = 0.06 + i * 0.32
        ax.add_patch(mpatches.FancyBboxPatch((x, 0.18), 0.26, 0.6,
                     boxstyle="round,pad=0.02", facecolor=MUTED, edgecolor=color, lw=2))
        ax.text(x + 0.13, 0.68, title, ha="center", fontsize=12, color=color, fontweight="bold")
        ax.text(x + 0.13, 0.42, body, ha="center", va="center", fontsize=10.5, color=FG)
        if i < 2:
            ax.annotate("", xy=(x + 0.315, 0.48), xytext=(x + 0.265, 0.48),
                        arrowprops=dict(arrowstyle="->", color=GREY, lw=1.6))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_title("Two null models: keep the degrees, or keep only the size")
    fig.tight_layout()
    fig.savefig(f"{FIGS}/fig_null_diagram.png", dpi=180)
    plt.close(fig)


def main() -> None:
    g, comm_of, labels = load_graph()
    fig_pagerank_indegree(g, comm_of)
    print("pagerank scatter done")
    fig_degree_rank(g)
    print("degree rank done")
    fig_ego_seed(g, comm_of)
    print("seed ego done")
    fig_community_type(labels, comm_of)
    print("community type done")
    fig_era_per_community(labels, comm_of)
    print("era composition done")
    fig_funnel()
    print("funnel done")
    fig_null_diagram()
    print("null diagram done")


if __name__ == "__main__":
    main()

# NOTE: dark-theme regeneration of analyze.py-era figures (network, degree_dist,
# community_sizes, community_vs_era, null_modularity) lives in
# scripts/restyle_dark_figures.py — run it after analyze.py to match deck theme.
