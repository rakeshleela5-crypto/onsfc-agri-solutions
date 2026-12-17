#!/usr/bin/env python3
"""
ONSFC High-Margin Agro-Byproducts, Pick-and-Shovel Factory Consumables, Port CFS & Solar EPC Harvester.

Covers Options 3, 4 & 5:
- Byproducts Supply & Buyers: Oilseed DOC / Cottonseed & Groundnut Cake, Rice Husk Ash (RHA) Silica,
  Coconut Shell Charcoal & Activated Carbon, Coir Pith, Tamarind Kernel Powder (TKP)
- Factory Consumables: Corrugated Export Boxes, Wooden Pallets, Stretch Wrap/BOPP Tapes & Industrial PPE
- Consolidation & Infrastructure: Port CFS/ICDs, Customs Freight Stations, Solar Mounting Structures & Cables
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

RAW_OUT_CSV = os.path.join(DATA_DIR, "_byproducts_b2b_solar_cfs_raw.csv")
STATE_FILE = os.path.join(DATA_DIR, "_byproducts_b2b_solar_cfs_hashes.json")

QUERY_GROUPS: List[Tuple[List[str], List[str]]] = [
    # Option 3A: Coir Pith, Coconut Shell Charcoal, Activated Carbon, Tamarind Kernel Powder & Oilseed DOC Origins
    (
        ["Pollachi", "Kangeyam", "Arsikere", "Tiptur", "Tumakuru", "Amalapuram", "Rajahmundry", "Alappuzha", "Kollam", "Coimbatore"],
        [
            "coconut shell charcoal activated carbon manufacturer in {loc}",
            "coir pith coco peat block exporter manufacturer in {loc}",
        ],
    ),
    (
        ["Adoni", "Gooty", "Anantapur", "Kurnool", "Raichur", "Ballari", "Davangere", "Dharmapuri", "Hindupur", "Tumakuru", "Guntur", "Miryalaguda"],
        [
            "cottonseed oil cake groundnut de oiled cake mill in {loc}",
            "tamarind seed tamarind kernel powder starch mill in {loc}",
        ],
    ),
    # Option 3B: High-Margin Buyers (Precipitated Silica, Tyre/Rubber, AAC/Cement, Aquafeed & Dairy DOC, Water Treatment Carbon)
    (
        ["Chennai", "Hyderabad", "Bengaluru", "Coimbatore", "Visakhapatnam", "Vijayawada", "Bhimavaram", "Nellore", "Kakinada", "Madurai", "Erode", "Guntur"],
        [
            "rice husk ash precipitated silica manufacturer buyer in {loc}",
            "rubber tyre retreading cement aac block manufacturer in {loc}",
            "aquafeed shrimp feed fish feed mill plant in {loc}",
        ],
    ),
    # Option 4: Pick-and-Shovel Factory Consumables (Corrugated Export Boxes, Wooden Pallets, Stretch Film/Tapes, Safety PPE)
    (
        ["Bengaluru", "Peenya", "Hosur", "Chennai", "Ambattur", "Tiruppur", "Coimbatore", "Hyderabad", "Jeedimetla", "Visakhapatnam", "Vijayawada", "Sri City"],
        [
            "corrugated box export carton packaging manufacturer in {loc}",
            "wooden pallet heat treated export pallet manufacturer in {loc}",
            "bopp tape stretch wrap film packaging manufacturer in {loc}",
            "industrial safety shoes helmet work gloves ppe supplier in {loc}",
        ],
    ),
    # Option 5: Port CFS/ICD Consolidation + Solar EPC Mounting Structures & Solar Cables
    (
        ["Chennai", "Ennore", "Krishnapatnam", "Kakinada", "Visakhapatnam", "Mangaluru", "Kochi", "Thoothukudi", "Bengaluru", "Hyderabad", "Anantapur"],
        [
            "container freight station cfs inland container depot in {loc}",
            "solar mounting structure galvanized steel cable manufacturer in {loc}",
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
    print(f"ONSFC Byproducts, Consumables, CFS & Solar EPC -> Grid: {len(all_qs)} | Pending: {len(queue)}", flush=True)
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
        print(f"[ByprodB2BCFS {b_idx+1}/{total_batches} | {len(batch)}q] {time.time()-t0:.1f}s | ok={ok_cnt} fail={fail_cnt} | +{len(batch_rows)} unique (Total={len(seen_keys)})", flush=True)
        time.sleep(0.8)


if __name__ == "__main__":
    main()
