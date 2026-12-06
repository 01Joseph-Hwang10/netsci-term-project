import argparse
import csv
import json
from pathlib import Path
from collections import Counter
from itertools import combinations

import networkx as nx
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.metrics import adjusted_rand_score

from analyze import load_graph
from era_permutation_test import calculate_metrics


def summarize(values):
    values = np.array(values)

    return {
        "mean": float(values.mean()),
        "std": float(values.std()),
        "min": float(values.min()),
        "max": float(values.max()),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=50)
    args = parser.parse_args()

    if args.runs < 2:
        parser.error("At least two runs are required")

    _, graph, _ = load_graph()

    nodes = list(graph.nodes())

    with open("data/labels.csv", encoding="utf-8") as f:
        labels = {
            row["title"]: row["era"]
            for row in csv.DictReader(f)
        }

    labeled_nodes = [
        n for n in nodes
        if n in labels
        and labels[n] not in ("", "unknown")
    ]

    eras = [labels[n] for n in labeled_nodes]

    with open(
        "results/communities.csv",
        encoding="utf-8",
    ) as f:
        original = {
            row["title"]: int(row["community"])
            for row in csv.DictReader(f)
        }

    original_partition = [
        original[n] for n in nodes
    ]

    beethoven = "Ludwig van Beethoven"
    symphony = "Symphony No. 5 (Beethoven)"

    if beethoven not in graph or symphony not in graph:
        raise ValueError("Beethoven nodes not found")

    partitions = []
    records = []

    for seed in range(args.runs):

        communities = nx.community.louvain_communities(
            graph,
            weight="weight",
            resolution=1.0,
            seed=seed,
        )

        assignments = {
            node: cid
            for cid, community in enumerate(communities)
            for node in community
        }

        partition = [
            assignments[n] for n in nodes
        ]

        partitions.append(partition)

        q = nx.community.modularity(
            graph,
            communities,
            weight="weight",
        )

        era_metrics = calculate_metrics(
            eras,
            [assignments[n] for n in labeled_nodes],
        )

        ari_original = adjusted_rand_score(
            original_partition,
            partition,
        )

        split = (
            assignments[beethoven]
            != assignments[symphony]
        )

        records.append({
            "seed": seed,
            "modularity": float(q),
            "n_communities": len(communities),
            "ari_vs_original": float(ari_original),
            "era_purity": era_metrics["purity"],
            "era_nmi": era_metrics["nmi"],
            "era_ari": era_metrics["ari"],
            "beethoven_split": split,
        })

        print(
            f"Seed {seed:2d} | "
            f"Q={q:.4f} | "
            f"Communities={len(communities)} | "
            f"ARI={ari_original:.4f} | "
            f"Purity={era_metrics['purity']:.4f} | "
            f"Split={split}",
            flush=True,
        )

    pairwise_ari = [
        float(adjusted_rand_score(a, b))
        for a, b in combinations(partitions, 2)
    ]

    report = {
        "runs": args.runs,
        "weighted": True,
        "resolution": 1.0,
        "community_count_distribution": dict(
            Counter(
                r["n_communities"] for r in records
            )
        ),
        "pairwise_ari": summarize(pairwise_ari),
        "beethoven_split_rate": float(np.mean([
            r["beethoven_split"] for r in records
        ])),
        "individual_runs": records,
        "pairwise_ari_values": pairwise_ari,
    }

    for key in (
        "modularity",
        "ari_vs_original",
        "era_purity",
        "era_nmi",
        "era_ari",
    ):
        report[key] = summarize([
            r[key] for r in records
        ])

    Path("results").mkdir(exist_ok=True)
    Path("assets/figures").mkdir(
        parents=True, exist_ok=True
    )

    with open(
        "results/louvain_stability.json",
        "w",
        encoding="utf-8",
    ) as f:
        json.dump(report, f, indent=2)

    fig, axes = plt.subplots(2, 2, figsize=(11, 8))

    axes[0, 0].hist(
        [r["modularity"] for r in records],
        bins=15,
        color="#4c72b0",
    )
    axes[0, 0].set_title("Modularity across seeds")
    axes[0, 0].set_xlabel("Modularity Q")

    counts = Counter(
        r["n_communities"] for r in records
    )
    axes[0, 1].bar(
        sorted(counts),
        [counts[k] for k in sorted(counts)],
        color="#55a868",
    )
    axes[0, 1].set_title("Number of communities")
    axes[0, 1].set_xticks(sorted(counts))

    axes[1, 0].hist(
        pairwise_ari,
        bins=20,
        color="#8172b3",
    )
    axes[1, 0].set_title("Pairwise partition ARI")
    axes[1, 0].set_xlabel("ARI")

    axes[1, 1].hist(
        [r["era_purity"] for r in records],
        bins=15,
        color="#c44e52",
    )
    axes[1, 1].set_title("Music-era purity across seeds")
    axes[1, 1].set_xlabel("Purity")

    fig.suptitle("Louvain stability across random seeds")
    fig.tight_layout()

    fig.savefig(
        "assets/figures/louvain_stability.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    print("\nSUMMARY")

    print(json.dumps({
        k: v for k, v in report.items()
        if k not in (
            "individual_runs",
            "pairwise_ari_values",
        )
    }, indent=2))


if __name__ == "__main__":
    main()
