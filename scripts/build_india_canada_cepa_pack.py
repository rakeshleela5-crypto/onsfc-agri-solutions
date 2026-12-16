#!/usr/bin/env python3
"""
ONSFC Agri Solutions - December 12, 2026 India-Canada CEPA Alignment Engine.

Builds targeted Manufacturing, EXIM, Rice Export Mill, Ready-to-Eat, Spice/Turmeric,
and Pulse Processor/Port-Importer buyer queues + 4-state farmer/FPO supply partners
into CSVs and an Excel Command Book (`ONSFC_India_Canada_CEPA_Command_Book.xlsx`).
"""

from __future__ import annotations

import contextlib
import os
import re
import sqlite3
import sys
from typing import Dict, List

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font

ROOT = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
SCRIPTS_DIR = os.path.join(ROOT, "scripts")
DATA_DIR = os.path.join(ROOT, "data")
LAUNCH_DIR = os.path.join(DATA_DIR, "launch_packs")
SUPPLY_DIR = os.path.join(DATA_DIR, "supply")
os.makedirs(LAUNCH_DIR, exist_ok=True)
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import build_us_india_trade_deal_pack as us_pack  # noqa: E402

EXIM_BUYERS_CSV = os.path.join(DATA_DIR, "ONSFC_Industrial_FoodProcessing_Exporters.csv")
SLIM_BUYERS_CSV = os.path.join(DATA_DIR, "ONSFC_CallReady_Slim_Verified.csv")
SUPPLY_MASTER_CSV = os.path.join(SUPPLY_DIR, "ONSFC_Supply_Pack_2_CropBelt_FPO_Mandi_Brokers_Verified.csv")
DB_PATH = os.path.join(DATA_DIR, "onsfc_database.db")

OUT_BUYERS_CSV = os.path.join(LAUNCH_DIR, "ONSFC_India_Canada_CEPA_EXIM_Buyers.csv")
OUT_SUPPLY_CSV = os.path.join(LAUNCH_DIR, "ONSFC_India_Canada_CEPA_Supply_Aggregators.csv")
OUT_XLSX = os.path.join(LAUNCH_DIR, "ONSFC_India_Canada_CEPA_Command_Book.xlsx")

