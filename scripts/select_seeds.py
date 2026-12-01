#!/usr/bin/env python3
"""
Candidate seed selection for the "A Wikipedia neighborhood" term project.

Pulls 100 curated candidate titles across domains, measures each seed's
first-hop out-link count via the MediaWiki Action API (no API key needed),
and writes seeds.csv with a feasibility verdict.

Usage: python3 scripts/select_seeds.py
Output: seeds.csv (same directory as project root)
"""

import csv
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://en.wikipedia.org/w/api.php"
HEADERS = {
    # Polite identification; the API is open, no key required.
    "User-Agent": "NetworkScienceTermProject/1.0 (educational use; term project seed survey)"
}
PLLIMIT = 500          # per-request limit for anonymous users
MAX_LINKS = 2000       # stop counting once we know it is a hub
MAX_REQUESTS_PER_SEED = 5
REQUEST_DELAY = 2.0    # seconds between requests (rate-limit courtesy)
MAX_RETRIES_ON_429 = 4
CSV_PATH = "seeds.csv"


SEEDS = [
    # Math / CS (12)
    ("Graph theory", "Math/CS"),
    ("PageRank", "Math/CS"),
    ("Turing machine", "Math/CS"),
    ("Boolean satisfiability problem", "Math/CS"),
    ("Fourier transform", "Math/CS"),
    ("Monte Carlo method", "Math/CS"),
    ("Cryptography", "Math/CS"),
    ("Compiler", "Math/CS"),
    ("Nash equilibrium", "Math/CS"),
    ("Cellular automaton", "Math/CS"),
    ("Type theory", "Math/CS"),
    ("Computational complexity theory", "Math/CS"),
    # Physics (10)
    ("Black hole", "Physics"),
    ("Quantum entanglement", "Physics"),
    ("Superconductivity", "Physics"),
    ("Neutron star", "Physics"),
    ("Standard Model", "Physics"),
    ("Chaos theory", "Physics"),
    ("Large Hadron Collider", "Physics"),
    ("Gravitational wave", "Physics"),
    ("Nuclear fusion", "Physics"),
    ("Photoelectric effect", "Physics"),
    # Space (10)
    ("Voyager 1", "Space"),
    ("Apollo program", "Space"),
    ("International Space Station", "Space"),
    ("Pluto", "Space"),
    ("Exoplanet", "Space"),
    ("Andromeda Galaxy", "Space"),
    ("Milky Way", "Space"),
    ("Europa (moon)", "Space"),
    ("Mars rover", "Space"),
    ("Cassini–Huygens", "Space"),
    # Biology / Medicine (12)
    ("CRISPR", "Biology/Medicine"),
    ("Photosynthesis", "Biology/Medicine"),
    ("Immune system", "Biology/Medicine"),
    ("DNA replication", "Biology/Medicine"),
    ("Alzheimer's disease", "Biology/Medicine"),
    ("Antibiotic", "Biology/Medicine"),
    ("Coral reef", "Biology/Medicine"),
    ("Mycorrhiza", "Biology/Medicine"),
    ("Neuroplasticity", "Biology/Medicine"),
    ("Circadian rhythm", "Biology/Medicine"),
    ("Vaccine", "Biology/Medicine"),
    ("Extinction event", "Biology/Medicine"),
    # Chemistry / Environment (8)
    ("Catalysis", "Chemistry/Environment"),
    ("Polymer", "Chemistry/Environment"),
    ("Hydrogen bond", "Chemistry/Environment"),
    ("Greenhouse gas", "Chemistry/Environment"),
    ("Lithium-ion battery", "Chemistry/Environment"),
    ("mRNA vaccine", "Chemistry/Environment"),
    ("Alloy", "Chemistry/Environment"),
    ("Microplastics", "Chemistry/Environment"),
    # Earth / Climate (8)
    ("Plate tectonics", "Earth/Climate"),
    ("El Niño–Southern Oscillation", "Earth/Climate"),
    ("Great Barrier Reef", "Earth/Climate"),
    ("Krakatoa", "Earth/Climate"),
    ("Amazon rainforest", "Earth/Climate"),
    ("Kyoto Protocol", "Earth/Climate"),
    ("Permafrost", "Earth/Climate"),
    ("Glacier", "Earth/Climate"),
    # History (10)
    ("Byzantine Empire", "History"),
    ("Silk Road", "History"),
    ("Industrial Revolution", "History"),
    ("Cold War", "History"),
    ("Genghis Khan", "History"),
    ("Ming dynasty", "History"),
    ("French Revolution", "History"),
    ("Hanseatic League", "History"),
    ("Rosetta Stone", "History"),
    ("Korean War", "History"),
    # Arts / Culture (10)
    ("Impressionism", "Arts/Culture"),
    ("Jazz", "Arts/Culture"),
    ("Studio Ghibli", "Arts/Culture"),
    ("Symphony No. 5 (Beethoven)", "Arts/Culture"),
    ("The Beatles", "Arts/Culture"),
    ("Mona Lisa", "Arts/Culture"),
    ("Harry Potter", "Arts/Culture"),
    ("Origami", "Arts/Culture"),
    ("Ballet", "Arts/Culture"),
    ("Les Misérables", "Arts/Culture"),
    # Food (6)
    ("Coffee", "Food"),
    ("Ramen", "Food"),
    ("Kimchi", "Food"),
    ("Espresso", "Food"),
    ("Fermentation in food processing", "Food"),
    ("Cheese", "Food"),
    # Sports (6)
    ("FIFA World Cup", "Sports"),
    ("Marathon", "Sports"),
    ("Chess", "Sports"),
    ("Go (game)", "Sports"),
    ("Formula One", "Sports"),
    ("Premier League", "Sports"),
    # Technology (8)
    ("Bitcoin", "Technology"),
    ("Neural network", "Technology"),
    ("Linux kernel", "Technology"),
    ("Global Positioning System", "Technology"),
    ("3D printing", "Technology"),
    ("Quantum computing", "Technology"),
    ("Semiconductor", "Technology"),
    ("SpaceX", "Technology"),
]


