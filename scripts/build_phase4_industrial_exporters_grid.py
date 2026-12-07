#!/usr/bin/env python3
"""
ONSFC Agri Solutions - Phase 4 Industrial Food Processing, Exporters, Ports, SEZs,
Cold Storage, Distilleries, Aquafeed, Cotton/Textile & Biomass Query Grid Generator.

Generates crisp 2-3 word single-intent Google Maps queries targeting missing high-ticket
B2B destination hubs across Andhra Pradesh, Telangana, Karnataka, Tamil Nadu & Puducherry,
deduplicated against all previously queued and completed queries.
"""

import hashlib
import json
import os

ROOT = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
DATA_DIR = os.path.join(ROOT, "data")
OUT_FILE = os.path.join(DATA_DIR, "master_phase4_industrial_exporters.txt")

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
]

AP_INDUSTRIAL_HUBS = [
    "Visakhapatnam Andhra Pradesh", "Visakhapatnam Port Andhra Pradesh",
    "Autonagar Visakhapatnam", "Parawada Visakhapatnam", "Atchutapuram Visakhapatnam",
    "Anakapalle Andhra Pradesh", "Kakinada Andhra Pradesh", "Kakinada Port Andhra Pradesh",
    "Peddapuram Andhra Pradesh", "Rajahmundry Andhra Pradesh", "Bhimavaram Andhra Pradesh",
    "Tadepalligudem Andhra Pradesh", "Eluru Andhra Pradesh", "Vijayawada Andhra Pradesh",
    "Autonagar Vijayawada", "Guntur Andhra Pradesh", "Guntur Mirchi Yard Andhra Pradesh",
    "Autonagar Guntur", "Mangalagiri Andhra Pradesh", "Tenali Andhra Pradesh",
    "Chilakaluripet Andhra Pradesh", "Piduguralla Andhra Pradesh", "Narasaraopet Andhra Pradesh",
    "Nellore Andhra Pradesh", "Krishnapatnam Port Nellore", "Gudur Andhra Pradesh",
    "Sri City Tada Andhra Pradesh", "Tirupati Andhra Pradesh", "Renigunta Andhra Pradesh",
    "Chittoor Andhra Pradesh", "Kuppam Andhra Pradesh", "Kurnool Andhra Pradesh",
    "Nandyal Andhra Pradesh", "Adoni Andhra Pradesh", "Tadipatri Andhra Pradesh",
    "Anantapur Andhra Pradesh", "Hindupur APIIC Andhra Pradesh", "Penukonda Andhra Pradesh",
    "Kadapa Andhra Pradesh", "Proddatur Andhra Pradesh", "Ongole Andhra Pradesh",
    "Srikakulam Andhra Pradesh", "Vizianagaram Andhra Pradesh",
]

TS_INDUSTRIAL_HUBS = [
    "Hyderabad Telangana", "Begum Bazaar Hyderabad", "Osmangunj Hyderabad",
    "Katedan Industrial Area Hyderabad", "Jeedimetla Industrial Area Hyderabad",
    "Balanagar Hyderabad", "Nacharam Industrial Area Hyderabad",
    "Mallapur Industrial Area Hyderabad", "Cherlapally Industrial Area Hyderabad",
    "Uppal Industrial Area Hyderabad", "Patancheru Telangana",
    "Pashamylaram Telangana", "Medchal Telangana", "Banda Mailaram Telangana",
    "Shamshabad Telangana", "Sanathnagar Hyderabad", "Shadnagar Telangana",
    "Jadcherla Telangana", "Mahbubnagar Telangana", "Warangal Telangana",
    "Enumamula Warangal", "Karimnagar Telangana", "Nizamabad Telangana",
    "Kamareddy Telangana", "Khammam Telangana", "Suryapet Telangana",
    "Miryalaguda Telangana", "Nalgonda Telangana", "Adilabad Telangana",
    "Nirmal Telangana", "Siddipet Telangana", "Mancherial Telangana",
]

KA_INDUSTRIAL_HUBS = [
    "Bengaluru Karnataka", "Peenya Industrial Area Bengaluru", "Yeshwanthpur APMC Bengaluru",
    "Bommasandra Industrial Area Bengaluru", "Jigani Industrial Area Bengaluru",
    "Bidadi Industrial Area Karnataka", "Dabaspet Industrial Area Karnataka",
    "Nelamangala Karnataka", "Whitefield Bengaluru", "Hoskote Karnataka",
    "Narasapura Kolar Karnataka", "Vemagal Kolar Karnataka", "Devanahalli Karnataka",
    "Tumakuru Karnataka", "Vasanthanarasapura Tumakuru", "Mysuru Karnataka",
    "Hebbal Industrial Area Mysuru", "Bandipalya APMC Mysuru", "Nanjangud Karnataka",
    "Mangaluru Karnataka", "Baikampady Mangaluru", "Udupi Karnataka",
    "Hubballi Karnataka", "Tarihal Hubballi", "Dharwad Karnataka",
    "Belagavi Karnataka", "Shiggaon Karnataka", "Byadagi Karnataka",
    "Davanagere Karnataka", "Harihar Karnataka", "Ballari Karnataka",
    "Hospet Karnataka", "Gangavathi Karnataka", "Sindhanur Karnataka",
    "Raichur Karnataka", "Kalaburagi Karnataka", "Bidar Karnataka", "Vijayapura Karnataka",
]

