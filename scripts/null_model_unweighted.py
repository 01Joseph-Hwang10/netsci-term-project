import argparse
import json
from pathlib import Path

import networkx as nx
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from analyze import load_graph


def modularity_score(graph):
    partition = nx.community.louvain_communities(
        graph,
        weight=None,
        resolution=1.0,
        seed=42,
    )

    q = nx.community.modularity(
        graph,
        partition,
        weight=None,
        resolution=1.0,
    )

    return float(q), len(partition)


def summarize(observed, scores):
    values = np.array(scores)

    mean = float(values.mean())
    std = float(values.std())

    exceedances = int(np.sum(values >= observed))

    return {
        "mean": mean,
        "std": std,
        "min": float(values.min()),
        "max": float(values.max()),
        "z_score": (
            (observed - mean) / std
            if std > 0 else None
        ),
        "p_value": (
            (exceedances + 1) / (len(values) + 1)
        ),
        "exceedances": exceedances,
        "values": values.tolist(),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=100)
    parser.add_argument("--swap-factor", type=int, default=10)
    args = parser.parse_args()

    if args.runs < 1 or args.swap_factor < 1:
        parser.error("runs and swap-factor must be positive")

    _, weighted_graph, _ = load_graph()

    # Remove all edge weights
    graph = nx.Graph()
    graph.add_nodes_from(weighted_graph.nodes())
    graph.add_edges_from(weighted_graph.edges())

    n = graph.number_of_nodes()
    m = graph.number_of_edges()

    original_degrees = dict(graph.degree())

    observed, n_communities = modularity_score(graph)

    print(f"Nodes: {n}")
    print(f"Edges: {m}")
    print(f"Observed unweighted Q: {observed:.6f}")
    print(f"Communities: {n_communities}", flush=True)

    config_scores = []
    er_scores = []
    edge_overlap = []

    original_edges = {
        frozenset((u, v)) for u, v in graph.edges()
    }

    for run in range(args.runs):

        # Configuration-style degree-preserving null
        rewired = graph.copy()

        nswap = args.swap_factor * m

        nx.double_edge_swap(
            rewired,
            nswap=nswap,
            max_tries=nswap * 50,
            seed=run,
        )

        # Verify that the null preserves degrees
        assert dict(rewired.degree()) == original_degrees
        assert rewired.number_of_nodes() == n
        assert rewired.number_of_edges() == m

        rewired_edges = {
            frozenset((u, v)) for u, v in rewired.edges()
        }

        overlap = len(
            original_edges & rewired_edges
        ) / m

        edge_overlap.append(overlap)

        q_config, _ = modularity_score(rewired)
        config_scores.append(q_config)

        # Erdos-Renyi null with identical N and M
        er = nx.gnm_random_graph(
            n, m, seed=10000 + run
        )

        q_er, _ = modularity_score(er)
        er_scores.append(q_er)

        print(
            f"{run + 1}/{args.runs} | "
            f"Config Q={q_config:.4f} | "
            f"ER Q={q_er:.4f} | "
            f"Overlap={overlap:.2%}",
            flush=True,
        )

    report = {
        "weighted": False,
        "nodes": n,
        "edges": m,
        "runs": args.runs,
        "swap_factor": args.swap_factor,
        "successful_swaps_per_run": args.swap_factor * m,
        "observed_modularity": observed,
        "observed_communities": n_communities,
        "config_model": summarize(
            observed, config_scores
        ),
        "erdos_renyi": summarize(
            observed, er_scores
        ),
        "mean_original_edge_overlap": float(
            np.mean(edge_overlap)
        ),
        "edge_overlap_values": edge_overlap,
    }

    Path("results").mkdir(exist_ok=True)
    Path("assets/figures").mkdir(
        parents=True, exist_ok=True
    )

    with open(
        "results/null_model_unweighted.json",
        "w",
        encoding="utf-8",
    ) as f:
        json.dump(report, f, indent=2)

    # Plot null distributions
    fig, ax = plt.subplots(figsize=(9, 5))

    bins = np.linspace(
        min(config_scores + er_scores) - 0.005,
        max(config_scores + er_scores) + 0.005,
        30,
    )

    ax.hist(
        config_scores,
        bins=bins,
        alpha=0.65,
        color="#55a868",
        label="Configuration model",
    )

    ax.hist(
        er_scores,
        bins=bins,
        alpha=0.65,
        color="#4c72b0",
        label="Erdos-Renyi",
    )

    ax.axvline(
        observed,
        color="#c44e52",
        linestyle="--",
        linewidth=2.5,
        label=f"Observed Q = {observed:.3f}",
    )

    ax.set_xlabel("Louvain modularity Q")
    ax.set_ylabel("Frequency")
    ax.set_title("Unweighted modularity vs. null models")
    ax.legend()

    fig.tight_layout()
    fig.savefig(
        "assets/figures/null_modularity_unweighted.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    print("\nSUMMARY")
    print(f"Observed Q: {observed:.6f}")

    for model in ("config_model", "erdos_renyi"):
        result = report[model]

        print(f"\n{model}")

        for key in (
            "mean", "std", "max",
            "z_score", "p_value"
        ):
            print(f"{key}: {result[key]}")

    print(
        "\nMean original edge overlap:",
        report["mean_original_edge_overlap"],
    )


if __name__ == "__main__":
    main()