def fetch_json(params: dict) -> dict:
    """GET with 429 back-off retry."""
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(1, MAX_RETRIES_ON_429 + 1):
        req = urllib.request.Request(url, headers=HEADERS)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as error:
            if error.code == 429 and attempt < MAX_RETRIES_ON_429:
                retry_after = error.headers.get("Retry-After")
                sleep_s = float(retry_after) if retry_after else 10.0 * attempt
                print(f"    429 rate-limited; sleeping {sleep_s:.0f}s (attempt {attempt})")
                time.sleep(sleep_s)
            else:
                raise
    raise RuntimeError("unreachable")


def count_outlinks(title: str) -> tuple[int, bool]:
    """Count first-hop out-links of `title`. Returns (count, truncated)."""
    params = {
        "action": "query",
        "format": "json",
        "maxlag": 5,
        "redirects": 1,
        "prop": "links",
        "plnamespace": 0,
        "pllimit": PLLIMIT,
        "titles": title,
    }
    count = 0
    requests_made = 0
    while requests_made < MAX_REQUESTS_PER_SEED:
        data = fetch_json(params)
        requests_made += 1
        pages = data.get("query", {}).get("pages", {})
        for page in pages.values():
            if "missing" in page:
                return 0, False
            count += len(page.get("links", []))
        if "continue" in data and count < MAX_LINKS:
            params.update(data["continue"])
        else:
            truncated = count >= MAX_LINKS
            return count, truncated
    return count, True


def verdict(count: int, truncated: bool) -> str:
    if truncated:
        return "hub (>2000 out-links; avoid as seed)"
    if count < 100:
        return "small (2-hop pool may be too thin)"
    if count <= 700:
        return "good (recommended range)"
    return "large (needs filtering)"


def write_csv(rows: list[dict]) -> None:
    with open(CSV_PATH, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=["no", "title", "url", "category", "outlinks_1hop", "verdict"]
        )
        writer.writeheader()
        writer.writerows(rows)


def load_previous() -> dict[str, dict]:
    """Resume support: reuse already-measured rows from a previous run."""
    if not os.path.exists(CSV_PATH):
        return {}
    with open(CSV_PATH, newline="", encoding="utf-8") as handle:
        rows = {row["title"]: row for row in csv.DictReader(handle)}
    print(f"resuming: {len(rows)} rows loaded, "
          f"{sum(1 for r in rows.values() if int(r['outlinks_1hop']) >= 0)} already measured")
    return rows


def main() -> None:
    previous = load_previous()
    rows = []
    t0 = time.time()
    for index, (title, category) in enumerate(SEEDS, start=1):
        cached = previous.get(title)
        if cached is not None and int(cached["outlinks_1hop"]) >= 0:
            rows.append(cached)
            continue
        try:
            count, truncated = count_outlinks(title)
        except Exception as error:
            count, truncated = -1, False
            print(f"[{index:3d}/100] {title}: ERROR {error}")
        else:
            print(
                f"[{index:3d}/100] {title}: {count} links"
                f"{' (truncated)' if truncated else ''}"
            )
        rows.append(
            {
                "no": index,
                "title": title,
                "url": "https://en.wikipedia.org/wiki/"
                + urllib.parse.quote(title.replace(" ", "_")),
                "category": category,
                "outlinks_1hop": count,
                "verdict": verdict(count, truncated) if count >= 0 else "error",
            }
        )
        # Incremental save: keep progress even if the run is interrupted.
        write_csv(rows)
        time.sleep(REQUEST_DELAY)

    write_csv(rows)

    good = sum(1 for r in rows if r["verdict"].startswith("good"))
    large = sum(1 for r in rows if r["verdict"].startswith("large"))
    hub = sum(1 for r in rows if r["verdict"].startswith("hub"))
    small = sum(1 for r in rows if r["verdict"].startswith("small"))
    print(
        f"\nDone in {time.time() - t0:.1f}s -> {CSV_PATH} | "
        f"good={good} large={large} hub={hub} small={small}"
    )


if __name__ == "__main__":
    main()
