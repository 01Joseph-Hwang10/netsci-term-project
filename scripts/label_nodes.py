#!/usr/bin/env python3
"""
Label each node with (era, type) using its Wikipedia categories as weak ground truth.

Era buckets (musicological standard):
  <=1600 Renaissance-or-earlier | 1601-1750 Baroque | 1751-1820 Classical
  | 1821-1900 Romantic | >=1901 Modern

Era sources (priority): explicit era-composer category > work year category
(e.g. "1808 compositions") > birth year from "… births" category.
Type buckets: composer, musician (non-composer person), work, form/genre,
theory, institution, other.

Usage:
  python3 scripts/label_nodes.py --report   # show category coverage, write nothing
  python3 scripts/label_nodes.py            # write data/labels.csv

Run with the netsci env python (stdlib only).
"""

import argparse
import csv
import json
import re
from collections import Counter

CATEGORIES_PATH = "tmp/categories.jsonl"
NODES_PATH = "data/nodes.csv"
OUT_PATH = "data/labels.csv"

ERA_COMPOSER_CATEGORIES = {
    "Medieval composers": "Medieval",
    "Renaissance composers": "Renaissance",
    "Baroque composers": "Baroque",
    "Classical-period composers": "Classical",
    "Classical composers": "Classical",
    "Romantic composers": "Romantic",
    "20th-century classical composers": "Modern",
    "21st-century classical composers": "Modern",
    "Modernist composers": "Modern",
}

# era categories that work for any article (compositions by musical period etc.)
ERA_KEYWORD_CATEGORIES = {
    "Baroque compositions": "Baroque",
    "Classical-period compositions": "Classical",
    "Classical compositions": "Classical",
    "Romantic compositions": "Romantic",
    "20th-century classical compositions": "Modern",
    "21st-century classical compositions": "Modern",
    "Renaissance compositions": "Renaissance",
    "Medieval compositions": "Medieval",
    "Baroque music": "Baroque",
    "Classical period (music)": "Classical",
    "Romantic music": "Romantic",
    "Romanticism": "Romantic",
    "20th-century classical music": "Modern",
    "21st-century classical music": "Modern",
    "Renaissance music": "Renaissance",
    "Medieval music": "Medieval",
}

YEAR_CATEGORY_PATTERNS = [
    re.compile(r"^(\d{3,4}) (compositions|operas|premieres)$"),
    re.compile(r"^(\d{3,4}) (works|symphonies|concertos|sonatas|ballets|masses|songs|choral|operettas|chamber|stage|incidental|string|piano|violin|organ|choral)"),
]

PERSON_SUFFIXES = (
    "composers", "conductors", "pianists", "violinists", "cellists", "organists",
    "singers", "soprano", "operatic", "librettists", "musicologists", "impresarios",
    "theorists", "viola", "clarinetists", "bassoonists", "flautists", "guitarists",
    "songwriters", "violin", "violists", "conductors", "critics",
)
WORK_KEYWORDS = (
    "symphonies", "operas", "concertos", "sonatas", "compositions", "premieres",
    "ballets", "masses", "songs", "string quartets", "chamber music",
    "compositions by", "symphonies by", "operas by", "concertos by",
    "albums", "cantatas", "oratorios", "operettas", "nocturnes", "etudes",
    "preludes", "fugues", "suites", "lieder", "art songs", "hymns", "anthems",
    "marches", "waltzes", "dances", "requiems", "psalms", "motets", "madrigals",
)
FORM_KEYWORDS = (
    "musical form", "musical forms", "music genres", "musical genres",
    "musical techniques", "musical terminology", "music theory", "musical styles",
    "musical notation", "tempo", "keys", "modes", "chords", "harmony", "counterpoint",
    "operas", "symphonies", "concertos", "sonata", "musical form", "song forms",
)
THEORY_KEYWORDS = (
    "musical terminology", "music theory", "musical notation", "music education",
    "tempo", "key signatures", "musical keys", "modes", "scale", "harmony",
    "counterpoint", "chords", "dynamics", "articulations", "clefs", "intervals",
)
INSTITUTION_KEYWORDS = (
    "orchestras", "conservatories", "opera houses", "record labels",
    "music venues", "choirs", "music schools", "music festivals",
    "musical groups", "ensembles", "opera companies", "music museums",
    "music publishers", "ballet companies", "radio orchestras",
)
INSTRUMENT_KEYWORDS = (
    "instruments", "musical instruments", "b-flat instruments", "c instruments",
    "transposing instruments", "natural horns and trumpets",
)
MEDIA_KEYWORDS = (
    "video games", "films", "film", "animated", "anime", "television",
    "disney", "franchise", "short films", "screen",
)
GENERIC_NOISE = (
    "living people", "articles", "pages", "wikipedia", "categories",
    "commons", "identifiers", "short description", "cs1",
)


