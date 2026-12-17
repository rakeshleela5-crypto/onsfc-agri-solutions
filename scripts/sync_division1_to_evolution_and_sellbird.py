#!/usr/bin/env python3
"""
ONSFC Division 1 Full Sync — Core Dry Agri & Institutional Food Pool (`live_verified_leads`, 231,285 rows)
to Evolution API (4 Group Mobile Packs) + Sellbird CRM (MX-verified email campaigns).

Exports lean UTF-8-BOM CSV packs well under GitHub's 100 MB limit:
- data/launch_packs/ONSFC_Div1_GroupA_Wholesalers_Kirana_Mobile_Only.csv
- data/launch_packs/ONSFC_Div1_GroupB_Hostels_Hotels_Caterers_Mobile_Only.csv
- data/launch_packs/ONSFC_Div1_GroupC_Mills_Snacks_Bakeries_Mobile_Only.csv
- data/launch_packs/ONSFC_Div1_GroupD_Feed_Hatchery_Biomass_Mobile_Only.csv
- data/launch_packs/ONSFC_Div1_Core_AllGroups_MX_Emails.csv

Syncs all DNS-MX verified Division 1 buyers into `sellbird/data/sellbird.db` across 4 Group campaigns:
- camp_onsfc_div1_group_a_wholesalers
- camp_onsfc_div1_group_b_hostels_hotels
- camp_onsfc_div1_group_c_mills_bakeries
- camp_onsfc_div1_group_d_feed_biomass
"""

from __future__ import annotations

import contextlib
import csv
import datetime
import json
import os
import re
import sqlite3
import sys
import uuid
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd

ROOT = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
SCRIPTS_DIR = ROOT / "scripts"
DATA_DIR = ROOT / "data"
LAUNCH_DIR = DATA_DIR / "launch_packs"
DB_PATH = DATA_DIR / "onsfc_database.db"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import prepare_multilingual_launch_kit as pml  # noqa: E402
from sync_multisector_trade_to_sellbird import (  # noqa: E402
    SELLBIRD_DB,
    clean_domain,
    pick_primary_email,
    upsert_campaign,
)

MOB_10_RE = re.compile(r"^[6-9]\d{9}$")
WET_NOISE_RE = re.compile(r"fruits and vegetables|fish\s*market|meat\s*shop|butcher|fisheries|fishries", re.IGNORECASE)

GROUP_SPECS = [
    (
        "Group A:",
        "group_a",
        LAUNCH_DIR / "ONSFC_Div1_GroupA_Wholesalers_Kirana_Mobile_Only.csv",
        "camp_onsfc_div1_group_a_wholesalers",
        "ONSFC Div 1 — Group A: Rice, Dal, Grain, Spice & Kirana Wholesalers",
        "Direct Farm-Origin Aged Sona Masoori Rice, Toor Dal & Cold-Pressed Groundnut Oil (Gooty NH-44)",
        "Namaskaram — ONSFC aggregates Aged Sona Masoori Rice (1:2.8 yield), Sortex Toor/Urad/Bengal Gram Dal, Bold Groundnut Kernels & Chilies directly from 5,000+ Gooty Mandal dryland farmers (<8.5% moisture, GST billed). Reply with weekly requirement for 25kg trial bag or today's EXW/FOR rate sheet.",
    ),
    (
        "Group B:",
        "group_b",
        LAUNCH_DIR / "ONSFC_Div1_GroupB_Hostels_Hotels_Caterers_Mobile_Only.csv",
        "camp_onsfc_div1_group_b_hostels_hotels",
        "ONSFC Div 1 — Group B: Hostels, Messes, Schools, Hotels & Caterers",
        "Zero-Stone Pneumatically Cleaned Aged Sona Masoori (1:2.8 Yield) & Bulk Dal for Kitchens",
        "Namaskaram — Supplying hostels, college messes, hospitals, temples & wedding caterers across South India directly from our Gooty 1-acre pneumatic de-stoning facility. 12-month Aged Sona Masoori, Unpolished Toor Dal & Pure Groundnut Oil at 8–12% below mandi wholesale. Reply for a 25kg/50kg trial lot!",
    ),
    (
        "Group C:",
        "group_c",
        LAUNCH_DIR / "ONSFC_Div1_GroupC_Mills_Snacks_Bakeries_Mobile_Only.csv",
        "camp_onsfc_div1_group_c_mills_bakeries",
        "ONSFC Div 1 — Group C: Rice/Dal/Oil/Spice Mills, Snacks & Bakeries",
        "Direct Farm-Gate Raw Pulses, Bold Groundnuts, Broken Rice & Dry Feedstock Lots",
        "Namaskaram — ONSFC supplies machine-graded Raw Groundnut Kernels, Chana, Broken Rice, Millets & Dry Spices straight from AP/Karnataka/Telangana dryland farmer belts with digital weighbridge receipts and Net-15 industrial scheduling. Share active buying specs!",
    ),
    (
        "Group D:",
        "group_d",
        LAUNCH_DIR / "ONSFC_Div1_GroupD_Feed_Hatchery_Biomass_Mobile_Only.csv",
        "camp_onsfc_div1_group_d_feed_biomass",
        "ONSFC Div 1 — Group D: Poultry/Cattle Feed, Hatcheries & Biomass Plants",
        "Bulk Yellow Maize, Broken Rice, Groundnut DOC/Haulms & Rice Husk Fuel Supply",
        "Namaskaram — ONSFC supplies moisture-tested Dry Yellow Maize, Broken Rice, Groundnut Haulms, Cottonseed/Groundnut DOC 45%, and Daily Rice Husk loads directly from Gooty & 4-state milling corridors. Share today's MT target rate!",
    ),
]

