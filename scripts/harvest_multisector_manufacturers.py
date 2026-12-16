#!/usr/bin/env python3
"""
ONSFC Global Trade Division - South India Original Manufacturers & Producers Harvester.

Targets ONLY Original Makers, Factory Floors, Foundries, Workshops, Weaving/Knitting Mills,
Tanneries, Shoe Stitching Units, GI Toy/Handicraft Clusters, Karigar Casting Hubs,
Pharma CDMO/API Plants, and Coastal Hatcheries/IQF Processors across South India
(Karnataka, Tamil Nadu, Andhra Pradesh, Telangana & Kerala origin belts) so ONSFC can procure
at factory-gate wholesale rates and sell to US/Canada Exporters & Overseas Buying Houses.

Writes raw output cleanly into isolated `data/_multisector_original_makers_raw.csv`.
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
from harvest_multisector_trade_deal import (  # noqa: E402
    MULTISECTOR_NOISE_CATS,
    MULTISECTOR_NOISE_RE,
    classify_multisector_track,
)

RAW_OUT_CSV = os.path.join(DATA_DIR, "_multisector_original_makers_raw.csv")
STATE_FILE = os.path.join(DATA_DIR, "_multisector_original_makers_hashes.json")

# Additional origin-maker filter: drop pure retail showrooms & training academies when tagging Makers
MAKER_ONLY_DROP_CATS = MULTISECTOR_NOISE_CATS | {
    "jewelry store", "jeweler", "gift shop", "department store", "shopping mall",
    "boutique", "fashion accessories store", "sportswear store", "mattress store",
    "home goods store", "antique furniture store", "bed shop", "carpet store",
    "fish store", "seafood market", "seafood restaurant", "pharmacy",
    "pharmaceutical products wholesaler", "real estate agency", "interior designer",
    "software training institute", "training centre", "computer training school",
    "educational institution", "coaching center", "saree shop", "toy store",
    "exercise equipment store", "sporting goods store", "leather goods store",
    "dry fruit store", "orthopedic shoe store", "stone carving", "granite supplier",
    "marble supplier", "marble contractor", "footwear store", "training institute",
}

MAKER_TRAINING_NOISE_RE = r"training institute|academy|tuition|\bclasses\b|coaching|\beducation\b|stone carving|marble|granite|marine drive|temple carving|\bidol\b"

MAKER_QUERY_GROUPS: List[Tuple[List[str], List[str]]] = [
    # 1. Textiles, Apparel & Garments Original Mills & Stitching Units
    (
        ["Tiruppur", "Somanur", "Palladam", "Erode", "Karur", "Salem", "Coimbatore", "Rajapalayam", "Peenya Bengaluru", "Doddaballapur", "Hindupur", "Pochampally", "Dharmavaram", "Gadwal", "Guntur", "Adoni"],
        [
            "garment knitting stitching apparel factory unit in {loc}",
            "cotton spinning powerloom grey fabric weaving mill in {loc}",
            "fabric dyeing printing bleaching processing house in {loc}",
            "handloom silk sari textile weaver cooperative society in {loc}",
        ],
    ),
    # 2. Leather & Footwear Original Tanneries & Shoe Factories
    (
        ["Ambur", "Ranipet", "Vaniyambadi", "Pernambut", "Chromepet", "Pallavaram", "Chennai", "Peenya Bengaluru", "Hyderabad"],
        [
            "leather tannery chrome vegetable tanning unit in {loc}",
            "shoe upper leather footwear factory stitching unit in {loc}",
            "leather sole safety boot shoe manufacturing unit in {loc}",
        ],
    ),
    # 3. EV Parts, Batteries & Precision Auto Components Original Foundries/Makers
    (
        ["Bidadi", "Narasapura", "Vemagal", "Bommasandra", "Jigani", "Peenya Bengaluru", "Tumakuru", "Belagavi", "Hosur", "Sriperumbudur", "Oragadam", "Coimbatore", "Patancheru"],
        [
            "lithium battery pack bms charger manufacturer in {loc}",
            "automotive die casting forging foundry factory in {loc}",
            "wiring harness cable assembly ev component manufacturer in {loc}",
            "cnc turned auto parts precision component factory in {loc}",
        ],
    ),
    # 4. Aerospace, Industrial Machinery & Electronics Original Makers
    (
        ["Devanahalli Bengaluru", "Peenya Bengaluru", "Belagavi", "Electronic City Bengaluru", "Bommasandra", "Ambattur", "Guindy", "Coimbatore", "Balanagar", "Kushaiguda", "Cherlapally", "Visakhapatnam"],
        [
            "aerospace precision cnc vmc machining job work factory in {loc}",
            "smt pcb assembly electronics manufacturing unit in {loc}",
            "industrial machinery transformer switchgear factory in {loc}",
            "sheet metal fabrication powder coating anodizing plant in {loc}",
        ],
    ),
    # 5. Gems & Jewellery Original Casting Foundries & Karigar Workshops
    (
        ["Coimbatore", "Thrissur", "Machilipatnam", "Hyderabad", "Chennai", "Bengaluru", "Hosur", "Vijayawada", "Tirupati", "Madurai"],
        [
            "gold jewellery casting hallmark karigar workshop manufacturer in {loc}",
            "1 gram imitation fashion jewellery factory maker in {loc}",
            "diamond cutting polishing gem workshop manufacturer in {loc}",
        ],
    ),
    # 6. Furniture, Coir Decor, Wooden Toys & Sports Original Makers
    (
        ["Channapatna", "Kondapalli", "Etikoppaka", "Mysuru", "Bengaluru", "Pollachi", "Kangeyam", "Alappuzha", "Tumakuru", "Tiptur", "Nilambur", "Coimbatore", "Chennai"],
        [
            "wooden furniture solid wood manufacturing factory workshop in {loc}",
            "wooden toy handicraft artisan workshop maker in {loc}",
            "coir fibre yarn door mat pith factory mill in {loc}",
            "sports goods gym fitness equipment manufacturer in {loc}",
        ],
    ),
    # 7. Generic Pharmaceuticals, APIs & Nutraceutical Original Manufacturing Plants
    (
        ["Pashamylaram", "Bollaram", "Gaddapotharam", "Kazipally", "Jeedimetla", "Parawada", "Atchutapuram", "Pydibhimavaram", "Jigani Bengaluru", "Bommasandra", "Alathur", "Cuddalore"],
        [
            "pharmaceutical api bulk drug manufacturing plant in {loc}",
            "pharma tablet capsule contract manufacturing plant in {loc}",
            "nutraceutical herbal ayurvedic extract manufacturing plant in {loc}",
        ],
    ),
    # 8. Coastal Marine & Frozen Seafood Hatcheries, Peeling Sheds & IQF Origin Plants
    (
        ["Bhimavaram", "Amalapuram", "Kakinada", "Machilipatnam", "Narsapur", "Ongole", "Nellore", "Mangaluru", "Malpe", "Udupi", "Kundapura", "Karwar", "Bhatkal", "Thoothukudi", "Rameswaram", "Nagapattinam", "Kochi", "Kollam"],
        [
            "shrimp prawn hatchery seed farm processing plant in {loc}",
            "seafood freezing iqf cold storage peeling shed in {loc}",
        ],
    ),
    # 9. IT, CAD/CAM Product Engineering & Registered CHA/CFS Units
    (
        ["Bengaluru", "Whitefield Bengaluru", "Electronic City Bengaluru", "Mysuru", "Hyderabad", "Chennai", "Coimbatore", "Visakhapatnam", "Mangaluru", "Kochi"],
        [
            "embedded software cad cam product engineering company in {loc}",
            "registered customs house agent cha freight forwarder cfs in {loc}",
        ],
    ),
    # 10. Deep MSME Industrial-Estate Owner Mobile Sweep (Leather, EV, Pharma, Marine, Gems, Crafts)
    (
        ["Periamet Chennai", "Ambur", "Ranipet", "Vaniyambadi", "Chromepet", "Peenya Bengaluru", "Madhavaram Chennai"],
        [
            "leather tannery shoe upper belt bag job work factory in {loc}",
            "footwear sole pu tpr leather shoe workshop manufacturer in {loc}",
        ],
    ),
    (
        ["Kurichi Coimbatore", "Guindy Chennai", "Ambattur Chennai", "Kakkalur", "Auto Nagar Vijayawada", "Auto Nagar Visakhapatnam", "Peenya Bengaluru", "Bommasandra Bengaluru", "Hosur"],
        [
            "ev battery charger lithium assembly auto parts msme factory in {loc}",
            "die casting precision cnc turned industrial parts job work in {loc}",
        ],
    ),
    (
        ["Jeedimetla Hyderabad", "Cherlapally Hyderabad", "Katedan Hyderabad", "Uppal Hyderabad", "Pashamylaram", "Jigani Bengaluru", "Peenya Bengaluru", "Hosur", "Madhavaram Chennai"],
        [
            "ayurvedic herbal pharma capsule syrup manufacturer in {loc}",
            "pharma packaging formulation liquid tablet manufacturer in {loc}",
        ],
    ),
    (
        ["Chirala", "Bapatla", "Repalle", "Nizampatnam", "Honnavar", "Mulki", "Nagapattinam", "Cuddalore", "Rameswaram", "Kakinada", "Bhimavaram"],
        [
            "shrimp aqua hatchery vannamei seed farm in {loc}",
            "dry fish prawn peeling ice cold plant seafood factory in {loc}",
        ],
    ),
    (
        ["Salem", "Erode", "Trichy", "Thanjavur", "Hubballi", "Nellore", "Rajahmundry", "Guntur", "Thrissur", "Coimbatore"],
        [
            "gold silver jewellery ornament workshop casting artisan in {loc}",
            "imitation bridal fashion bangle jewellery wholesale maker in {loc}",
        ],
    ),
    (
        ["Hunsur", "Hassan", "Arsikere", "Shivamogga", "Dharmapuri", "Krishnagiri", "Tenkasi", "Tirunelveli", "Channapatna", "Pollachi"],
        [
            "coir pith fibre rope doormat factory manufacturer in {loc}",
            "wooden furniture saw mill teakwood workshop maker in {loc}",
        ],
    ),
]


def classify_original_maker_track(title: str, category: str) -> str:
    """Classify genuine South India factory / workshop / plant into the 9 Maker tracks."""
    cat_l = str(category or "").strip().lower()
    title_l = str(title or "").strip().lower()
    if cat_l in MAKER_ONLY_DROP_CATS and not re.search(
        r"factory|plant|mfg|manufactur|workshop|casting|mill|tannery|foundry|hatchery|iqf|peeling|extract|api|labs",
        title_l,
    ):
        return ""
    blob = f"{title_l} | {cat_l}"
    if re.search(MULTISECTOR_NOISE_RE, blob) or re.search(MAKER_TRAINING_NOISE_RE, blob):
        return ""

    # High-priority factory-floor overrides before generic keywords
    if re.search(r"garments?|fabrics?|knit|\btex\b|cotex|spinners?|textile|apparel|handloom|powerloom|weaving|sizing|dye\s*works|dyeing|bleaching|sari|silk", blob) and not re.search(r"machine manufacturer|machinery|software|logistics", title_l):
        return "Track 1: Textiles, Apparel & Garments (Canada 18%->0% | US $111B Market)"
    if re.search(r"tannery|tanning|leathers?|footwear|shoe factory|shoe upper|safety shoe|safety solutions|boot", blob) and cat_l not in ("shoe store", "leather goods store", "orthopedic shoe store", "footwear store"):
        return "Track 2: Leather, Footwear & Tanneries (Canada 20%->0% | US $30B Basket)"
    if re.search(r"\bev\b|electric vehicle|battery|lithium|wiring harness|auto component|auto parts|automobile|turned component|suprajit|forging", blob):
        return "Track 3: EV Parts, Batteries & Auto Components (Canada 25%->0% | US Auto Quota)"
    if re.search(r"aerospace|aircraft|\bcnc\b|\bvmc\b|foundry|die casting|stamping|anodizing|plating service|metal finisher|metal fabricator|sheet metal|powder coating|switch gear|switchgear|transformer|pcb|smt|engineering works|machine shop|machining|precision", blob):
        return "Track 4: Aerospace (US 0% KA 65%), Machinery & Electronics (Canada 9%/8%->0%)"
    if re.search(r"hatchery|peeling|\biqf\b|seafood|shrimp|prawn|vannamei|fishery|marine|aquaculture", blob) and cat_l not in ("dry fruit store", "grocery store", "supermarket"):
        return "Track 8: Coastal Marine & Frozen Seafood Processing (Mangaluru/AP US & Canada)"
    if re.search(r"handicraft|wooden|coir|coco pith|bamboo|channapatna|kondapalli|etikoppaka|fitness equipment|sports goods|toy|furniture manufacturer|furniture maker|decor", blob) and (cat_l in ("handicraft", "furniture manufacturer", "furniture maker", "fitness equipment wholesaler", "manufacturer", "exporter", "wholesaler", "craft", "manufacturer") or re.search(r"handicraft|craft|decor|toys?|coir|fitness|furniture|sports", title_l)):
        return "Track 6: Furniture, Coir Decor, Wooden Toys & Sports (Canada 18%->0%)"
    if re.search(r"pharma|bulk drug|api\b|capsule|tablet|nutraceutical|ayurved|herbal extract|formulation|biotech", blob):
        return "Track 7: Generic Pharmaceuticals, APIs & Nutraceuticals (US Tariff-Free)"
    if re.search(r"karigar|1 gram|hallmark|goldsmith|casting|jewel|gem|diamond|bullion", blob) and (cat_l in ("jewelry manufacturer", "wholesale jeweler", "goldsmith", "manufacturer", "exporter") or re.search(r"mfg|manufactur|cast|karigar|gem|diamond|exports?|industries|works", title_l)):
        return "Track 5: Gems & Jewellery Exporters (Canada 9%->0% $21.67B | US $44B)"

    base = classify_multisector_track(title, category)
    if base:
        return base
    if re.search(r"logistics service|transportation service|freight|customs|cfs|cha|cad|cam|embedded|firmware|software", blob):
        return "Track 9: IT, Engineering Services & EXIM Freight Forwarders (Canada 111 Sectors | BLR #1)"
    return ""


def build_queries() -> List[str]:
    seen = set()
    queries = []
    for locs, tmpls in MAKER_QUERY_GROUPS:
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
        f"South India Original Makers Harvest -> Grid: {len(all_qs)} "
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
            f"[MakerBatch {b_idx+1}/{total_batches} | {len(batch)}q] {time.time()-t0:.1f}s "
            f"| ok={ok_cnt} fail={fail_cnt} | +{len(batch_rows)} unique factories (Total={len(seen_keys)})",
            flush=True,
        )
        time.sleep(1.0)


if __name__ == "__main__":
    main()
