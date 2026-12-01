#!/usr/bin/env python3
"""
Two-hop out-link crawl from a seed Wikipedia article (MediaWiki Action API).

- Hop 1: seed's article-space out-links.
- Hop 2: out-links of every 1-hop page.
- Raw results are persisted incrementally to tmp/crawl_raw.jsonl as
  {"source": <title>, "links": [<title>, ...]} lines (one per crawled page),
  so interrupted runs resume cleanly.
- Politeness: descriptive User-Agent, maxlag=5, inter-request delay,
  429 back-off with Retry-After.

Usage:
    python3 scripts/crawl.py "Symphony No. 5 (Beethoven)"

No API key required.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://en.wikipedia.org/w/api.php"
HEADERS = {
    "User-Agent": "NetworkScienceTermProject/1.0 (educational; two-hop neighborhood crawl for course term project)"
}
PLLIMIT = 500
REQUEST_DELAY = 0.6      # seconds between API requests
MAX_RETRIES_ON_429 = 5
RAW_PATH = "tmp/crawl_raw.jsonl"


def fetch_links(title: str, max_requests: int = 40) -> list[str] | None:
    """All article-space out-links of `title` (redirects not resolved). None = page missing."""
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
    links: list[str] = []
    requests_made = 0
    while requests_made < max_requests:
        data = fetch_json(params)
        requests_made += 1
        pages = data.get("query", {}).get("pages", {})
        for page in pages.values():
            if "missing" in page:
                return None
            links.extend(item["title"] for item in page.get("links", []))
        if "continue" in data:
            params.update(data["continue"])
        else:
            return links
    return links  # safety cap hit (only reachable for pages with >20k links)


def fetch_json(params: dict) -> dict:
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
                print(f"  429 rate-limited; sleeping {sleep_s:.0f}s (attempt {attempt})", flush=True)
                time.sleep(sleep_s)
            else:
                raise
    raise RuntimeError("unreachable")


def load_done_sources() -> set[str]:
    done = set()
    if os.path.exists(RAW_PATH):
        with open(RAW_PATH, encoding="utf-8") as handle:
            for line in handle:
                try:
                    done.add(json.loads(line)["source"])
                except (json.JSONDecodeError, KeyError):
                    pass
    return done


def append_raw(source: str, links: list[str]) -> None:
    os.makedirs(os.path.dirname(RAW_PATH), exist_ok=True)
    with open(RAW_PATH, "a", encoding="utf-8") as handle:
        handle.write(json.dumps({"source": source, "links": links}, ensure_ascii=False) + "\n")


def main() -> None:
    seed = sys.argv[1] if len(sys.argv) > 1 else "Symphony No. 5 (Beethoven)"
    done = load_done_sources()
    print(f"seed: {seed} | already crawled pages: {len(done)}", flush=True)

    # Hop 1
    if seed in done:
        with open(RAW_PATH, encoding="utf-8") as handle:
            seed_links = next(json.loads(l)["links"] for l in handle if json.loads(l)["source"] == seed)
        print(f"hop1: cached, {len(seed_links)} out-links", flush=True)
    else:
        seed_links = fetch_links(seed)
        if seed_links is None:
            sys.exit(f"seed page missing: {seed}")
        append_raw(seed, seed_links)
        done.add(seed)
        print(f"hop1: {len(seed_links)} out-links", flush=True)

    # Hop 2
    total = len(seed_links)
    for index, title in enumerate(sorted(seed_links), start=1):
        if title in done:
            continue
        try:
            links = fetch_links(title)
        except Exception as error:
            print(f"[{index:3d}/{total}] {title}: ERROR {error}", flush=True)
            continue
        if links is None:
            links = []  # missing/redirect-broken page: record as empty so we don't retry
        append_raw(title, links)
        done.add(title)
        if index % 10 == 0 or index == total:
            print(f"[{index:3d}/{total}] {title}: {len(links)} links (cumulative pages crawled: {len(done)})", flush=True)
        time.sleep(REQUEST_DELAY)

    # Summary
    one_hop = set(seed_links)
    two_hop: set[str] = set()
    with open(RAW_PATH, encoding="utf-8") as handle:
        for line in handle:
            record = json.loads(line)
            if record["source"] in one_hop:
                two_hop.update(record["links"])
    nodes = {seed} | one_hop | two_hop
    print(
        f"\nDONE. node pool: {len(nodes)} = 1 (seed) + {len(one_hop)} (1-hop) + {len(two_hop)} (2-hop unique)",
        flush=True,
    )


if __name__ == "__main__":
    main()
