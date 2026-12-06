import argparse
import csv
import json
from pathlib import Path
from collections import Counter

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.metrics import (
    adjusted_rand_score,
    normalized_mutual_info_score,
)
from sklearn.metrics.cluster import contingency_matrix


def calculate_metrics(eras, communities):
    matrix = contingency_matrix(communities, eras)

    purity = matrix.max(axis=1).sum() / matrix.sum()

    return {
        "purity": float(purity),
        "nmi": float(
            normalized_mutual_info_score(eras, communities)
        ),
        "ari": float(
            adjusted_rand_score(eras, communities)
        ),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    rng = np.random.default_rng(args.seed)

    # Load existing era labels
    with open("data/labels.csv", encoding="utf-8") as f:
        labels = {
            row["title"]: row["era"]
            for row in csv.DictReader(f)
        }

    # Load existing Louvain community assignments
    with open("results/communities.csv", encoding="utf-8") as f:
        assignments = {
            row["title"]: int(row["community"])
            for row in csv.DictReader(f)
        }

    # Use the same labeled nodes as the original validation
    titles = [
        t for t in assignments
        if t in labels and labels[t] not in ("", "unknown")
    ]

    eras = np.array([labels[t] for t in titles])
    communities = np.array([assignments[t] for t in titles])

    print("Labeled nodes:", len(titles))
    print("Era distribution:", dict(Counter(eras)))
    print("Community distribution:", dict(Counter(communities)))

    # Reproduce the original metrics
    observed = calculate_metrics(eras, communities)

    with open("results/validation.json", encoding="utf-8") as f:
        original = json.load(f)

    for metric in observed:
        expected = original[f"{metric}_era"]

        if not np.isclose(observed[metric], expected):
            raise ValueError(
                f"{metric} mismatch: "
                f"{observed[metric]} vs {expected}"
            )

    print("\nOriginal metrics reproduced successfully.")
    print(observed)

    # Permutation test
    null = {metric: [] for metric in observed}

    for run in range(args.runs):

        shuffled_eras = rng.permutation(eras)

        scores = calculate_metrics(
            shuffled_eras, communities
        )

        for metric, value in scores.items():
            null[metric].append(value)

        if (run + 1) % 100 == 0:
            print(f"{run + 1}/{args.runs} completed")

    # Statistical comparison
    report = {
        "runs": args.runs,
        "seed": args.seed,
        "labeled_nodes": len(titles),
        "metrics": {},
    }

    for metric in observed:

        values = np.array(null[metric])
        obs = observed[metric]

        mean = float(values.mean())
        std = float(values.std())

        z = (obs - mean) / std if std > 0 else None

        exceedances = int(np.sum(values >= obs))

        p_value = (exceedances + 1) / (args.runs + 1)

        report["metrics"][metric] = {
            "observed": obs,
            "null_mean": mean,
            "null_std": std,
            "null_min": float(values.min()),
            "null_max": float(values.max()),
            "z_score": z,
            "exceedances": exceedances,
            "p_value": p_value,
            "null_values": values.tolist(),
        }

        print(f"\n{metric.upper()}")
        print(f"Observed : {obs:.6f}")
        print(f"Null mean: {mean:.6f}")
        print(f"Null std : {std:.6f}")
        print(f"Z-score  : {z}")
        print(f"p-value  : {p_value:.6f}")

    # Save results
    Path("results").mkdir(exist_ok=True)
    Path("assets/figures").mkdir(parents=True, exist_ok=True)

    with open(
        "results/era_permutation_test.json",
        "w",
        encoding="utf-8",
    ) as f:
        json.dump(report, f, indent=2)

    # Generate histograms
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))

    for ax, metric in zip(axes, observed):

        values = np.array(null[metric])
        obs = observed[metric]
        p = report["metrics"][metric]["p_value"]

        ax.hist(
            values,
            bins=25,
            color="#4c72b0",
            alpha=0.8,
            label="Permuted labels",
        )

        ax.axvline(
            obs,
            color="#c44e52",
            linewidth=2.5,
            linestyle="--",
            label=f"Observed = {obs:.3f}",
        )

        ax.set_title(f"{metric.upper()} (p = {p:.4f})")
        ax.set_xlabel(metric.upper())
        ax.set_ylabel("Frequency")
        ax.legend(fontsize=8)

    fig.suptitle(
        "Music-era alignment: label permutation test",
        fontsize=14,
    )

    fig.tight_layout()
    fig.savefig(
        "assets/figures/era_permutation_test.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    print("\nResults and figure saved.")


if __name__ == "__main__":
    main()