OUT_MX_CSV = LAUNCH_DIR / "ONSFC_Div1_Core_AllGroups_MX_Emails.csv"
OUT_SELLBIRD_EXPORT = SELLBIRD_DB.parent.parent / "ONSFC_Sellbird_Division1_Core_MX.csv"


def normalize_mobile(raw_mob: str, raw_phone: str) -> str:
    for cand in (raw_mob, raw_phone):
        d = re.sub(r"\D", "", str(cand or ""))
        if len(d) == 12 and d.startswith("91"):
            d = d[2:]
        elif len(d) == 11 and d.startswith("0"):
            d = d[1:]
        elif len(d) > 10 and d.startswith("91"):
            d = d[-10:]
        if MOB_10_RE.match(d):
            return d
    return ""


def make_bilingual_msg(lang: str, title: str, crops: str) -> str:
    clean_name = re.sub(r"\s+", " ", str(title or "").strip())[:36]
    short_crops = ", ".join([c.strip() for c in crops.split(",")[:4]])
    if "Kannada" in lang:
        return (
            f"ನಮಸ್ಕಾರ {clean_name} ಸರ್! ONSFC Agri (Gooty NH-44) - "
            f"ರೈತರಿಂದ ನೇರ {short_crops} (Sortex, <8.5% ತೇವಾಂಶ) ಹೋಲ್‌ಸೇಲ್ ದರದಲ್ಲಿ. "
            f"25kg ಟ್ರಯಲ್ ಬ್ಯಾಗ್ / ಇಂದಿನ ರೇಟ್ ಕಳುಹಿಸಬೇಕೇ?"
        )
    if "Tamil" in lang:
        return (
            f"வணக்கம் சார் {clean_name}! ONSFC Agri (Gooty NH-44) - "
            f"விவசாயிகளிடமிருந்து நேரடியாக {short_crops} (Sortex, <8.5% ஈரம்) மொத்த விலையில். "
            f"25kg சாம்பிள் / இன்றைய விலை அனுப்பலாமா?"
        )
    if "Telugu" in lang:
        return (
            f"నమస్కారం {clean_name} గారు! ONSFC Agri (Gooty NH-44) - "
            f"రైతుల నుండి నేరుగా {short_crops} (Sortex, <8.5% తేమ) హోల్‌సేల్ ధరలకు. "
            f"25kg ట్రయల్ బ్యాగ్ / ఈరోజు రేట్ వాట్సాప్ చేయమంటారా?"
        )
    return (
        f"Namaskaram {clean_name}! ONSFC Agri (Gooty NH-44) supplies direct farm-origin "
        f"{short_crops} (0% stones Sortex, <8.5% moisture, GST billed). "
        f"May we send a 25kg trial bag or today's EXW/FOR rate card?"
    )


