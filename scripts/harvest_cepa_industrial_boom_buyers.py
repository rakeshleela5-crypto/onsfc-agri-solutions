#!/usr/bin/env python3
"""
ONSFC Agri Solutions - India-Canada CEPA Industrial & Canteen Boom Buyer Harvester.

Targets high-frequency recurring & industrial buyers accelerated by the Dec 2026
India-Canada CEPA tariff cuts:
1. Industrial, Corporate & Factory Canteen Contractors + Tech Park Caterers across
   Karnataka EV/Battery/Machinery/IT belts (Peenya, Bommasandra, Jigani, E-City,
   Whitefield, Bidadi, Narasapura, Vemagal, Tumakuru, Doddaballapur, Hosur, etc.).
2. Corrugated Box, Kraft Paper & Maize/Tapioca Starch Export Packaging manufacturers.
3. Textile & Apparel Sizing Mills, Spinning Mills & Zero-Liquid-Discharge Dyeing Boilers (18%->0%).
4. Leather, Footwear & Tannery Steam-Boiler & Worker-Canteen Hubs (20%->0%: Ambur, Ranipet, Vaniyambadi).
5. Furniture, Coir, Craft & Decor Export manufacturers (18%->0%).

Reuses `harvest_us_india_trade_buyers.fetch_buyer_query` and `fast_gmaps_harvest` cleanly,
saving raw verified records into `data/_cepa_industrial_boom_buyers_raw.csv`.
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

RAW_OUT_CSV = os.path.join(DATA_DIR, "_cepa_industrial_boom_buyers_raw.csv")
STATE_FILE = os.path.join(DATA_DIR, "_cepa_industrial_boom_buyers_hashes.json")

CEPA_BOOM_NOISE_CATS = {
    "shoe store", "clothing store", "furniture store", "mattress store", "interior designer",
    "real estate builders & construction company", "toy museum", "carpet store",
    "office furniture store", "sportswear store", "baby store", "baby clothing store",
    "clothing accessories store", "picture frame shop", "curtain supplier and maker",
    "lamp shade supplier", "idol manufacturer", "antique furniture store", "gift shop",
    "home goods store", "bed shop", "craft store", "print shop", "paint store",
    "orthopedic shoe store", "men's clothing store", "uniform store", "fabric store",
    "yarn store", "leather goods store", "house cleaning service",
    "building materials supplier", "metal fabricator", "steel fabricator",
    "woodworking supply store", "saw mill", "carpenter", "exhibition and trade center",
}

CEPA_BOOM_NOISE_RE = (
    r"kitchen equipment|cooking equipment|catering equipment|vessel|utensil|"
    r"\bmachinery\b|machine tools|\bcnc\b|\blathe\b|welding|bolt|screw|bearing|"
    r"pump\b|valve|real estate|apartments|interior|boutique|\btailor\b|dry clean|"
    r"laundry|beauty|salon|shoe repair|cobbler|\bcafe\b|coffee shop|tea stall|"
    r"bubble tea|ice cream|pizza|burger"
)

CEPA_INDUSTRIAL_TRACK_DEFS: List[Tuple[str, str]] = [
    (
        "Track 1: EV, Machinery & IT Industrial Canteens, Caterers & Staff Hostels",
        r"cater|canteen|cafeteria|hostel|dormitory|\bpg\b|paying guest|\bmess\b|"
        r"compass group|sodexo|elior|tiffin|food factory|commissary|mtr foods|"
        r"food manufacturer|food processing|food products|flour mill|rice mill|tea exporter",
    ),
    (
        "Track 2: Corrugated Box, Kraft Paper & Maize/Tapioca Starch Packaging",
        r"corrugat|kraft|carton|packaging|paper mill|paper bag|starch|\bmaize\b|tapioca|dextrine|box mfg|box manufacturer",
    ),
    (
        "Track 3: Textiles & Apparel (18%->0%): Sizing Starch, Spinning & Dyeing Boilers",
        r"textile mill|cotton mill|spinning|sizing|ginning|weaving mill|dyeworks|dyeing|"
        r"bleaching|garment exporter|textile exporter|clothing manufacturer|apparel|"
        r"knitwear|hosiery|jute mill|fabric product|threads & yarns|clothing wholesaler|clothing supplier",
    ),
    (
        "Track 4: Leather & Footwear (20%->0%): Tanneries, Shoe Factories & Biomass Boilers",
        r"tannery|leather exporter|leather products manufacturer|shoe factory|"
        r"footwear.*(?:factory|exporter|manufacturer|wholesaler)|biomass|briquette|"
        r"pellet|rice husk|solid fuel|coal supplier|firewood|boiler",
    ),
    (
        "Track 5: Furniture, Coir & Craft Exporters (18%->0%) & Industrial Packaging Agro",
        r"\bcoir\b|coco pith|mattress manufacturer|furniture manufacturer|furniture maker|"
        r"furniture wholesaler|handicraft exporter|handicrafts wholesaler",
    ),
]


def classify_cepa_industrial_track(title: str, category: str) -> str:
    """Return the matched CEPA Industrial Boom track or empty string if retail/equipment noise."""
    import re

    cat = str(category or "").strip().lower()
    if cat in CEPA_BOOM_NOISE_CATS:
        return ""
    blob = f"{title or ''} | {category or ''}".lower()
    if re.search(CEPA_BOOM_NOISE_RE, blob):
        return ""
    for track_name, pattern in CEPA_INDUSTRIAL_TRACK_DEFS:
        if re.search(pattern, blob):
            return track_name
    return ""

INDUSTRIAL_BOOM_QUERY_GROUPS: List[Tuple[List[str], List[str]]] = [
    # 1. Karnataka EV/Auto/Machinery/IT Industrial Canteens & Staff Messes
    (
        [
            "Peenya Bengaluru", "Bommasandra Bengaluru", "Jigani Bengaluru",
            "Electronic City Bengaluru", "Whitefield Bengaluru", "Dabaspet",
            "Bidadi", "Narasapura Kolar", "Vemagal Kolar", "Tumakuru",
            "Doddaballapur", "Devanahalli", "Hoskote", "Nelamangala",
            "Hosur", "Sriperumbudur", "Oragadam", "Sri City",
        ],
        [
            "industrial catering service contractor in {loc}",
            "corporate canteen caterers in {loc}",
            "factory canteen contractor in {loc}",
            "working mens womens hostel pg mess in {loc}",
        ],
    ),
    # 2. Corrugated Box, Kraft Paper & Maize/Tapioca Starch Packaging
    (
        [
            "Peenya Bengaluru", "Bommasandra Bengaluru", "Jigani Bengaluru",
            "Bidadi", "Kolar", "Tumakuru", "Doddaballapur", "Hosur",
            "Tiruppur", "Coimbatore", "Erode", "Ranipet", "Vellore",
            "Chennai", "Sriperumbudur", "Hyderabad", "Jeedimetla", "Guntur",
        ],
        [
            "corrugated box manufacturer packaging in {loc}",
            "kraft paper carton packaging factory in {loc}",
            "maize tapioca corn starch supplier in {loc}",
        ],
    ),
    # 3. Textiles & Apparel (18% -> 0%): Sizing Starch, Spinning & Dyeing Boilers
    (
        [
            "Tiruppur", "Palladam", "Erode", "Perundurai", "Coimbatore",
            "Karur", "Salem", "Bengaluru", "Peenya Bengaluru",
            "Bommasandra Bengaluru", "Doddaballapur", "Hindupur", "Adoni", "Guntur",
        ],
        [
            "textile sizing mill starch yarn in {loc}",
            "garment apparel manufacturing exporter factory in {loc}",
            "textile dyeing bleaching boiler factory in {loc}",
            "cotton spinning textile mill in {loc}",
        ],
    ),
    # 4. Leather & Footwear (20% -> 0%) + Industrial Biomass Steam Boiler Fuel
    (
        [
            "Ambur", "Ranipet", "Vaniyambadi", "Vellore", "Chennai",
            "Sriperumbudur", "Bengaluru", "Peenya Bengaluru",
            "Bommasandra Bengaluru", "Hosur", "Coimbatore", "Tiruppur",
        ],
        [
            "leather tannery exporter factory in {loc}",
            "footwear shoe manufacturer exporter in {loc}",
            "biomass briquette rice husk pellet supplier in {loc}",
            "industrial steam boiler fuel rice husk in {loc}",
        ],
    ),
    # 5. Furniture, Coir, Craft & Decor Exports (18% -> 0%)
    (
        [
            "Bengaluru", "Mysuru", "Tumakuru", "Tiptur", "Arsikere",
            "Channapatna", "Pollachi", "Coimbatore", "Erode", "Chennai",
            "Hosur", "Hindupur",
        ],
        [
            "coir fibre mattress pith exporter manufacturer in {loc}",
            "wooden furniture decor handicraft exporter in {loc}",
        ],
    ),
]


def build_queries() -> List[str]:
    seen = set()
    queries = []
    for locs, tmpls in INDUSTRIAL_BOOM_QUERY_GROUPS:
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
        f"CEPA Industrial Boom Buyer Harvest -> Grid: {len(all_qs)} "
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
            f"[CEPAIndBatch {b_idx+1}/{total_batches} | {len(batch)}q] {time.time()-t0:.1f}s "
            f"| ok={ok_cnt} fail={fail_cnt} | +{len(batch_rows)} unique buyers (Total={len(seen_keys)})",
            flush=True,
        )
        time.sleep(1.0)


if __name__ == "__main__":
    main()
