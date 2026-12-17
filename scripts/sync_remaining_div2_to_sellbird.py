#!/usr/bin/env python3
"""
Sync remaining MX-verified Division 2 bilateral Trade Deal Agri/CEPA buyers
(`US-India Agri EXIM`, `India-Canada CEPA Agri`, `CEPA Industrial Boom`)
into Sellbird DB so Sellbird covers 100% of MX-usable buyers across Divisions 1, 2 & 3.
"""

from __future__ import annotations

import csv
import datetime
import json
import sqlite3
import sys
import uuid
from pathlib import Path
from typing import Dict, List

import pandas as pd

ROOT = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
SCRIPTS_DIR = ROOT / "scripts"
LAUNCH_DIR = ROOT / "data" / "launch_packs"
for p in (str(SCRIPTS_DIR),):
    if p not in sys.path:
        sys.path.insert(0, p)

import prepare_multilingual_launch_kit as pml  # noqa: E402
from sync_multisector_trade_to_sellbird import SELLBIRD_DB, clean_domain, pick_primary_email, upsert_campaign  # noqa: E402

EXPORT_CSV = SELLBIRD_DB.parent.parent / "ONSFC_Sellbird_Div2_Bilateral_Extra_MX.csv"

SLICE_SPECS = [
    (
        LAUNCH_DIR / "ONSFC_US_India_TradeDeal_EXIM_Buyers.csv",
        "trade_deal_track",
        "camp_onsfc_us_india_agri_exim_buyers",
        "ONSFC Div 2 — US-India Trade Deal Agri & Food EXIM Buyers",
        "India US Trade Deal sortex spice, rice, nut, and oilseed export lots",
        "Namaskaram. Under expanded US India bilateral food and spice trade channels, ONSFC aggregates Sortex Sona Masoori Rice, Curcumin Turmeric, Sesame, Raw Cashew, Tamarind, and Green Coffee directly from South India origin hubs. Reply if you want current FOB export pricing or sample specs.",
    ),
    (
        LAUNCH_DIR / "ONSFC_India_Canada_CEPA_EXIM_Buyers.csv",
        "canada_cepa_track",
        "camp_onsfc_india_canada_cepa_agri_buyers",
        "ONSFC Div 2 — India-Canada CEPA Agri, Pulses, Seafood & Spice Buyers",
        "Direct South India pulses, Sortex rice, millets, and seafood EXIM lots",
        "Namaskaram. Under India Canada CEPA trade channels, ONSFC consolidates Sortex Sona Masoori Rice, Tropical Pulses, Millets, Turmeric blends, and coastal agro lots for Canadian and Indian export buyers. Reply if you would like current container rate cards.",
    ),
    (
        LAUNCH_DIR / "ONSFC_CEPA_Industrial_Boom_Buyers.csv",
        "cepa_boom_track",
        "camp_onsfc_cepa_industrial_boom_buyers",
        "ONSFC Div 2 — CEPA Industrial Boom Factories, Starch, Packaging & Canteens",
        "Direct industrial maize starch, rice husk steam fuel, and staff mess staples",
        "Namaskaram. ONSFC supplies South India textile mills, packaging plants, and SEZ factories with Sizing Starch Maize, Boiler Biomass Rice Husk briquettes, and 5 AM Staff Hostel Mess rice and dal staples direct from Gooty farms. Reply for bulk factory pricing.",
    ),
]


