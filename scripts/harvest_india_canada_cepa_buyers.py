#!/usr/bin/env python3
"""
ONSFC Agri Solutions - India-Canada CEPA (December 2026) Multi-Sector Buyer Harvester.

Captures Manufacturing, Port EXIM Exporters/Importers, Ready-to-Eat / Diaspora Food Factories,
Rice Export Mills (Sona Masoori / Ponni / Basmati), Turmeric/Spice Exporters, and Pulse Millers
aligned with Canada's 97.77% tariff elimination & India-Canada pulse/potash CEPA tracks.

Reuses `harvest_us_india_trade_buyers.fetch_buyer_query` and `fast_gmaps_harvest` cleanly,
writing raw leads into isolated `data/_india_canada_cepa_buyers_raw.csv`.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Tuple

import pandas as pd

ROOT = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
SCRIPTS_DIR = os.path.join(ROOT, "scripts")
DATA_DIR = os.path.join(ROOT, "data")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import fast_gmaps_harvest as fgh  # noqa: E402
import harvest_us_india_trade_buyers as us_h  # noqa: E402

RAW_OUT_CSV = os.path.join(DATA_DIR, "_india_canada_cepa_buyers_raw.csv")
STATE_FILE = os.path.join(DATA_DIR, "_india_canada_cepa_buyers_hashes.json")

CANADA_QUERY_GROUPS: List[Tuple[List[str], List[str]]] = [
    (
        ["Kakinada", "Vijayawada", "Miryalaguda", "Nellore", "Kurnool", "Gangavathi", "Sindhanur", "Arani", "Thanjavur", "Chennai", "Karnal", "Mumbai"],
        [
            "rice exporter sortex modern rice mill in {loc}",
            "sona masoori basmati rice exporter in {loc}",
            "parboiled rice mill exporter in {loc}",
        ],
    ),
    (
        ["Bengaluru", "Chennai", "Hyderabad", "Coimbatore", "Madurai", "Kochi", "Vijayawada", "Mumbai", "Pune", "Ahmedabad"],
        [
            "ready to eat food manufacturer exporter in {loc}",
            "instant dosa idli mix food factory in {loc}",
            "pickle papad spice mix exporter in {loc}",
            "indian snacks namkeen sweets manufacturer exporter in {loc}",
        ],
    ),
    (
        ["Erode", "Nizamabad", "Guntur", "Byadgi", "Virudhunagar", "Kochi", "Bengaluru", "Hyderabad", "Chennai", "Navi Mumbai"],
        [
            "turmeric spice exporter north america in {loc}",
            "ethnic indian spices masalas exporter in {loc}",
            "garlic ginger paste tamarind exporter in {loc}",
        ],
    ),
    (
        ["Chennai", "Krishnapatnam", "Kakinada", "Visakhapatnam", "Thoothukudi", "Kochi", "Navi Mumbai", "Kalaburagi", "Tandur", "Guntur", "Bengaluru", "Hyderabad"],
        [
            "pulses lentils yellow peas importer in {loc}",
            "dal mill besan chana processor in {loc}",
            "urad toor dal miller wholesale in {loc}",
            "agro food merchant exporter canada in {loc}",
        ],
    ),
    (
        ["Kakinada", "Bhimavaram", "Visakhapatnam", "Kochi", "Chennai", "Thoothukudi", "Mangaluru", "Coimbatore", "Anantapur", "Guntur"],
        [
            "frozen cooked shrimp seafood exporter in {loc}",
            "millet health food organic exporter in {loc}",
            "jaggery cane sugar exporter manufacturer in {loc}",
        ],
    ),
]


def build_queries() -> List[str]:
    seen = set()
    queries = []
    for locs, tmpls in CANADA_QUERY_GROUPS:
        for loc in locs:
            for tmpl in tmpls:
                q = " ".join(tmpl.format(loc=loc).split()).strip()
                ql = q.lower()
                if q and ql not in seen:
                    seen.add(ql)
                    queries.append(q)
    return queries


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=14)
    parser.add_argument("--batch-size", type=int, default=110)
    parser.add_argument("--max-queries", type=int, default=0)
    args = parser.parse_args()

    completed = set()
    if os.path.exists(STATE_FILE):
        try:
            completed = set(json.load(open(STATE_FILE, encoding="utf-8")))
        except Exception:
            completed = set()

    all_qs = build_queries()
    queue = [q for q in all_qs if fgh.query_hash(q) not in completed]
    if args.max_queries > 0:
        queue = queue[: args.max_queries]

    print(
        f"India-Canada CEPA Multi-Sector Buyer Harvest -> Grid: {len(all_qs)} "
        f"| Completed: {len(completed)} | Pending: {len(queue)}",
        flush=True,
    )
    if not queue:
        return

    fields = fgh.CSV_HEADERS
    need_header = not os.path.exists(RAW_OUT_CSV) or os.path.getsize(RAW_OUT_CSV) == 0
    seen_keys = set()
    if not need_header:
        try:
            prev = pd.read_csv(RAW_OUT_CSV, usecols=["title", "phone", "address"], dtype=str).fillna("")
            seen_keys = set(zip(prev["title"].str.lower(), prev["phone"], prev["address"].str.lower()))
        except Exception:
            seen_keys = set()

    total_batches = (len(queue) + args.batch_size - 1) // args.batch_size
    for b_idx in range(total_batches):
        batch = queue[b_idx * args.batch_size : (b_idx + 1) * args.batch_size]
        if not fgh.wait_for_maps_https():
            print("Maps HTTPS unreachable. Saving checkpoint cleanly.", flush=True)
            break

        t0 = time.time()
        batch_rows = []
        ok_cnt = 0
        fail_cnt = 0
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futs = [pool.submit(us_h.fetch_buyer_query, q) for q in batch]
            for fut in as_completed(futs):
                _, qid, rows, ok = fut.result()
                if ok:
                    ok_cnt += 1
                    completed.add(qid)
                else:
                    fail_cnt += 1
                for r in rows:
                    key = (r["title"].lower(), r["phone"], r["address"].lower())
                    if key not in seen_keys:
                        seen_keys.add(key)
                        batch_rows.append(r)

        if batch_rows:
            mode = "w" if need_header else "a"
            enc = "utf-8-sig" if need_header else "utf-8"
            with open(RAW_OUT_CSV, mode, newline="", encoding=enc) as cf:
                writer = csv.DictWriter(cf, fieldnames=fields)
                if need_header:
                    writer.writeheader()
                    need_header = False
                writer.writerows(batch_rows)

        with open(STATE_FILE, "w", encoding="utf-8") as sf:
            json.dump(sorted(completed), sf)

        print(
            f"[CanadaCEPABatch {b_idx+1}/{total_batches} | {len(batch)}q] {time.time()-t0:.1f}s "
            f"| ok={ok_cnt} fail={fail_cnt} | +{len(batch_rows)} unique buyers (Total={len(seen_keys)})",
            flush=True,
        )
        time.sleep(1.0)


if __name__ == "__main__":
    main()
