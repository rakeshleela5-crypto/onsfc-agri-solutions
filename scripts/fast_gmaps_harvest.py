#!/usr/bin/env python3
"""
ONSFC Agri Solutions - High-Speed Pure-HTTP Google Maps B2B Buyer Harvester
Calls Google Maps' search JSON endpoint directly (matching gosom/google-maps-scraper's
fast-mode `multiple.go` schema, while preserving Google's canonical phone spacing so
5+5 Indian mobile numbers remain cleanly distinguishable from STD landlines).

Automatically:
1. Skips queries already completed in .resume.json or data/_fast_completed_hashes.json.
2. Routes each query to its regional South India (lat, lon) anchor for exact local results.
3. Appends raw places to data/onsfc_fast_gmaps_verified.csv every 100 queries.
4. Runs scripts/ingest_live_gmaps_leads.py every 500 queries until >= 50,000 unique
   10-digit Indian mobile numbers are verified on disk, then runs final email enrichment.
"""

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd

ROOT = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
DATA_DIR = os.path.join(ROOT, "data")
SCRIPTS_DIR = os.path.join(ROOT, "scripts")
RESUME_JSON = os.path.join(DATA_DIR, "onsfc_5000_live_gmaps_verified.csv.resume.json")
FAST_CSV = os.path.join(DATA_DIR, "onsfc_fast_gmaps_verified.csv")
FAST_STATE = os.path.join(DATA_DIR, "_fast_completed_hashes.json")
MOBILE_CSV = os.path.join(DATA_DIR, "ONSFC_Mobile_Only_Buyers.csv")
SLIM_CSV = os.path.join(DATA_DIR, "ONSFC_CallReady_Slim_Verified.csv")

CSV_HEADERS = [
    "input_id", "link", "title", "category", "address", "website", "phone",
    "plus_code", "review_count", "review_rating", "latitude", "longitude",
    "cid", "status", "timezone", "price_range", "data_id", "place_id", "emails",
]