def fast_sellbird_sync(mx_df: pd.DataFrame) -> Dict[str, object]:
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect(str(SELLBIRD_DB))
    summary: Dict[str, object] = {}
    exported_rows: List[Dict[str, str]] = []

    try:
        cur = conn.cursor()
        # Load lookup dicts in memory so upserting ~10k+ records runs in <1 second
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

        group_ids: Dict[str, List[str]] = {g[1]: [] for g in GROUP_SPECS}
        group_stats: Dict[str, Dict[str, int]] = {
            g[1]: {"mx_rows": 0, "new_companies": 0, "new_prospects": 0} for g in GROUP_SPECS
        }

        for _, row in mx_df.iterrows():
            em = pick_primary_email(row["email_clean"])
            if not em:
                continue
            grp_full = row["onsfc_buyer_group"]
            spec = next((g for g in GROUP_SPECS if grp_full.startswith(g[0])), GROUP_SPECS[0])
            gkey = spec[1]
            tag = f"ONSFC_DIV1_{gkey.upper()}"

            name = row["title"].strip()
            if not name:
                continue
            mx_st = row["mx_status"]
            em_status = "verified" if mx_st == "mx_valid" else "risky"
            state = row["state_region"]
            addr = row["address"]
            cat = row["category"]
            website = row["website"]
            phone = row["whatsapp_e164"] or row["mobile_10_digit"] or row["phone"]
            hero = row["suggested_hero_commodities"]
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
                        cid,
                        name[:180],
                        domain[:120],
                        website[:240],
                        hero[:400],
                        (cat or grp_full)[:160],
                        f"{state} — {addr}"[:160],
                        f"{grp_full} | Commodities: {hero} | {addr}"[:800],
                        phone[:60],
                        tag,
                        now,
                        now,
                    ),
                )
                comp_by_name[name.lower()] = cid
                if domain:
                    comp_by_domain[domain.lower()] = cid
                group_stats[gkey]["new_companies"] += 1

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
                        pid,
                        cid,
                        "Procurement",
                        "Manager",
                        em,
                        phone[:60],
                        1 if phone else 0,
                        "Procurement & Purchase Head",
                        "Procurement",
                        name[:180],
                        (cat or grp_full)[:160],
                        f"[{state}] {grp_full}. Hero lots: {hero}"[:1000],
                        em_status,
                        "Asia/Kolkata",
                        tag,
                        now,
                        now,
                    ),
                )
                pros_by_email[em.lower()] = pid
                group_stats[gkey]["new_prospects"] += 1

            group_stats[gkey]["mx_rows"] += 1
            group_ids[gkey].append(pid)
            exported_rows.append({
                "group_key": gkey,
                "onsfc_buyer_group": grp_full,
                "state_region": state,
                "company_name": name,
                "category": cat,
                "email": em,
                "email_status": em_status,
                "phone": phone,
                "suggested_hero_commodities": hero,
            })

        for _, gkey, _, camp_id, camp_name, subj, body in GROUP_SPECS:
            upsert_campaign(
                cur,
                camp_id,
                camp_name,
                [{"step": 1, "delay_days": 0, "subject": subj, "body": body}],
                list(dict.fromkeys(group_ids[gkey])),
                now,
            )

        conn.commit()
        summary["groups"] = group_stats
        summary["total_prospects_in_sellbird"] = cur.execute("SELECT COUNT(*) FROM prospects").fetchone()[0]
        summary["total_companies_in_sellbird"] = cur.execute("SELECT COUNT(*) FROM companies").fetchone()[0]
        summary["total_campaigns_in_sellbird"] = cur.execute("SELECT COUNT(*) FROM campaigns").fetchone()[0]
    finally:
        conn.close()

    with OUT_SELLBIRD_EXPORT.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(
            fh,
            fieldnames=[
                "group_key",
                "onsfc_buyer_group",
                "state_region",
                "company_name",
                "category",
                "email",
                "email_status",
                "phone",
                "suggested_hero_commodities",
            ],
        )
        w.writeheader()
        w.writerows(exported_rows)

    summary["sellbird_export_csv"] = str(OUT_SELLBIRD_EXPORT)
    return summary


