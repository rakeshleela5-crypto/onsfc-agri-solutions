#!/usr/bin/env python3
"""Sync MX-verified Tracks 10-15 Original Makers & Pure Buyers (India/USA/Canada) into Sellbird."""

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
    infer_timezone,
    pick_primary_email,
    upsert_campaign,
    upsert_company,
    upsert_prospect,
)

MAKERS_CSV = ROOT / "data" / "launch_packs" / "ONSFC_Tracks10_15_Original_Makers.csv"
BUYERS_CSV = ROOT / "data" / "launch_packs" / "ONSFC_Tracks10_15_Pure_Buyers_India_US_Canada.csv"
EXPORT_CSV = SELLBIRD_DB.parent.parent / "ONSFC_Sellbird_Tracks10_15_MX.csv"


def sync_pack(cursor: sqlite3.Cursor, csv_path: Path, role: str, source_tag: str, now: str, exported: List[Dict[str, str]]) -> Dict[str, object]:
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
            market = (row.get("buyer_market") or "").strip()
            phone = (row.get("whatsapp_e164") or row.get("phone") or "").strip()
            addr = (row.get("address") or "").strip()
            track = (row.get("trade_track") or "").strip()
            sku = (row.get("suggested_hero_commodities") or "").strip()

            cid, c_new = upsert_company(
                cursor,
                name=name,
                domain=clean_domain(website, em),
                website=website,
                industry=row.get("category") or track,
                location=f"{state} — {addr}".strip(" —"),
                description=sku,
                notes=f"{track} | {market} | {sku} | Address: {addr}",
                phone=phone,
                source=source_tag,
                now=now,
            )
            if c_new:
                stats["new_companies"] = int(stats["new_companies"]) + 1

            email_status = "verified" if mx == "mx_valid" else "risky"
            title_role = "Head of Buying & EXIM Imports" if role == "buyer" else "Plant Director / Export Manufacturing Lead"
            pid, p_new = upsert_prospect(
                cursor,
                company_id=cid,
                email=em,
                email_status=email_status,
                phone=phone,
                title_role=title_role,
                company_name=name,
                industry=row.get("category") or track,
                personalization_notes=f"[{market}] {track}. Trade focus: {sku}.",
                timezone_str=infer_timezone(state),
                source=source_tag,
                now=now,
            )
            if p_new:
                stats["new_prospects"] = int(stats["new_prospects"]) + 1
            stats["ids"].append(pid)  # type: ignore[attr-defined]
            exported.append({
                "role": role,
                "market": market,
                "track": track,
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
        b_s = sync_pack(cur, BUYERS_CSV, "buyer", "ONSFC_Tracks10_15_Buyers_2026", now, exported)
        m_s = sync_pack(cur, MAKERS_CSV, "maker", "ONSFC_Tracks10_15_Makers_2026", now, exported)

        upsert_campaign(
            cur,
            "camp_onsfc_tracks10_15_buyers",
            "ONSFC Tracks 10-15 Ceramics, Granite, Chemicals, Castings & Extracts Buyers",
            [
                {
                    "step": 1,
                    "delay_days": 0,
                    "subject": "Factory-Direct Indian Exports: Ceramics, Granite, Chemicals, Packaging & Hardware — ONSFC",
                    "body": "Hello Procurement Team — ONSFC consolidates factory-direct container shipments across India's newly tariff-advantaged Canada CEPA (0%) & US Trade Deal verticals (Ceramics/Tiles, Natural Granite/Quartz, Specialty Chemicals/Dyes, Foundries/SS Kitchenware, FIBC Packaging & Herbal Extracts). Happy to quote FOB/CIF specs.",
                },
            ],
            b_s["ids"],  # type: ignore[arg-type]
            now,
        )
        upsert_campaign(
            cur,
            "camp_onsfc_tracks10_15_makers",
            "ONSFC Tracks 10-15 Indian Original Makers Procurement Empanelment",
            [
                {
                    "step": 1,
                    "delay_days": 0,
                    "subject": "Direct US & Canada Buyer Orders for Ceramics, Granite, Chemicals, Castings & Packaging — ONSFC",
                    "body": "Namaskaram — ONSFC is empaneling factory-direct Indian manufacturers in Ceramics, Granite/Quartz, Chemicals, FIBC Plastics, Foundry Castings/SS Kitchenware & Herbal Extracts for US & Canada CEPA 0% tariff buyers. Reply with OEM catalog & capacity.",
                },
            ],
            m_s["ids"],  # type: ignore[arg-type]
            now,
        )
        conn.commit()
    finally:
        conn.close()

    with EXPORT_CSV.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["role", "market", "track", "state_region", "company_name", "email", "email_status", "phone", "sku"])
        w.writeheader()
        w.writerows(exported)

    print(
        json.dumps(
            {
                "tracks10_15_buyers_email": {k: v for k, v in b_s.items() if k != "ids"},
                "tracks10_15_makers_email": {k: v for k, v in m_s.items() if k != "ids"},
                "export_csv": str(EXPORT_CSV),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