GEO_RULES = [
    ("hyderabad", (17.3850, 78.4867)), ("secunderabad", (17.4399, 78.4983)),
    ("warangal", (17.9689, 79.5941)), ("hanamkonda", (18.0072, 79.5584)),
    ("karimnagar", (18.4386, 79.1288)), ("nizamabad", (18.6725, 78.0941)),
    ("khammam", (17.2473, 80.1514)), ("nalgonda", (17.0575, 79.2684)),
    ("mahbubnagar", (16.7488, 78.0035)), ("suryapet", (17.1415, 79.6236)),
    ("adilabad", (19.6641, 78.5320)), ("siddipet", (18.1019, 78.8520)),
    ("bengaluru", (12.9716, 77.5946)), ("bangalore", (12.9716, 77.5946)),
    ("mysuru", (12.2958, 76.6394)), ("mangaluru", (12.9141, 74.8560)),
    ("udupi", (13.3409, 74.7421)), ("hubballi", (15.3647, 75.1240)),
    ("dharwad", (15.4589, 75.0078)), ("belagavi", (15.8497, 74.4977)),
    ("ballari", (15.1394, 76.9214)), ("davanagere", (14.4644, 75.9218)),
    ("shivamogga", (13.9299, 75.5681)), ("tumakuru", (13.3379, 77.1173)),
    ("kalaburagi", (17.3297, 76.8343)), ("raichur", (16.2120, 77.3439)),
    ("vijayapura", (16.8302, 75.7100)), ("bidar", (17.9104, 77.5199)),
    ("hassan", (13.0033, 76.1004)), ("mandya", (12.5218, 76.8951)),
    ("chennai", (13.0827, 80.2707)), ("coimbatore", (11.0168, 76.9558)),
    ("madurai", (9.9252, 78.1198)), ("salem", (11.6643, 78.1460)),
    ("tiruchirappalli", (10.7905, 78.7047)), ("trichy", (10.7905, 78.7047)),
    ("erode", (11.3410, 77.7172)), ("namakkal", (11.2189, 78.1674)),
    ("tiruppur", (11.1085, 77.3411)), ("vellore", (12.9165, 79.1325)),
    ("hosur", (12.7409, 77.8253)), ("tirunelveli", (8.7139, 77.7567)),
    ("nagercoil", (8.1833, 77.4119)), ("thanjavur", (10.7870, 79.1378)),
    ("thoothukudi", (8.7642, 78.1348)), ("dindigul", (10.3624, 77.9695)),
    ("kanchipuram", (12.8342, 79.7036)), ("pondicherry", (11.9416, 79.8083)),
    ("puducherry", (11.9416, 79.8083)), ("vijayawada", (16.5062, 80.6480)),
    ("guntur", (16.3067, 80.4365)), ("visakhapatnam", (17.6868, 83.2185)),
    ("kakinada", (16.9891, 82.2475)), ("rajahmundry", (17.0005, 81.8040)),
    ("tirupati", (13.6288, 79.4192)), ("nellore", (14.4426, 79.9865)),
    ("kurnool", (15.8281, 78.0373)), ("adoni", (15.6275, 77.2750)),
    ("nandyal", (15.4777, 78.4873)), ("anantapur", (14.6819, 77.6006)),
    ("kadapa", (14.4673, 78.8242)), ("proddatur", (14.7502, 78.5481)),
    ("ongole", (15.5057, 80.0499)), ("eluru", (16.7107, 81.0952)),
    ("srikakulam", (18.2949, 83.8938)), ("vizianagaram", (18.1067, 83.3956)),
    ("chittoor", (13.2172, 79.1003)), ("parawada", (17.6480, 83.0950)),
    ("atchutapuram", (17.5620, 82.9760)), ("krishnapatnam", (14.2520, 80.1230)),
    ("sri city", (13.5530, 79.9920)), ("tada", (13.5880, 80.0250)),
    ("kuppam", (12.7470, 78.3420)), ("pashamylaram", (17.5300, 78.1870)),
    ("patancheru", (17.5326, 78.2648)), ("jeedimetla", (17.5150, 78.4580)),
    ("katedan", (17.3090, 78.4420)), ("nacharam", (17.4320, 78.5540)),
    ("mallapur", (17.4420, 78.5730)), ("cherlapally", (17.4700, 78.5990)),
    ("jadcherla", (16.7620, 78.1410)), ("banda mailaram", (17.7720, 78.6650)),
    ("bidadi", (12.7980, 77.3820)), ("jigani", (12.7850, 77.6400)),
    ("bommasandra", (12.8160, 77.6940)), ("dabaspet", (13.2310, 77.2410)),
    ("narasapura", (13.1330, 78.0060)), ("vemagal", (13.1920, 78.0210)),
    ("shiggaon", (14.9910, 75.2220)), ("byadagi", (14.6770, 75.4890)),
    ("gangavathi", (15.4310, 76.5280)), ("sindhanur", (15.7670, 76.7570)),
    ("baikampady", (12.9560, 74.8120)), ("ennore", (13.2200, 80.3200)),
    ("sriperumbudur", (12.9670, 79.9470)), ("oragadam", (12.8330, 79.9490)),
    ("gummidipoondi", (13.4060, 80.1110)), ("perundurai", (11.2750, 77.5840)),
    ("pollachi", (10.6580, 77.0080)), ("palladam", (10.9920, 77.2850)),
    ("virudhunagar", (9.5870, 77.9510)), ("sivakasi", (9.4530, 77.8020)),
    ("rajapalayam", (9.4520, 77.5540)), ("theni", (10.0100, 77.4770)),
    ("bhimavaram", (16.5449, 81.5212)), ("palakollu", (16.5177, 81.7244)),
    ("narasapuram", (16.4337, 81.6966)), ("amalapuram", (16.5775, 82.0061)),
    ("tadepalligudem", (16.8146, 81.5271)), ("tanuku", (16.7544, 81.6817)),
    ("nidadavole", (16.9061, 81.6717)), ("mandapeta", (16.8632, 81.9288)),
    ("ramachandrapuram", (16.8350, 82.0280)), ("palasa", (18.7726, 84.4106)),
    ("gudivada", (16.4355, 80.9953)), ("machilipatnam", (16.1875, 81.1389)),
    ("tenali", (16.2428, 80.6400)), ("chilakaluripet", (16.0892, 80.1672)),
    ("orvakal", (15.6910, 78.1510)), ("kadiri", (14.1137, 78.1610)),
    ("zaheerabad", (17.6814, 77.6074)), ("miryalaguda", (16.8722, 79.5661)),
    ("kodad", (16.9977, 79.9693)), ("jagtial", (18.7895, 78.9120)),
    ("bodhan", (18.6626, 77.9001)), ("kamareddy", (18.3204, 78.3420)),
    ("challakere", (14.3119, 76.6512)), ("chitradurga", (14.2251, 76.3980)),
    ("harihar", (14.5130, 75.8065)), ("kangeyam", (11.0061, 77.5620)),
    ("kangayam", (11.0061, 77.5620)), ("vellakoil", (10.9461, 77.7176)),
    ("arani", (12.6699, 79.2856)), ("vandavasi", (12.5020, 79.6050)),
    ("panruti", (11.7740, 79.5530)), ("cuddalore", (11.7480, 79.7714)),
    ("tindivanam", (12.2300, 79.6500)), ("attur", (11.5947, 78.6003)),
    ("kovilpatti", (9.1715, 77.8696)),
    ("telangana", (17.85, 79.10)),
    ("karnataka", (14.52, 75.72)), ("tamil nadu", (11.12, 78.65)),
    ("andhra pradesh", (15.91, 79.74)),
]

