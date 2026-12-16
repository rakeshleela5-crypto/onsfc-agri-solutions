#!/usr/bin/env python3
"""
ONSFC Agri Solutions - US-India Trade Deal Multi-Sector Buyer Harvester.

Targets high-margin Manufacturing, EXIM/Export Houses, Processing Factories, Nutraceuticals,
Aquafeed/Shrimp Feed Plants & Wholesale Super-Stockists aligned with the December 2026
US-India Interim Bilateral Trade Agreement.

Reuses `harvest_phase6_supply_network` & `fast_gmaps_harvest` HTTP extraction and saves
into `data/_us_india_trade_buyers_raw.csv` before ingestion into master buyer packs.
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
import harvest_phase6_supply_network as h6  # noqa: E402

RAW_OUT_CSV = os.path.join(DATA_DIR, "_us_india_trade_buyers_raw.csv")
STATE_FILE = os.path.join(DATA_DIR, "_us_india_trade_buyers_hashes.json")

US_INDIA_NOISE_CATS = {
    "clothing store", "hardware store", "electronics store", "electronics repair shop",
    "electrical supply store", "aquarium shop", "fish store", "seafood restaurant",
    "aerospace company", "government office", "pet store", "cafe", "coffee shop",
    "tea stall", "shoe store", "furniture store", "interior designer", "beauty salon",
    "boutique", "hospital", "medical clinic", "clinic", "diagnostic center",
    "computer store", "mobile phone repair shop", "electrician", "electrical repair shop",
    "electrical installation service", "plumbing supply store", "concrete contractor",
    "security system installation service", "repair service", "general contractor", "contractor",
}

US_INDIA_NOISE_RE = (
    r"aquarium|pet shop|live fish|fish stall|fish mart|fish market|meenu|mutton|"
    r"chicken center|electronics repair|power tools|cctv|security system|plumb|"
    r"electrician|concrete cutting|\btailor\b|salon|boutique|\bcafe\b|coffee shop|"
    r"coffee house|tea stall|bubble tea|ice cream|pizza|burger|bar & grill|machinery"
)

US_INDIA_POSITIVE_B2B_RE = (
    r"turmeric|haldi|curcumin|oleoresin|sesame|gingelly|castor|groundnut|peanut|"
    r"oil mill|oil refinery|solvent|chilli|chili|pepper|cardamom|coriander|masala|"
    r"spice|copra|coconut|desiccated|cashew|kaju|tamarind|\bcoffee\b|\btea\b|"
    r"arabica|robusta|araku|nilgiri|shrimp|prawn|seafood|marine|aquafeed|fishery|"
    r"fish feed|aquaculture|cold storage|ice plant|ice supplier|basmati|rice mill|"
    r"rice export|sona masoori|rice wholesaler|parboiled|ready to eat|processed food|"
    r"food processing|food product|food manufacturer|food factory|agro food|instant mix|"
    r"papad|pickle|vermicelli|namkeen|snacks|sweets|sweet shop|chikki|bakery|dry fruit|"
    r"pharma|nutraceutical|capsule|starch|tapioca|maize|\bsoy\b|soybean|moringa|herbal|"
    r"cater|canteen|cafeteria|hostel|\bmess\b|\bpg\b|export|exim|import|apeda|"
    r"spices board|commodity|grain|pulse|dal|lentil|millet|ragi|jaggery|garment|"
    r"textile|spinning|sizing|corrugated|kraft|packaging|biomass|briquette|pellet"
)


def is_us_india_b2b_row(title: str, category: str) -> bool:
    """Return True if raw scraped US-India buyer row is genuine B2B agro/EXIM/industrial/canteen off-taker."""
    cat_l = str(category or "").strip().lower()
    title_l = str(title or "").strip().lower()
    if cat_l in US_INDIA_NOISE_CATS:
        return False
    blob = f"{title_l} | {cat_l}"
    if re.search(US_INDIA_NOISE_RE, blob):
        return False
    if cat_l == "pharmacy" and not re.search(
        r"pvt|private|ltd|limited|api|lab|labs|pharma company|biotech|dry fish|ind", title_l
    ):
        return False
    if cat_l == "seafood market" and not re.search(r"export|limited|ltd|pvt|process|cold|ice", title_l):
        return False
    return bool(re.search(US_INDIA_POSITIVE_B2B_RE, blob))

TRACK_QUERY_GROUPS: List[Tuple[List[str], List[str]]] = [
    (
        ["Erode", "Nizamabad", "Duggirala", "Sangli", "Kochi", "Bengaluru", "Hyderabad", "Chennai", "Mumbai"],
        [
            "turmeric processing factory in {loc}",
            "curcumin oleoresin extractor in {loc}",
            "spice oleoresin manufacturer in {loc}",
            "turmeric exporter wholesale in {loc}",
        ],
    ),
    (
        ["Kangeyam", "Erode", "Chennai", "Hyderabad", "Bengaluru", "Kakinada", "Anantapur", "Srikakulam", "Ahmedabad", "Mumbai"],
        [
            "sesame seeds exporter in {loc}",
            "gingelly sesame oil mill in {loc}",
            "castor oil mill manufacturer in {loc}",
            "cold pressed oil manufacturer in {loc}",
        ],
    ),
    (
        ["Kochi", "Bengaluru", "Guntur", "Byadgi", "Warangal", "Virudhunagar", "Madurai", "Chennai", "Hyderabad", "Navi Mumbai"],
        [
            "spice exporter manufacturer in {loc}",
            "black pepper spice wholesale in {loc}",
            "masala spice grinding factory in {loc}",
            "red chilli exporter in {loc}",
            "coriander seeds wholesale trader in {loc}",
        ],
    ),
    (
        ["Tiptur", "Pollachi", "Coimbatore", "Bengaluru", "Kochi", "Kakinada", "Chennai", "Mysuru"],
        [
            "virgin coconut oil manufacturer in {loc}",
            "desiccated coconut manufacturer in {loc}",
            "copra oil mill wholesale in {loc}",
        ],
    ),
    (
        ["Panruti", "Palasa", "Kollam", "Mangaluru", "Tumakuru", "Hindupur", "Chittoor", "Chennai", "Hyderabad"],
        [
            "cashew processing factory in {loc}",
            "cashew exporter wholesale in {loc}",
            "tamarind concentrate manufacturer in {loc}",
            "seedless tamarind wholesale trader in {loc}",
        ],
    ),
    (
        ["Chikkamagaluru", "Bengaluru", "Madikeri", "Coimbatore", "Coonoor", "Kochi", "Chennai", "Visakhapatnam"],
        [
            "coffee roaster exporter wholesale in {loc}",
            "instant coffee manufacturer in {loc}",
            "green coffee bean exporter in {loc}",
            "tea exporter wholesale factory in {loc}",
        ],
    ),
    (
        ["Kakinada", "Bhimavaram", "Nellore", "Visakhapatnam", "Machilipatnam", "Karur", "Dindigul", "Bengaluru", "Hyderabad", "Chennai"],
        [
            "shrimp feed aquafeed factory in {loc}",
            "seafood prawn exporter in {loc}",
            "soybean protein meal manufacturer in {loc}",
            "moringa leaf powder exporter in {loc}",
            "herbal nutraceutical extract manufacturer in {loc}",
        ],
    ),
    (
        ["Chennai", "Thoothukudi", "Kochi", "Mangaluru", "Visakhapatnam", "Kakinada", "Krishnapatnam", "Hyderabad", "Bengaluru", "Navi Mumbai"],
        [
            "agricultural commodities exporter in {loc}",
            "apeda agro food exporter in {loc}",
            "pulses grain importer exporter in {loc}",
        ],
    ),
    # US-India Interim Agreement Expansion (Dec 15, 2026):
    # Coastal Marine/Aquafeed, Basmati & Processed Food EXIM, Pharma Maize-Starch/Boilers, Aerospace/Electronics/Apparel SEZ Canteens
    (
        ["Mangaluru", "Udupi", "Karwar", "Kundapura", "Baikampady", "Malpe", "Bhatkal", "Kakinada", "Bhimavaram", "Nellore", "Visakhapatnam", "Kochi", "Thoothukudi"],
        [
            "seafood marine exporter processing plant in {loc}",
            "shrimp prawn fish feed mill in {loc}",
            "ice cold storage seafood factory in {loc}",
        ],
    ),
    (
        ["Bengaluru", "Hyderabad", "Chennai", "Coimbatore", "Vijayawada", "Guntur", "Kurnool", "Nandyal", "Gangavathi", "Sindhanur", "Kochi", "Mumbai", "Karnal", "Amritsar"],
        [
            "basmati non basmati rice exporter in {loc}",
            "us fda apeda food exporter processed food in {loc}",
            "dehydrated spices snacks namkeen exporter in {loc}",
        ],
    ),
    (
        ["Pashamylaram", "Patancheru", "Jeedimetla", "Bollaram Hyderabad", "Jigani Bengaluru", "Bommasandra Bengaluru", "Peenya Bengaluru", "Parawada Visakhapatnam", "Atchutapuram", "Chennai"],
        [
            "pharmaceutical bulk drug api manufacturer in {loc}",
            "pharma starch capsule excipient supplier in {loc}",
            "nutraceutical tablet capsule manufacturing in {loc}",
        ],
    ),
    (
        ["Devanahalli Bengaluru", "Yelahanka Bengaluru", "Hebbal Bengaluru", "Doddaballapur", "Chikkaballapur", "Belagavi", "Attibele Bengaluru", "Bidadi", "Vemagal Kolar"],
        [
            "aerospace defence industrial catering canteen in {loc}",
            "sez tech park corporate canteen caterers in {loc}",
            "electronics hardware industrial mess contractor in {loc}",
            "garment apparel factory canteen in {loc}",
        ],
    ),
]


def build_queries() -> List[str]:
    seen = set()
    queries = []
    for locs, tmpls in TRACK_QUERY_GROUPS:
        for loc in locs:
            for tmpl in tmpls:
                q = " ".join(tmpl.format(loc=loc).split()).strip()
                ql = q.lower()
                if q and ql not in seen:
                    seen.add(ql)
                    queries.append(q)
    return queries


def fetch_buyer_query(q: str) -> Tuple[str, str, list, bool]:
    qid = fgh.query_hash(q)
    lat, lon = h6.supply_geo_for_query(q)
    rows = []
    seen_local = set()

    for offset in (0, 20, 40):
        pb = (
            f"!4m12!1m3!1d3826.902183192154!2d{lon:.4f}!3d{lat:.4f}"
            f"!2m3!1f0!2f0!3f0!3m2!1i600!2i800!4f13.0!7i20!8i{offset}"
            f"!10b1!12m22!1m3!18b1!30b1!34e1!2m3!5m1!6e2!20e3!4b0!10b1!12b1!13b1"
            f"!16b1!17m1!3e1!20m3!5e2!6b1!14b1!46m1!1b0!96b1!19m4!2m3!1i360!2i120!4i8"
        )
        import urllib.parse
        import urllib.request

        url = "https://maps.google.com/search?" + urllib.parse.urlencode({
            "tbm": "map", "authuser": "0", "hl": "en", "q": q, "pb": pb,
        })

        raw = ""
        last_err = None
        for attempt in range(3):
            try:
                req = urllib.request.Request(
                    url,
                    headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:131.0) Gecko/20100101 Firefox/131.0"},
                )
                with urllib.request.urlopen(req, timeout=18) as resp:
                    raw = resp.read().decode("utf-8", errors="ignore")
                last_err = None
                break
            except Exception as exc:
                last_err = exc
                time.sleep(1.2 * (attempt + 1))

        if last_err is not None or "\n" not in raw:
            return (q, qid, rows, offset > 0)

        try:
            data = json.loads(raw.split("\n", 1)[1])
            items = data[0][1] if data and isinstance(data[0], list) and len(data[0]) > 1 else []
        except Exception:
            break

        if not items or len(items) < 2:
            break

        page_added = 0
        for item in items[1:]:
            if not isinstance(item, list) or len(item) <= 14 or not isinstance(item[14], list):
                continue
            row = fgh.extract_rows_from_business(qid, item[14])
            if not row:
                continue
            key = (row["title"].lower(), row["phone"], row["address"].lower())
            if key not in seen_local:
                seen_local.add(key)
                rows.append(row)
                page_added += 1

        if len(items) < 21 or page_added == 0:
            break

    return (q, qid, rows, True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=14)
    parser.add_argument("--batch-size", type=int, default=120)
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
        f"US-India Trade Deal Multi-Sector Buyer Harvest -> Grid: {len(all_qs)} "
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
            futs = [pool.submit(fetch_buyer_query, q) for q in batch]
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
            f"[TradeBuyerBatch {b_idx+1}/{total_batches} | {len(batch)}q] {time.time()-t0:.1f}s "
            f"| ok={ok_cnt} fail={fail_cnt} | +{len(batch_rows)} unique buyers (Total={len(seen_keys)})",
            flush=True,
        )
        time.sleep(1.0)


if __name__ == "__main__":
    main()
