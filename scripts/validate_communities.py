#!/usr/bin/env python3
"""
Validation: do Louvain communities match music-history ground truth?

Reads results/communities.csv (from analyze.py) and data/labels.csv
(title, era, type) and reports:
  - contingency tables community × era, community × type
  - purity, weighted purity for both axes
  - Normalized Mutual Information (NMI) and Adjusted Rand Index (ARI)

Run with: /opt/homebrew/Caskroom/miniforge/base/envs/netsci/bin/python scripts/validate_communities.py

Outputs: results/validation.json, assets/figures/community_vs_era.png
"""

import csv
import json
import os
from collections import Counter, defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import linear_sum_assignment
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

COMMUNITIES_PATH = "results/communities.csv"
LABELS_PATH = "data/labels.csv"
OUT_JSON = "results/validation.json"
FIG_PATH = "assets/figures/community_vs_era.png"


def purity(confusion: np.ndarray) -> float:
    # each community -> its majority class; weighted by community size
    return float(confusion.max(axis=1).sum() / confusion.sum())


def main() -> None:
    labels: dict[str, dict[str, str]] = {}
    with open(LABELS_PATH, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            labels[row["title"]] = {"era": row["era"], "type": row["type"]}

    assignments: dict[str, int] = {}
    community_sizes: dict[int, int] = Counter()
    with open(COMMUNITIES_PATH, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            assignments[row["title"]] = int(row["community"])
            community_sizes[int(row["community"])] = int(row["size"])

    labeled_nodes = [t for t in assignments if t in labels and labels[t]["era"] not in ("", "unknown")]
    eras = sorted({labels[t]["era"] for t in labeled_nodes})
    community_ids = sorted(community_sizes)

    era_index = {era: i for i, era in enumerate(eras)}
    community_index = {c: i for i, c in enumerate(community_ids)}
    confusion = np.zeros((len(community_ids), len(eras)), dtype=int)
    for title in labeled_nodes:
        confusion[community_index[assignments[title]], era_index[labels[title]["era"]]] += 1

    y_true = [era_index[labels[t]["era"]] for t in labeled_nodes]
    y_pred = [community_index[assignments[t]] for t in labeled_nodes]

    report = {
        "labeled_nodes": len(labeled_nodes),
        "total_nodes": len(assignments),
        "label_coverage": len(labeled_nodes) / len(assignments),
        "eras": eras,
        "purity_era": purity(confusion),
        "nmi_era": float(normalized_mutual_info_score(y_true, y_pred)),
        "ari_era": float(adjusted_rand_score(y_true, y_pred)),
        "contingency_era": {
            str(community_ids[i]): {eras[j]: int(confusion[i, j]) for j in range(len(eras))}
            for i in range(len(community_ids))
        },
    }

    # same for type axis
    typed_nodes = [t for t in assignments if t in labels and labels[t]["type"] not in ("", "unknown")]
    types = sorted({labels[t]["type"] for t in typed_nodes})
    type_index = {t: i for i, t in enumerate(types)}
    confusion_type = np.zeros((len(community_ids), len(types)), dtype=int)
    for title in typed_nodes:
        confusion_type[community_index[assignments[title]], type_index[labels[title]["type"]]] += 1
    y_true_type = [type_index[labels[t]["type"]] for t in typed_nodes]
    y_pred_type = [community_index[assignments[t]] for t in typed_nodes]
    report["types"] = types
    report["purity_type"] = purity(confusion_type)
    report["nmi_type"] = float(normalized_mutual_info_score(y_true_type, y_pred_type))
    report["ari_type"] = float(adjusted_rand_score(y_true_type, y_pred_type))
    report["contingency_type"] = {
        str(community_ids[i]): {types[j]: int(confusion_type[i, j]) for j in range(len(types))}
        for i in range(len(community_ids))
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, ensure_ascii=False)

    # dominant era per community (for the console + slide table)
    print(f"labeled: {report['labeled_nodes']}/{report['total_nodes']} ({report['label_coverage']:.0%})")
    print(f"era purity={report['purity_era']:.3f} NMI={report['nmi_era']:.3f} ARI={report['ari_era']:.3f}")
    print(f"type purity={report['purity_type']:.3f} NMI={report['nmi_type']:.3f} ARI={report['ari_type']:.3f}")
    print("\ncommunity -> dominant era/type:")
    for i, community in enumerate(community_ids):
        era_col = confusion[i]
        type_col = confusion_type[i]
        era = eras[int(np.argmax(era_col))] if era_col.sum() else "-"
        era_share = era_col.max() / era_col.sum() if era_col.sum() else 0
        node_type = types[int(np.argmax(type_col))] if type_col.sum() else "-"
        print(
            f"  C{community} (n={community_sizes[community]}): {era} {era_share:.0%} | "
            f"mostly {node_type} | labeled {int(era_col.sum())}"
        )

    # figure: community × era share (stacked)
    shares = confusion / np.maximum(confusion.sum(axis=1, keepdims=True), 1)
    fig, axis = plt.subplots(figsize=(10, 5))
    bottom = np.zeros(len(community_ids))
    for j, era in enumerate(eras):
        axis.bar([f"C{c}" for c in community_ids], shares[:, j], bottom=bottom, label=era)
        bottom += shares[:, j]
    axis.set_xlabel("Louvain community (ranked by size)")
    axis.set_ylabel("share of labeled nodes")
    axis.set_title("Community composition by music-historical era")
    axis.legend(bbox_to_anchor=(1.02, 1), loc="upper left", fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_PATH, dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    main()
