#!/usr/bin/env python3
"""Sync MX-verified Groundnut Haulms Buyers & Origin Supply into Sellbird."""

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

BUYERS_CSV = ROOT / "data" / "launch_packs" / "ONSFC_Groundnut_Haulms_Buyers_All.csv"
SUPPLY_CSV = ROOT / "data" / "supply" / "ONSFC_Groundnut_Haulms_Origin_Supply.csv"
EXPORT_CSV = SELLBIRD_DB.parent.parent / "ONSFC_Sellbird_GroundnutHaulms_MX.csv"


def ingest_file(cursor: sqlite3.Cursor, csv_path: Path, role: str, source_tag: str, now: str, exported: List[Dict[str, str]]) -> Dict[str, object]:
    stats: Dict[str, object] = {"scanned": 0, "usable": 0, "new_companies": 0, "new_prospects": 0, "ids": []}
    with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            stats["scanned"] = int(stats["scanned"]) + 1
            mx = (row.get("mx_status") or "").strip().lower()
            if mx not in ("mx_valid", "a_only"):
                continue
            em = pick_primary_email(row.get("email_clean", ""))
            if not em:
                continue
            stats["usable"] = int(stats["usable"]) + 1
            name = (row.get("title") or "").strip()
            if not name:
                continue
            website = (row.get("website") or "").strip()
            state = (row.get("state_region") or "").strip()
            phone = (row.get("whatsapp_e164") or row.get("phone") or "").strip()
            addr = (row.get("address") or "").strip()
            segment = (row.get("groundnut_haulm_tier") or row.get("haulm_origin_belt") or "").strip()
            sku = (row.get("recommended_haulm_sku") or row.get("procured_byproducts") or "").strip()

            cid, c_new = upsert_company(
                cursor,
                name=name,
                domain=clean_domain(website, em),
                website=website,
                industry=segment,
                location=f"{state} — {addr}".strip(" —"),
                description=sku,
                notes=f"{segment} | {sku} | Address: {addr}",
                phone=phone,
                source=source_tag,
                now=now,
            )
            if c_new:
                stats["new_companies"] = int(stats["new_companies"]) + 1

            email_status = "verified" if mx == "mx_valid" else "risky"
            title_role = "Farm / Feed / Plant Procurement Head" if role == "haulm_buyer" else "Origin Decorticator / FPO Director"
            pid, p_new = upsert_prospect(
                cursor,
                company_id=cid,
                email=em,
                email_status=email_status,
                phone=phone,
                title_role=title_role,
                company_name=name,
                industry=segment,
                personalization_notes=f"[{state}] {segment}. Target Haulm/Shell SKU: {sku}.",
                timezone_str="Asia/Kolkata",
                source=source_tag,
                now=now,
            )
            if p_new:
                stats["new_prospects"] = int(stats["new_prospects"]) + 1
            stats["ids"].append(pid)  # type: ignore[attr-defined]
            exported.append({
                "role": role,
                "segment": segment,
                "state_region": state,
                "company_name": name,
                "email": em,
                "email_status": email_status,
                "phone": phone,
                "sku": sku,
            })
    return stats


def main() -> None:
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    exported: List[Dict[str, str]] = []
    conn = sqlite3.connect(str(SELLBIRD_DB))
    try:
        cur = conn.cursor()
        b_s = ingest_file(cur, BUYERS_CSV, "haulm_buyer", "ONSFC_GroundnutHaulms_Buyers_2026", now, exported)
        s_s = ingest_file(cur, SUPPLY_CSV, "haulm_supply", "ONSFC_GroundnutHaulms_Supply_2026", now, exported)

        upsert_campaign(
            cur,
            "camp_onsfc_groundnut_haulms_buyers",
            "ONSFC Gooty Groundnut Haulms & Bales (Dairy, Goat, Feed, Mushroom, Biofuel)",
            [
                {
                    "step": 1,
                    "delay_days": 0,
                    "subject": "Sun-Dried Baled Groundnut Haulms (<12% Moisture, Zero Aflatoxin) from Gooty — ONSFC",
                    "body": "Namaskaram — ONSFC Gooty Hub (Anantapur Groundnut Bowl) supplies hydraulic-baled & chopped Grade-A sun-dried Groundnut Haulms (<12% moisture) for dairy cattle/goats/feed mills alongside Grade-B haulms & peanut shells for biomass/mushroom compost buyers. Share your weekly tonnage so we send today's delivered FOR rate?",
                },
                {
                    "step": 2,
                    "delay_days": 3,
                    "subject": "Re: Trial Bale / 10-MT Groundnut Haulm Quote — ONSFC Gooty",
                    "body": "Quick follow-up — hydraulic baling at Gooty lowers truck freight significantly across KA, AP, TS & TN routes. Reply with your district for delivered rates.",
                },
            ],
            b_s["ids"],  # type: ignore[arg-type]
            now,
        )
        upsert_campaign(
            cur,
            "camp_onsfc_groundnut_haulms_supply",
            "ONSFC Rayalaseema & Chitradurga Groundnut Haulms & Shells Procurement",
            [
                {
                    "step": 1,
                    "delay_days": 0,
                    "subject": "Bulk Procurement of <12% Sun-Dried Groundnut Haulms & Peanut Shells — ONSFC Gooty",
                    "body": "Namaskaram — ONSFC lifts daily bulk lots of <12% sun-dried Groundnut Haulms and Peanut Decorticator Shells across Rayalaseema, Chitradurga & TN belts on weighbridge calibration & spot settlement. Share today's ex-yard MT pricing?",
                },
            ],
            s_s["ids"],  # type: ignore[arg-type]
            now,
        )
        conn.commit()
    finally:
        conn.close()

    with EXPORT_CSV.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["role", "segment", "state_region", "company_name", "email", "email_status", "phone", "sku"])
        w.writeheader()
        w.writerows(exported)

    print(
        json.dumps(
            {
                "haulms_buyers_email": {k: v for k, v in b_s.items() if k != "ids"},
                "haulms_supply_email": {k: v for k, v in s_s.items() if k != "ids"},
                "export_csv": str(EXPORT_CSV),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
