#!/usr/bin/env python3
"""
Fetch the Wikipedia categories of every node in data/nodes.csv (batched, cached).

Categories are the weak ground truth for labeling articles
(composer / work / form / theory / era). Batches of 50 titles per request,
incremental cache in tmp/categories.jsonl, 429 back-off, no API key.

Usage: python3 scripts/fetch_categories.py
Writes: tmp/categories.jsonl  {"title": ..., "categories": [...]}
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
    "User-Agent": "NetworkScienceTermProject/1.0 (educational; category fetch for term project)"
}
BATCH = 50
REQUEST_DELAY = 0.6
MAX_RETRIES_ON_429 = 5
CACHE_PATH = "tmp/categories.jsonl"
NODES_PATH = "data/nodes.csv"
HIDDEN_PREFIX = "Hidden"
SKIP_PREFIXES = ("Articles", "Pages", "Wikipedia", "CS1", "Use ", "All ", "Webarchive",
                 "Articles with", "Pages with", "Commons category", "Track listings")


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
                print(f"  429; sleeping {sleep_s:.0f}s (attempt {attempt})", flush=True)
                time.sleep(sleep_s)
            else:
                raise
    raise RuntimeError("unreachable")


def clean(categories: list[str]) -> list[str]:
    kept = []
    for category in categories:
        if category.startswith("Hidden") or category.startswith("Wikipedia"):
            continue
        if any(category.startswith(p) for p in SKIP_PREFIXES):
            continue
        kept.append(category)
    return kept


def main() -> None:
    with open(NODES_PATH, newline="", encoding="utf-8") as handle:
        titles = [row["title"] for row in csv.DictReader(handle)]

    done: set[str] = set()
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH, encoding="utf-8") as handle:
            for line in handle:
                try:
                    done.add(json.loads(line)["title"])
                except (json.JSONDecodeError, KeyError):
                    pass
    print(f"nodes: {len(titles)} | already fetched: {len(done)}", flush=True)

    todo = [t for t in titles if t not in done]
    os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)
    out = open(CACHE_PATH, "a", encoding="utf-8")

    total_batches = (len(todo) + BATCH - 1) // BATCH
    for batch_index in range(total_batches):
        batch = todo[batch_index * BATCH:(batch_index + 1) * BATCH]
        params = {
            "action": "query",
            "format": "json",
            "maxlag": 5,
            "redirects": 1,
            "prop": "categories",
            "cllimit": 500,
            "clshow": "!hidden",
            "titles": "|".join(batch),
        }
        data = fetch_json(params)
        pages = data.get("query", {}).get("pages", {})
        # accumulate categories per resolved page title across pagination
        category_map: dict[str, list[str]] = {}
        for page in pages.values():
            if "title" in page:
                category_map[page["title"]] = list(page.get("categories", []))
        # normalize redirects: map requested -> resolved title
        redirect_map = {}
        for redirect in data.get("query", {}).get("redirects", []):
            redirect_map[redirect["from"]] = redirect["to"]

        # paginate: cllimit=500 can truncate across the 50-title batch;
        # each continuation returns the NEXT chunk of categories for the pages
        while "continue" in data:
            params.update(data["continue"])
            data = fetch_json(params)
            for page in data.get("query", {}).get("pages", {}).values():
                if "title" in page:
                    category_map.setdefault(page["title"], []).extend(page.get("categories", []))

        for requested in batch:
            resolved = redirect_map.get(requested, requested)
            categories = []
            for item in category_map.get(resolved, []):
                if "title" in item:
                    categories.append(item["title"].removeprefix("Category:"))
            categories = clean(categories)
            out.write(json.dumps({"title": requested, "categories": categories}, ensure_ascii=False) + "\n")
            done.add(requested)
        out.flush()
        print(f"batch {batch_index + 1}/{total_batches} done ({len(done)}/{len(titles)})", flush=True)
        time.sleep(REQUEST_DELAY)
    out.close()
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
