#!/usr/bin/env python3
"""
ONSFC Rice Husk Arbitrage Division - Missed Rice Mills & Husk Destination Harvester.

Targets two complementary workflows across AP, Telangana, Karnataka & Tamil Nadu:
1. Rice Mills (Buy Side for Raw/Parboiled Rice Husk, Rice Bran & Broken Rice) across all missed
   mega-milling clusters (West Godavari, East Godavari, Miryalaguda, Suryapet, Nizamabad,
   Gangavathi-Sindhanur, Raichur, Davanagere-Mandya, Cauvery Delta Thanjavur-Tiruvarur, Arni-Kangeyam).
2. Industrial Rice Husk Destinations (Sell Side for loose/bagged Rice Husk, 90mm Briquettes,
   Biomass Pellets & Rice Husk Ash): Biomass Power Plants, Briquette/Pellet Mills, Paper & Kraft
   Mills, Brick/AAC Block Kilns, Solvent Extraction Plants, Dyeing/Sizing Boilers, Distilleries &
   Poultry Sheds/Hatcheries.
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

RAW_OUT_CSV = os.path.join(DATA_DIR, "_rice_mills_and_husk_raw.csv")
STATE_FILE = os.path.join(DATA_DIR, "_rice_mills_and_husk_hashes.json")

RICE_MILL_TOWNS = [
    # Andhra Pradesh Mega Milling Bowls (West/East Godavari, Krishna, Guntur, Rayalaseema, North Coastal)
    "Bhimavaram", "Tadepalligudem", "Tanuku", "Eluru", "Palakollu",
    "Kakinada", "Mandapeta", "Samalkot", "Ramachandrapuram", "Rajahmundry",
    "Gudivada", "Vijayawada", "Tenali", "Guntur", "Machilipatnam",
    "Nandyal", "Kurnool", "Adoni", "Nellore", "Srikakulam", "Vizianagaram",
    # Telangana Mega Milling Bowls
    "Miryalaguda", "Suryapet", "Kodad", "Huzurnagar", "Nalgonda",
    "Nizamabad", "Bodhan", "Kamareddy", "Karimnagar", "Jagtial", "Peddapalli",
    "Warangal", "Khammam", "Siddipet",
    # Karnataka Rice Bowls
    "Gangavathi", "Sindhanur", "Karatagi", "Koppal", "Raichur", "Manvi", "Siruguppa", "Ballari",
    "Davanagere", "Harihar", "Mandya", "Maddur", "Shivamogga", "Hassan",
    # Tamil Nadu Delta & Mill Belts
    "Thanjavur", "Tiruvarur", "Kumbakonam", "Mannargudi", "Nagapattinam", "Pattukkottai",
    "Kangeyam", "Arni", "Vellore", "Villupuram", "Kallakurichi", "Tiruvannamalai",
    "Salem", "Erode", "Madurai", "Pudukkottai",
]

MEGA_MILL_TOWNS = {
    "Bhimavaram", "Tadepalligudem", "Tanuku", "Mandapeta", "Miryalaguda",
    "Suryapet", "Nizamabad", "Karimnagar", "Gangavathi", "Sindhanur",
    "Raichur", "Davanagere", "Mandya", "Thanjavur", "Tiruvarur", "Kumbakonam",
    "Kangeyam", "Arni", "Nandyal", "Nellore",
}

HUSK_BUYER_HUBS = [
    "Bengaluru", "Peenya", "Doddaballapur", "Hosur", "Coimbatore",
    "Tiruppur", "Erode", "Karur", "Salem", "Chennai", "Vellore",
    "Namakkal", "Madurai", "Hyderabad", "Patancheru", "Karimnagar",
    "Khammam", "Nalgonda", "Warangal", "Vijayawada", "Guntur",
    "Visakhapatnam", "Kakinada", "Rajahmundry", "Kurnool", "Anantapur",
    "Tirupati", "Raichur", "Ballari", "Davanagere", "Hubballi", "Mysuru",
]


def build_queries() -> List[str]:
    queries: List[str] = []
    seen = set()

    def add(q: str) -> None:
        ql = q.lower().strip()
        if q and ql not in seen:
            seen.add(ql)
            queries.append(q)

    for loc in RICE_MILL_TOWNS:
        add(f"rice mill in {loc}")
        add(f"modern rice mill boiled rice mill in {loc}")
        if loc in MEGA_MILL_TOWNS:
            add(f"paddy hulling parboiled rice industry in {loc}")
            add(f"rice husk trader rice bran mill in {loc}")

    for loc in HUSK_BUYER_HUBS:
        add(f"rice husk briquette biomass pellet manufacturer in {loc}")
        add(f"biomass power plant boiler fuel supplier in {loc}")
        add(f"kraft paper mill cardboard paper mill in {loc}")
        add(f"chamber brick kiln fly ash brick aac block manufacturer in {loc}")
        add(f"solvent extraction rice bran oil plant in {loc}")

    for loc in ["Tiruppur", "Erode", "Karur", "Salem", "Doddaballapur", "Bengaluru", "Hyderabad", "Coimbatore", "Chennai", "Guntur"]:
        add(f"textile dyeing bleaching steam boiler mill in {loc}")

    for loc in ["Namakkal", "Palladam", "Anantapur", "Hyderabad", "Vijayawada", "Belagavi", "Chittoor", "Kurnool"]:
        add(f"poultry hatchery poultry farm feed in {loc}")

    return queries


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=14)
    parser.add_argument("--batch-size", type=int, default=90)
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
        f"ONSFC Rice Mills & Husk Buyers Harvest -> Grid: {len(all_qs)} "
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
            f"[RiceHuskBatch {b_idx+1}/{total_batches} | {len(batch)}q] {time.time()-t0:.1f}s "
            f"| ok={ok_cnt} fail={fail_cnt} | +{len(batch_rows)} unique (Total={len(seen_keys)})",
            flush=True,
        )
        time.sleep(1.0)


if __name__ == "__main__":
    main()