def main() -> None:
    LAUNCH_DIR.mkdir(parents=True, exist_ok=True)
    with contextlib.closing(sqlite3.connect(str(DB_PATH))) as conn:
        df = pd.read_sql_query(
            """
            SELECT title, category, onsfc_buyer_group, mobile_10_digit, whatsapp_e164,
                   phone, emails, website, address, review_rating, review_count
            FROM live_verified_leads
            """,
            conn,
        ).fillna("")

    print(f"Loaded Division 1 Core Pool (`live_verified_leads`): {len(df):,} rows", flush=True)

    # Filter clear wet-retail category noise while preserving Group D dry poultry/dairy feed buyers
    is_group_d = df["onsfc_buyer_group"].str.startswith("Group D:")
    cat_title = (df["title"] + " " + df["category"]).str.lower()
    wet_mask = (~is_group_d) & cat_title.str.contains(WET_NOISE_RE)
    df = df[~wet_mask].copy()
    print(f"After filtering wet-retail noise ({wet_mask.sum()} rows): {len(df):,} dry/institutional buyers", flush=True)

    # Geo/language & normalized mobile
    st_lang = [pml.detect_state_and_language(a) for a in df["address"]]
    df["state_region"] = [x[0] for x in st_lang]
    df["preferred_language"] = [x[1] for x in st_lang]
    df["mobile_10_digit"] = [normalize_mobile(m, p) for m, p in zip(df["mobile_10_digit"], df["phone"])]
    df["whatsapp_e164"] = ["+91" + m if m else "" for m in df["mobile_10_digit"]]
    df["suggested_hero_commodities"] = [
        pml.hero_commodities_for_row(g, "", f"{t} {c}")
        for g, t, c in zip(df["onsfc_buyer_group"], df["title"], df["category"])
    ]

    # 1. Export 4 lean Evolution API Mobile-Only packs (each well under 100 MB)
    evo_stats: Dict[str, Dict[str, object]] = {}
    all_mob_seen = set()
    for prefix, gkey, out_csv, _, _, _, _ in GROUP_SPECS:
        sub = df[df["onsfc_buyer_group"].str.startswith(prefix) & df["mobile_10_digit"].ne("")].copy()
        sub["rev_num"] = pd.to_numeric(sub["review_count"], errors="coerce").fillna(0)
        sub = sub.sort_values(by=["rev_num"], ascending=[False]).drop_duplicates(subset=["mobile_10_digit"]).copy()
        sub["whatsapp_message_bilingual"] = [
            make_bilingual_msg(lg, tit, cr)
            for lg, tit, cr in zip(sub["preferred_language"], sub["title"], sub["suggested_hero_commodities"])
        ]
        cols = [
            "onsfc_buyer_group",
            "state_region",
            "preferred_language",
            "title",
            "category",
            "mobile_10_digit",
            "whatsapp_e164",
            "whatsapp_message_bilingual",
            "suggested_hero_commodities",
            "address",
        ]
        sub[cols].to_csv(out_csv, index=False, encoding="utf-8-sig")
        sz_mb = round(out_csv.stat().st_size / (1024 * 1024), 2)
        all_mob_seen.update(sub["mobile_10_digit"].tolist())
        evo_stats[gkey] = {"rows": int(len(sub)), "size_mb": sz_mb, "file": out_csv.name}
        print(f"  Evolution Pack {gkey}: {len(sub):,} unique +91 mobiles ({sz_mb} MB) -> {out_csv.name}", flush=True)

    # 2. DNS MX verification across all rows with emails
    em_df = df[df["emails"].str.contains("@", na=False)].copy()
    print(f"Resolving DNS MX for {len(em_df):,} Division 1 email rows (reusing _dns_mx_cache.json)...", flush=True)
    _, mx_res = pml.verify_domains_mx(em_df["emails"])
    em_df["email_clean"] = mx_res["mx_verified_emails"].values
    em_df["mx_status"] = mx_res["mx_status"].values
    mx_valid = em_df[em_df["mx_status"].isin(["mx_valid", "a_only"]) & em_df["email_clean"].ne("")].copy()
    mx_valid["rev_num"] = pd.to_numeric(mx_valid["review_count"], errors="coerce").fillna(0)
    mx_valid = mx_valid.sort_values(by=["mx_status", "rev_num"], ascending=[False, False]).copy()

    mx_cols = [
        "onsfc_buyer_group",
        "state_region",
        "preferred_language",
        "title",
        "category",
        "email_clean",
        "mx_status",
        "mobile_10_digit",
        "whatsapp_e164",
        "phone",
        "website",
        "suggested_hero_commodities",
        "address",
    ]
    mx_valid[mx_cols].to_csv(OUT_MX_CSV, index=False, encoding="utf-8-sig")
    print(f"Saved Division 1 MX-Verified CSV: {len(mx_valid):,} rows ({round(OUT_MX_CSV.stat().st_size / (1024*1024), 2)} MB) -> {OUT_MX_CSV.name}", flush=True)

    # 3. Sync MX-verified Division 1 emails into Sellbird CRM
    sb_summary = fast_sellbird_sync(mx_valid)
    result = {
        "total_clean_core_rows": int(len(df)),
        "total_unique_core_mobiles": len(all_mob_seen),
        "evolution_packs": evo_stats,
        "division1_mx_usable_rows": int(len(mx_valid)),
        "sellbird": sb_summary,
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
