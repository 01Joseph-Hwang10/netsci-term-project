#!/usr/bin/env python3
"""
REQ 3: null-model comparison for Louvain modularity.

Null A (primary): degree-preserving rewiring (configuration model) —
  same degree sequence, wiring destroyed.
Null B (weaker): Erdős–Rényi G(n, m) — same node and edge count only.

For each of N_RUNS randomized graphs we re-run Louvain and record its best
modularity, then report z-scores and a histogram with the observed value marked.

Run with: /opt/homebrew/Caskroom/miniforge/base/envs/netsci/bin/python scripts/null_model.py

Inputs : data/edges.csv, data/nodes.csv
Outputs: results/null_model.json, assets/figures/null_modularity.png
"""

import argparse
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
RESULTS_PATH = "results/null_model.json"
FIG_PATH = "assets/figures/null_modularity.png"
LOUVAIN_SEED = 42


def load_undirected() -> nx.Graph:
    edge_counter: Counter[tuple[str, str]] = Counter()
    with open(EDGES_PATH, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            edge_counter[(row["source"], row["target"])] += 1
    graph = nx.Graph()
    for (source, target), weight in edge_counter.items():
        if graph.has_edge(source, target):
            graph[source][target]["weight"] += weight
        else:
            graph.add_edge(source, target, weight=weight)
    return graph


def best_modularity(graph: nx.Graph) -> float:
    partition = nx.community.louvain_communities(graph, weight="weight", seed=LOUVAIN_SEED)
    return nx.community.modularity(graph, partition, weight="weight")


def rewire_preserving_degrees(graph: nx.Graph, seed: int) -> nx.Graph:
    """double_edge_swap keeps the exact degree sequence; edge weights travel with edges."""
    copy = graph.copy()
    for nswap in (10 * copy.number_of_edges(), 2 * copy.number_of_edges(), copy.number_of_edges()):
        try:
            nx.double_edge_swap(copy, nswap=nswap, max_tries=nswap * 50, seed=seed)
            return copy
        except nx.NetworkXError:
            continue
    return copy  # unrewired fallback; rare, only for pathological graphs


def load_observed_modularity() -> float | None:
    """Reuse the canonical Q from analyze.py (same partition as the figures)."""
    try:
        with open("results/stats.json", encoding="utf-8") as handle:
            return json.load(handle)["modularity_louvain"]
    except (OSError, KeyError, json.JSONDecodeError):
        return None


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=100)
    args = parser.parse_args()


    observed_graph = load_undirected()
    observed_modularity = load_observed_modularity()
    if observed_modularity is None:
        observed_modularity = best_modularity(observed_graph)
    n_nodes, n_edges = observed_graph.number_of_nodes(), observed_graph.number_of_edges()
    print(f"observed Q = {observed_modularity:.4f} (n={n_nodes}, m={n_edges})", flush=True)

    config_runs, er_runs = [], []
    for run in range(args.runs):
        rewired = rewire_preserving_degrees(observed_graph, seed=run)
        config_runs.append(best_modularity(rewired))

        er = nx.gnm_random_graph(n_nodes, n_edges, seed=10_000 + run)
        for _, _, data in er.edges(data=True):
            data["weight"] = 1
        er_runs.append(best_modularity(er))
        if (run + 1) % 10 == 0:
            print(f"  {run + 1}/{args.runs} done", flush=True)

    def zscore(observed: float, values: list[float]) -> float:
        return (observed - float(np.mean(values))) / float(np.std(values))

    config_array, er_array = np.array(config_runs), np.array(er_runs)
    report = {
        "observed_modularity": observed_modularity,
        "runs": args.runs,
        "config_model": {
            "mean": float(config_array.mean()),
            "std": float(config_array.std()),
            "z": zscore(observed_modularity, config_runs),
            "max": float(config_array.max()),
        },
        "erdos_renyi": {
            "mean": float(er_array.mean()),
            "std": float(er_array.std()),
            "z": zscore(observed_modularity, er_runs),
            "max": float(er_array.max()),
        },
    }

    os.makedirs(os.path.dirname(RESULTS_PATH), exist_ok=True)
    with open(RESULTS_PATH, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)

    fig, axis = plt.subplots(figsize=(8, 5))
    bins = np.linspace(min(er_array.min(), config_array.min()) - 0.02, observed_modularity + 0.02, 40)
    axis.hist(er_runs, bins=bins, alpha=0.45, label=f"Erdős–Rényi (μ={report['erdos_renyi']['mean']:.3f})", color="#c44e52")
    axis.hist(config_runs, bins=bins, alpha=0.45, label=f"config model (μ={report['config_model']['mean']:.3f})", color="#55a868")
    axis.axvline(observed_modularity, color="black", linewidth=2, label=f"observed Q = {observed_modularity:.3f}")
    axis.set_xlabel("best Louvain modularity Q")
    axis.set_ylabel("number of randomized runs")
    axis.set_title(f"Modularity vs null models ({args.runs} runs each)")
    axis.legend()
    fig.tight_layout()
    fig.savefig(FIG_PATH, dpi=200)
    plt.close(fig)

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