CANADA_CEPA_TRACKS: List[Dict[str, str]] = [
    {
        "track": "Track 1: Export Rice Mills (Sona Masoori, Basmati, Parboiled)",
        "pattern": r"rice mill|rice export|basmati|sona masoori|parboiled|\bponni\b|\bpaddy\b",
        "tariff_edge": "Canada eliminates 97.77% tariff lines (>90% Indian agri exports duty-free for diaspora rice)",
        "primary_belts": "Kurnool, Nandyal, Gangavathi, Sindhanur, Miryalaguda, Nellore, Thanjavur, Arani",
        "hub_spec": "12–14M Aged Sona BPT 5204 & RNR 15048 Sortex (<12% Moist, 0.00% Stones)",
        "target_buyers": "Modern Rice Mills, Parboiled Exporters, South Asia Grocery Packagers for Canada",
    },
    {
        "track": "Track 2: Ready-to-Eat, Instant Dosa/Idli Mix & Pickles",
        "pattern": r"ready to eat|instant mix|\bdosa\b|\bidli\b|batter|pickle|papad|chutney|vermicelli|semiya|tamarind|appalam",
        "tariff_edge": "Zero-duty Canadian entry on MSME processed & packaged Indian ethnic foods",
        "primary_belts": "Gooty Hub Idli Nookalu; Tenali/Tirunelveli Urad Gota; Kadiri/Bagepalli Tamarind",
        "hub_spec": "Triple-Screened 1.2–1.5mm Idli Broken; Pure White Urad Gota (1:3.2 batter volume)",
        "target_buyers": "RTE Meal Factories, Batter & Instant Mix Brands, Pickle/Papad Exporters",
    },
    {
        "track": "Track 3: National Turmeric Board & Spice Blend Exporters",
        "pattern": r"turmeric|haldi|curcumin|masala|\bspice\b|chilli|chili|\bpepper\b|cardamom|coriander|ginger|oleoresin",
        "tariff_edge": "National Turmeric Board Canadian push + zero-tariff Canadian spice/masala access",
        "primary_belts": "Nizamabad, Armoor, Korutla, Duggirala, Erode, Guntur, Warangal, Byadgi, Coorg",
        "hub_spec": "Moisture < 10%, Curcumin 3%–5.5%+, Teja/Byadgi Destoned Color Sorted",
        "target_buyers": "Spice Masala Grinders, Curcumin/Oleoresin Plants, Canadian Ethnic Export Houses",
    },
    {
        "track": "Track 4: Tropical Pulses (Toor/Urad/Desi Chana) & Snacks/Besan",
        "pattern": r"dal mill|\bpulse\b|\btoor\b|\burad\b|\bchana\b|\bbesan\b|putnalu|namkeen|sweets|chikki|mithai|snacks|roasting|dalia",
        "tariff_edge": "Zero-duty Canadian snack/besan retail access + Indian TRQ arbitrage for Canadian lentils/yellow peas",
        "primary_belts": "Tandur & Kalaburagi Toor; Tadipatri & Gadag Desi Chana/Putnalu; Tenali Urad",
        "hub_spec": "Unpolished Sortex Toor (>22.5% Protein); <9.5% Moist Crisp Putnalu/Besan Chana",
        "target_buyers": "Dal Millers, Besan & Mithai/Namkeen Factories, Domestic + Canada Snack Exporters",
    },
    {
        "track": "Track 5: Potash-Cost Edge Millets, Groundnut, Copra & Jaggery",
        "pattern": r"millet|\bragi\b|jaggery|\bsesame\b|\bcopra\b|groundnut|cashew|moringa|oil mill",
        "tariff_edge": "Zero-duty Canadian Potash lowers India farm costs; duty-free Canadian entry for organic millets/oils/jaggery",
        "primary_belts": "Anantapur/Kadiri Groundnut; Bagepalli/Tumakuru Ragi & Copra; Anakapalli Jaggery; Jagtial/Kangeyam Sesame",
        "hub_spec": "Ragi (>340mg Ca), Aflatoxin-Negative Groundnut, 99.95% Sesame, Natural Jaggery",
        "target_buyers": "Health/Millet Exporters, Oil Expellers, Chikki & Organic Sweetener Processors",
    },
    {
        "track": "Track 6: Seafood / Shrimp Exporters, Feed Mills & Port Traders",
        "pattern": r"shrimp|prawn|seafood|aquafeed|\blentil\b|yellow pea|peas|import|export|exim",
        "tariff_edge": "Seafood/crustaceans among top India->Canada food lines + Port TRQ pulse & potash trade",
        "primary_belts": "Kakinada, Bhimavaram, Nellore, Chennai, Krishnapatnam, Visakhapatnam, Thoothukudi, Kochi",
        "hub_spec": "Yellow Feed Maize (<13.5% Moist, >68% Starch), Broken Rice, Non-GM Soy Meal",
        "target_buyers": "Coastal Shrimp Feed Mills, Marine Exporters, Port Pulse Importers & Container EXIM Houses",
    },
]


def classify_canada_track(text: str) -> str:
    low = str(text or "").lower()
    for item in CANADA_CEPA_TRACKS:
        if re.search(item["pattern"], low):
            return item["track"]
    return ""


def build_buyer_pitch(track: str, title: str, state: str) -> str:
    clean_name = re.sub(r"\s+", " ", str(title or "").strip())[:34]
    short_track = track.split(": ", 1)[-1]
    return (
        f"Namaskaram {clean_name}! ONSFC Agri (Gooty NH-44 Hub) supplies sortex-cleaned, lab-tested 5-25 MT origin lots for {short_track} ({state}) — "
        f"built for India-Canada CEPA duty-free exports (97.77% lines zeroed). Share your spec & weekly off-take rate?"
    )


def build_supply_pitch(track: str, title: str, crops: str) -> str:
    clean_name = re.sub(r"\s+", " ", str(title or "").strip())[:34]
    short_track = track.split(": ", 1)[-1]
    return (
        f"Namaskaram {clean_name}! ONSFC Agri Hub is directly procuring clean dry harvest lots for {short_track} ({crops[:58]}) for Rice/Spice/RTE Canada-CEPA exporters & Indian mills with digital weighbridge & same-day RTGS/UPI. Share ready load?"
    )


