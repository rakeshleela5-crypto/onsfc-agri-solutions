#!/usr/bin/env python3
"""Sync MX-verified All-5 Expansion Packs (South Makers, EU/GCC, Byproducts, B2B/CFS) into Sellbird."""

from __future__ import annotations

import csv
import datetime
import json
import sqlite3
import sys
from pathlib import Path
from typing import Dict, List

ROOT = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from sync_multisector_trade_to_sellbird import (  # noqa: E402
    SELLBIRD_DB,
    clean_domain,
    pick_primary_email,
    upsert_campaign,
    upsert_company,
    upsert_prospect,
)

FILES = [
    ("south_makers", ROOT / "data" / "launch_packs" / "ONSFC_SouthIndia_4Core_TradeDeal_Makers_All.csv", "core_maker_vertical", "Asia/Kolkata", "ONSFC_SouthIndia_4Core_Makers_2026"),
    ("eu_gcc", ROOT / "data" / "launch_packs" / "ONSFC_EU_GCC_Direct_Importers.csv", "eu_gcc_sector", "Europe/London", "ONSFC_EU_GCC_Importers_2026"),
    ("byproducts", ROOT / "data" / "launch_packs" / "ONSFC_Byproducts_RHA_DOC_Coir_TKP_Network.csv", "byproduct_track", "Asia/Kolkata", "ONSFC_Byproducts_RHA_DOC_2026"),
    ("b2b_cfs", ROOT / "data" / "launch_packs" / "ONSFC_B2B_FactoryConsumables_CFS_Solar_Directory.csv", "b2b_cfs_solar_segment", "Asia/Kolkata", "ONSFC_B2B_CFS_Solar_2026"),
]
EXPORT_CSV = SELLBIRD_DB.parent.parent / "ONSFC_Sellbird_All5_Global_Expansion_MX.csv"


def tz_for(row: Dict[str, str], default_tz: str) -> str:
    mkt = (row.get("buyer_market") or "").lower()
    if "gcc" in mkt or "uae" in mkt or "saudi" in str(row.get("state_region", "")).lower():
        return "Asia/Dubai"
    return default_tz


def main() -> None:
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    exported: List[Dict[str, str]] = []
    summary: Dict[str, object] = {}

    conn = sqlite3.connect(str(SELLBIRD_DB))
    try:
        cur = conn.cursor()
        camp_ids: Dict[str, List[str]] = {}
        for key, path, col, def_tz, tag in FILES:
            st = {"scanned": 0, "usable": 0, "new_companies": 0, "new_prospects": 0}
            ids: List[str] = []
            with path.open("r", encoding="utf-8-sig", newline="") as fh:
                for row in csv.DictReader(fh):
                    st["scanned"] += 1
                    mx = (row.get("mx_status") or "").strip().lower()
                    if mx not in ("mx_valid", "a_only"):
                        continue
                    em = pick_primary_email(row.get("email_clean", ""))
                    if not em:
                        continue
                    st["usable"] += 1
                    name = (row.get("title") or "").strip()
                    if not name:
                        continue
                    website = (row.get("website") or "").strip()
                    state = (row.get("state_region") or "").strip()
                    phone = (row.get("whatsapp_e164") or row.get("phone") or "").strip()
                    addr = (row.get("address") or "").strip()
                    seg = (row.get(col) or "").strip()

                    cid, c_new = upsert_company(
                        cur, name=name, domain=clean_domain(website, em), website=website,
                        industry=row.get("category") or seg, location=f"{state} — {addr}".strip(" —"),
                        description=seg, notes=f"{seg} | {state} | Address: {addr}", phone=phone, source=tag, now=now,
                    )
                    if c_new:
                        st["new_companies"] += 1
                    email_status = "verified" if mx == "mx_valid" else "risky"
                    role_lbl = "Global Import Procurement Director" if key == "eu_gcc" else "Factory / Commercial Operations Lead"
                    pid, p_new = upsert_prospect(
                        cur, company_id=cid, email=em, email_status=email_status, phone=phone,
                        title_role=role_lbl, company_name=name, industry=row.get("category") or seg,
                        personalization_notes=f"[{state}] {seg}.", timezone_str=tz_for(row, def_tz), source=tag, now=now,
                    )
                    if p_new:
                        st["new_prospects"] += 1
                    ids.append(pid)
                    exported.append({
                        "group": key, "segment": seg, "state_region": state,
                        "company_name": name, "email": em, "email_status": email_status, "phone": phone,
                    })
            camp_ids[key] = ids
            summary[key] = st

        upsert_campaign(
            cur, "camp_onsfc_eu_gcc_importers",
            "ONSFC EU FTA (0% Duty) & GCC Gulf Direct Importers — India Export Desk",
            [{"step": 1, "delay_days": 0, "subject": "Direct Indian Factory Containers (EU FTA / UAE CEPA) — ONSFC India", "body": "Hello Team — ONSFC consolidates direct OEM exports from South India's top Textile, Leather/Footwear, Frozen Seafood, Engineering/Auto & Food/Granite manufacturers at 0% / preferential tariff access. Share active SKUs for FOB/CIF pricing."}],
            camp_ids["eu_gcc"], now,
        )
        upsert_campaign(
            cur, "camp_onsfc_south_4core_makers",
            "ONSFC Whole South India Makers — Textiles, Leather, Marine & Engineering Empanelment",
            [{"step": 1, "delay_days": 0, "subject": "Export Orders from EU, USA & Canada Buyers for Your Factory — ONSFC India", "body": "Namaskaram — ONSFC is booking direct container supply across South India for EU FTA, US & Canada buyers in Textiles, Leather/Footwear, Seafood & Precision Engineering. Reply with monthly capacity & rate sheet."}],
            camp_ids["south_makers"], now,
        )
        upsert_campaign(
            cur, "camp_onsfc_byproducts_b2b_cfs",
            "ONSFC Byproducts (DOC/RHA/Charcoal) & Factory Packaging / CFS / Solar Partners",
            [{"step": 1, "delay_days": 0, "subject": "Bulk Agro-Byproducts, Export Cartons/Pallets & CFS Partnerships — ONSFC", "body": "Namaskaram — ONSFC matches bulk RHA silica, oilseed DOC, coconut shell charcoal, export packaging cartons/pallets, PPE & Port CFS consolidation across South India. Reply to connect with our trade desk."}],
            camp_ids["byproducts"] + camp_ids["b2b_cfs"], now,
        )
        conn.commit()
    finally:
        conn.close()

    with EXPORT_CSV.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["group", "segment", "state_region", "company_name", "email", "email_status", "phone"])
        w.writeheader()
        w.writerows(exported)
    summary["export_csv"] = str(EXPORT_CSV)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
