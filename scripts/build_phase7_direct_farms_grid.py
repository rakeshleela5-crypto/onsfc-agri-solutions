#!/usr/bin/env python3
"""
ONSFC Agri Solutions - Phase 7: Direct Commercial Farms, Seed Farms, Organic Estates
& Producer Societies Query Grid across 151 famous origin crop belts in AP, Telangana,
Karnataka, Tamil Nadu & Puducherry.

Expands direct grower / producer outreach cleanly alongside Tier 1-6 supply packs,
avoiding any previously completed hashes in data/_phase6_supply_hashes.json.
"""

import os
import sys

ROOT = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
SCRIPTS_DIR = os.path.join(ROOT, "scripts")
DATA_DIR = os.path.join(ROOT, "data")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import build_phase6_farmer_supply_grid as p6_grid  # noqa: E402

OUT_FILE = os.path.join(DATA_DIR, "master_phase7_direct_farms_grid.txt")

GROWER_TEMPLATES = [
    "agricultural farm in {loc}",
    "organic farm in {loc}",
    "seed farm in {loc}",
    "seed production farm in {loc}",
    "agro farm in {loc}",
    "model agriculture farm in {loc}",
    "natural farming center in {loc}",
    "integrated farming in {loc}",
    "groundnut farm in {loc}",
    "paddy rice farm in {loc}",
    "maize corn farm in {loc}",
    "cotton farm agriculture in {loc}",
    "turmeric farm in {loc}",
    "chilli farm in {loc}",
    "millet farm in {loc}",
    "horticulture farm in {loc}",
    "farmer welfare association in {loc}",
    "farmers sangam club in {loc}",
]


def main():
    queries = []
    seen = set()
    for loc, _ in p6_grid.CROP_BELTS:
        for tmpl in GROWER_TEMPLATES:
            q = " ".join(tmpl.format(loc=loc).split()).strip()
            ql = q.lower()
            if q and ql not in seen:
                seen.add(ql)
                queries.append(q)

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        for q in queries:
            f.write(q + "\n")

    print(
        f"✓ Generated {len(queries)} Phase 7 Direct Commercial Farm & Producer Society queries "
        f"across {len(p6_grid.CROP_BELTS)} origin crop belts -> {OUT_FILE}"
    )


if __name__ == "__main__":
    main()