def prepare_buyers() -> pd.DataFrame:
    frames = []
    if os.path.exists(EXIM_BUYERS_CSV):
        ex = pd.read_csv(EXIM_BUYERS_CSV, dtype=str).fillna("")
        ex["source_dataset"] = "EXIM_FoodProcessing_Buyers"
        frames.append(ex)
    if os.path.exists(SLIM_BUYERS_CSV):
        sl = pd.read_csv(SLIM_BUYERS_CSV, dtype=str).fillna("")
        sl["source_dataset"] = "Verified_Master_Directory"
        frames.append(sl)
    if not frames:
        return pd.DataFrame()

    raw = pd.concat(frames, ignore_index=True).fillna("")
    blob = (
        raw["title"] + " " + raw["category"] + " " + raw.get("vertical", pd.Series("", index=raw.index))
    ).str.lower()
    is_noise = blob.apply(lambda t: any(tok in t for tok in us_pack.BUYER_RETAIL_CAFE_NOISE))
    raw["canada_cepa_track"] = blob.apply(classify_canada_track)
    df = raw[(raw["canada_cepa_track"].ne("")) & (~is_noise)].copy()

    df["mobile_10_digit"] = df["mobile_10_digit"].apply(lambda x: x if re.match(r"^[6-9]\d{9}$", str(x)) else "")
    df["email_clean"] = df.get("emails", pd.Series("", index=df.index)).apply(
        lambda e: "" if "%" in str(e) else str(e).strip()
    )
    df = df[df["mobile_10_digit"].ne("") | df["email_clean"].ne("")].copy()

    df["has_mob"] = df["mobile_10_digit"].ne("").astype(int)
    df["has_email"] = df["email_clean"].ne("").astype(int)
    df["rev_num"] = pd.to_numeric(df.get("review_count", 0), errors="coerce").fillna(0)
    df = df.sort_values(by=["has_email", "has_mob", "rev_num"], ascending=[False, False, False])

    df["_dedup"] = (
        df["title"].str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
        + "_"
        + df["mobile_10_digit"]
        + "_"
        + df["email_clean"].str.lower()
    )
    df = df.drop_duplicates(subset=["_dedup"]).drop(columns=["_dedup"]).copy()
    df["state_region"] = df.get("state_region", pd.Series("", index=df.index))
    df["whatsapp_pitch"] = [
        build_buyer_pitch(tr, nm, st or "India EXIM")
        for tr, nm, st in zip(df["canada_cepa_track"], df["title"], df["state_region"])
    ]
    df["click_to_whatsapp_url"] = [
        us_pack.bounded_wa_url(m, "Namaskaram! ONSFC India-Canada CEPA Supply")
        for m in df["mobile_10_digit"]
    ]
    return df


def prepare_suppliers() -> pd.DataFrame:
    if not os.path.exists(SUPPLY_MASTER_CSV):
        return pd.DataFrame()
    sup = pd.read_csv(SUPPLY_MASTER_CSV, dtype=str).fillna("")
    blob = (
        sup["title"] + " " + sup["category"] + " " + sup["primary_origin_crops"] + " " + sup["origin_crop_belt"]
    ).str.lower()
    sup["canada_cepa_track"] = blob.apply(classify_canada_track)
    df = sup[sup["canada_cepa_track"].ne("")].copy()

    df["mobile_10_digit"] = df["mobile_10_digit"].apply(lambda x: x if re.match(r"^[6-9]\d{9}$", str(x)) else "")
    df["mx_verified_emails"] = df["mx_verified_emails"].apply(lambda e: "" if "%" in str(e) else str(e).strip())
    df = df[df["mobile_10_digit"].ne("") | df["mx_verified_emails"].ne("")].copy()

    df["has_mob"] = df["mobile_10_digit"].ne("").astype(int)
    df["has_mx"] = df["mx_status"].isin(["mx_valid", "a_only"]).astype(int)
    df["is_fpo_or_farm"] = df["supply_tier"].str.contains("Tier 1", na=False).astype(int)
    df = df.sort_values(by=["has_mob", "is_fpo_or_farm", "has_mx"], ascending=[False, False, False])
    df["cepa_procurement_pitch"] = [
        build_supply_pitch(tr, nm, cr)
        for tr, nm, cr in zip(df["canada_cepa_track"], df["title"], df["primary_origin_crops"])
    ]
    df["click_to_whatsapp_url"] = [
        us_pack.bounded_wa_url(m, "Namaskaram! ONSFC India-Canada CEPA Harvest")
        for m in df["mobile_10_digit"]
    ]
    return df


