#!/usr/bin/env python3
"""
ONSFC Full South India Makers + EU FTA (Dec 16, 2026) & GCC Gulf Importers Harvester.

1. Deep-harvests EVERY remaining South India manufacturing belt across TN, KA, AP, TS & Kerala
   for Textiles/Apparel, Leather/Footwear, Marine/Frozen Seafood & Engineering/Auto/Castings.
2. Harvests Direct EU (Germany, Netherlands, UK, Belgium, France, Italy, Spain) and GCC Gulf
   (Dubai/UAE, Saudi Arabia, Qatar, Oman, Kuwait) wholesale importers & buyers.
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

RAW_OUT_CSV = os.path.join(DATA_DIR, "_south_makers_eu_gcc_raw.csv")
STATE_FILE = os.path.join(DATA_DIR, "_south_makers_eu_gcc_hashes.json")

QUERY_GROUPS: List[Tuple[List[str], List[str]]] = [
    # 1. Whole South India Textiles & Apparel Makers (Tier 1/2/3 Towns across TN/KA/AP/TS/KL)
    (
        [
            "Tiruppur", "Avinashi", "Palladam", "Somanur", "Coimbatore", "Erode", "Karur",
            "Salem", "Namakkal", "Madurai", "Rajapalayam", "Sivakasi", "Bengaluru", "Peenya",
            "Doddaballapur", "Hindupur", "Nagari", "Guntur", "Chirala", "Pochampally",
            "Warangal", "Sircilla", "Gadwal", "Kannur", "Ernakulam",
        ],
        [
            "garment manufacturer knitwear apparel factory exporter in {loc}",
            "cotton textile mill weaving home textile manufacturer in {loc}",
        ],
    ),
    # 2. Whole South India Leather, Tanneries & Footwear Makers
    (
        [
            "Ambur", "Vaniyambadi", "Ranipet", "Pernambut", "Vellore", "Chromepet",
            "Pallavaram", "Madhavaram", "Erode", "Dindigul", "Bengaluru", "Peenya",
            "Hyderabad", "Vijayawada", "Warangal", "Kozhikode", "Thrissur", "Ernakulam",
        ],
        [
            "leather tannery leather goods bag factory in {loc}",
            "footwear safety shoes shoe upper manufacturer factory in {loc}",
        ],
    ),
    # 3. Whole South India Coastal Marine, Hatcheries, Cold Storage & Frozen Seafood Processors
    (
        [
            "Bhimavaram", "Amalapuram", "Kakinada", "Narsapur", "Machilipatnam", "Visakhapatnam",
            "Ongole", "Chirala", "Nellore", "Gudur", "Kavali", "Srikakulam",
            "Mangaluru", "Malpe", "Udupi", "Kundapura", "Bhatkal", "Honnavar", "Karwar",
            "Kochi", "Aroor", "Alappuzha", "Kollam", "Neendakara",
            "Thoothukudi", "Rameswaram", "Nagapattinam", "Cuddalore", "Kasimedu", "Ennore",
        ],
        [
            "frozen seafood shrimp prawn processing plant exporter in {loc}",
            "marine fish cold storage aquaculture packing factory in {loc}",
        ],
    ),
    # 4. Whole South India Engineering Goods, Precision CNC, Foundries, Forgings & Electrical
    (
        [
            "Peenya", "Bommasandra", "Jigani", "Bidadi", "Narasapura", "Vemagal", "Hoskote",
            "Devanahalli", "Belagavi", "Hubballi", "Dharwad", "Shivamogga", "Tumakuru", "Harihar",
            "Mysuru", "Hosur", "Coimbatore", "Kurichi", "Guindy", "Ambattur", "Sriperumbudur",
            "Oragadam", "Tiruchirappalli", "Madurai", "Salem", "Balanagar", "Jeedimetla",
            "Patancheru", "Cherlapally", "Kushaiguda", "Nacharam", "Vijayawada", "Gajuwaka",
            "Sri City", "Kalamassery", "Kochi",
        ],
        [
            "precision cnc machining aerospace engineering manufacturer in {loc}",
            "industrial foundry casting forging valve pump switchgear manufacturer in {loc}",
        ],
    ),
    # 5. EU 27 + UK Direct Wholesale Importers & Distributors (Dec 2026 India-EU FTA)
    (
        ["London", "Birmingham", "Manchester", "Frankfurt", "Hamburg", "Munich", "Dusseldorf", "Rotterdam", "Amsterdam", "Antwerp", "Paris", "Milan", "Madrid", "Barcelona", "Warsaw"],
        [
            "textile apparel garment wholesale importer distributor in {loc}",
            "leather footwear shoes wholesale importer distributor in {loc}",
            "frozen seafood shrimp wholesale importer distributor in {loc}",
            "industrial machinery auto parts hardware importer distributor in {loc}",
            "granite ceramic tiles chemicals spices wholesale importer in {loc}",
        ],
    ),
    # 6. GCC Gulf Direct Importers & Re-Export Hubs (UAE CEPA, Saudi, Qatar, Oman, Kuwait)
    (
        ["Dubai", "Jebel Ali", "Abu Dhabi", "Sharjah", "Riyadh", "Jeddah", "Dammam", "Doha", "Muscat", "Kuwait City"],
        [
            "rice spices pulses foodstuff wholesale importer trading in {loc}",
            "animal fodder hay cattle feed alfalfa wholesale importer in {loc}",
            "garments textiles leather footwear wholesale importer in {loc}",
            "granite marble ceramic tiles building materials importer in {loc}",
            "engineering hardware industrial chemicals frozen seafood importer in {loc}",
        ],
    ),
]


def build_queries() -> List[str]:
    queries: List[str] = []
    seen = set()
    for locs, templates in QUERY_GROUPS:
        for tmpl in templates:
            for loc in locs:
                q = tmpl.format(loc=loc).strip()
                ql = q.lower()
                if q and ql not in seen:
                    seen.add(ql)
                    queries.append(q)
    return queries


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=14)
    parser.add_argument("--batch-size", type=int, default=100)
    args = parser.parse_args()

    completed = set()
    if os.path.exists(STATE_FILE):
        try:
            completed = set(json.load(open(STATE_FILE, encoding="utf-8")))
        except Exception:
            completed = set()

    all_qs = build_queries()
    queue = [q for q in all_qs if fgh.query_hash(q) not in completed]
    print(f"ONSFC Full South India Makers + EU/GCC Importers -> Grid: {len(all_qs)} | Pending: {len(queue)}", flush=True)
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
            print("Maps HTTPS unreachable. Saving checkpoint.", flush=True)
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
                w = csv.DictWriter(cf, fieldnames=fields)
                if need_header:
                    w.writeheader()
                    need_header = False
                w.writerows(batch_rows)
        with open(STATE_FILE, "w", encoding="utf-8") as sf:
            json.dump(sorted(completed), sf)
        print(f"[SouthMakersEUGCC {b_idx+1}/{total_batches} | {len(batch)}q] {time.time()-t0:.1f}s | ok={ok_cnt} fail={fail_cnt} | +{len(batch_rows)} unique (Total={len(seen_keys)})", flush=True)
        time.sleep(0.8)


if __name__ == "__main__":
    main()
