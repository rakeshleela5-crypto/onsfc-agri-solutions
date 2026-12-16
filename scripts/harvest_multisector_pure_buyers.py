#!/usr/bin/env python3
"""
ONSFC Global Trade Division - Pan-India, USA & Canada 100% Pure Buyer Harvester.

Captures genuine BUY-SIDE demand partners across ALL 9 Trade Deal items so ONSFC can
buy factory-direct from its 4,684+ Mobile South India Original Makers and sell to:
1. Pan-India Export Buying Houses, Merchant Trading Cos & Mega Metro Wholesale Distributors
   (Mumbai, Delhi-NCR, Gurugram, Noida, Ahmedabad, Surat, Jaipur, Kanpur, Agra, Kolkata,
    Ludhiana, Bengaluru, Chennai, Hyderabad)
2. Direct Canada Importers & Distributors (Toronto, Mississauga, Brampton, Vancouver, Montreal)
3. Direct USA Importers & Distributors (New York, Edison/Newark NJ, Los Angeles, Chicago, Houston)

Saves raw results cleanly into isolated `data/_multisector_pure_buyers_raw.csv`.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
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
from harvest_multisector_manufacturers import MAKER_TRAINING_NOISE_RE  # noqa: E402
from harvest_multisector_trade_deal import MULTISECTOR_NOISE_RE, MULTISECTOR_TRACK_DEFS  # noqa: E402

RAW_OUT_CSV = os.path.join(DATA_DIR, "_multisector_pure_buyers_raw.csv")
STATE_FILE = os.path.join(DATA_DIR, "_multisector_pure_buyers_hashes.json")

PURE_BUYER_DROP_CATS = {
    "shoe repair shop", "cobbler", "tailor", "custom tailor", "beauty salon", "hair salon",
    "barber shop", "dry cleaner", "laundry", "pawn shop", "mobile phone repair shop",
    "computer repair service", "television repair service", "watch repair service",
    "key duplication service", "car wash", "tire shop", "gas station", "petrol pump",
    "baby store", "toy museum", "gift shop", "picture frame shop", "cafe", "tea stall",
    "bakery", "restaurant", "ice cream shop", "seafood restaurant", "software training institute",
    "training centre", "computer training school", "educational institution", "coaching center",
    "auto repair shop", "mechanic", "car repair and maintenance service", "motorcycle repair shop",
    "hardware store", "hospital", "medical clinic", "clinic", "diagnostic center",
}

PURE_BUYER_ROLE_RE = (
    r"export|import|exim|buying house|buying office|buying agent|sourcing agent|"
    r"sourcing|procurement|\bbuyer\b|supplier|wholesal|distribut|stockist|trader|"
    r"trading|dealer|merchant|freight|forwarder|customs|shipping line|supply chain|"
    r"medical supply|medical equipment|safety equipment|industrial equipment|"
    r"electrical equipment|retail chain|importers|\binc\b|\bllc\b|ltd\b|\bcorp\b|"
    r"enterprises|agencies"
)


def classify_pure_buyer_track(title: str, category: str) -> str:
    """Classify genuine buy-side / exporter / wholesale / importer entity into the 9 Trade Deal items."""
    cat_l = str(category or "").strip().lower()
    title_l = str(title or "").strip().lower()
    if cat_l in PURE_BUYER_DROP_CATS and not re.search(r"export|import|wholesal|distribut|buying house", title_l):
        return ""
    blob = f"{title_l} | {cat_l}"
    if re.search(MULTISECTOR_NOISE_RE, blob) or re.search(MAKER_TRAINING_NOISE_RE, blob):
        return ""
    if re.search(r"stone carving|granite|marble|marine drive|temple|car wash|puncture|tyre repair", blob):
        return ""

    # Drop generic brick-and-mortar retail stores unless explicit B2B/wholesale/export/corporate entity
    if re.search(r"\bstore\b|\bshop\b", cat_l) and not re.search(
        r"medical supply|export|import|wholesal|distribut|buying|inc\b|llc\b|ltd\b|traders|enterprise|global|india|corp",
        blob,
    ):
        return ""

    # Require explicit demand/channel/import/export/wholesale role
    if not re.search(PURE_BUYER_ROLE_RE, blob):
        return ""

    if re.search(r"\bev\b|electric vehicle|battery|lithium|auto part|auto spares|automobile|automotive|tyre|tire|charging", blob):
        return "Track 3: EV Parts, Batteries & Auto Components (Canada 25%->0% | US Auto Quota)"
    if re.search(r"leather|footwear|shoe|boot|tannery|safety shoe|safety equipment|handbag|wallet", blob) and cat_l not in ("shoe repair shop", "cobbler"):
        return "Track 2: Leather, Footwear & Tanneries (Canada 20%->0% | US $30B Basket)"
    if re.search(r"aerospace|aircraft|machinery|machine tool|switchgear|electrical|electronic|\bpcb\b|hardware|industrial equipment|cnc|tool", blob):
        return "Track 4: Aerospace (US 0% KA 65%), Machinery & Electronics (Canada 9%/8%->0%)"
    if re.search(r"seafood|shrimp|prawn|lobster|crab|fish|marine", blob) and "marine drive" not in blob:
        return "Track 8: Coastal Marine & Frozen Seafood Processing (Mangaluru/AP US & Canada)"
    if re.search(r"pharma|medicine|drug|capsule|nutraceutical|surgical|medical supply|medical equipment|healthcare|herbal|ayurved", blob) and cat_l != "hospital":
        return "Track 7: Generic Pharmaceuticals, APIs & Nutraceuticals (US Tariff-Free)"
    if re.search(r"jewel|gem|diamond|gold|silver|bullion|imitation|pearl|bangle", blob):
        return "Track 5: Gems & Jewellery Exporters (Canada 9%->0% $21.67B | US $44B)"
    if re.search(r"furniture|coir|wooden toy|\btoys?\b|sporting goods|sports goods|fitness|handicraft|decor|rattan|bamboo|carpet|rug", blob):
        return "Track 6: Furniture, Coir Decor, Wooden Toys & Sports (Canada 18%->0%)"
    if re.search(r"garment|apparel|textile|cloth|clothing|knitwear|hosiery|fabric|fashion|yarn|cotton|linen|silk|towel|bedsheet|home textile", blob):
        return "Track 1: Textiles, Apparel & Garments (Canada 18%->0% | US $111B Market)"
    if re.search(r"freight|customs|shipping|container|buying house|merchant|exim|import export|export house|exporter|wholesaler|software|it consulting|engineering services|logistics", blob):
        return "Track 9: IT, Engineering Services & EXIM Freight Forwarders (Canada 111 Sectors | BLR #1)"
    return ""


PURE_BUYER_QUERY_GROUPS: List[Tuple[List[str], List[str]]] = [
    # --- A. PAN-INDIA BUYING HOUSES & METRO WHOLESALE DISTRIBUTORS ---
    (
        ["Delhi", "Mumbai", "Bengaluru", "Chennai", "Hyderabad", "Pune", "Ahmedabad", "Kolkata"],
        [
            "ev battery auto spare parts wholesale distributor in {loc}",
            "automotive parts exporter buying house in {loc}",
        ],
    ),
    (
        ["Delhi", "Mumbai", "Kanpur", "Agra", "Chennai", "Kolkata", "Bengaluru", "Hyderabad"],
        [
            "leather footwear safety shoes wholesale distributor exporter in {loc}",
            "leather goods bags exporter buying house in {loc}",
        ],
    ),
    (
        ["Mumbai", "Pune", "Delhi", "Ahmedabad", "Bengaluru", "Chennai", "Hyderabad", "Rajkot"],
        [
            "industrial machinery electrical switchgear wholesale distributor in {loc}",
            "engineering precision hardware exporter buying agent in {loc}",
        ],
    ),
    (
        ["Mumbai", "Ahmedabad", "Hyderabad", "Bengaluru", "Chennai", "Delhi", "Vadodara", "Kolkata"],
        [
            "pharmaceutical generic medicine exporter trading company in {loc}",
            "pharma wholesale stockist distributor nutraceutical exporter in {loc}",
        ],
    ),
    (
        ["Mumbai", "Delhi", "Bengaluru", "Chennai", "Hyderabad", "Pune", "Kolkata", "Jaipur"],
        [
            "furniture home decor handicrafts exporter buying house in {loc}",
            "toys sports goods wholesale distributor importer in {loc}",
        ],
    ),
    (
        ["Mumbai", "Surat", "Jaipur", "Delhi", "Bengaluru", "Chennai", "Hyderabad", "Ahmedabad"],
        [
            "diamond gold jewellery export buying house wholesale in {loc}",
        ],
    ),
    (
        ["Gurugram", "Noida", "Delhi", "Mumbai", "Bengaluru", "Tiruppur", "Chennai", "Ludhiana"],
        [
            "apparel textile garment international buying house sourcing agent in {loc}",
        ],
    ),
    (
        ["Mumbai", "Navi Mumbai", "Kochi", "Chennai", "Bengaluru", "Hyderabad", "Delhi", "Visakhapatnam"],
        [
            "frozen seafood shrimp wholesale distributor horeca buyer in {loc}",
        ],
    ),
    (
        ["Mumbai", "Delhi", "Chennai", "Bengaluru", "Hyderabad", "Ahmedabad"],
        [
            "merchant exporter export trading house usa canada in {loc}",
        ],
    ),
    # --- B. DIRECT OVERSEAS CANADA & USA IMPORTERS / WHOLESALE DISTRIBUTORS ---
    (
        ["Toronto", "Mississauga", "Brampton", "Vancouver", "Montreal", "New York", "Edison NJ", "Los Angeles", "Chicago", "Houston"],
        [
            "apparel clothing textile wholesale importer distributor in {loc}",
            "footwear leather shoes wholesale importer distributor in {loc}",
            "auto parts electric vehicle battery wholesale distributor in {loc}",
            "industrial machinery electrical equipment wholesale distributor in {loc}",
            "furniture home decor handicrafts wholesale importer in {loc}",
            "fine jewelry diamond bullion wholesale importer distributor in {loc}",
            "seafood shrimp frozen fish wholesale distributor importer in {loc}",
            "generic pharmaceutical medical supplies wholesale distributor in {loc}",
        ],
    ),
]


def build_queries() -> List[str]:
    seen = set()
    queries = []
    for locs, tmpls in PURE_BUYER_QUERY_GROUPS:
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
    parser.add_argument("--batch-size", type=int, default=80)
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
        f"ONSFC Pan-India, USA & Canada Pure Buyer Harvest -> Grid: {len(all_qs)} "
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
            f"[PureBuyerBatch {b_idx+1}/{total_batches} | {len(batch)}q] {time.time()-t0:.1f}s "
            f"| ok={ok_cnt} fail={fail_cnt} | +{len(batch_rows)} unique buyers (Total={len(seen_keys)})",
            flush=True,
        )
        time.sleep(1.0)


if __name__ == "__main__":
    main()
