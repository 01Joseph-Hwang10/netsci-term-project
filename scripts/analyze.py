#!/usr/bin/env python3
"""
Core analysis: measures + Louvain communities + figures.

Run with: /opt/homebrew/Caskroom/miniforge/base/envs/netsci/bin/python scripts/analyze.py

Inputs : data/edges.csv, data/nodes.csv, (optional) data/labels.csv
Outputs: results/stats.json, results/communities.csv, assets/figures/network.png,
         assets/figures/degree_dist.png, assets/figures/community_sizes.png
"""

import csv
import json
import os
from collections import Counter

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

EDGES_PATH = "data/edges.csv"
NODES_PATH = "data/nodes.csv"
LABELS_PATH = "data/labels.csv"
RESULTS_DIR = "results"
FIGS_DIR = "assets/figures"
SEED = "Symphony No. 5 (Beethoven)"
LOUVAIN_SEED = 42


def load_graph() -> tuple[nx.DiGraph, nx.Graph, dict[str, str]]:
    roles: dict[str, str] = {}
    with open(NODES_PATH, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            roles[row["title"]] = row["role"]

    edge_counter: Counter[tuple[str, str]] = Counter()
    with open(EDGES_PATH, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            edge_counter[(row["source"], row["target"])] += 1

    directed = nx.DiGraph()
    directed.add_nodes_from(roles)
    for (source, target), weight in edge_counter.items():
        directed.add_edge(source, target, weight=weight)

    undirected = nx.Graph()
    undirected.add_nodes_from(roles)
    for (source, target), weight in edge_counter.items():
        if undirected.has_edge(source, target):
            undirected[source][target]["weight"] += weight
        else:
            undirected.add_edge(source, target, weight=weight)
    return directed, undirected, roles


def top_table(counter: Counter, graph: nx.DiGraph, n: int = 10) -> list[dict]:
    return [
        {"title": title, "in_degree": graph.in_degree(title), "out_degree": graph.out_degree(title), "weight": count}
        for title, count in counter.most_common(n)
    ]


def main() -> None:
    os.makedirs(RESULTS_DIR, exist_ok=True)
    os.makedirs(FIGS_DIR, exist_ok=True)
    directed, undirected, roles = load_graph()
    stats: dict = {"n_nodes": directed.number_of_nodes(), "n_edges": directed.number_of_edges()}

    # ---- REQ 2: basic measures ----
    stats["density_directed"] = nx.density(directed)
    stats["reciprocity"] = nx.overall_reciprocity(directed)
    stats["clustering_undirected"] = nx.average_clustering(undirected, weight="weight")

    in_degrees = [d for _, d in directed.in_degree()]
    out_degrees = [d for _, d in directed.out_degree()]
    stats["avg_in_degree"] = float(np.mean(in_degrees))
    stats["avg_out_degree"] = float(np.mean(out_degrees))
    stats["max_in_degree"] = int(max(in_degrees))
    stats["max_out_degree"] = int(max(out_degrees))
    stats["top_in_degree"] = sorted(
        ({"title": t, "in_degree": d} for t, d in directed.in_degree()), key=lambda x: -x["in_degree"]
    )[:15]

    weak = list(nx.weakly_connected_components(directed))
    stats["n_weak_components"] = len(weak)
    largest_weak = max(weak, key=len)
    stats["largest_weak_fraction"] = len(largest_weak) / stats["n_nodes"]
    stats["n_strong_components"] = nx.number_strongly_connected_components(directed)

    undirected_largest = undirected.subgraph(largest_weak).copy()
    if nx.is_connected(undirected_largest):
        stats["avg_shortest_path_undirected_largest"] = nx.average_shortest_path_length(undirected_largest)
    else:
        stats["avg_shortest_path_undirected_largest"] = None
    stats["avg_clustering_largest"] = nx.average_clustering(undirected_largest, weight="weight")

    # ---- Louvain communities on the undirected projection ----
    partition = nx.community.louvain_communities(
        undirected, weight="weight", seed=LOUVAIN_SEED, resolution=1.0
    )
    partition = sorted(partition, key=len, reverse=True)
    modularity = nx.community.modularity(undirected, partition, weight="weight")
    stats["modularity_louvain"] = modularity
    stats["n_communities"] = len(partition)
    stats["community_sizes"] = [len(c) for c in partition]

    with open(os.path.join(RESULTS_DIR, "communities.csv"), "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["community", "size", "title", "in_degree", "out_degree"])
        for index, community in enumerate(partition):
            ranked = sorted(community, key=lambda t: -directed.in_degree(t))
            for title in ranked:
                writer.writerow([index, len(community), title, directed.in_degree(title), directed.out_degree(title)])

    # ---- figures ----
    # 1) network layout colored by community (REQ 1)
    node_size = [20 + 8 * directed.in_degree(node) for node in undirected]
    node_index = {node: i for i, node in enumerate(undirected)}
    colors = np.zeros(undirected.number_of_nodes())
    for index, community in enumerate(partition):
        for node in community:
            colors[node_index[node]] = index
    position = nx.spring_layout(undirected, weight="weight", seed=LOUVAIN_SEED, k=1.0 / np.sqrt(stats["n_nodes"]) * 1.5, iterations=100)
    fig, axis = plt.subplots(figsize=(14, 10))
    nx.draw_networkx_edges(undirected, position, alpha=0.08, ax=axis)
    nx.draw_networkx_nodes(
        undirected, position, node_size=node_size, node_color=colors, cmap=plt.cm.tab20, alpha=0.85, ax=axis, linewidths=0
    )
    top_nodes = sorted(undirected, key=lambda t: -directed.in_degree(t))[:25]
    nx.draw_networkx_labels(
        undirected, position, labels={t: t for t in top_nodes}, font_size=6, ax=axis
    )
    axis.set_title(f"Wikipedia neighborhood of {SEED} — Louvain communities ({stats['n_communities']} communities, Q={modularity:.3f})")
    axis.axis("off")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS_DIR, "network.png"), dpi=200)
    plt.close(fig)

    # 2) in/out degree distributions
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for axis, values, label in (
        (axes[0], in_degrees, "in-degree"),
        (axes[1], out_degrees, "out-degree"),
    ):
        counts = Counter(values)
        degrees = sorted(counts)
        axis.loglog(degrees, [counts[d] for d in degrees], "o-", markersize=3)
        axis.set_xlabel(label)
        axis.set_ylabel("number of nodes")
        axis.set_title(f"{label} distribution")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS_DIR, "degree_dist.png"), dpi=200)
    plt.close(fig)

    # 3) community sizes
    fig, axis = plt.subplots(figsize=(8, 4))
    axis.bar(range(1, len(partition) + 1), stats["community_sizes"], color="#4c72b0")
    axis.set_xlabel("community (ranked by size)")
    axis.set_ylabel("nodes")
    axis.set_title("Louvain community sizes")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS_DIR, "community_sizes.png"), dpi=200)
    plt.close(fig)

    with open(os.path.join(RESULTS_DIR, "stats.json"), "w", encoding="utf-8") as handle:
        json.dump(stats, handle, indent=2, ensure_ascii=False)

    # compact console summary
    print(json.dumps({k: v for k, v in stats.items() if k != "top_in_degree"}, indent=2, ensure_ascii=False))
    print("\ntop in-degree nodes:")
    for item in stats["top_in_degree"][:10]:
        print(f"  {item['title']}: {item['in_degree']}")


if __name__ == "__main__":
    main()
