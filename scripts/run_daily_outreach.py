#!/usr/bin/env python3
"""
ONSFC Permanent Rolling Daily Multi-Division Outreach Manager (Divisions 1, 2 & 3).

Designed to run automatically every morning at 09:30 AM IST via Windows Task Scheduler
(`scripts/onsfc_daily_930am.ps1`), or manually via CLI:
  python scripts/run_daily_outreach.py --prepare   # Build fresh Div 1+2+3 WhatsApp/Email/Call queues
  python scripts/run_daily_outreach.py             # Safe dry-run verification
  python scripts/run_daily_outreach.py --live      # Live send today's 50 Sellbird + up to 45 WhatsApp,
                                                   # then auto-stage next morning's fresh batch
"""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import csv
import datetime
import json
import os
import re
import sqlite3
import sys
import urllib.request
import uuid
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd

ROOT = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
SCRIPTS_DIR = ROOT / "scripts"
LAUNCH_DIR = ROOT / "data" / "launch_packs"
LOGS_DIR = ROOT / "data" / "logs"
LOCK_FILE = ROOT / "data" / "_daily_outreach.lock"
SELLBIRD_DIR = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\sellbird")

for p in (str(SCRIPTS_DIR), str(SELLBIRD_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

import send_whatsapp_evolution as swe  # noqa: E402
from run_day2_morning_launch import (  # noqa: E402
    BREW_EXCLUDE_RE,
    HOSTEL_CAT_KEEP_RE,
    PAPER_BOILER_INCLUDE_RE,
    RICE_INDUSTRIAL_TIERS,
    WHOLESALE_CAT_KEEP_RE,
    get_logged_phones,
    select_verified_whatsapp_slice,
)
from dotenv import load_dotenv  # noqa: E402
from sellbird.agents.sender import Sender  # noqa: E402
from sellbird.brain import Brain  # noqa: E402
from sellbird.config import compliance_footer_lines, compliance_of, live_do_not_contact, load_config, load_env  # noqa: E402
from sellbird.email_style import style_problems  # noqa: E402
from sellbird.gate import pre_send_check  # noqa: E402
from sellbird.state import StateManager  # noqa: E402

QUEUE_WA_CSV = LAUNCH_DIR / "ONSFC_Day2_930AM_90_WhatsApp_Queue.csv"
CALL_SHEET_CSV = LAUNCH_DIR / "ONSFC_Day2_Staff_Priority_Call_Sheet.csv"

NON_INDUSTRIAL_RETAIL_RE = re.compile(r"lenskart|optician|eyewear|optical", re.I)

CLEAN_CAMPAIGN_TEMPLATES: Dict[str, Tuple[str, str]] = {
    "camp_onsfc_div1_group_a_wholesalers": (
        "Direct farm Sona Masoori Rice and Toor Dal lots from Gooty",
        "Namaskaram. ONSFC aggregates 12 month Aged Sona Masoori Rice, Sortex Toor Dal, Bengal Gram, and Groundnut Kernels directly from 5,000 Gooty Mandal dryland farmers. All bags are machine cleaned under 8.5 percent moisture with GST billing. Reply if you want a 25kg trial bag or today wholesale EXW Gooty rate."
    ),
    "camp_onsfc_div1_group_b_hostels_hotels": (
        "Clean Aged Sona Masoori and Toor Dal direct from Gooty farmers",
        "Namaskaram. ONSFC supplies hostels, college messes, hotels, and caterers across Andhra Pradesh and Karnataka directly from our Gooty NH 44 pneumatic cleaning hub. We dispatch 12 month Aged Sona Masoori with high cooking yield, Unpolished Toor Dal, and Groundnut Oil below mandi middleman rates. Reply if you would like a 25kg trial lot or today wholesale rate list."
    ),
    "camp_onsfc_eu_gcc_importers": (
        "Direct Indian factory container sourcing under EU FTA and UAE CEPA",
        "Hello Team. ONSFC India consolidates container loads directly from audited South India Textile, Leather Footwear, Marine Seafood, Granite Stone, and Spice producers under preferential tariff access. Please let us know your active product categories so we can share current FOB and CIF quotes."
    ),
    "camp_onsfc_multisector_pure_buyers": (
        "Direct South India factory supply for US and Canada export buyers",
        "Namaskaram. ONSFC links South India manufacturers across Apparel, Leather Footwear, Auto Components, Seafood, Engineering Goods, and Pharma Packaging directly with US and Canada merchant exporters. Reply if you are sourcing fresh factory capacity or container lots."
    ),
    "camp_onsfc_tracks10_15_buyers": (
        "Direct Granite, Ceramic Tiles, Castings, and Botanical Export Lots",
        "Namaskaram. ONSFC aggregates commercial export lots directly from AP and Tamil Nadu Granite quarries, Ceramic kilns, Foundry casting plants, Specialty Chemical units, and Spice Extractors for US and Canada importers. Share active product specs if you need factory quotes."
    ),
    "camp_onsfc_us_india_agri_exim_buyers": (
        "India US Trade Deal sortex spice, rice, nut, and oilseed export lots",
        "Namaskaram. Under expanded US India bilateral food and spice trade channels, ONSFC aggregates Sortex Sona Masoori Rice, Curcumin Turmeric, Sesame, Raw Cashew, Tamarind, and Green Coffee directly from South India origin hubs. Reply if you want current FOB export pricing or sample specs."
    ),
    "camp_onsfc_india_canada_cepa_agri_buyers": (
        "Direct South India pulses, Sortex rice, millets, and seafood EXIM lots",
        "Namaskaram. Under India Canada CEPA trade channels, ONSFC consolidates Sortex Sona Masoori Rice, Tropical Pulses, Millets, Turmeric blends, and coastal agro lots for Canadian and Indian export buyers. Reply if you would like current container rate cards."
    ),
    "camp_onsfc_cepa_industrial_boom_buyers": (
        "Direct raw starch, broken rice, and canteen staples from South India",
        "Namaskaram. ONSFC supplies industrial broken raw rice, yellow maize, Sortex besan, tapioca starch, and factory canteen food staples across South India directly from origin mills and farmer clusters. Reply if you want today ex mill or delivered factory quotes."
    ),
    "camp_onsfc_div1_group_c_mills_bakeries": (
        "Raw paddy, groundnut kernels, cottonseed, and pulses for processing mills",
        "Namaskaram. ONSFC aggregates clean dryland paddy, bold groundnut kernels, Bengal gram, maize, and sesame directly from contracted AP and Karnataka farmer belts for dal, oil, flour, snack, and bakery processors. Reply for today spot lot availability."
    ),
    "camp_onsfc_div1_group_d_feed_biomass": (
        "Low moisture yellow maize, broken rice, DOC, and rice husk for feed plants",
        "Namaskaram. ONSFC supplies consistent dryland yellow maize, sorted broken raw rice, cottonseed cake, groundnut haulms, and dry rice husk directly to cattle feed, poultry feed, hatchery, and biomass boiler units. Reply if you need today FOR pricing."
    ),
    "camp_onsfc_rice_husk_destination_buyers": (
        "Daily bulk Rice Husk and biomass fuel loads from South India mills",
        "Namaskaram. ONSFC Logistics Desk aggregates daily dry Rice Husk and 90mm biomass briquettes directly from contracted paddy mills in AP, Karnataka, and Telangana. Steady factory gate delivery for brick kilns, AAC blocks, paper mills, and boilers with GST billing. Reply if you need current FOR tonnage pricing."
    ),
    "camp_onsfc_groundnut_haulms_buyers": (
        "Direct Baled Dry Groundnut Haulms and Shells from Gooty Belt",
        "Namaskaram. ONSFC aggregates sun dried high protein Groundnut Haulms and crushed shells directly from Rayalaseema and Chitradurga farming clusters for dairy farms, cattle feed plants, mushroom units, and biomass boilers. Reply if you need current FOR rates per MT."
    ),
    "camp_onsfc_byproducts_b2b_cfs": (
        "Bulk Oilseed DOC, RHA Silica, Export Cartons, and CFS Consolidation",
        "Namaskaram. ONSFC supplies industrial Cottonseed and Groundnut DOC, Rice Husk Ash Silica, Coconut Shell Charcoal, Export Corrugated Boxes, Wooden Pallets, and Port CFS consolidation across South India. Let us know your active procurement category to receive today price quotes."
    ),
}


def compute_next_930am_ist_utc() -> str:
    """Compute next 09:30 AM IST converted to naive UTC ISO string (never hardcoded)."""
    ist_tz = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    now_ist = datetime.datetime.now(ist_tz)
    target_date = now_ist.date() + datetime.timedelta(days=1) if now_ist.time() >= datetime.time(9, 25) else now_ist.date()
    next_ist = datetime.datetime.combine(target_date, datetime.time(9, 30), tzinfo=ist_tz)
    return next_ist.astimezone(datetime.timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds")


def compute_now_utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds")


def df_rows_to_wa(df: pd.DataFrame, msg_col: str, grp_col: str, seg_label: str) -> List[Dict[str, str]]:
    out: List[Dict[str, str]] = []
    seen = set()
    seen_names = set()
    for _, r in df.iterrows():
        ph = swe.normalize_indian_e164_digits(r.get("whatsapp_e164") or r.get("mobile_10_digit") or "")
        msg = str(r.get(msg_col) or "").strip()
        title_clean = str(r.get("title") or "").strip()
        brand_key = re.sub(r"[^a-z0-9]", "", title_clean.lower())[:20]
        if not ph or not msg or ph in seen or (brand_key and brand_key in seen_names):
            continue
        seen.add(ph)
        if brand_key:
            seen_names.add(brand_key)
        out.append({
            "phone_e164": ph,
            "mobile_10_digit": ph[2:],
            "whatsapp_e164": "+" + ph,
            "title": title_clean,
            "category": str(r.get("category") or "").strip(),
            "day2_segment": seg_label,
            "tier_or_group": str(r.get(grp_col) or "").strip(),
            "state_region": str(r.get("state_region") or "").strip(),
            "preferred_language": str(r.get("preferred_language") or "").strip(),
            "address": str(r.get("address") or "").strip(),
            "message": msg,
            "whatsapp_message_bilingual": msg,
            "cold_call_opener_local": str(r.get("cold_call_opener_local") or msg).strip(),
        })
    return out


def take_targets(
    client: swe.EvolutionClient | None,
    candidates: List[Dict[str, str]],
    target_n: int,
    used: set[str],
    seg_label: str,
) -> List[Dict[str, str]]:
    if client is not None:
        return select_verified_whatsapp_slice(client, candidates, target_n, used, seg_label)
    picked: List[Dict[str, str]] = []
    for c in candidates:
        if len(picked) >= target_n:
            break
        if c["phone_e164"] in used:
            continue
        used.add(c["phone_e164"])
        picked.append(c)
    return picked


def interleave_division_queues(*pools: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """Round-robin interleave items across multiple sub-queues so any slice covers every segment."""
    out: List[Dict[str, str]] = []
    idx = 0
    while True:
        added = False
        for p in pools:
            if idx < len(p):
                out.append(p[idx])
                added = True
        if not added:
            break
        idx += 1
    return out


def build_all_division_whatsapp_and_callsheet() -> Dict[str, object]:
    key = swe.load_evolution_api_key()
    client = swe.EvolutionClient("http://127.0.0.1:8080", key)
    code, state, _ = client.connection_state("onsfc-gooty")
    live_checker = client if (code == 200 and state == "open") else None

    used = get_logged_phones()

    gb_df = pd.read_csv(LAUNCH_DIR / "ONSFC_Div1_GroupB_Hostels_Hotels_Caterers_Mobile_Only.csv", dtype=str).fillna("")
    gb_df = gb_df[gb_df["state_region"].isin(["Andhra Pradesh", "Karnataka"]) & gb_df["category"].str.contains(HOSTEL_CAT_KEEP_RE) & ~(gb_df["title"] + " " + gb_df["category"]).str.contains(BREW_EXCLUDE_RE)].copy()
    ga_df = pd.read_csv(LAUNCH_DIR / "ONSFC_Div1_GroupA_Wholesalers_Kirana_Mobile_Only.csv", dtype=str).fillna("")
    ga_df = ga_df[ga_df["state_region"].isin(["Andhra Pradesh", "Karnataka"]) & ga_df["category"].str.contains(WHOLESALE_CAT_KEEP_RE) & ~(ga_df["title"] + " " + ga_df["category"]).str.contains(BREW_EXCLUDE_RE)].copy()
    gc_df = pd.read_csv(LAUNCH_DIR / "ONSFC_Div1_GroupC_Mills_Snacks_Bakeries_Mobile_Only.csv", dtype=str).fillna("")
    gc_df = gc_df[~(gc_df["title"] + " " + gc_df["category"]).str.contains(BREW_EXCLUDE_RE)].copy()
    # Prioritize groundnut kernels, peanut chikki/butter, oil mills, solvent & dal mills first
    gc_df["_gn_prio"] = (gc_df["title"] + " " + gc_df["category"]).str.contains(
        r"groundnut|peanut|chikki|oil\s*mill|expeller|solvent|dal\s*mill|poha|murmura", case=False, regex=True
    ).astype(int)
    gc_df = gc_df.sort_values(by=["_gn_prio"], ascending=False).drop(columns=["_gn_prio"]).copy()
    gd_df = pd.read_csv(LAUNCH_DIR / "ONSFC_Div1_GroupD_Feed_Hatchery_Biomass_Mobile_Only.csv", dtype=str).fillna("")
    gd_df = gd_df[~(gd_df["title"] + " " + gd_df["category"]).str.contains(BREW_EXCLUDE_RE)].copy()

    t19_df = pd.read_csv(LAUNCH_DIR / "ONSFC_MultiSector_Pure_Buyers_India_US_Canada.csv", dtype=str).fillna("")
    t19_ind = t19_df[t19_df["mobile_10_digit"].str.len() == 10].copy()
    t1015_df = pd.read_csv(LAUNCH_DIR / "ONSFC_Tracks10_15_Pure_Buyers_Mobile_Only.csv", dtype=str).fillna("")

    rh_df = pd.read_csv(LAUNCH_DIR / "ONSFC_Rice_Husk_Destination_Buyers_Mobile_Only.csv", dtype=str).fillna("")
    # Unlock ALL 7 Rice Husk destination tiers (Briquettes, Co-Gen, Solvent/Rice Bran Oil, Paper, Brick/AAC, Dyeing, Distillery/Dairy)
    rh_clean = rh_df[rh_df["husk_buyer_tier"].str.startswith("Tier ") & ~(rh_df["title"] + " " + rh_df["category"]).str.contains(BREW_EXCLUDE_RE)].copy()
    gh_df = pd.read_csv(LAUNCH_DIR / "ONSFC_Groundnut_Haulms_Buyers_Mobile_Only.csv", dtype=str).fillna("")
    gh_df = gh_df[~(gh_df["title"] + " " + gh_df["category"]).str.contains(BREW_EXCLUDE_RE)].copy()
    byp_df = pd.read_csv(LAUNCH_DIR / "ONSFC_Byproducts_RHA_DOC_Mobile_Only.csv", dtype=str).fillna("")
    byp_df = byp_df[~(byp_df["title"] + " " + byp_df["category"]).str.contains(BREW_EXCLUDE_RE)].copy()
    b2b_df = pd.read_csv(LAUNCH_DIR / "ONSFC_B2B_FactoryConsumables_CFS_Solar_Mobile_Only.csv", dtype=str).fillna("")
    b2b_df = b2b_df[~(b2b_df["title"] + " " + b2b_df["category"]).str.contains(BREW_EXCLUDE_RE)].copy()

    q_d1_gb = take_targets(live_checker, df_rows_to_wa(gb_df, "whatsapp_message_bilingual", "onsfc_buyer_group", "Div1_Hostels_Hotels"), 8, used, "Div1_Hostels_Hotels")
    q_d1_ga = take_targets(live_checker, df_rows_to_wa(ga_df, "whatsapp_message_bilingual", "onsfc_buyer_group", "Div1_Wholesalers"), 8, used, "Div1_Wholesalers")
    q_d1_gc = take_targets(live_checker, df_rows_to_wa(gc_df, "whatsapp_message_bilingual", "onsfc_buyer_group", "Div1_Groundnut_Oil_Mills_Snacks"), 8, used, "Div1_Groundnut_Oil_Mills_Snacks")
    q_d1_gd = take_targets(live_checker, df_rows_to_wa(gd_df, "whatsapp_message_bilingual", "onsfc_buyer_group", "Div1_Feed_Poultry_Biomass"), 6, used, "Div1_Feed_Poultry_Biomass")
    q_d2_t19 = take_targets(live_checker, df_rows_to_wa(t19_ind, "whatsapp_pitch_bilingual", "buyer_track", "Div2_Tracks1_9_EXIM_Buyers"), 15, used, "Div2_Tracks1_9_EXIM_Buyers")
    q_d2_t10 = take_targets(live_checker, df_rows_to_wa(t1015_df, "whatsapp_pitch_bilingual", "trade_track", "Div2_Tracks10_15_EXIM_Buyers"), 10, used, "Div2_Tracks10_15_EXIM_Buyers")
    q_d3_rh = take_targets(live_checker, df_rows_to_wa(rh_clean, "whatsapp_pitch_bilingual", "husk_buyer_tier", "Div3_RiceHusk_Brick_Paper_Solvent"), 15, used, "Div3_RiceHusk_Brick_Paper_Solvent")
    q_d3_gh = take_targets(live_checker, df_rows_to_wa(gh_df, "whatsapp_pitch_bilingual", "groundnut_haulm_tier", "Div3_Groundnut_Haulms_Dairy"), 10, used, "Div3_Groundnut_Haulms_Dairy")
    q_d3_byp = take_targets(live_checker, df_rows_to_wa(byp_df, "whatsapp_pitch_bilingual", "byproduct_track", "Div3_Byproducts_DOC_RHA"), 5, used, "Div3_Byproducts_DOC_RHA")
    q_d3_b2b = take_targets(live_checker, df_rows_to_wa(b2b_df, "whatsapp_pitch_bilingual", "b2b_cfs_solar_segment", "Div3_Packaging_CFS_Solar"), 5, used, "Div3_Packaging_CFS_Solar")

    div1_interleaved = interleave_division_queues(q_d1_gc, q_d1_gb, q_d1_ga, q_d1_gd)
    div2_interleaved = interleave_division_queues(q_d2_t19, q_d2_t10)
    div3_interleaved = interleave_division_queues(q_d3_rh, q_d3_gh, q_d3_byp, q_d3_b2b)
    all_q = interleave_division_queues(div1_interleaved, div2_interleaved, div3_interleaved)
    q_cols = [
        "day2_segment", "tier_or_group", "state_region", "preferred_language",
        "title", "category", "mobile_10_digit", "whatsapp_e164",
        "whatsapp_message_bilingual", "cold_call_opener_local", "address",
    ]
    with QUEUE_WA_CSV.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=q_cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(all_q)

    eu_df = pd.read_csv(LAUNCH_DIR / "ONSFC_EU_GCC_Direct_Importers.csv", dtype=str).fillna("")
    eu_ph = eu_df[eu_df["phone"].str.strip().ne("")].copy()
    near_re = re.compile(r"gooty|anantapur|kurnool|nandyal|tadipatri|guntakal|adoni|ballari|bellary|hindupur|dharmavaram|kadiri|penukonda|raichur", re.IGNORECASE)

    call_rows: List[Dict[str, str]] = [
        {
            "priority": "P0_HOT_CALLBACK",
            "division": "Division 3 (Rice Husk / Paper Mill)",
            "segment": "Paper Mill Buyer (Replied in Kannada)",
            "state_region": "Karnataka",
            "company_name": "Bluecat Paper",
            "call_number": "+91 9742583228",
            "suggested_offer": "Daily Dry Rice Husk / Kraft Biomass Loads",
            "local_call_script": "Namaskara sir! Following up on your Kannada WhatsApp reply for Bluecat Paper. What daily MT tonnage of dry Rice Husk / biomass do you need at your mill?",
            "address": "Karnataka",
        },
        {
            "priority": "P0_HOT_CALLBACK",
            "division": "Division 1 (Group B Hotel)",
            "segment": "Hotel Buyer (Replied 'Sure')",
            "state_region": "Andhra Pradesh",
            "company_name": "Hotel Kamat Dwarakanagar",
            "call_number": "+91 9988646999",
            "suggested_offer": "12-Mo Aged Sona Masoori BPT 5204 (50kg trial @ Rs 3,150)",
            "local_call_script": "Namaskaram sir! ONSFC Gooty Hub నుండి మాట్లాడుతున్నాము - మీరే 50kg సోనా మసూరి ట్రయల్ బ్యాగ్ కోసం Sure అన్నారు కదా, మొదటి ట్రయల్ లాట్ ఎప్పుడు పంపమంటారు?",
            "address": "Dwarakanagar, Visakhapatnam, Andhra Pradesh",
        },
    ]
    seen_call_nums = {"+91 9742583228", "+91 9988646999"}

    def add_call_rows(prio: str, div_lbl: str, src: pd.DataFrame, seg_col: str, ph_col: str, offer_col: str, script_col: str, max_n: int) -> None:
        added = 0
        for _, r in src.iterrows():
            if added >= max_n:
                break
            raw_ph = str(r.get(ph_col) or "").strip()
            if not raw_ph:
                continue
            fmt_ph = raw_ph if raw_ph.startswith("+") else ("+91 " + raw_ph[-10:] if len(re.sub(r"\D", "", raw_ph)) >= 10 else raw_ph)
            if fmt_ph in seen_call_nums:
                continue
            seen_call_nums.add(fmt_ph)
            call_rows.append({
                "priority": prio,
                "division": div_lbl,
                "segment": str(r.get(seg_col) or ""),
                "state_region": str(r.get("state_region") or r.get("buyer_market") or ""),
                "company_name": str(r.get("title") or ""),
                "call_number": fmt_ph,
                "suggested_offer": str(r.get(offer_col) or "ONSFC Direct Factory / Farm Supply")[:120],
                "local_call_script": str(r.get(script_col) or "")[:240],
                "address": str(r.get("address") or ""),
            })
            added += 1

    add_call_rows("P1_DIV1_RAYALASEEMA", "Division 1 (Core Agro)", ga_df[ga_df["address"].str.contains(near_re)], "onsfc_buyer_group", "whatsapp_e164", "suggested_hero_commodities", "whatsapp_message_bilingual", 8)
    add_call_rows("P1_DIV1_GROUNDNUT_MILLS", "Division 1 (Groundnut Oil / Dal / Snacks)", gc_df, "onsfc_buyer_group", "whatsapp_e164", "suggested_hero_commodities", "whatsapp_message_bilingual", 6)
    add_call_rows("P1_DIV1_FEED_BIOMASS", "Division 1 (Cattle Feed / Poultry / Biomass)", gd_df, "onsfc_buyer_group", "whatsapp_e164", "suggested_hero_commodities", "whatsapp_message_bilingual", 4)
    add_call_rows("P1_DIV1_RAYALASEEMA", "Division 1 (Hostels/Hotels)", gb_df[gb_df["address"].str.contains(near_re)], "onsfc_buyer_group", "whatsapp_e164", "suggested_hero_commodities", "whatsapp_message_bilingual", 6)
    add_call_rows("P2_DIV2_EU_GCC_INTL", "Division 2 (EU FTA / GCC Importers)", eu_ph, "eu_gcc_sector", "phone", "eu_gcc_sector", "cold_call_opener_local", 8)
    add_call_rows("P2_DIV2_US_CA_EXIM", "Division 2 (IN/US/CA EXIM Buyers)", t19_ind, "buyer_track", "whatsapp_e164", "buyer_track", "cold_call_opener_local", 7)
    add_call_rows("P3_DIV3_BYPRODUCTS", "Division 3 (Brick/Paper/Haulms/DOC/CFS)", pd.concat([rh_clean.head(30), gh_df.head(20), byp_df.head(15)], ignore_index=True).fillna(""), "category", "whatsapp_e164", "category", "cold_call_opener_local", 15)

    with CALL_SHEET_CSV.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(call_rows[0].keys()))
        w.writeheader()
        w.writerows(call_rows)

    return {
        "evolution_instance_state": state if code == 200 else "unreachable",
        "whatsapp_queue_csv": str(QUEUE_WA_CSV),
        "whatsapp_queue_total": len(all_q),
        "whatsapp_by_division": {
            "Division1_Total": len(q_d1_gb) + len(q_d1_ga) + len(q_d1_gc) + len(q_d1_gd),
            "Division2_Total": len(q_d2_t19) + len(q_d2_t10),
            "Division3_Total": len(q_d3_rh) + len(q_d3_gh) + len(q_d3_byp) + len(q_d3_b2b),
        },
        "call_sheet_csv": str(CALL_SHEET_CSV),
        "call_sheet_total": len(call_rows),
    }


PORTAL_URL = "https://onsfc-agri-solutions.rakeshleela5.workers.dev/"


def append_portal_link(body: str, portal_url: str = PORTAL_URL) -> str:
    """Attach the branded ONSFC web portal & reel hub link to cold Sellbird body while staying <=1 link."""
    clean = str(body or "").strip()
    if "http://" in clean.lower() or "https://" in clean.lower():
        return clean
    url = str(portal_url or "").strip()
    if not url.startswith("https://"):
        return clean
    return f"{clean}\n\nProduct catalog and quote portal: {url}"


# Preserve helper alias for callers/tests referencing prior function name
def append_drive_video_link(body: str, share_json: Path | None = None) -> str:
    return append_portal_link(body)


ACTIVE_OUTBOX_STATUSES = ("sent", "approved", "sending", "queued", "paused")


def fetch_active_outbox_emails(cur: sqlite3.Cursor) -> set[str]:
    """Return lowercased emails already sent or actively queued (ignoring stale pending_review drafts)."""
    ph = ",".join("?" * len(ACTIVE_OUTBOX_STATUSES))
    rows = cur.execute(f"SELECT to_email FROM outbox WHERE status IN ({ph})", ACTIVE_OUTBOX_STATUSES).fetchall()
    return {str(r[0]).lower() for r in rows if r[0]}


def demote_stale_approved_sequences(cur: sqlite3.Cursor, cutoff_utc: str) -> int:
    """Move overdue/leftover cold sequence drafts to pending_review so only balanced daily batches auto-send."""
    cur.execute(
        """
        UPDATE outbox
        SET status = 'pending_review', updated_at = ?
        WHERE status = 'approved' AND kind = 'sequence' AND (send_at IS NULL OR send_at <= ?)
        """,
        (cutoff_utc, cutoff_utc),
    )
    return cur.rowcount or 0


async def stage_balanced_50_sellbird(send_at_utc: str | None = None, force_replace_future: bool = True) -> Dict[str, object]:
    cfg = load_config()
    footer = "\n".join(compliance_footer_lines(cfg))
    sc = sqlite3.connect(str(SELLBIRD_DIR / "data" / "sellbird.db"))
    cur = sc.cursor()

    for cid, (subj, body) in CLEAN_CAMPAIGN_TEMPLATES.items():
        cur.execute("UPDATE campaigns SET sequence_json = ? WHERE id = ?", (json.dumps([{"step": 1, "delay_days": 0, "subject": subj, "body": append_portal_link(body)}]), cid))

    now_utc = compute_now_utc()
    target_send_at = send_at_utc or compute_next_930am_ist_utc()

    if force_replace_future:
        demote_stale_approved_sequences(cur, now_utc)
        cur.execute("DELETE FROM outbox WHERE status = 'approved' AND send_at > ?", (now_utc,))

    existing_emails = fetch_active_outbox_emails(cur)
    existing_due_approved = cur.execute(
        "SELECT COUNT(*) FROM outbox WHERE status = 'approved' AND send_at <= ?",
        (now_utc,),
    ).fetchone()[0]
    sent_today = cur.execute(
        "SELECT COUNT(*) FROM outbox WHERE status = 'sent' AND date(sent_at) = date('now')",
    ).fetchone()[0]

    # When called during live run (send_at <= now) if today's daily cap is already met, do not stage duplicates
    if target_send_at <= now_utc and (sent_today + existing_due_approved) >= cfg.channels.email.max_daily_sends:
        sc.commit()
        sc.close()
        return {
            "sellbird_daily_cap": cfg.channels.email.max_daily_sends,
            "sellbird_staged_total": 0,
            "already_sent_today": sent_today,
            "existing_due": existing_due_approved,
        }

    quotas = [
        # Div 1 Domestic Agri & Institutional Food (18/day)
        ("camp_onsfc_div1_group_b_hostels_hotels", 6, False, True),
        ("camp_onsfc_div1_group_a_wholesalers", 6, False, True),
        ("camp_onsfc_div1_group_c_mills_bakeries", 4, False, False),
        ("camp_onsfc_div1_group_d_feed_biomass", 2, False, False),
        # Div 2 Both US-India & India-Canada CEPA + EU/GCC Trade Deals (22/day)
        ("camp_onsfc_us_india_agri_exim_buyers", 5, False, False),
        ("camp_onsfc_multisector_pure_buyers", 5, False, False),
        ("camp_onsfc_india_canada_cepa_agri_buyers", 4, False, False),
        ("camp_onsfc_eu_gcc_importers", 4, False, False),
        ("camp_onsfc_cepa_industrial_boom_buyers", 2, False, False),
        ("camp_onsfc_tracks10_15_buyers", 2, False, False),
        # Div 3 Industrial Rice Husk, Haulms & Byproducts (10/day)
        ("camp_onsfc_rice_husk_destination_buyers", 4, True, False),
        ("camp_onsfc_groundnut_haulms_buyers", 3, False, False),
        ("camp_onsfc_byproducts_b2b_cfs", 3, False, False),
    ]

    daily_target = cfg.channels.email.max_daily_sends
    staged_ids: List[str] = []
    staged_breakdown: Dict[str, int] = {}

    def _fill_from_campaign(cid: str, need: int, skip_brews: bool, only_ap_ka: bool) -> int:
        if need <= 0 or len(staged_ids) >= daily_target:
            return 0
        subj, raw_body = CLEAN_CAMPAIGN_TEMPLATES[cid]
        body_base = append_portal_link(raw_body)
        if style_problems(subj, body_base, kind="cold", names=(), shape=False):
            return 0
        row = cur.execute("SELECT prospect_ids_json FROM campaigns WHERE id = ?", (cid,)).fetchone()
        pids = json.loads(row[0]) if row else []
        if not pids:
            return 0

        # Prioritize brand-new (`new` + newest `created_at`) verified buyers before older queued leads
        candidates = []
        for i in range(0, len(pids), 500):
            chunk = pids[i:i + 500]
            ph = ",".join("?" * len(chunk))
            candidates.extend(
                cur.execute(
                    f"""
                    SELECT id, email, email_status, company, industry, personalization_notes, status, coalesce(created_at, '')
                    FROM prospects
                    WHERE id IN ({ph}) AND email_status = 'verified' AND status IN ('new', 'queued')
                    """,
                    chunk,
                ).fetchall()
            )
        candidates.sort(key=lambda r: (0 if r[6] == "new" else 1, "" if not r[7] else str(r[7])), reverse=False)
        # Keep status='new' first while sorting each bucket newest created_at descending
        candidates.sort(key=lambda r: str(r[7]), reverse=True)
        candidates.sort(key=lambda r: 0 if r[6] == "new" else 1)

        added = 0
        for pid, em, em_st, comp, ind, notes, p_st, _cr in candidates:
            if added >= need or len(staged_ids) >= daily_target:
                break
            if em.lower() in existing_emails:
                continue
            if BREW_EXCLUDE_RE.search(f"{comp} {ind} {notes}"):
                continue
            if cid == "camp_onsfc_byproducts_b2b_cfs" and NON_INDUSTRIAL_RETAIL_RE.search(f"{comp} {ind} {em}"):
                continue
            if only_ap_ka and not any(st in str(notes) for st in ("Andhra Pradesh", "Karnataka")):
                continue

            oid = f"obx_{uuid.uuid4().hex[:12]}"
            cur.execute("DELETE FROM outbox WHERE status = 'pending_review' AND lower(to_email) = ?", (em.lower(),))
            cur.execute(
                """
                INSERT INTO outbox (
                    id, campaign_id, prospect_id, conversation_id, step, kind,
                    to_email, subject, body, status, send_at, provider, created_at, updated_at, approved_by
                ) VALUES (?, ?, ?, NULL, 1, 'sequence', ?, ?, ?, 'approved', ?, 'smtp', ?, ?, 'you')
                """,
                (oid, cid, pid, em, subj, body_base, target_send_at, now_utc, now_utc),
            )
            existing_emails.add(em.lower())
            staged_ids.append(oid)
            staged_breakdown[cid] = staged_breakdown.get(cid, 0) + 1
            added += 1
        return added

    # Pass 1: primary balanced quotas across Div 1, Div 2 and Div 3
    for cid, q_n, skip_brews, only_ap_ka in quotas:
        if len(staged_ids) >= daily_target:
            break
        _fill_from_campaign(cid, min(q_n, daily_target - len(staged_ids)), skip_brews, only_ap_ka)

    # Pass 2: if depleted niche campaigns left < daily_target, top up across remaining verified Div 1/2/3 pools (including TS/TN)
    if len(staged_ids) < daily_target:
        for cid, _, skip_brews, _ in quotas:
            if len(staged_ids) >= daily_target:
                break
            _fill_from_campaign(cid, daily_target - len(staged_ids), skip_brews, False)

    sc.commit()
    sc.close()

    st = StateManager()
    await st.init_db()
    passed = 0
    for oid in staged_ids:
        it = await st.get_outbox_item(oid)
        pros = await st.get_prospect(it["prospect_id"])
        full = it["body"] + "\n\n" + footer
        if not style_problems(it["subject"], it["body"], kind="cold", names=(), shape=False) and pre_send_check(
            it["to_email"], it["subject"], full, prospect=pros, allow_risky=False, kind="sequence",
            postal_address=compliance_of(cfg).postal_address, do_not_contact=live_do_not_contact(cfg),
        ):
            passed += 1

    return {
        "sellbird_daily_cap": cfg.channels.email.max_daily_sends,
        "sellbird_send_at_utc": target_send_at,
        "sellbird_staged_total": len(staged_ids),
        "sellbird_gate_passed": passed,
        "sellbird_by_campaign": staged_breakdown,
    }


async def drain_sellbird_daily() -> Dict[str, object]:
    load_dotenv(SELLBIRD_DIR / ".env", override=False)
    cfg = load_config()
    env = load_env()
    st = StateManager()
    await st.init_db()
    brain = Brain(st, cfg.brain)
    sender = Sender(brain, st, cfg, env)
    before = await st.count_outbox_sent_today()
    for _ in range(10):
        cur = await st.count_outbox_sent_today()
        if cur >= cfg.channels.email.max_daily_sends:
            break
        await sender._drain_due()
        after = await st.count_outbox_sent_today()
        if after == cur:
            break
    final_cnt = await st.count_outbox_sent_today()
    return {"emails_sent_today": final_cnt, "emails_sent_this_run": final_cnt - before, "daily_cap": cfg.channels.email.max_daily_sends}


def remaining_unsent_in_queue() -> int:
    if not QUEUE_WA_CSV.exists():
        return 0
    sent_set = get_logged_phones()
    df = pd.read_csv(QUEUE_WA_CSV, dtype=str).fillna("")
    return sum(
        1
        for x in df["whatsapp_e164"]
        if swe.normalize_indian_e164_digits(x) and swe.normalize_indian_e164_digits(x) not in sent_set
    )


def should_replenish_queue(remaining: int, wa_limit: int, wa_summary: Dict[str, object]) -> bool:
    """Only re-probe WhatsApp numbers for rollover when below target cap and session stayed healthy."""
    return (
        remaining < wa_limit
        and not bool(wa_summary.get("aborted_connection_closed"))
        and int(wa_summary.get("sent") or 0) > 0
    )


def acquire_lock() -> bool:
    LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
    if LOCK_FILE.exists():
        try:
            pid = int(LOCK_FILE.read_text().strip() or "0")
            # Ignore stale lock older than 2 hours
            age = datetime.datetime.now().timestamp() - LOCK_FILE.stat().st_mtime
            if age < 7200 and pid > 0:
                return False
        except Exception:
            pass
    LOCK_FILE.write_text(str(os.getpid()), encoding="utf-8")
    return True


def release_lock() -> None:
    try:
        if LOCK_FILE.exists():
            LOCK_FILE.unlink()
    except Exception:
        pass


def main() -> int:
    parser = argparse.ArgumentParser(description="ONSFC Permanent Rolling Daily Outreach Runner (Div 1, 2 & 3)")
    parser.add_argument("--prepare", action="store_true", help="Prepare & stage next 09:30 AM IST batch across Div 1, 2 & 3")
    parser.add_argument("--live", action="store_true", help="Execute live sends for today's batch, then auto-prepare tomorrow's")
    parser.add_argument("--wa-limit", type=int, default=50, help="Daily WhatsApp limit per run (default 50/day at ~30s gap)")
    args = parser.parse_args()

    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    if args.prepare:
        res_wa = build_all_division_whatsapp_and_callsheet()
        res_sb = asyncio.run(stage_balanced_50_sellbird(force_replace_future=True))
        print(json.dumps({"prepare": {**res_wa, **res_sb}}, indent=2))
        return 0

    if not acquire_lock():
        print(json.dumps({"skipped": "Another daily outreach run holds _daily_outreach.lock"}))
        return 0

    try:
        # Auto-replenish if queue or today's outbox is empty
        if remaining_unsent_in_queue() < args.wa_limit:
            build_all_division_whatsapp_and_callsheet()
        if args.live:
            asyncio.run(stage_balanced_50_sellbird(send_at_utc=compute_now_utc(), force_replace_future=False))

        key = swe.load_evolution_api_key()
        client = swe.EvolutionClient("http://127.0.0.1:8080", key)
        ledger = swe.DispatchLedger(swe.DEFAULT_DB)
        code, state, _ = client.connection_state("onsfc-gooty")

        if args.live and (code != 200 or state != "open"):
            wa_summary = {"skipped_reason": f"onsfc-gooty is '{state if code == 200 else 'offline'}' (re-scan QR before WhatsApp dispatch)", "sent": 0}
        else:
            # Queue rows were already WhatsApp-verified when built in build_all_division_whatsapp_and_callsheet();
            # skip duplicate bulk whatsappNumbers probes and pace at ~30s (28-35s) between buyers.
            wa_summary = swe.dispatch_campaign(
                csv_path=QUEUE_WA_CSV,
                pack_label="daily-div123-balanced",
                client=client,
                ledger=ledger,
                instance_name="onsfc-gooty",
                limit=args.wa_limit,
                live=args.live,
                check_whatsapp=False,
                strict_dry=True,
                min_delay=28.0,
                max_delay=35.0,
            )

        if args.live:
            sb_summary = asyncio.run(drain_sellbird_daily())
            # Self-healing rollover: only probe & replenish if fewer than wa_limit verified buyers remain and session stays open
            rem_wa = remaining_unsent_in_queue()
            if should_replenish_queue(rem_wa, args.wa_limit, wa_summary):
                next_wa = build_all_division_whatsapp_and_callsheet()
                next_wa_total = next_wa["whatsapp_queue_total"]
            else:
                next_wa_total = rem_wa
            next_sb = asyncio.run(stage_balanced_50_sellbird(send_at_utc=compute_next_930am_ist_utc(), force_replace_future=True))
            rollover = {"next_wa_total": next_wa_total, "next_sellbird_staged": next_sb.get("sellbird_staged_total", 0)}
        else:
            sb_summary = {"dry_run": "Ready in Sellbird outbox for Div 1 + Div 2 + Div 3"}
            rollover = {"dry_run": True}

        out = {
            "timestamp_utc": compute_now_utc(),
            "whatsapp": wa_summary,
            "sellbird": sb_summary,
            "rollover_for_next_day": rollover,
        }
        log_file = LOGS_DIR / f"daily_outreach_{datetime.date.today().isoformat()}.json"
        log_file.write_text(json.dumps(out, indent=2), encoding="utf-8")
        print(json.dumps(out, indent=2))
        return 0
    finally:
        release_lock()


if __name__ == "__main__":
    raise SystemExit(main())
