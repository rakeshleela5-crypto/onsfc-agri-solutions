#!/usr/bin/env python3
"""
ONSFC Agri Solutions - Phase 5 Focused Niche Food Processing, Commodity EXIM,
Coastal AP Aqua/Cashew/Rice, Telangana Agro/Food Parks & Packaging Grid Generator.

Targets the exact specialized industrial & export niches verified thin in audit:
roller flour mills, fried gram/dalia, peanut processing/butter, rice bran/cottonseed/coconut oil,
shrimp/fish/aqua feed, ethanol/distillery/corn & tapioca starch, corrugated box/packaging,
factory canteens/corporate catering, millet/cashew/tamarind/dehydrated processing,
hybrid seed companies, commodity-specific exporters, CFS/ICD customs agents,
cotton pressing/textile sizing, biomass pellets & fly ash bricks.
"""

import hashlib
import json
import os

ROOT = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
DATA_DIR = os.path.join(ROOT, "data")
OUT_FILE = os.path.join(DATA_DIR, "master_phase5_niche_ap_ts_exim.txt")

PRIOR_FILES = [
    "5000_ground_buyers_live_scrape_queries.txt",
    "priority_batch1_live_queries.txt",
    "batch3_feeder_deep_queries.txt",
    "batch4_clean5k_queries.txt",
    "batch5a_mobile_boost.txt",
    "batch5b_mobile_boost.txt",
    "batch6_cross5k_mobiles.txt",
    "batch7a_10k.txt", "batch7b_10k.txt", "batch7c_10k.txt", "batch7d_10k.txt",
    "batch8a_10k.txt", "batch8b_10k.txt",
    "batch9_rayalaseema_cross10k.txt",
    "batch10_metro_cross10k.txt",
    "master_50k_south_india_queries.txt",
    "master_50k_phase2_queries.txt",
    "master_50k_crisp_grid.txt",
    "master_phase4_industrial_exporters.txt",
]

AP_NICHE_HUBS = [
    "Bhimavaram Andhra Pradesh", "Palakollu Andhra Pradesh", "Narasapuram Andhra Pradesh",
    "Amalapuram Andhra Pradesh", "Tadepalligudem Andhra Pradesh", "Tanuku Andhra Pradesh",
    "Nidadavole Andhra Pradesh", "Mandapeta Andhra Pradesh", "Ramachandrapuram Andhra Pradesh",
    "Kakinada Andhra Pradesh", "Peddapuram Andhra Pradesh", "Rajahmundry Andhra Pradesh",
    "Eluru Andhra Pradesh", "Palasa Srikakulam Andhra Pradesh", "Srikakulam Andhra Pradesh",
    "Vizianagaram Andhra Pradesh", "Visakhapatnam Andhra Pradesh", "Anakapalle Andhra Pradesh",
    "Vijayawada Andhra Pradesh", "Gudivada Andhra Pradesh", "Machilipatnam Andhra Pradesh",
    "Guntur Andhra Pradesh", "Tenali Andhra Pradesh", "Chilakaluripet Andhra Pradesh",
    "Ongole Andhra Pradesh", "Nellore Andhra Pradesh", "Gudur Andhra Pradesh",
    "Krishnapatnam Nellore", "Sri City Tada Andhra Pradesh", "Tirupati Andhra Pradesh",
    "Orvakal Kurnool Andhra Pradesh", "Kurnool Andhra Pradesh", "Nandyal Andhra Pradesh",
    "Adoni Andhra Pradesh", "Anantapur Andhra Pradesh", "Hindupur Andhra Pradesh",
    "Tadipatri Andhra Pradesh", "Kadiri Andhra Pradesh", "Kadapa Andhra Pradesh",
    "Proddatur Andhra Pradesh",
]

TS_NICHE_HUBS = [
    "Hyderabad Telangana", "Jeedimetla Hyderabad", "Katedan Hyderabad",
    "Pashamylaram Telangana", "Zaheerabad Telangana", "Jadcherla Telangana",
    "Banda Mailaram Telangana", "Miryalaguda Telangana", "Suryapet Telangana",
    "Kodad Telangana", "Nalgonda Telangana", "Khammam Telangana",
    "Warangal Telangana", "Karimnagar Telangana", "Jagtial Telangana",
    "Nizamabad Telangana", "Bodhan Telangana", "Kamareddy Telangana",
    "Mahbubnagar Telangana", "Adilabad Telangana",
]

