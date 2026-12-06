#!/usr/bin/env python3
"""
Exact distance structure of the neighborhood graph: diameter, center,
path-length distribution, directed navigable core.

Run with: /opt/homebrew/Caskroom/miniforge/base/envs/netsci/bin/python scripts/compute_distances.py

Inputs : data/edges.csv
Outputs: results/distances.json

Motivated by "I Made a Graph of Wikipedia" (adumb, 2024), which the course
posted as a good example: alongside the mean geodesic we report the
longest shortest path, the full distribution, and the directed core.
"""

import csv
import json
from collections import defaultdict

import networkx as nx

EDGES_PATH = "data/edges.csv"
RESULTS_DIR = "results"
SEED = "Symphony No. 5 (Beethoven)"


def load_directed_graph() -> nx.DiGraph:
    graph = nx.DiGraph()
    with open(EDGES_PATH, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            graph.add_edge(row["source"], row["target"])
    return graph


def diameter_pair(graph: nx.Graph, candidates: list[str]) -> tuple[str, str, list[str]]:
    """A concrete (source, target, path) that realizes the graph diameter."""
    for source in sorted(candidates):
        lengths = nx.single_source_shortest_path_length(graph, source)
        for target in sorted(candidates):
            if lengths.get(target) == max(lengths.values()):
                if len(lengths.values()) and max(lengths.values()) == nx.diameter(graph):
                    return source, target, nx.shortest_path(graph, source, target)
    raise RuntimeError("no diameter-realizing pair found among candidates")


def main() -> None:
    graph = load_directed_graph()

    undirected = graph.to_undirected()
    largest_weak = max(nx.connected_components(undirected), key=len)
    undirected_largest = undirected.subgraph(largest_weak).copy()

    eccentricity = nx.eccentricity(undirected_largest)
    diameter = max(eccentricity.values())
    radius = min(eccentricity.values())
    periphery = sorted(node for node, e in eccentricity.items() if e == diameter)
    center = sorted(node for node, e in eccentricity.items() if e == radius)
    source, target, path = diameter_pair(undirected_largest, periphery)

    length_counts: dict[int, int] = defaultdict(int)
    for _, lengths in nx.shortest_path_length(undirected_largest):
        for d in lengths.values():
            length_counts[d] += 1
    total_pairs = sum(length_counts.values())
    cumulative = 0
    percentiles: dict[int, int] = {}
    for d in sorted(length_counts):
        cumulative += length_counts[d]
        for p in (50, 90, 95, 99):
            if p not in percentiles and cumulative >= total_pairs * p / 100:
                percentiles[p] = d
    mean_geodesic = sum(d * c for d, c in length_counts.items()) / total_pairs

    strong_components = list(nx.strongly_connected_components(graph))
    gscc = max(strong_components, key=len)
    directed_core = graph.subgraph(gscc).copy()
    directed_ecc = nx.eccentricity(directed_core)
    directed_diameter = max(directed_ecc.values())
    directed_periphery = sorted(n for n, e in directed_ecc.items() if e == directed_diameter)
    d_source, d_target, d_path = diameter_pair(directed_core, directed_periphery)

    distances = {
        "graph": {"n_nodes": graph.number_of_nodes(), "n_edges": graph.number_of_edges()},
        "undirected": {
            "largest_weak_component": len(largest_weak),
            "diameter": diameter,
            "radius": radius,
            "center": center,
            "n_periphery": len(periphery),
            "diameter_pair": [source, target],
            "diameter_path": path,
            "path_length_distribution": {str(d): c for d, c in sorted(length_counts.items())},
            "percentiles": {str(p): v for p, v in percentiles.items()},
            "mean_geodesic": mean_geodesic,
        },
        "directed": {
            "n_strong_components": len(strong_components),
            "gscc_size": len(gscc),
            "gscc_fraction": len(gscc) / graph.number_of_nodes(),
            "gscc_diameter": directed_diameter,
            "gscc_diameter_pair": [d_source, d_target],
            "gscc_diameter_path": d_path,
        },
        "example_pairs": {
            "Mickey Mouse -> Ludwig van Beethoven": nx.shortest_path(
                undirected, "Mickey Mouse", "Ludwig van Beethoven"
            ),
            "Ludwig van Beethoven -> Mickey Mouse": nx.shortest_path(
                undirected, "Ludwig van Beethoven", "Mickey Mouse"
            ),
        },
    }

    with open(f"{RESULTS_DIR}/distances.json", "w", encoding="utf-8") as handle:
        json.dump(distances, handle, indent=2)
    print(json.dumps(distances, indent=1))


if __name__ == "__main__":
    main()