def main() -> None:
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect(str(SELLBIRD_DB))
    cur = conn.cursor()

    comp_by_name: Dict[str, str] = {
        r[0]: r[1]
        for r in cur.execute("SELECT lower(name), id FROM companies WHERE name IS NOT NULL").fetchall()
    }
    comp_by_domain: Dict[str, str] = {
        r[0]: r[1]
        for r in cur.execute("SELECT lower(domain), id FROM companies WHERE domain IS NOT NULL AND domain != ''").fetchall()
    }
    pros_by_email: Dict[str, str] = {
        r[0]: r[1]
        for r in cur.execute("SELECT lower(email), id FROM prospects WHERE email IS NOT NULL").fetchall()
    }

    summary: Dict[str, object] = {}
    exported: List[Dict[str, str]] = []

    try:
        for csv_path, track_col, camp_id, camp_name, subj, body in SLICE_SPECS:
            df = pd.read_csv(csv_path, dtype=str).fillna("")
            sub = df[df["email_clean"].str.contains("@", na=False)].copy()
            _, mx_res = pml.verify_domains_mx(sub["email_clean"])
            sub["email_verified_mx"] = mx_res["mx_verified_emails"].values
            sub["mx_status"] = mx_res["mx_status"].values
            usable = sub[sub["mx_status"].isin(["mx_valid", "a_only"]) & sub["email_verified_mx"].ne("")].copy()

            st = {"csv_email_rows": int(len(sub)), "mx_usable_rows": int(len(usable)), "new_companies": 0, "new_prospects": 0}
            camp_pids: List[str] = []

            for _, row in usable.iterrows():
                em = pick_primary_email(row["email_verified_mx"])
                if not em:
                    continue
                name = row["title"].strip()
                if not name:
                    continue
                mx_st = row["mx_status"]
                em_status = "verified" if mx_st == "mx_valid" else "risky"
                state = row.get("state_region", "").strip()
                addr = row.get("address", "").strip()
                cat = row.get("category", "").strip()
                website = row.get("website", "").strip()
                phone = (row.get("whatsapp_e164") or row.get("mobile_10_digit") or "").strip()
                track = row.get(track_col, "").strip()
                domain = clean_domain(website, em)

                cid = comp_by_name.get(name.lower()) or (comp_by_domain.get(domain.lower()) if domain else None)
                if not cid:
                    cid = f"comp_{uuid.uuid4().hex[:12]}"
                    cur.execute(
                        """
                        INSERT INTO companies (
                            id, name, domain, website, description, industry, location,
                            notes, phone, source, created_at, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            cid, name[:180], domain[:120], website[:240], track[:400],
                            (cat or track)[:160], f"{state} — {addr}"[:160],
                            f"{track} | {addr}"[:800], phone[:60], camp_id.upper(), now, now,
                        ),
                    )
                    comp_by_name[name.lower()] = cid
                    if domain:
                        comp_by_domain[domain.lower()] = cid
                    st["new_companies"] += 1

                pid = pros_by_email.get(em.lower())
                if not pid:
                    pid = f"pros_{uuid.uuid4().hex[:12]}"
                    cur.execute(
                        """
                        INSERT INTO prospects (
                            id, company_id, first_name, last_name, email, email_verified,
                            phone, phone_verified, title, department, company, industry,
                            status, personalization_notes, email_status, timezone, source,
                            created_at, updated_at
                        ) VALUES (?, ?, ?, ?, ?, 1, ?, ?, ?, ?, ?, ?, 'new', ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            pid, cid, "Procurement", "Director", em, phone[:60], 1 if phone else 0,
                            "EXIM & Procurement Lead", "Trade Desk", name[:180], (cat or track)[:160],
                            f"[{state}] {track}"[:1000], em_status, "Asia/Kolkata", camp_id.upper(), now, now,
                        ),
                    )
                    pros_by_email[em.lower()] = pid
                    st["new_prospects"] += 1

                camp_pids.append(pid)
                exported.append({
                    "campaign_id": camp_id,
                    "track": track,
                    "state_region": state,
                    "company_name": name,
                    "email": em,
                    "email_status": em_status,
                    "phone": phone,
                })

            upsert_campaign(cur, camp_id, camp_name, [{"step": 1, "delay_days": 0, "subject": subj, "body": body}], list(dict.fromkeys(camp_pids)), now)
            summary[camp_id] = st

        conn.commit()
        summary["total_prospects_in_sellbird"] = cur.execute("SELECT COUNT(*) FROM prospects").fetchone()[0]
        summary["total_companies_in_sellbird"] = cur.execute("SELECT COUNT(*) FROM companies").fetchone()[0]
        summary["total_campaigns_in_sellbird"] = cur.execute("SELECT COUNT(*) FROM campaigns").fetchone()[0]
    finally:
        conn.close()

    with EXPORT_CSV.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["campaign_id", "track", "state_region", "company_name", "email", "email_status", "phone"])
        w.writeheader()
        w.writerows(exported)
    summary["export_csv"] = str(EXPORT_CSV)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