PIN_RE = re.compile(r"\b([56]\d{5})\b")

PHASE3_ZONES = [
    # Tier-2 Major Urban Pin Codes across AP, Telangana, Karnataka, Tamil Nadu & Puducherry
    "520001 Vijayawada", "520002 Vijayawada", "520007 Vijayawada", "520010 Vijayawada", "520011 Vijayawada",
    "530001 Visakhapatnam", "530002 Visakhapatnam", "530016 Visakhapatnam", "530017 Visakhapatnam", "530026 Visakhapatnam", "530048 Visakhapatnam",
    "522001 Guntur", "522002 Guntur", "522004 Guntur", "522006 Guntur", "522503 Mangalagiri",
    "517501 Tirupati", "517502 Tirupati", "517507 Tirupati", "518001 Kurnool", "518002 Kurnool", "518501 Nandyal",
    "515001 Anantapur", "515004 Anantapur", "516001 Kadapa", "516360 Proddatur", "524001 Nellore", "523001 Ongole",
    "533001 Kakinada", "533101 Rajahmundry", "534001 Eluru", "532001 Srikakulam",
    "506001 Warangal", "506002 Warangal", "505001 Karimnagar", "503001 Nizamabad", "507001 Khammam", "509001 Mahbubnagar",
    "570001 Mysuru", "570004 Mysuru", "570017 Mysuru", "575001 Mangaluru", "575002 Mangaluru", "580020 Hubballi", "580029 Hubballi",
    "590001 Belagavi", "583101 Ballari", "577001 Davanagere", "577201 Shivamogga", "572101 Tumakuru", "585101 Kalaburagi", "584101 Raichur",
    "641001 Coimbatore", "641002 Coimbatore", "641004 Coimbatore", "641012 Coimbatore", "641018 Coimbatore", "641035 Coimbatore",
    "625001 Madurai", "625009 Madurai", "625016 Madurai", "625020 Madurai",
    "620001 Tiruchirappalli", "620008 Tiruchirappalli", "620018 Tiruchirappalli",
    "636001 Salem", "636002 Salem", "636004 Salem", "636007 Salem",
    "638001 Erode", "641601 Tiruppur", "632001 Vellore", "635109 Hosur", "627001 Tirunelveli", "605001 Puducherry",
]

PHASE3_TEMPLATES = [
    "kirana store in {loc}", "provision store in {loc}", "supermarket in {loc}",
    "general store in {loc}", "rice merchant in {loc}", "wholesale grocery in {loc}",
    "spice shop in {loc}", "dal merchant in {loc}", "dry fruits in {loc}",
    "bakery in {loc}", "sweet shop in {loc}", "tiffin center in {loc}",
    "hotel mess in {loc}", "catering service in {loc}", "hostel in {loc}",
    "pg accommodation in {loc}", "flour mill in {loc}", "rice mill in {loc}",
    "oil mill in {loc}", "poultry farm in {loc}", "cattle feed in {loc}",
]