def sample_balanced(df: pd.DataFrame, max_rows: int = 300) -> pd.DataFrame:
    if len(df) <= max_rows:
        return df.copy()
    per_track = max(30, max_rows // len(CANADA_CEPA_TRACKS))
    chosen = []
    used = set()
    for t in CANADA_CEPA_TRACKS:
        sub = df[df["canada_cepa_track"] == t["track"]].head(per_track)
        chosen.append(sub)
        used.update(sub.index)
    out = pd.concat(chosen)
    if len(out) < max_rows:
        rem = df[~df.index.isin(used)].head(max_rows - len(out))
        out = pd.concat([out, rem])
    return out.head(max_rows).copy()


def build_workbook(buyers_all: pd.DataFrame, supply_all: pd.DataFrame) -> None:
    wb = Workbook()

    ws1 = wb.active
    ws1.title = "India_Canada_CEPA_Strategy"
    ws1["A1"] = "ONSFC Agri Solutions — Dec 12, 2026 India–Canada CEPA Procurement & Profit Playbook"
    ws1["A1"].font = us_pack.TITLE_FONT
    ws1.merge_cells("A1:E1")
    ws1["A2"] = "Canada eliminates 97.77% tariff lines (>90% Indian agri/processed foods duty-free) | Target: CAD 70B by 2030 (formal signing 2027)"
    ws1["A2"].font = Font(italic=True, color="475569", size=10)
    ws1.merge_cells("A2:E2")

    ws1.append([])
    ws1.append(["Metric", "Queued / Verified Status", "Strategic Profit & Arbitrage Guidance"])
    ws1.append(["Export & Processing Buyers Queued (Sheet 2)", "=COUNTA(CEPA_Buyer_Queue_300!C4:C303)", "Rice Export Mills, RTE/Idli-Dosa Mixes, Turmeric/Spices, Dal/Snacks & Port EXIM"])
    ws1.append(["4-State Origin Supply Queued (Sheet 3)", "=COUNTA(CEPA_Supply_Queue_300!C4:C303)", "FPOs, Direct Farms, APMC Mandis, Millers & Potash/Fertilizer Village Kendras"])
    ws1.append(["India Fertilizer Cost Gain (Canadian Potash)", "Zero Import Duty on Canadian Potash", "Lowers Paddy, Turmeric, Chilli & Cotton grower input costs across 4 South Indian states"])
    ws1.append(["Canadian Pulse Import TRQ Watch-List", "Calibrated TRQ: Yellow Peas & Masoor", "Procure Tropical Toor/Urad/Desi Chana from farms; broker TRQ Yellow Peas at ports"])

    ws1.append([])
    ws1.append(["CEPA Track", "India–Canada Tariff Edge", "Primary 4-State Supply Belts", "Gooty Hub Spec", "Target Multi-Sector Buyers"])
    hdr_row = ws1.max_row
    for item in CANADA_CEPA_TRACKS:
        ws1.append([item["track"], item["tariff_edge"], item["primary_belts"], item["hub_spec"], item["target_buyers"]])
    us_pack.style_table(ws1, hdr_row, {1: 42, 2: 40, 3: 46, 4: 38, 5: 42})

    ws2 = wb.create_sheet("CEPA_Buyer_Queue_300")
    ws2["A1"] = "Top 300 Rice Export Mills, RTE/Diaspora Foods, Spices, Dal/Snack & Port Buyers (India–Canada CEPA)"
    ws2["A1"].font = us_pack.TITLE_FONT
    ws2.merge_cells("A1:I1")
    ws2.append([])
    ws2.append(["Track", "Category", "Company / Mill / Exporter", "Mobile (10d)", "Email", "Website", "Open WhatsApp Chat (<=255 chars)", "WhatsApp CEPA Pitch", "Address"])
    us_pack.style_table(ws2, 3, {1: 38, 2: 24, 3: 32, 4: 14, 5: 28, 6: 26, 7: 22, 8: 55, 9: 36})

    for row_idx, (_, r) in enumerate(sample_balanced(buyers_all, 300).iterrows(), start=4):
        ws2.append([
            r["canada_cepa_track"], r.get("category", ""), r.get("title", ""), r["mobile_10_digit"],
            r["email_clean"], r.get("website", ""), "WhatsApp Buyer" if r["click_to_whatsapp_url"] else "",
            r["whatsapp_pitch"], r.get("address", ""),
        ])
        if r["click_to_whatsapp_url"]:
            cell = ws2.cell(row_idx, 7)
            cell.hyperlink = r["click_to_whatsapp_url"]
            cell.font = Font(color="059669", bold=True, underline="single")

    ws3 = wb.create_sheet("CEPA_Supply_Queue_300")
    ws3["A1"] = "Top 300 4-State FPOs, Commercial Farms & Mandis Supplying India–Canada CEPA Export Crops"
    ws3["A1"].font = us_pack.TITLE_FONT
    ws3.merge_cells("A1:J1")
    ws3.append([])
    ws3.append(["Track", "Supply Tier", "FPO / Farm / APMC Name", "State", "Crop Belt", "Mobile (10d)", "MX Email", "Open WhatsApp Chat (<=255 chars)", "Procurement Pitch", "Address"])
    us_pack.style_table(ws3, 3, {1: 38, 2: 28, 3: 34, 4: 16, 5: 24, 6: 14, 7: 26, 8: 22, 9: 55, 10: 36})

    for row_idx, (_, r) in enumerate(sample_balanced(supply_all, 300).iterrows(), start=4):
        ws3.append([
            r["canada_cepa_track"], r.get("supply_tier", ""), r.get("title", ""), r.get("state_region", ""),
            r.get("origin_crop_belt", ""), r["mobile_10_digit"], r["mx_verified_emails"],
            "WhatsApp Supplier" if r["click_to_whatsapp_url"] else "", r["cepa_procurement_pitch"], r.get("address", ""),
        ])
        if r["click_to_whatsapp_url"]:
            cell = ws3.cell(row_idx, 8)
            cell.hyperlink = r["click_to_whatsapp_url"]
            cell.font = Font(color="059669", bold=True, underline="single")

    ws4 = wb.create_sheet("CEPA_Track_Summary")
    ws4["A1"] = "ONSFC India–Canada CEPA — Full Matched Buyer & Supply Coverage Across 6 Tracks"
    ws4["A1"].font = us_pack.TITLE_FONT
    ws4.merge_cells("A1:G1")
    ws4.append([])
    ws4.append(["CEPA Track", "Total Buyers", "Buyers (Mobile)", "Buyers (Email)", "Total 4-State Supply Nodes", "Supply (Mobile)", "Supply (MX Email)"])
    us_pack.style_table(ws4, 3, {1: 46, 2: 14, 3: 16, 4: 16, 5: 24, 6: 16, 7: 18})

    for item in CANADA_CEPA_TRACKS:
        tr = item["track"]
        bm = buyers_all[buyers_all["canada_cepa_track"] == tr]
        sm = supply_all[supply_all["canada_cepa_track"] == tr]
        ws4.append([
            tr, len(bm), int(bm["mobile_10_digit"].ne("").sum()) if len(bm) else 0,
            int(bm["email_clean"].ne("").sum()) if len(bm) else 0,
            len(sm), int(sm["mobile_10_digit"].ne("").sum()) if len(sm) else 0,
            int(sm["mx_verified_emails"].ne("").sum()) if len(sm) else 0,
        ])

    wb.save(OUT_XLSX)


def main() -> None:
    buyers = prepare_buyers()
    supply = prepare_suppliers()

    buyer_cols = [
        c for c in [
            "canada_cepa_track", "state_region", "preferred_language", "title", "category",
            "mobile_10_digit", "whatsapp_e164", "email_clean", "website", "whatsapp_pitch",
            "click_to_whatsapp_url", "address", "review_count", "source_dataset", "link",
        ] if c in buyers.columns
    ]
    supply_cols = [
        c for c in [
            "canada_cepa_track", "supply_tier", "state_region", "origin_crop_belt", "primary_origin_crops",
            "title", "category", "mobile_10_digit", "whatsapp_e164", "mx_verified_emails",
            "mx_status", "website", "cepa_procurement_pitch", "click_to_whatsapp_url", "address", "link",
        ] if c in supply.columns
    ]

    buyers[buyer_cols].to_csv(OUT_BUYERS_CSV, index=False, encoding="utf-8-sig")
    supply[supply_cols].to_csv(OUT_SUPPLY_CSV, index=False, encoding="utf-8-sig")
    build_workbook(buyers, supply)

    with contextlib.closing(sqlite3.connect(DB_PATH)) as conn:
        buyers[buyer_cols].to_sql("india_canada_cepa_buyers", conn, if_exists="replace", index=False)
        supply[supply_cols].to_sql("india_canada_cepa_supply", conn, if_exists="replace", index=False)
        conn.commit()

    print(
        f"✓ India-Canada CEPA Buyers: {len(buyers)} (mob={int(buyers['mobile_10_digit'].ne('').sum())}, email={int(buyers['email_clean'].ne('').sum())}) -> {OUT_BUYERS_CSV}"
    )
    print(
        f"✓ India-Canada CEPA Supply: {len(supply)} (mob={int(supply['mobile_10_digit'].ne('').sum())}, mx={int(supply['mx_verified_emails'].ne('').sum())}) -> {OUT_SUPPLY_CSV}"
    )
    print(f"✓ India-Canada CEPA Workbook -> {OUT_XLSX} [{os.path.getsize(OUT_XLSX)/1024:.1f} KB]")


if __name__ == "__main__":
    main()