TN_PY_INDUSTRIAL_HUBS = [
    "Chennai Tamil Nadu", "Chennai Port Parrys", "Ambattur Industrial Estate Chennai",
    "Guindy Industrial Estate Chennai", "Sriperumbudur Tamil Nadu", "Oragadam Tamil Nadu",
    "Maraimalai Nagar Tamil Nadu", "Red Hills Chennai", "Gummidipoondi Tamil Nadu",
    "Hosur SIPCOT Tamil Nadu", "Krishnagiri Tamil Nadu", "Dharmapuri Tamil Nadu",
    "Vellore Tamil Nadu", "Ranipet Tamil Nadu", "Coimbatore Tamil Nadu",
    "Kurichi Coimbatore", "Pollachi Tamil Nadu", "Palladam Tamil Nadu",
    "Tiruppur Tamil Nadu", "Erode Tamil Nadu", "Perundurai SIPCOT Erode",
    "Salem Tamil Nadu", "Leigh Bazaar Salem", "Namakkal Tamil Nadu",
    "Tiruchengode Tamil Nadu", "Karur Tamil Nadu", "Tiruchirappalli Tamil Nadu",
    "Thanjavur Tamil Nadu", "Kumbakonam Tamil Nadu", "Madurai Tamil Nadu",
    "Kappalur Madurai", "Dindigul Tamil Nadu", "Virudhunagar Tamil Nadu",
    "Sivakasi Tamil Nadu", "Rajapalayam Tamil Nadu", "Theni Tamil Nadu",
    "Tirunelveli Tamil Nadu", "Thoothukudi Port Tamil Nadu", "Nagercoil Tamil Nadu",
    "Puducherry India",
]

INDUSTRIAL_EXPORTER_TEMPLATES = [
    # 1. Food Processing, Packaged Staples & Agro Manufacturing
    "food processing company in {loc}",
    "food manufacturing company in {loc}",
    "agro food products in {loc}",
    "ready to eat food in {loc}",
    "namkeen snacks manufacturer in {loc}",
    "papad manufacturer in {loc}",
    "vermicelli factory in {loc}",
    "poha mill in {loc}",
    "murmura bhatti in {loc}",
    "besan mill in {loc}",
    "sago factory in {loc}",
    "spice manufacturer in {loc}",
    "oleoresin extraction in {loc}",
    "coffee roaster in {loc}",
    "chikki manufacturer in {loc}",
    # 2. Exporters, EXIM, Ports & Mandi Destination Hubs
    "agro exporter in {loc}",
    "rice exporter in {loc}",
    "spices exporter in {loc}",
    "food products exporter in {loc}",
    "import export company in {loc}",
    "apmc commission agent in {loc}",
    "grain broker in {loc}",
    "cold storage in {loc}",
    "warehouse godown in {loc}",
    # 3. Heavy Agro-Industrial, Feed, Distilleries, Cotton & Biomass
    "oil refinery in {loc}",
    "distillery brewery in {loc}",
    "maize starch in {loc}",
    "aquafeed mill in {loc}",
    "poultry feed manufacturer in {loc}",
    "cattle feed manufacturer in {loc}",
    "cotton ginning mill in {loc}",
    "spinning mill in {loc}",
    "biomass briquette in {loc}",
    "paper mill in {loc}",
    "brick works in {loc}",
    "industrial catering in {loc}",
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
    hubs = interleave(AP_INDUSTRIAL_HUBS, TS_INDUSTRIAL_HUBS, KA_INDUSTRIAL_HUBS, TN_PY_INDUSTRIAL_HUBS)
    queries = []
    # Outer loop = hub (interleaved AP/TS/KA/TN), or template? Hub outer interleaved gives balanced state coverage every batch,
    # Wait: template outer or hub outer? Hub outer hits every hub across all 4 states cleanly; OR template outer ensures
    # Exporters + Food Processing + Distilleries + Cotton + Biomass are hit across ALL 153 hubs right from Batch 1!
    for tmpl in INDUSTRIAL_EXPORTER_TEMPLATES:
        for loc in hubs:
            q = tmpl.format(loc=loc).strip()
            h = query_hash(q)
            if h not in seen:
                seen.add(h)
                queries.append(q)

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(queries) + "\n")

    print(
        f"Generated {len(queries)} non-overlapping Phase 4 queries across {len(hubs)} industrial/port/mandi hubs -> {OUT_FILE}"
    )


if __name__ == "__main__":
    main()
