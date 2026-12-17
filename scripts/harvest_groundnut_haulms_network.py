#!/usr/bin/env python3
"""
ONSFC Dry Groundnut Haulms & Peanut Shell Arbitrage Harvester.

Captures BOTH missing demand niches AND Rayalaseema/KA/TN/Gujarat Groundnut Belt origin supply:
1. Demand Side (Dry Groundnut Haulms & Peanut Shells across 4 Sectors):
   - Gaushalas & Cattle Shelters
   - Commercial Dairy Farms & District Milk Unions / Dairy Co-Ops
   - Commercial Sheep & Goat Farms
   - TMR Fodder Block Plants & Dry Fodder/Hay/Roughage Traders
   - Compounded Cattle Feed Mills
   - Commercial Button/Oyster Mushroom Farms (Nitrogen Compost Base)
   - Vermicompost & Organic Manure Manufacturers
2. Supply Side (Gooty/Anantapur Belt + Chitradurga + TN + Saurashtra):
   - Groundnut Decorticators & Peanut Oil Mills (bulk Peanut Shells + farmer contacts)
   - Groundnut Belt FPOs, Fodder Aggregators & Baling Operators
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List

import pandas as pd

ROOT = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
SCRIPTS_DIR = os.path.join(ROOT, "scripts")
DATA_DIR = os.path.join(ROOT, "data")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import fast_gmaps_harvest as fgh  # noqa: E402
import harvest_us_india_trade_buyers as us_h  # noqa: E402

RAW_OUT_CSV = os.path.join(DATA_DIR, "_groundnut_haulms_raw.csv")
STATE_FILE = os.path.join(DATA_DIR, "_groundnut_haulms_hashes.json")

DAIRY_FODDER_HUBS = [
    "Bengaluru", "Kolar", "Chikkaballapur", "Tumakuru", "Mandya", "Mysuru", "Hassan",
    "Belagavi", "Hubballi", "Ballari", "Hyderabad", "Sangareddy", "Siddipet", "Medchal",
    "Karimnagar", "Nalgonda", "Warangal", "Vijayawada", "Guntur", "Tirupati", "Chittoor",
    "Anantapur", "Kurnool", "Ongole", "Visakhapatnam", "Chennai", "Coimbatore", "Erode",
    "Salem", "Namakkal", "Tiruppur", "Madurai", "Vellore", "Anand", "Mehsana", "Palanpur", "Rajkot",
]

RUMINANT_MUSHROOM_HUBS = [
    "Bengaluru", "Tumakuru", "Mandya", "Mysuru", "Hubballi", "Belagavi", "Hyderabad",
    "Shadnagar", "Nalgonda", "Warangal", "Karimnagar", "Anantapur", "Kurnool", "Chittoor",
    "Madanapalle", "Vijayawada", "Guntur", "Visakhapatnam", "Chennai", "Coimbatore",
    "Erode", "Salem", "Namakkal", "Madurai", "Tiruchirappalli", "Dindigul", "Pune",
    "Anand", "Rajkot", "Junagadh",
]

GROUNDNUT_ORIGIN_TOWNS = [
    "Gooty", "Anantapur", "Kalyandurg", "Rayadurg", "Madakasira", "Uravakonda",
    "Dharmavaram", "Kadiri", "Hindupur", "Tadipatri", "Penukonda", "Kurnool",
    "Adoni", "Yemmiganur", "Proddatur", "Pulivendula", "Challakere", "Chitradurga",
    "Hiriyur", "Pavagada", "Sira", "Gadag", "Ballari", "Tiruvannamalai", "Villupuram",
    "Tindivanam", "Pollachi", "Junagadh", "Gondal", "Rajkot", "Amreli", "Jamnagar",
]


def build_queries() -> List[str]:
    queries: List[str] = []
    seen = set()

    def add(q: str) -> None:
        ql = q.lower().strip()
        if q and ql not in seen:
            seen.add(ql)
            queries.append(q)

    for loc in DAIRY_FODDER_HUBS:
        add(f"gaushala cow shelter goshala in {loc}")
        add(f"cattle fodder dry fodder hay supplier in {loc}")
        add(f"commercial dairy farm milk producers union in {loc}")
        add(f"cattle feed manufacturer pellet feed plant in {loc}")

    for loc in RUMINANT_MUSHROOM_HUBS:
        add(f"commercial goat farm sheep farm in {loc}")
        add(f"mushroom farm mushroom cultivation in {loc}")
        add(f"vermicompost organic manure manufacturer in {loc}")

    for loc in GROUNDNUT_ORIGIN_TOWNS:
        add(f"groundnut decorticator peanut oil mill in {loc}")
        add(f"groundnut trader fpo agricultural society in {loc}")

    for loc in ["Anantapur", "Kalyandurg", "Kadiri", "Kurnool", "Adoni", "Challakere", "Chitradurga", "Pavagada", "Tiruvannamalai", "Gondal", "Junagadh"]:
        add(f"dry fodder straw hay silage baling supplier in {loc}")

    return queries


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=14)
    parser.add_argument("--batch-size", type=int, default=95)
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
        f"ONSFC Groundnut Haulms Buyers & Origin Supply -> Grid: {len(all_qs)} "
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
            f"[HaulmsBatch {b_idx+1}/{total_batches} | {len(batch)}q] {time.time()-t0:.1f}s "
            f"| ok={ok_cnt} fail={fail_cnt} | +{len(batch_rows)} unique (Total={len(seen_keys)})",
            flush=True,
        )
        time.sleep(1.0)


if __name__ == "__main__":
    main()
