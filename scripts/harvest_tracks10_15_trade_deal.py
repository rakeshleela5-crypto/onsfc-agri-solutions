#!/usr/bin/env python3
"""
ONSFC Global Trade Division - Missed PIB US-India & India-Canada CEPA Tracks (10 to 15) Harvester.

Captures BOTH Original Makers (Procurement Side) AND Buying Houses / Exporters / US & Canada
Direct Importers (Sell Side) across the 6 official Trade Deal goods verticals previously omitted:
- Track 10: Ceramics, Porcelain/Vitrified Tiles, Sanitaryware & Glassware (Canada 0% | US $30B)
- Track 11: Natural Granite, Quartz, Marble & Engineered Stone (US/CA Construction & Decor)
- Track 12: Plastics, HDPE/FIBC Jumbo Export Packaging, Houseware & Safety/Optical Gear (CA 0%)
- Track 13: Specialty Chemicals, Textile Dyes, Pigments & Agrochemicals (Canada 2.5%-15.5% -> 0%)
- Track 14: Iron/Steel Foundry Castings, Forgings & Stainless Steel Kitchenware (US/CA Hardware)
- Track 15: Herbal Extracts, Spice Oleoresins, Essential Oils, Coffee/Tea & Handloom Rugs (US BTA)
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

RAW_OUT_CSV = os.path.join(DATA_DIR, "_tracks10_15_raw.csv")
STATE_FILE = os.path.join(DATA_DIR, "_tracks10_15_hashes.json")

TRACK_10_15_DEFS: List[Tuple[str, str]] = [
    (
        "Track 10: Ceramics, Tiles, Sanitaryware & Glassware (Canada 0% | US $30B)",
        r"ceramic|vitrified\s*tile|porcelain\s*tile|sanitaryware|sanitary\s*ware|tile\s*manufactur|"
        r"tiles\s*exporter|glassware|glass\s*bottle|borosilicate|technical\s*ceramic|terracotta",
    ),
    (
        "Track 11: Natural Granite, Quartz & Engineered Stone (US & Canada Decor)",
        r"granite|quartz\s*(?:slab|stone|export|manufactur)|engineered\s*stone|marble\s*(?:slab|export|factory)|"
        r"natural\s*stone|slate\s*stone|monument\s*export|stone\s*polishing|quarry",
    ),
    (
        "Track 12: Plastics, FIBC Export Bags & Safety Gear (Canada 0% Lines)",
        r"\bfibc\b|jumbo\s*bag|pp\s*woven|woven\s*sack|injection\s*mould|plastic\s*(?:manufactur|product|packaging|houseware)|"
        r"hdpe|polyethylene|safety\s*helmet|protective\s*gear|optical\s*frame|eyewear\s*manufactur|corrugated\s*box",
    ),
    (
        "Track 13: Specialty Chemicals, Dyes & Pigments (Canada 15.5%->0% CEPA)",
        r"specialty\s*chemical|chemical\s*(?:manufactur|exporter|plant|industries|ind\b)|dye(?:stuff|s\b)|"
        r"pigment|agrochemical|intermediat|resin\s*manufactur|solvent\s*manufactur|industrial\s*chemical",
    ),
    (
        "Track 14: Iron/Steel Castings, Foundries & SS Kitchenware (US/CA)",
        r"foundry|grey\s*iron|ductile\s*iron|steel\s*casting|investment\s*casting|die\s*casting|forging|"
        r"stainless\s*steel\s*(?:utensil|kitchenware|cookware)|cookware\s*manufactur|kitchenware\s*(?:manufactur|exporter)|"
        r"builders\s*hardware|brass\s*hardware",
    ),
    (
        "Track 15: Herbal Extracts, Oleoresins & Handloom Rugs (US BTA / MSME)",
        r"oleoresin|essential\s*oil|herbal\s*extract|botanical\s*extract|ayurved(?:ic)?\s*(?:manufactur|exporter)|"
        r"spice\s*extract|instant\s*coffee|coffee\s*exporter|tea\s*exporter|dhurrie|handloom\s*rug|"
        r"carpet\s*(?:manufactur|exporter)|rug\s*(?:manufacturer|exporter|importer|wholesale)",
    ),
]

QUERY_GROUPS: List[Tuple[List[str], List[str]]] = [
    # Track 10: Ceramics, Tiles, Sanitaryware & Glassware (Makers + IN/US/CA Buyers)
    (
        ["Morbi", "Peddapuram", "Karaikal", "Bengaluru", "Chennai", "Hyderabad", "Firozabad", "Coimbatore", "Vijayawada", "Ahmedabad"],
        [
            "ceramic tiles sanitaryware manufacturer exporter in {loc}",
            "glassware glass bottle industrial ceramic manufacturer in {loc}",
        ],
    ),
    (
        ["Mumbai", "Delhi", "Bengaluru", "Chennai", "Hyderabad", "Toronto", "Mississauga", "Vancouver", "New York", "Houston", "Chicago"],
        [
            "ceramic tile sanitaryware wholesale distributor importer in {loc}",
            "glassware tabletop wholesale distributor importer in {loc}",
        ],
    ),
    # Track 11: Natural Granite, Quartz & Engineered Stone (South India Makers + US/CA Buyers)
    (
        ["Ongole", "Chimakurthy", "Karimnagar", "Khammam", "Hosur", "Krishnagiri", "Chamarajanagar", "Ilkal", "Bengaluru", "Madurai"],
        [
            "granite factory slab cutting polishing exporter in {loc}",
            "quartz engineered stone marble manufacturer exporter in {loc}",
        ],
    ),
    (
        ["Mumbai", "Chennai", "Bengaluru", "Hyderabad", "Toronto", "Mississauga", "Brampton", "Vancouver", "New York", "Houston", "Dallas", "Chicago", "Atlanta"],
        [
            "granite marble quartz slab wholesale importer in {loc}",
        ],
    ),
    # Track 12: Plastics, FIBC Jumbo Export Bags, Moulded Goods & Safety/Optical Gear
    (
        ["Peenya", "Jeedimetla", "Patancheru", "Ambattur", "Coimbatore", "Hosur", "Hyderabad", "Vijayawada", "Vapi", "Ahmedabad", "Sri City", "Bengaluru"],
        [
            "fibc jumbo bag pp woven sack manufacturer exporter in {loc}",
            "injection moulded plastic houseware packaging manufacturer in {loc}",
        ],
    ),
    (
        ["Mumbai", "Delhi", "Chennai", "Bengaluru", "Hyderabad", "Toronto", "Chicago", "Los Angeles", "Houston", "Edison NJ", "Newark NJ"],
        [
            "plastic packaging fibc bulk bag distributor importer in {loc}",
            "safety helmet protective equipment optical wholesale importer in {loc}",
        ],
    ),
    # Track 13: Specialty Chemicals, Dyes, Pigments & Agrochemicals (Canada 0%)
    (
        ["Hyderabad", "Jeedimetla", "Pashamylaram", "Patancheru", "Visakhapatnam", "Cuddalore", "Erode", "Tiruppur", "Mettur", "Bengaluru", "Vapi", "Ankleshwar"],
        [
            "specialty chemical manufacturer exporter in {loc}",
            "textile dyes pigments agrochemical manufacturer in {loc}",
        ],
    ),
    (
        ["Mumbai", "Ahmedabad", "Delhi", "Chennai", "Hyderabad", "Bengaluru", "Kolkata", "Toronto", "Montreal", "Chicago", "Houston", "Newark NJ"],
        [
            "industrial chemicals dyes pigment distributor importer in {loc}",
        ],
    ),
    # Track 14: Iron/Steel Castings, Foundries & Stainless Steel Kitchenware
    (
        ["Belagavi", "Coimbatore", "Peenya", "Hosur", "Ambattur", "Rajkot", "Salem", "Kumbakonam", "Hyderabad", "Balanagar", "Vijayawada"],
        [
            "iron steel foundry casting forging manufacturer exporter in {loc}",
            "stainless steel kitchenware cookware utensils manufacturer exporter in {loc}",
        ],
    ),
    (
        ["Mumbai", "Delhi", "Bengaluru", "Chennai", "Hyderabad", "Toronto", "Mississauga", "New York", "Los Angeles", "Chicago", "Houston"],
        [
            "stainless steel cookware kitchenware wholesale distributor importer in {loc}",
            "metal castings hardware wholesale distributor importer in {loc}",
        ],
    ),
    # Track 15: Herbal Extracts, Oleoresins, Essential Oils, Coffee/Tea & Handloom Rugs
    (
        ["Kochi", "Erode", "Guntur", "Bengaluru", "Mysuru", "Chikkamagaluru", "Hyderabad", "Chennai", "Salem", "Adoni", "Warangal", "Panipat", "Jaipur"],
        [
            "spice oleoresin essential oil herbal extract manufacturer exporter in {loc}",
            "handloom carpet dhurrie rug manufacturer exporter in {loc}",
        ],
    ),
    (
        ["Mumbai", "Delhi", "Bengaluru", "Chennai", "Kochi", "Toronto", "Vancouver", "New York", "Los Angeles", "Chicago"],
        [
            "herbal extract essential oil ayurvedic bulk importer distributor in {loc}",
            "rugs carpets home decor wholesale importer in {loc}",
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
        f"ONSFC Tracks 10-15 Trade Deal (Makers + US/CA/IN Buyers) -> Grid: {len(all_qs)} "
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
            f"[T10-15Batch {b_idx+1}/{total_batches} | {len(batch)}q] {time.time()-t0:.1f}s "
            f"| ok={ok_cnt} fail={fail_cnt} | +{len(batch_rows)} unique (Total={len(seen_keys)})",
            flush=True,
        )
        time.sleep(1.0)


if __name__ == "__main__":
    main()
