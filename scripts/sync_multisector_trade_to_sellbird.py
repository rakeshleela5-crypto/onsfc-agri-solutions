#!/usr/bin/env python3
"""Sync MX-verified 9-track Pure Buyers (India/USA/Canada) & South India Makers into Sellbird."""

from __future__ import annotations

import csv
import datetime
import json
import re
import sqlite3
import uuid
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlparse

ROOT = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
PURE_BUYERS_CSV = ROOT / "data" / "launch_packs" / "ONSFC_MultiSector_Pure_Buyers_India_US_Canada.csv"
MAKERS_CSV = ROOT / "data" / "launch_packs" / "ONSFC_MultiSector_Original_Manufacturers_Supply.csv"

SELLBIRD_DIR = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\sellbird")
SELLBIRD_DB = SELLBIRD_DIR / "data" / "sellbird.db"
EXPORT_CSV = SELLBIRD_DIR / "ONSFC_Sellbird_TradeDeal_Buyers_Makers_MX.csv"

EMAIL_RE = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")
SKIP_LOCAL_PARTS = ("noreply", "no-reply", "donotreply", "unsubscribe", "privacy", "legal", "gdpr", "abuse", "postmaster")
PREFERRED_PREFIXES = ("export", "sales", "procurement", "purchase", "sourcing", "bizdev", "trade", "business", "info", "contact", "admin")
NON_CORP_DOMAINS = {
    "gmail.com", "googlemail.com", "yahoo.com", "yahoo.co.in", "yahoo.in",
    "hotmail.com", "outlook.com", "live.com", "msn.com", "rediffmail.com",
    "icloud.com", "me.com", "aol.com", "proton.me", "protonmail.com",
    "gmx.com", "mail.com", "yandex.com",
    "indiamart.com", "justdial.com", "tradeindia.com", "exportersindia.com",
    "facebook.com", "instagram.com", "linkedin.com", "youtube.com",
    "twitter.com", "x.com", "wa.me", "api.whatsapp.com", "linktr.ee",
}


def pick_primary_email(raw_emails: str) -> str:
    """Choose the highest-priority valid commercial email from a semicolon/comma list."""
    candidates: List[str] = []
    for part in re.split(r"[;,\s]+", str(raw_emails or "").strip()):
        addr = part.strip().strip("<>\"'").lower()
        if not addr or not EMAIL_RE.match(addr):
            continue
        local = addr.split("@", 1)[0]
        if any(tok in local for tok in SKIP_LOCAL_PARTS):
            continue
        candidates.append(addr)
    if not candidates:
        return ""
    for pref in PREFERRED_PREFIXES:
        for c in candidates:
            if c.split("@", 1)[0].startswith(pref):
                return c
    return candidates[0]


def clean_domain(website: str, email: str) -> str:
    host = ""
    if website:
        host = urlparse(website if "://" in website else f"https://{website}").netloc.lower()
        host = host.split(":", 1)[0]
        if host.startswith("www."):
            host = host[4:]
    if not host or host in NON_CORP_DOMAINS:
        email_host = email.split("@", 1)[1].lower() if "@" in email else ""
        host = "" if email_host in NON_CORP_DOMAINS else email_host
    return "" if host in NON_CORP_DOMAINS else host


def infer_timezone(state_region: str) -> str:
    sr = (state_region or "").strip().lower()
    if sr == "usa":
        return "America/New_York"
    if sr == "canada":
        return "America/Toronto"
    return "Asia/Kolkata"


