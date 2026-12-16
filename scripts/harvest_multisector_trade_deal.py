#!/usr/bin/env python3
"""
ONSFC Global Trade Division - Multi-Sector Non-Agri & EXIM Trade Deal Harvester.

Captures manufacturing suppliers, merchant buying houses, freight forwarders, and export partners
across ALL non-agricultural & bilateral trade deal product verticals highlighted in the
Dec 2026 India-Canada CEPA (0% duty on 99.6%) & India-USA Interim Bilateral Deal ($500B goal):
1. Textiles & Apparel (Canada 18%->0%; US $111B market, Karnataka 20% share)
2. Leather & Footwear (Canada 20%->0%; US $30B labour-intensive basket)
3. EV Parts, Batteries & Auto Components (Canada 25%->0%; US Auto Parts quota)
4. Aerospace Parts (US 0%, KA 65% share), Machinery & Electrical/Electronics (Canada 9%/8%->0%)
5. Gems & Jewellery (Canada 9%->0% $21.67B; US $44B)
6. Furniture, Coir Decor, Sports & Wooden Toys/Handicrafts (Canada 18%->0%)
7. Generic Pharmaceuticals, APIs & Medical Consumables (US tariff-free generic access)
8. Marine & Frozen Seafood Processing Plants (US advantageous marine duties; Mangaluru/AP)
9. IT, Engineering Services Exports & US/Canada Freight Forwarders (Canada 111 sectors; BLR #1)

Writes raw scrape results cleanly to isolated `data/_multisector_non_agri_raw.csv` (without touching
or inflating `ONSFC_CallReady_Slim_Verified.csv`).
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

RAW_OUT_CSV = os.path.join(DATA_DIR, "_multisector_non_agri_raw.csv")
STATE_FILE = os.path.join(DATA_DIR, "_multisector_non_agri_hashes.json")

MULTISECTOR_NOISE_CATS = {
    "shoe repair shop", "cobbler", "tailor", "custom tailor", "beauty salon", "hair salon",
    "barber shop", "dry cleaner", "laundry", "pawn shop", "mobile phone repair shop",
    "computer repair service", "television repair service", "watch repair service",
    "key duplication service", "car wash", "tire shop", "gas station", "petrol pump",
    "baby store", "toy museum", "gift shop", "picture frame shop", "cafe", "tea stall",
    "bakery", "restaurant", "ice cream shop", "grocery store", "supermarket",
    "shoe store", "clothing store", "furniture store", "toy store", "electrical supply store",
    "electronics store", "hardware store",
}

MULTISECTOR_NOISE_RE = (
    r"shoe repair|cobbler|\btailor\b|dry clean|laundry|beauty parlour|hair salon|"
    r"car wash|puncture|mobile repair|laptop repair|tv repair|pawn broker|loan against gold|"
    r"driving school|coaching center|tuition|marriage bureau"
)

MULTISECTOR_TRACK_DEFS: List[Tuple[str, str]] = [
    (
        "Track 3: EV Parts, Batteries & Auto Components (Canada 25%->0% | US Auto Quota)",
        r"electric vehicle|\bev\b|battery manufacturer|battery pack|power pack|\bbattery\b|"
        r"lithium|wiring harness|auto component|auto parts|automobile parts|precision auto|"
        r"automotive|charging station|\bbms\b|motor controller|mobility pvt",
    ),
    (
        "Track 4: Aerospace (US 0% KA 65%), Machinery & Electronics (Canada 9%/8%->0%)",
        r"aerospace|aircraft|aviation|defence|\bcnc\b|machine shop|machining manufacturer|"
        r"machine tool|mechanical engineering|industrial machinery|industrial equipment|"
        r"switchgear|transformer|\bpcb\b|electronics company|electronics manufactur|"
        r"electrical products wholesaler|semiconductor|data center|electrical equipment|"
        r"forging|die casting|precision component|precision machine|electrotech",
    ),
    (
        "Track 1: Textiles, Apparel & Garments (Canada 18%->0% | US $111B Market)",
        r"garment exporter|textile exporter|apparel|clothing manufacturer|clothing wholesaler|"
        r"knitwear|hosiery|textile mill|cotton mill|spinning|weaving|dyeworks|"
        r"fabric product manufacturer|fabric wholesaler|buying house|home textile|ready made garment",
    ),
    (
        "Track 2: Leather, Footwear & Tanneries (Canada 20%->0% | US $30B Basket)",
        r"leather exporter|leather products manufacturer|leather goods supplier|leather garment|"
        r"tannery|shoe factory|footwear manufacturer|footwear exporter|footwear wholesaler|"
        r"safety shoe|leather bag|shoe upper",
    ),
    (
        "Track 5: Gems & Jewellery Exporters (Canada 9%->0% $21.67B | US $44B)",
        r"jewellery exporter|jewelry exporter|jewellery manufacturer|jewelry manufacturer|"
        r"wholesale jeweler|diamond|gemstone|bullion|goldsmith|silverware|lab grown diamond|"
        r"imitation jewellery manufacturer",
    ),
    (
        "Track 6: Furniture, Coir Decor, Wooden Toys & Sports (Canada 18%->0%)",
        r"furniture manufacturer|furniture maker|furniture exporter|furniture wholesaler|"
        r"wooden furniture|wooden toy|\btoy manufacturer\b|sports goods|handicraft exporter|"
        r"handicrafts wholesaler|\bcoir\b|home decor|bamboo craft",
    ),
    (
        "Track 7: Generic Pharmaceuticals, APIs & Nutraceuticals (US Tariff-Free)",
        r"pharmaceutical|pharma company|bulk drug|api manufacturer|generic medicine|"
        r"capsule|nutraceutical|surgical|medical device|biotech",
    ),
    (
        "Track 8: Coastal Marine & Frozen Seafood Processing (Mangaluru/AP US & Canada)",
        r"seafood exporter|seafood wholesaler|marine export|frozen shrimp|prawn|fish processing|"
        r"aquaculture|fishery|cold storage seafood",
    ),
    (
        "Track 9: IT, Engineering Services & EXIM Freight Forwarders (Canada 111 Sectors | BLR #1)",
        r"freight forward|customs broker|customs house|container freight|inland container|"
        r"shipping service|shipping line|import export company|export house|merchant exporter|"
        r"software company|software exporter|engineering consultant|engineering design|"
        r"it consulting|cad cam|outsourcing|automation|it solutions",
    ),
]


def classify_multisector_track(title: str, category: str) -> str:
    """Return matched Non-Agri/EXIM Trade Deal track or empty string if irrelevant consumer service."""
    cat_l = str(category or "").strip().lower()
    if cat_l in MULTISECTOR_NOISE_CATS:
        return ""
    title_l = str(title or "").strip().lower()
    blob = f"{title_l} | {cat_l}"
    if re.search(MULTISECTOR_NOISE_RE, blob):
        return ""
    if cat_l == "pharmacy" and not re.search(r"pvt|ltd|limited|api|lab|pharma company|biotech|ind", title_l):
        return ""
    if cat_l in ("jeweler", "jewelry store") and not re.search(
        r"export|mfg|manufactur|wholesale|diamond|gems|bullion|pvt|ltd", title_l
    ):
        return ""
    for track_name, pattern in MULTISECTOR_TRACK_DEFS:
        if re.search(pattern, blob):
            return track_name
    return ""


MULTISECTOR_QUERY_GROUPS: List[Tuple[List[str], List[str]]] = [
    # EV Parts, Batteries & Precision Auto Components (Canada 25% -> 0%; US Auto Quota)
    (
        ["Bidadi", "Narasapura Kolar", "Vemagal Kolar", "Bommasandra Bengaluru", "Jigani Bengaluru", "Peenya Bengaluru", "Tumakuru", "Hosur", "Sriperumbudur", "Oragadam", "Coimbatore", "Hyderabad"],
        [
            "ev electric vehicle battery component manufacturer in {loc}",
            "automotive parts precision machining manufacturer in {loc}",
        ],
    ),
    # Aerospace (US 0% KA 65%), Machinery & Electronics (Canada 9%/8%->0%, KA 16% Electronics)
    (
        ["Devanahalli Bengaluru", "Peenya Bengaluru", "Belagavi", "Electronic City Bengaluru", "Bommasandra Bengaluru", "Hoskote", "Hosur", "Chennai", "Coimbatore", "Hyderabad", "Patancheru"],
        [
            "aerospace precision cnc machining manufacturer in {loc}",
            "pcb electronics manufacturing ems exporter in {loc}",
            "industrial machinery electrical switchgear manufacturer in {loc}",
        ],
    ),
    # Gems & Jewellery (Canada 9%->0% $21.67B | US $44B)
    (
        ["Bengaluru", "Chennai", "Coimbatore", "Hyderabad", "Hosur", "Mumbai", "Surat", "Jaipur", "Kochi", "Thrissur"],
        [
            "jewellery diamond gold manufacturer exporter in {loc}",
            "gemstones silver jewellery wholesale exporter in {loc}",
        ],
    ),
    # Furniture, Wooden Toys, Sports & Handicrafts (Canada 18%->0%; US $30B)
    (
        ["Channapatna", "Mysuru", "Bengaluru", "Chennai", "Coimbatore", "Pollachi", "Erode", "Vijayawada", "Visakhapatnam", "Hyderabad"],
        [
            "wooden furniture manufacturer exporter in {loc}",
            "wooden toys sports goods handicraft exporter in {loc}",
        ],
    ),
    # Apparel Buying Houses, Footwear Exporters & US/Canada Freight Forwarders / Merchant EXIM
    (
        ["Bengaluru", "Tiruppur", "Chennai", "Ambur", "Ranipet", "Hyderabad", "Coimbatore", "Mangaluru", "Kochi", "Thoothukudi", "Visakhapatnam", "Navi Mumbai"],
        [
            "international freight forwarder customs broker usa canada in {loc}",
            "apparel garment buying house exporter in {loc}",
            "leather footwear shoe factory exporter in {loc}",
        ],
    ),
    # IT & Engineering Design Services Exports (Canada 111 sectors | BLR #1 US digital trade)
    (
        ["Bengaluru", "Whitefield Bengaluru", "Electronic City Bengaluru", "Hyderabad", "Chennai", "Pune"],
        [
            "software engineering design cad services exporter in {loc}",
        ],
    ),
]


def build_queries() -> List[str]:
    seen = set()
    queries = []
    for locs, tmpls in MULTISECTOR_QUERY_GROUPS:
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
    parser.add_argument("--batch-size", type=int, default=75)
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
        f"ONSFC Multi-Sector Non-Agri Trade Deal Harvest -> Grid: {len(all_qs)} "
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
            f"[MultiSectorBatch {b_idx+1}/{total_batches} | {len(batch)}q] {time.time()-t0:.1f}s "
            f"| ok={ok_cnt} fail={fail_cnt} | +{len(batch_rows)} unique partners (Total={len(seen_keys)})",
            flush=True,
        )
        time.sleep(1.0)


if __name__ == "__main__":
    main()
