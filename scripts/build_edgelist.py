#!/usr/bin/env python3
"""
Build the analysis edge list from the raw crawl.

Node set (definition: "two hops out" neighborhood):
  seed + all 1-hop out-neighbors + 2-hop out-neighbors of 1-hop pages.
Edges: for every crawled source (seed or 1-hop page), keep links whose
target is in the node set. Out-links of 2-hop pages are not crawled.

If the raw node pool exceeds MAX_NODES, 2-hop nodes are kept by the number
of distinct neighborhood pages linking to them (in-degree within the crawl),
which is a documented, reproducible filter.

Run with the netsci conda env python (only stdlib needed).

Usage: python3 scripts/build_edgelist.py [--max-nodes 1600]
Writes: data/edges.csv, data/nodes.csv, data/build_report.json
"""

import argparse
import csv
import json
import os
from collections import Counter, defaultdict

RAW_PATH = "tmp/crawl_raw.jsonl"
OUT_DIR = "data"
SEED = "Symphony No. 5 (Beethoven)"

# Bibliographic / web infrastructure pages that appear only as citation-template
# link targets; they are not music knowledge and are removed before analysis.
STOP_NODES = {
    "ISBN (identifier)", "Doi (identifier)", "Hdl (identifier)",
    "ISSN (identifier)", "JSTOR (identifier)", "LCCN (identifier)",
    "OCLC (identifier)", "PMID (identifier)", "S2CID (identifier)",
    "Wayback Machine", "Internet Archive", "ProQuest", "Google Books",
    "Library of Congress",
}


def load_raw() -> dict[str, list[str]]:
    raw: dict[str, list[str]] = {}
    with open(RAW_PATH, encoding="utf-8") as handle:
        for line in handle:
            record = json.loads(line)
            raw[record["source"]] = record["links"]
    return raw


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-nodes", type=int, default=1600)
    parser.add_argument("--min-indegree", type=int, default=0,
                        help="explicit threshold K; overrides --max-nodes when > 0")
    args = parser.parse_args()

    raw = load_raw()
    if SEED not in raw:
        raise SystemExit(f"seed not crawled yet: {SEED}")
    one_hop = set(raw[SEED])
    crawled_one_hop = [t for t in one_hop if t in raw]
    missing = len(one_hop) - len(crawled_one_hop)

    # raw 2-hop pool
    in_link_count: Counter[str] = Counter()
    for source in crawled_one_hop:
        for target in raw[source]:
            in_link_count[target] += 1
    seed_link_count: Counter[str] = Counter()
    for target in raw[SEED]:
        seed_link_count[target] += 1

    two_hop_all = set(in_link_count) | set(seed_link_count)
    two_hop_all -= {SEED} | one_hop
    pool_size = 1 + len(one_hop) + len(two_hop_all)

    # threshold filter on 2-hop nodes if pool too large
    threshold = 0
    kept_two_hop = set(two_hop_all)
    if args.min_indegree > 0:
        threshold = args.min_indegree
        kept_two_hop = {
            t for t in two_hop_all
            if seed_link_count.get(t, 0) + in_link_count.get(t, 0) >= threshold
        }
    elif pool_size > args.max_nodes:
        budget = args.max_nodes - 1 - len(one_hop)
        counts = sorted(
            ((seed_link_count.get(t, 0) + in_link_count.get(t, 0), t) for t in two_hop_all),
            reverse=True,
        )
        if budget < len(counts):
            cutoff = counts[budget][0]
            threshold = cutoff
            kept_two_hop = {t for c, t in counts if c >= cutoff}
            # may keep slightly more than budget if ties; acceptable and documented

    nodes = {SEED} | one_hop | kept_two_hop
    nodes -= STOP_NODES

    # edges: only from crawled sources, targets within node set
    edge_counter: Counter[tuple[str, str]] = Counter()
    for source in [SEED] + crawled_one_hop:
        if source in STOP_NODES:
            continue
        for target in raw[source]:
            if target in nodes and target != source:
                edge_counter[(source, target)] += 1

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "edges.csv"), "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["source", "target"])
        for (source, target), weight in sorted(edge_counter.items()):
            for _ in range(weight):  # preserve multiplicity as repeated edges
                writer.writerow([source, target])

    with open(os.path.join(OUT_DIR, "nodes.csv"), "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["title", "role"])
        for node in sorted(nodes):
            role = "seed" if node == SEED else ("one_hop" if node in one_hop else "two_hop")
            writer.writerow([node, role])

    report = {
        "seed": SEED,
        "one_hop_pages": len(one_hop),
        "one_hop_crawled": len(crawled_one_hop),
        "one_hop_missing": missing,
        "two_hop_pool_raw": len(two_hop_all),
        "node_pool_raw_total": pool_size,
        "indegree_threshold_applied": threshold,
        "final_nodes": len(nodes),
        "final_edges": sum(edge_counter.values()),
        "duplicate_link_pairs": sum(1 for v in edge_counter.values() if v > 1),
    }
    with open(os.path.join(OUT_DIR, "build_report.json"), "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, ensure_ascii=False)
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