KA_NICHE_HUBS = [
    "Bengaluru Karnataka", "Peenya Bengaluru", "Bommasandra Bengaluru",
    "Dabaspet Karnataka", "Bidadi Karnataka", "Yeshwanthpur Bengaluru",
    "Tumakuru Karnataka", "Challakere Karnataka", "Chitradurga Karnataka",
    "Davanagere Karnataka", "Harihar Karnataka", "Shivamogga Karnataka",
    "Hassan Karnataka", "Mandya Karnataka", "Mysuru Karnataka",
    "Mangaluru Karnataka", "Hubballi Karnataka", "Byadagi Karnataka",
    "Shiggaon Karnataka", "Belagavi Karnataka", "Gangavathi Karnataka",
    "Sindhanur Karnataka", "Raichur Karnataka", "Kalaburagi Karnataka",
    "Bidar Karnataka",
]

TN_PY_NICHE_HUBS = [
    "Chennai Tamil Nadu", "Ennore Port Chennai", "Sriperumbudur Tamil Nadu",
    "Hosur Tamil Nadu", "Krishnagiri Tamil Nadu", "Dharmapuri Tamil Nadu",
    "Kangeyam Tamil Nadu", "Vellakoil Tamil Nadu", "Arani Tamil Nadu",
    "Vandavasi Tamil Nadu", "Panruti Tamil Nadu", "Cuddalore Tamil Nadu",
    "Tindivanam Tamil Nadu", "Pollachi Tamil Nadu", "Coimbatore Tamil Nadu",
    "Palladam Tamil Nadu", "Tiruppur Tamil Nadu", "Erode Tamil Nadu",
    "Perundurai Tamil Nadu", "Salem Tamil Nadu", "Namakkal Tamil Nadu",
    "Attur Salem Tamil Nadu", "Kovilpatti Tamil Nadu", "Virudhunagar Tamil Nadu",
    "Madurai Tamil Nadu", "Thanjavur Tamil Nadu", "Kumbakonam Tamil Nadu",
    "Thoothukudi Tamil Nadu", "Puducherry India",
]

PHASE5_TEMPLATES = [
    "roller flour mill in {loc}",
    "fried gram mill in {loc}",
    "dalia besan mill in {loc}",
    "peanut processing in {loc}",
    "peanut butter factory in {loc}",
    "rice bran oil in {loc}",
    "cottonseed oil in {loc}",
    "coconut oil mill in {loc}",
    "shrimp feed in {loc}",
    "fish feed in {loc}",
    "aqua feed in {loc}",
    "ethanol plant in {loc}",
    "grain distillery in {loc}",
    "corn starch in {loc}",
    "tapioca starch in {loc}",
    "corrugated box in {loc}",
    "factory canteen in {loc}",
    "corporate catering in {loc}",
    "millet processing in {loc}",
    "cashew processing in {loc}",
    "tamarind processing in {loc}",
    "dehydrated food in {loc}",
    "seed company in {loc}",
    "chilli exporter in {loc}",
    "grain exporter in {loc}",
    "container freight in {loc}",
    "customs agent in {loc}",
    "cotton pressing in {loc}",
    "textile sizing in {loc}",
    "biomass pellet in {loc}",
    "fly ash brick in {loc}",
]


def query_hash(q: str) -> str:
    return "resume:" + hashlib.sha256(q.encode("utf-8") + b"\x00").hexdigest()


def interleave(*lists):
    res = []
    maxlen = max(len(x) for x in lists)
    for i in range(maxlen):
        for lst in lists:
            if i < len(lst):
                res.append(lst[i])
    return res


def load_seen_hashes() -> set[str]:
    seen = set()
    for fn in PRIOR_FILES:
        p = os.path.join(DATA_DIR, fn)
        if os.path.exists(p):
            with open(p, encoding="utf-8", errors="ignore") as f:
                for line in f:
                    s = line.strip()
                    if s:
                        seen.add(query_hash(s))
    for state_fn in ("onsfc_5000_live_gmaps_verified.csv.resume.json", "_fast_completed_hashes.json"):
        p = os.path.join(DATA_DIR, state_fn)
        if os.path.exists(p):
            try:
                d = json.load(open(p, encoding="utf-8"))
                seen.update(d.get("completed_inputs", []) if isinstance(d, dict) else d)
            except Exception:
                pass
    return seen


def main():
    seen = load_seen_hashes()
    hubs = interleave(AP_NICHE_HUBS, TS_NICHE_HUBS, KA_NICHE_HUBS, TN_PY_NICHE_HUBS)
    queries = []
    for tmpl in PHASE5_TEMPLATES:
        for loc in hubs:
            q = tmpl.format(loc=loc).strip()
            h = query_hash(q)
            if h not in seen:
                seen.add(h)
                queries.append(q)

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(queries) + "\n")

    print(
        f"Generated {len(queries)} Phase 5 niche processing/EXIM queries across {len(hubs)} AP/TS/KA/TN clusters -> {OUT_FILE}"
    )


if __name__ == "__main__":
    main()