def query_hash(q: str) -> str:
    return "resume:" + hashlib.sha256(q.encode("utf-8") + b"\x00").hexdigest()


def geo_for_query(q: str) -> tuple[float, float]:
    ql = q.lower()
    for key, coords in GEO_RULES:
        if key in ql:
            return coords
    m = PIN_RE.search(q)
    if m:
        pin2 = int(m.group(1)[:2])
        if 50 <= pin2 <= 50:
            return (17.3850, 78.4867)
        if 51 <= pin2 <= 53:
            return (15.9129, 79.7400)
        if 56 <= pin2 <= 59:
            return (12.9716, 77.5946)
        if 60 <= pin2 <= 64:
            return (11.1271, 78.6569)
    return (14.6819, 77.6006)


def unwrap_website(raw: str) -> str:
    if not raw or not isinstance(raw, str):
        return ""
    if raw.startswith("/url?") or "google.com/url?" in raw:
        parsed = urllib.parse.urlparse(raw)
        qs = urllib.parse.parse_qs(parsed.query)
        if "q" in qs and qs["q"]:
            return qs["q"][0]
    return raw


def nested_get(obj, *idxs, default=""):
    cur = obj
    for idx in idxs:
        if isinstance(cur, list) and 0 <= idx < len(cur):
            cur = cur[idx]
        else:
            return default
    return cur if cur is not None else default


def extract_rows_from_business(qid: str, b: list) -> dict | None:
    title = b[11] if len(b) > 11 and isinstance(b[11], str) else ""
    if not title:
        return None

    cats = b[13] if len(b) > 13 and isinstance(b[13], list) else []
    category = str(cats[0]) if cats and cats[0] else ""

    addr_str = b[18] if len(b) > 18 and isinstance(b[18], str) else ""
    if addr_str:
        prefix = title + ","
        if addr_str.startswith(prefix):
            addr_str = addr_str[len(prefix):].strip()
    else:
        addr_parts = b[2] if len(b) > 2 and isinstance(b[2], list) else []
        addr_str = ", ".join(str(x) for x in addr_parts if x is not None)

    web_raw = nested_get(b, 7, 0, default="")
    website = unwrap_website(web_raw) if isinstance(web_raw, str) else ""

    # Preserve spaces in phone so 5+5 mobile numbers stay distinct from STD landlines
    phone = str(nested_get(b, 178, 0, 0, default="")).strip()
    plus_code = str(nested_get(b, 183, 2, 2, 0, default=""))
    rating = nested_get(b, 4, 7, default="")
    rev_cnt = nested_get(b, 4, 8, default="")
    lat = nested_get(b, 9, 2, default="")
    lon = nested_get(b, 9, 3, default="")
    status = str(nested_get(b, 34, 4, 4, default="") or nested_get(b, 88, 0, default=""))
    tz = str(nested_get(b, 30, default=""))
    price = str(nested_get(b, 4, 2, default=""))
    data_id = str(nested_get(b, 10, default=""))
    place_id = str(nested_get(b, 78, default=""))
    link = b[27] if len(b) > 27 and isinstance(b[27], str) and b[27].startswith("http") else (
        f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote_plus(title)}&query_place_id={place_id}"
        if place_id else f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote_plus(title)}"
    )

    return {
        "input_id": qid,
        "link": link,
        "title": title,
        "category": category,
        "address": addr_str,
        "website": website,
        "phone": phone,
        "plus_code": plus_code,
        "review_count": int(rev_cnt) if isinstance(rev_cnt, (int, float)) else 0,
        "review_rating": float(rating) if isinstance(rating, (int, float)) else "",
        "latitude": lat,
        "longitude": lon,
        "cid": "",
        "status": status,
        "timezone": tz,
        "price_range": price,
        "data_id": data_id,
        "place_id": place_id,
        "emails": "",
    }