def era_from_year(year: int) -> str:
    if year <= 1600:
        return "Renaissance-or-earlier"
    if year <= 1750:
        return "Baroque"
    if year <= 1820:
        return "Classical"
    if year <= 1900:
        return "Romantic"
    return "Modern"


ERA_SUBSTRING_PATTERNS = [
    ("Renaissance composers", "Renaissance"),
    ("Medieval composers", "Medieval"),
    ("Baroque composers", "Baroque"),
    ("Classical-period composers", "Classical"),
    ("Classical composers", "Classical"),
    ("Romantic composers", "Romantic"),
    ("20th-century classical composers", "Modern"),
    ("21st-century classical composers", "Modern"),
    ("17th-century classical composers", "Baroque"),
    ("18th-century classical composers", "Classical"),
    ("19th-century classical composers", "Romantic"),
]


def era_from_categories(categories: list[str]) -> tuple[str, str]:
    """Returns (era, source)."""
    # 1) explicit era-composer category
    for category in categories:
        if category in ERA_COMPOSER_CATEGORIES:
            return ERA_COMPOSER_CATEGORIES[category], "category"
    # 1b) era keyword categories (work periods, era topics)
    for category in categories:
        if category in ERA_KEYWORD_CATEGORIES:
            return ERA_KEYWORD_CATEGORIES[category], "category"
    # 1c) nationality-qualified era-composer categories (substring)
    for category in categories:
        for pattern, era in ERA_SUBSTRING_PATTERNS:
            if pattern in category:
                return era, "category"
    # 2) year-of-work categories
    for category in categories:
        for pattern in YEAR_CATEGORY_PATTERNS:
            match = pattern.match(category)
            if match:
                return era_from_year(int(match.group(1))), "work-year"
    # 3) birth year
    for category in categories:
        match = re.match(r"^(\d{3,4}) births$", category)
        if match:
            return era_from_year(int(match.group(1))), "birth-year"
    return "", ""


def type_from_categories(categories: list[str]) -> str:
    lowered = [c.lower() for c in categories]
    joined = " | ".join(lowered)
    if any(c.endswith("composers") for c in lowered):
        return "composer"
    if any(any(k in c for k in WORK_KEYWORDS) for c in lowered):
        return "work"
    if any(any(k in c for k in THEORY_KEYWORDS) for c in lowered):
        return "theory"
    if any(any(k in c for k in INSTRUMENT_KEYWORDS) for c in lowered):
        return "instrument"
    if any(any(k in c for k in MEDIA_KEYWORDS) for c in lowered):
        return "media"
    if any(any(k in c for k in FORM_KEYWORDS) for c in lowered):
        return "form/genre"
    if any(any(k in c for k in INSTITUTION_KEYWORDS) for c in lowered):
        return "institution"
    if any(c.endswith(PERSON_SUFFIXES) or c.endswith("births") or c.endswith("deaths") for c in lowered):
        return "musician"
    return "other"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", action="store_true", help="only print coverage stats")
    args = parser.parse_args()

    with open(NODES_PATH, newline="", encoding="utf-8") as handle:
        titles = [row["title"] for row in csv.DictReader(handle)]

    category_map: dict[str, list[str]] = {}
    with open(CATEGORIES_PATH, encoding="utf-8") as handle:
        for line in handle:
            record = json.loads(line)
            category_map[record["title"]] = record["categories"]

    rows = []
    era_counter: Counter = Counter()
    type_counter: Counter = Counter()
    unmatched_categories: Counter = Counter()
    for title in titles:
        categories = category_map.get(title, [])
        era, era_source = era_from_categories(categories)
        node_type = type_from_categories(categories)
        era_counter[f"{era or 'none'}"] += 1
        type_counter[node_type] += 1
        if not categories:
            unmatched_categories["<no categories fetched>"] += 1
        elif not era:
            unmatched_categories["<era unmatched>"] += len(categories)
        if node_type == "other":
            unmatched_categories["<type=other>"] += 1
        rows.append({"title": title, "era": era, "era_source": era_source, "type": node_type})

    print("era distribution:", dict(era_counter))
    print("type distribution:", dict(type_counter))
    print(f"unmatched tally: {dict(unmatched_categories)}")

    if args.report:
        # top categories among nodes whose era/type is missing, for rule refinement
        missing = [
            (title, category_map.get(title, []))
            for title in titles
            if not next(r for r in rows if r["title"] == title)["era"]
            or next(r for r in rows if r["title"] == title)["type"] == "other"
        ]
        flat = Counter(
            category
            for _, cats in missing
            for category in cats
            if not any(category.lower().endswith(noise) for noise in GENERIC_NOISE)
        )
        print(f"\nunlabeled nodes: {len(missing)}; their top categories:")
        for category, count in flat.most_common(40):
            print(f"  {count:3d}  {category}")
        return

    with open(OUT_PATH, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["title", "era", "era_source", "type"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"written {OUT_PATH} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
