#!/usr/bin/env python3
"""Sync MX-verified 4-State Rice Mills & Rice Husk Destination Buyers into Sellbird."""

from __future__ import annotations

import csv
import datetime
import json
import sqlite3
from pathlib import Path
from typing import Dict, List

import sys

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

MILLS_CSV = ROOT / "data" / "supply" / "ONSFC_Rice_Mills_Husk_Supply_4State.csv"
BUYERS_CSV = ROOT / "data" / "launch_packs" / "ONSFC_Rice_Husk_Destination_Buyers_4State.csv"
EXPORT_CSV = SELLBIRD_DB.parent.parent / "ONSFC_Sellbird_RiceHusk_Mills_Buyers_MX.csv"


def sync_csv(cursor: sqlite3.Cursor, csv_path: Path, role: str, source_tag: str, now: str, exported: List[Dict[str, str]]) -> Dict[str, object]:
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
            segment = (row.get("milling_belt") or row.get("husk_buyer_tier") or "").strip()
            sku = (row.get("suggested_sku_byproducts") or row.get("suggested_sku_needed") or "").strip()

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
            title_role = "Rice Mill Proprietor / Dispatch Manager" if role == "rice_mill" else "Boiler / Fuel Procurement Manager"
            p_notes = f"[{state}] {segment}. Target Rice Husk SKU: {sku}."
            pid, p_new = upsert_prospect(
                cursor,
                company_id=cid,
                email=em,
                email_status=email_status,
                phone=phone,
                title_role=title_role,
                company_name=name,
                industry=segment,
                personalization_notes=p_notes,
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
        mills_s = sync_csv(cur, MILLS_CSV, "rice_mill", "ONSFC_RiceMills_Husk_2026", now, exported)
        buyers_s = sync_csv(cur, BUYERS_CSV, "husk_buyer", "ONSFC_RiceHusk_Buyers_2026", now, exported)

        upsert_campaign(
            cur,
            "camp_onsfc_rice_mills_husk_supply",
            "ONSFC 4-State Rice Mills — Daily Rice Husk & Bran Lorry Lifting",
            [
                {
                    "step": 1,
                    "delay_days": 0,
                    "subject": "Daily Lorry Lifting of Raw & Boiled Rice Husk (Ex-Mill Spot Payment) — ONSFC",
                    "body": "Namaskaram — ONSFC Agri Logistics lifts daily 10-30 MT tipper/truck loads of Rice Husk (Chhilka), Rice Husk Ash & Rice Bran directly from rice mills across AP, Telangana, Karnataka & Tamil Nadu with weighbridge calibration & spot payment. What is today's ex-mill rate per MT?",
                },
                {
                    "step": 2,
                    "delay_days": 3,
                    "subject": "Re: Standing Rice Husk Lifting Schedule — ONSFC Fleet",
                    "body": "Following up briefly — we have industrial biomass, paper & brick buyers ready near your milling belt for recurring weekly lifting.",
                },
            ],
            mills_s["ids"],  # type: ignore[arg-type]
            now,
        )
        upsert_campaign(
            cur,
            "camp_onsfc_rice_husk_destination_buyers",
            "ONSFC 4-State Industrial Rice Husk & 90mm Briquette Fuel Supply",
            [
                {
                    "step": 1,
                    "delay_days": 0,
                    "subject": "Mill-Direct Dry Rice Husk & 90mm Biomass Briquettes (10-30 MT FOR Delivery) — ONSFC",
                    "body": "Namaskaram — ONSFC supplies low-moisture bulk Rice Husk, Biomass Pellets & Briquettes directly from major AP, Telangana, Karnataka & Tamil Nadu Rice Mills straight to your boiler/plant at mill-direct FOR rates. May we send today's delivered quote for your district?",
                },
                {
                    "step": 2,
                    "delay_days": 3,
                    "subject": "Re: Rice Husk Boiler Fuel Trial Load — ONSFC",
                    "body": "Quick follow-up — let us know your weekly MT requirement & target FOR rate so we schedule a trial tipper from our nearest rice milling belt.",
                },
            ],
            buyers_s["ids"],  # type: ignore[arg-type]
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
                "rice_mills_email": {k: v for k, v in mills_s.items() if k != "ids"},
                "husk_buyers_email": {k: v for k, v in buyers_s.items() if k != "ids"},
                "export_csv": str(EXPORT_CSV),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