def fetch_query(q: str) -> tuple[str, str, list[dict], bool]:
    qid = query_hash(q)
    lat, lon = geo_for_query(q)
    rows = []
    seen_local = set()

    for offset in (0, 20, 40, 60, 80):
        pb = (
            f"!4m12!1m3!1d3826.902183192154!2d{lon:.4f}!3d{lat:.4f}"
            f"!2m3!1f0!2f0!3f0!3m2!1i600!2i800!4f13.0!7i20!8i{offset}"
            f"!10b1!12m22!1m3!18b1!30b1!34e1!2m3!5m1!6e2!20e3!4b0!10b1!12b1!13b1"
            f"!16b1!17m1!3e1!20m3!5e2!6b1!14b1!46m1!1b0!96b1!19m4!2m3!1i360!2i120!4i8"
        )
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
                time.sleep(1.5 * (attempt + 1))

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
            row = extract_rows_from_business(qid, item[14])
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


def build_pending_queue(completed_hashes: set[str], query_file: str = "") -> list[str]:
    queue = []
    seen_hashes = set(completed_hashes)

    def add_line(line: str):
        s = line.strip()
        if not s:
            return
        h = query_hash(s)
        if h not in seen_hashes:
            seen_hashes.add(h)
            queue.append(s)

    if query_file:
        p = (
            query_file
            if os.path.isabs(query_file)
            else (
                os.path.join(ROOT, query_file)
                if os.path.exists(os.path.join(ROOT, query_file))
                else os.path.join(DATA_DIR, query_file)
            )
        )
        if os.path.exists(p):
            with open(p, encoding="utf-8", errors="ignore") as f:
                for line in f:
                    add_line(line)
        return queue

    for fname in (
        "master_phase5_niche_ap_ts_exim.txt",
        "master_phase4_industrial_exporters.txt",
        "master_50k_crisp_grid.txt",
        "master_50k_south_india_queries.txt",
        "master_50k_phase2_queries.txt",
    ):
        p = os.path.join(DATA_DIR, fname)
        if os.path.exists(p):
            with open(p, encoding="utf-8", errors="ignore") as f:
                for line in f:
                    add_line(line)

    # Phase 3 expansion tail in case earlier files exhaust before target
    for loc in PHASE3_ZONES:
        for tmpl in PHASE3_TEMPLATES:
            add_line(tmpl.format(loc=loc))

    return queue


def wait_for_maps_https(max_attempts: int = 20) -> bool:
    for attempt in range(1, max_attempts + 1):
        try:
            with urllib.request.urlopen("https://www.google.com/maps", timeout=15) as r:
                if r.status == 200:
                    return True
        except Exception:
            pass
        print(f"Waiting for Google Maps HTTPS connectivity ({attempt}/{max_attempts})...", flush=True)
        time.sleep(15)
    return False