def upsert_company(
    cursor: sqlite3.Cursor,
    name: str,
    domain: str,
    website: str,
    industry: str,
    location: str,
    description: str,
    notes: str,
    phone: str,
    source: str,
    now: str,
) -> Tuple[str, bool]:
    row = cursor.execute("SELECT id FROM companies WHERE lower(name) = lower(?)", (name,)).fetchone()
    if row:
        return row[0], False
    if domain:
        drow = cursor.execute("SELECT id FROM companies WHERE domain != '' AND lower(domain) = lower(?)", (domain,)).fetchone()
        if drow:
            return drow[0], False
    comp_id = f"comp_{uuid.uuid4().hex[:12]}"
    cursor.execute(
        """
        INSERT INTO companies (
            id, name, domain, website, description, industry, location,
            notes, phone, source, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (comp_id, name, domain, website, description[:400], industry[:160], location[:160], notes[:800], phone[:60], source, now, now),
    )
    return comp_id, True


def upsert_prospect(
    cursor: sqlite3.Cursor,
    company_id: str,
    email: str,
    email_status: str,
    phone: str,
    title_role: str,
    company_name: str,
    industry: str,
    personalization_notes: str,
    timezone_str: str,
    source: str,
    now: str,
) -> Tuple[str, bool]:
    row = cursor.execute("SELECT id FROM prospects WHERE lower(email) = lower(?)", (email,)).fetchone()
    if row:
        return row[0], False
    pros_id = f"pros_{uuid.uuid4().hex[:12]}"
    cursor.execute(
        """
        INSERT INTO prospects (
            id, company_id, first_name, last_name, email, email_verified,
            phone, phone_verified, title, department, company, industry,
            status, personalization_notes, email_status, timezone, source,
            created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, 1, ?, ?, ?, ?, ?, ?, 'new', ?, ?, ?, ?, ?, ?)
        """,
        (
            pros_id,
            company_id,
            "Procurement",
            "Director",
            email,
            phone[:60],
            1 if phone else 0,
            title_role[:120],
            "Procurement & EXIM",
            company_name[:180],
            industry[:160],
            personalization_notes[:1000],
            email_status,
            timezone_str,
            source,
            now,
            now,
        ),
    )
    return pros_id, True


def upsert_campaign(
    cursor: sqlite3.Cursor,
    campaign_id: str,
    name: str,
    sequence_steps: List[Dict[str, object]],
    prospect_ids: List[str],
    now: str,
) -> None:
    existing = cursor.execute("SELECT prospect_ids_json FROM campaigns WHERE id = ?", (campaign_id,)).fetchone()
    merged_ids = list(dict.fromkeys((json.loads(existing[0]) if existing and existing[0] else []) + prospect_ids))
    if existing:
        cursor.execute(
            "UPDATE campaigns SET name = ?, sequence_json = ?, prospect_ids_json = ? WHERE id = ?",
            (name, json.dumps(sequence_steps, ensure_ascii=False), json.dumps(merged_ids), campaign_id),
        )
    else:
        cursor.execute(
            """
            INSERT INTO campaigns (id, name, channel, sequence_json, prospect_ids_json, status, created_at)
            VALUES (?, ?, 'email', ?, ?, 'draft', ?)
            """,
            (campaign_id, name, json.dumps(sequence_steps, ensure_ascii=False), json.dumps(merged_ids), now),
        )


def ingest_pack(
    cursor: sqlite3.Cursor,
    csv_path: Path,
    role: str,
    source_tag: str,
    now: str,
    exported_rows: List[Dict[str, str]],
) -> Dict[str, object]:
    stats: Dict[str, object] = {
        "rows_scanned": 0,
        "usable_email_rows": 0,
        "new_companies": 0,
        "new_prospects": 0,
        "prospect_ids": [],
    }
    if not csv_path.exists():
        raise FileNotFoundError(f"Missing CSV pack: {csv_path}")

    with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            stats["rows_scanned"] = int(stats["rows_scanned"]) + 1
            mx = (row.get("mx_status") or "").strip().lower()
            if mx not in ("mx_valid", "a_only"):
                continue
            email = pick_primary_email(row.get("email_clean", ""))
            if not email:
                continue
            stats["usable_email_rows"] = int(stats["usable_email_rows"]) + 1

            company_name = (row.get("title") or "").strip()
            if not company_name:
                continue
            category = (row.get("category") or "").strip()
            website = (row.get("website") or "").strip()
            state_region = (row.get("state_region") or "").strip()
            phone = (row.get("whatsapp_e164") or row.get("phone") or row.get("mobile_10_digit") or "").strip()
            address = (row.get("address") or "").strip()
            hero = (row.get("suggested_hero_commodities") or "").strip()
            track = (row.get("buyer_track") or row.get("maker_track") or "").strip()
            market_or_tier = (row.get("buyer_market") or row.get("maker_tier") or "").strip()
            matched_counterpart = (row.get("matched_south_india_makers") or row.get("matched_export_buyers") or "").strip()

            domain = clean_domain(website, email)
            notes = f"{track} | {market_or_tier} | Commodities: {hero} | Counterparts: {matched_counterpart} | Address: {address}"
            comp_id, comp_created = upsert_company(
                cursor,
                name=company_name,
                domain=domain,
                website=website,
                industry=category or track,
                location=f"{state_region} — {address}".strip(" —"),
                description=hero or track,
                notes=notes,
                phone=phone,
                source=source_tag,
                now=now,
            )
            if comp_created:
                stats["new_companies"] = int(stats["new_companies"]) + 1

            email_status = "verified" if mx == "mx_valid" else "risky"
            title_role = "Head of Buying & EXIM Imports" if role == "buyer" else "Plant Director / Export Manufacturing Lead"
            p_notes = f"[{market_or_tier}] {track}. Sourcing/Supply focus: {hero}. Paired hubs: {matched_counterpart}."
            pros_id, pros_created = upsert_prospect(
                cursor,
                company_id=comp_id,
                email=email,
                email_status=email_status,
                phone=phone,
                title_role=title_role,
                company_name=company_name,
                industry=category or track,
                personalization_notes=p_notes,
                timezone_str=infer_timezone(state_region),
                source=source_tag,
                now=now,
            )
            if pros_created:
                stats["new_prospects"] = int(stats["new_prospects"]) + 1
            stats["prospect_ids"].append(pros_id)  # type: ignore[attr-defined]
            exported_rows.append(
                {
                    "role": role,
                    "market_or_tier": market_or_tier,
                    "track": track,
                    "state_region": state_region,
                    "company_name": company_name,
                    "email": email,
                    "email_status": email_status,
                    "phone": phone,
                    "website": website,
                    "commodities": hero,
                }
            )
    return stats


def main() -> None:
    if not SELLBIRD_DB.exists():
        raise FileNotFoundError(f"Sellbird SQLite database not found: {SELLBIRD_DB}")

    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    exported_rows: List[Dict[str, str]] = []

    conn = sqlite3.connect(str(SELLBIRD_DB))
    try:
        cursor = conn.cursor()
        buyer_stats = ingest_pack(
            cursor,
            PURE_BUYERS_CSV,
            role="buyer",
            source_tag="ONSFC_MultiSector_PureBuyers_2026",
            now=now,
            exported_rows=exported_rows,
        )
        maker_stats = ingest_pack(
            cursor,
            MAKERS_CSV,
            role="maker",
            source_tag="ONSFC_SouthIndia_Makers_2026",
            now=now,
            exported_rows=exported_rows,
        )

        buyer_sequence = [
            {
                "step": 1,
                "delay_days": 0,
                "subject": "Direct South India Manufacturer Consolidation (0% Canada CEPA / US Trade Deal) — ONSFC",
                "body": "Hello Procurement Team — ONSFC consolidates factory-direct shipments across 5,794 verified South India original manufacturers (Tiruppur/Bengaluru Apparel, Ambur Leather, Peenya EV/Aero/Machinery, Hyderabad Pharma, Coastal Seafood & Gems) for US, Canada & India buying houses. Happy to share FOB/CIF factory quotes for your active SKUs.",
            },
            {
                "step": 2,
                "delay_days": 4,
                "subject": "Re: Factory Quote & Sample Dispatch Window — South India Direct",
                "body": "Following up briefly — let us know which product specs or target landed pricing your sourcing desk is evaluating this month so our South India plant leads can prepare matched samples.",
            },
        ]
        maker_sequence = [
            {
                "step": 1,
                "delay_days": 0,
                "subject": "Verified India, USA & Canada Export Buyer Orders for Your Manufacturing Unit — ONSFC",
                "body": "Namaskaram — ONSFC is empaneling verified South India original manufacturers across Karnataka, Tamil Nadu, Telangana, Andhra Pradesh & Kerala to fulfill recurring orders from 6,856 India buying houses plus US ($500B deal) & Canada (0% CEPA duty) importers. Reply with your monthly capacity & product catalog to receive buyer RFQs.",
            },
            {
                "step": 2,
                "delay_days": 4,
                "subject": "Re: Export Order Aggregation via ONSFC South India Desk",
                "body": "Quick follow-up — we handle consolidated EXIM forwarding, buyer verification, and merchant-export settlement so your factory focuses 100% on production.",
            },
        ]

        upsert_campaign(
            cursor,
            "camp_onsfc_multisector_pure_buyers",
            "ONSFC 9-Track Trade Deal Pure Buyers (India + USA + Canada)",
            buyer_sequence,
            buyer_stats["prospect_ids"],  # type: ignore[arg-type]
            now,
        )
        upsert_campaign(
            cursor,
            "camp_onsfc_southindia_original_makers",
            "ONSFC 9-Track South India Original Manufacturers Empanelment",
            maker_sequence,
            maker_stats["prospect_ids"],  # type: ignore[arg-type]
            now,
        )
        conn.commit()
    finally:
        conn.close()

    with EXPORT_CSV.open("w", encoding="utf-8-sig", newline="") as fh:
        fieldnames = ["role", "market_or_tier", "track", "state_region", "company_name", "email", "email_status", "phone", "website", "commodities"]
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(exported_rows)

    print(
        json.dumps(
            {
                "pure_buyers": {k: v for k, v in buyer_stats.items() if k != "prospect_ids"},
                "pure_buyers_campaign_prospects": len(buyer_stats["prospect_ids"]),
                "south_india_makers": {k: v for k, v in maker_stats.items() if k != "prospect_ids"},
                "makers_campaign_prospects": len(maker_stats["prospect_ids"]),
                "export_csv": str(EXPORT_CSV),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