def current_counts() -> tuple[int, int]:
    uniq_mob = 0
    clean_rows = 0
    if os.path.exists(MOBILE_CSV):
        m = pd.read_csv(MOBILE_CSV, usecols=["mobile_10_digit"], dtype=str)
        uniq_mob = int(m["mobile_10_digit"].dropna().nunique())
    if os.path.exists(SLIM_CSV):
        with open(SLIM_CSV, encoding="utf-8", errors="ignore") as f:
            clean_rows = max(0, sum(1 for _ in f) - 1)
    return uniq_mob, clean_rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=int, default=50000)
    parser.add_argument("--workers", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=100)
    parser.add_argument("--ingest-every", type=int, default=5)
    parser.add_argument("--query-file", type=str, default="")
    args = parser.parse_args()

    completed = set()
    if os.path.exists(RESUME_JSON):
        try:
            with open(RESUME_JSON, encoding="utf-8") as f:
                completed.update(json.load(f).get("completed_inputs", []))
        except Exception:
            pass
    fast_completed = set()
    if os.path.exists(FAST_STATE):
        try:
            with open(FAST_STATE, encoding="utf-8") as f:
                fast_completed = set(json.load(f))
            completed.update(fast_completed)
        except Exception:
            fast_completed = set()

    queue = build_pending_queue(completed, args.query_file)
    uniq_now, clean_now = current_counts()
    print(
        f"Starting Pure-HTTP Turbo Harvest -> Current Mobiles: {uniq_now} / {args.target} "
        f"| Clean Buyers: {clean_now} | Completed Hashes: {len(completed)} | Pending Queue: {len(queue)}",
        flush=True,
    )

    if args.target > 0 and uniq_now >= args.target:
        print(f"Target {args.target} already reached ({uniq_now})!", flush=True)
        return

    need_header = not os.path.exists(FAST_CSV) or os.path.getsize(FAST_CSV) == 0
    seen_fast_keys = set()
    if not need_header:
        try:
            prev = pd.read_csv(FAST_CSV, usecols=["title", "phone", "address"], dtype=str).fillna("")
            seen_fast_keys = set(zip(prev["title"].str.lower(), prev["phone"], prev["address"].str.lower()))
        except Exception:
            seen_fast_keys = set()

    total_batches = (len(queue) + args.batch_size - 1) // args.batch_size
    for b_idx in range(total_batches):
        batch = queue[b_idx * args.batch_size : (b_idx + 1) * args.batch_size]
        if not wait_for_maps_https():
            print("Network unreachable after retries. Exiting cleanly at checkpoint.", flush=True)
            break

        t0 = time.time()
        batch_rows = []
        batch_ok = 0
        batch_fail = 0
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futs = [pool.submit(fetch_query, q) for q in batch]
            for fut in as_completed(futs):
                _, qid, rows, ok = fut.result()
                if ok:
                    batch_ok += 1
                    fast_completed.add(qid)
                else:
                    batch_fail += 1
                for r in rows:
                    key = (r["title"].lower(), r["phone"], r["address"].lower())
                    if key not in seen_fast_keys:
                        seen_fast_keys.add(key)
                        batch_rows.append(r)

        if batch_rows:
            mode = "w" if need_header else "a"
            enc = "utf-8-sig" if need_header else "utf-8"
            with open(FAST_CSV, mode, newline="", encoding=enc) as cf:
                writer = csv.DictWriter(cf, fieldnames=CSV_HEADERS)
                if need_header:
                    writer.writeheader()
                    need_header = False
                writer.writerows(batch_rows)

        with open(FAST_STATE, "w", encoding="utf-8") as sf:
            json.dump(sorted(fast_completed), sf)

        dt = time.time() - t0
        print(
            f"[FastBatch {b_idx + 1}/{total_batches} | {len(batch)}q] {dt:.1f}s "
            f"| ok={batch_ok} fail={batch_fail} | +{len(batch_rows)} unique raw places",
            flush=True,
        )

        if batch_fail > len(batch) * 0.25:
            print("High transient failure rate in batch — cooling down 30s...", flush=True)
            time.sleep(30)
        else:
            time.sleep(1.5)

        if (b_idx + 1) % args.ingest_every == 0 or b_idx + 1 == total_batches:
            subprocess.run([sys.executable, "-u", os.path.join(SCRIPTS_DIR, "ingest_live_gmaps_leads.py")], check=True)
            uniq_now, clean_now = current_counts()
            free_gb = shutil.disk_usage("C:\\").free / (1024 ** 3)
            print(
                f"CHECKPOINT -> Clean Buyers: {clean_now} | Unique Indian Mobiles: {uniq_now} / {args.target} "
                f"| Free Disk: {free_gb:.2f}GB",
                flush=True,
            )
            if free_gb < 0.25:
                print("LOW DISK (<0.25GB). Pausing safely.", flush=True)
                break
            if args.target > 0 and uniq_now >= args.target:
                print(f"TARGET REACHED! {uniq_now} >= {args.target} unique verified Indian mobile numbers!", flush=True)
                break

    print("\nRunning final website business email extraction & ingest sync...", flush=True)
    subprocess.run([sys.executable, "-u", os.path.join(SCRIPTS_DIR, "extract_emails_from_websites.py")], check=True)
    subprocess.run([sys.executable, "-u", os.path.join(SCRIPTS_DIR, "ingest_live_gmaps_leads.py")], check=True)
    uniq_final, clean_final = current_counts()
    print(f"FINAL -> Clean Buyers: {clean_final} | Unique Indian Mobiles: {uniq_final}", flush=True)


if __name__ == "__main__":
    main()
