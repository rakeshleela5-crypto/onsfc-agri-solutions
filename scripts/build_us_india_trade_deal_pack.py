#!/usr/bin/env python3
"""
ONSFC Agri Solutions - December 2026 US-India Trade Deal Alignment Engine.

Builds targeted 4-state farmer/FPO procurement queues, South India EXIM buyer lists,
and an actionable 4-sheet Excel Command Book (`ONSFC_US_India_TradeDeal_Command_Book.xlsx`)
aligned with the India-United States Interim Bilateral Trade Agreement across 7 dry-crop tracks.
"""

from __future__ import annotations

import contextlib
import os
import re
import sqlite3
import sys
import urllib.parse
from typing import Dict, List, Tuple

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
DATA_DIR = os.path.join(ROOT, "data")
LAUNCH_DIR = os.path.join(DATA_DIR, "launch_packs")
SUPPLY_DIR = os.path.join(DATA_DIR, "supply")
os.makedirs(LAUNCH_DIR, exist_ok=True)

EXIM_BUYERS_CSV = os.path.join(DATA_DIR, "ONSFC_Industrial_FoodProcessing_Exporters.csv")
SLIM_BUYERS_CSV = os.path.join(DATA_DIR, "ONSFC_CallReady_Slim_Verified.csv")
SUPPLY_MASTER_CSV = os.path.join(SUPPLY_DIR, "ONSFC_Supply_Pack_2_CropBelt_FPO_Mandi_Brokers_Verified.csv")
DB_PATH = os.path.join(DATA_DIR, "onsfc_database.db")

OUT_BUYERS_CSV = os.path.join(LAUNCH_DIR, "ONSFC_US_India_TradeDeal_EXIM_Buyers.csv")
OUT_SUPPLY_CSV = os.path.join(LAUNCH_DIR, "ONSFC_US_India_TradeDeal_Supply_Aggregators.csv")
OUT_XLSX = os.path.join(LAUNCH_DIR, "ONSFC_US_India_TradeDeal_Command_Book.xlsx")

HEADER_FILL = PatternFill(start_color="065F46", end_color="065F46", fill_type="solid")
HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)
TITLE_FONT = Font(bold=True, color="064E3B", size=14)
THIN_BORDER = Border(
    left=Side(style="thin", color="CBD5E1"),
    right=Side(style="thin", color="CBD5E1"),
    top=Side(style="thin", color="CBD5E1"),
    bottom=Side(style="thin", color="CBD5E1"),
)

# Notice coffee shops/cafes excluded when matching commercial tea/coffee/spice trade buyers
BUYER_RETAIL_CAFE_NOISE = (
    "cafe", "coffee shop", "coffee house", "tea stall", "chai", "bubble tea",
    "bakery", "ice cream", "pizza", "burger", "restaurant", "bistro", "bar & grill",
)

TRADE_DEAL_TRACKS: List[Dict[str, str]] = [
    {
        "track": "Track 1: Dry Turmeric & Curcumin (Haldi)",
        "pattern": r"turmeric|haldi|curcumin",
        "tariff_edge": "Preferential US Spice Access (zero/reduced barriers vs regional peers)",
        "primary_belts": "Nizamabad, Armoor, Korutla (TG); Duggirala, Kadapa, Proddatur (AP); Erode, Gobichettipalayam (TN); Chamarajanagar (KA)",
        "hub_spec": "Moisture < 10%, ETO-Free, Curcumin 3.0%–5.5%+",
        "target_buyers": "Oleoresin Extractors, Clean-Label Spice Exporters, Pharma/Nutraceutical Houses",
    },
    {
        "track": "Track 2: Sortex Sesame & Castor Oilseeds",
        "pattern": r"\bsesame\b|\bgingelly\b|\btil\b|\bcastor\b",
        "tariff_edge": "Optimized US Oilseeds & Industrial Derivative Market Entry",
        "primary_belts": "Jagtial, Gadwal, Jadcherla (TG); Srikakulam, Kalyandurg, Prakasam (AP); Kangeyam, Erode, Tindivanam (TN); Pavagada (KA)",
        "hub_spec": "99.95% Optical Sortex White/Black Sesame; >47% Oil Bold Castor",
        "target_buyers": "Tahini & US Bakery Sesame Exporters, Gingelly Mills, Castor Oil/Sebacic Chemical Plants",
    },
    {
        "track": "Track 3: Export Spices Basket (Chillies, Pepper, Coriander, Ginger)",
        "pattern": r"chilli|chili|\bpepper\b|cardamom|coriander|fenugreek|cumin|byadgi|\bteja\b|ginger|oleoresin",
        "tariff_edge": "Explicit US Preferential Access Across India's Whole & Ground Spice Basket",
        "primary_belts": "Guntur, Warangal, Byadgi (Chillies); Coorg, Hassan, Chikmagalur, Theni (Pepper/Ginger/Cardamom); Jammalamadugu (Coriander)",
        "hub_spec": "Teja 70k-90k SHU; Byadgi 120-160 ASTA; Pepper 550-600 GL; Destoned & Metal Checked",
        "target_buyers": "Masala Conglomerates, US Spice Packagers, Oleoresin & Volatile Oil Processors",
    },
    {
        "track": "Track 4: Dry Milling/Ball Copra & Coconut Oilseeds",
        "pattern": r"copra|coconut|desiccated",
        "tariff_edge": "US Preferential Coconut Products, Agroforestry & Vegetable Wax/Oil Track",
        "primary_belts": "Tiptur, Arsikere, Tumakuru, Mysuru (KA); Pollachi, Kangeyam, Udumalpet (TN); Konaseema / Amalapuram (AP)",
        "hub_spec": "Sulfur-Free, Moisture < 6.0%, >65% Virgin Oil Recovery",
        "target_buyers": "Virgin Coconut Oil Plants, Desiccated Powder Mills, US Agroforestry Food Importers",
    },
    {
        "track": "Track 5: Raw Cashew (RCN) & Dry Seedless Tamarind",
        "pattern": r"cashew|kaju|tamarind",
        "tariff_edge": "Preferential Access for Value-Added Agroforestry, Tree Nuts & Processed Pulps",
        "primary_belts": "Panruti, Ariyalur, Cuddalore (TN) & Palasa, Srikakulam, Kakinada (AP) [Cashew]; Kadiri, Hindupur, Madakasira, Bagepalli (Tamarind)",
        "hub_spec": "48-52 lbs KOR RCN (<9% Moist); Fiber/Seed-Free Clean Tamarind Slab",
        "target_buyers": "W240/W320 Cashew Kernels Processors, Tamarind Concentrate & Paste Exporters",
    },
    {
        "track": "Track 6: Green Coffee Beans & Nilgiri Tea",
        "pattern": r"\bcoffee\b|\btea\b|arabica|robusta|\baraku\b|nilgiri|coonoor|chikkamagaluru|chikmagalur",
        "tariff_edge": "Preferential US Entry for Coffee, Tea & Soluble Extracts / Concentrates",
        "primary_belts": "Chikkamagaluru, Coorg/Madikeri, Hassan, Sakleshpur (KA); Araku Valley (AP); Nilgiris, Coonoor, Valparai (TN)",
        "hub_spec": "Plantation A / Cherry AB Parchment < 11% Moisture; Orthodox/CTC Export Lots",
        "target_buyers": "Specialty Roasters, Instant Coffee Spray-Dry Plants, Global Beverage EXIM Houses",
    },
    {
        "track": "Track 7: Non-GM Soy / Protein Meals, Moringa & Shrimp Feed",
        "pattern": r"\bsoy\b|soybean|soyabean|\bsoya\b|moringa|protein concentrate|de-oiled|oilcake|oil meal|aquafeed|shrimp|prawn feed|fish meal",
        "tariff_edge": "US Boost to Indian Shrimp Exports & Non-GM Protein Concentrates (GM Imports Stay Banned)",
        "primary_belts": "Adilabad, Nizamabad, Metpally (TG); Bidar, Haveri (KA) [Non-GM Soy]; Karur, Dindigul, Anantapur [Moringa]; Kakinada/Bhimavaram [Aquafeed]",
        "hub_spec": "Identity-Preserved Non-GM Certified Lots; Aflatoxin < 20 ppb",
        "target_buyers": "Coastal AP Shrimp Feed Mills, Non-GM Soy Protein Extractors, US Nutraceutical Botanical Buyers",
    },
]


def classify_track(text: str) -> str:
    low = str(text or "").lower()
    for item in TRADE_DEAL_TRACKS:
        if re.search(item["pattern"], low):
            return item["track"]
    return ""


def bounded_wa_url(mobile_10: str, prefix: str = "Namaskaram! ONSFC Agri US-India Export Desk") -> str:
    mob = re.sub(r"\D", "", str(mobile_10 or ""))
    if not re.match(r"^[6-9]\d{9}$", mob):
        return ""
    return f"https://wa.me/91{mob}?text={urllib.parse.quote(prefix[:75])}"


def build_trade_buyer_pitch(track: str, title: str, state: str) -> str:
    clean_name = re.sub(r"\s+", " ", str(title or "").strip())[:34]
    short_track = track.split(": ", 1)[-1]
    return (
        f"Namaskaram {clean_name}! ONSFC Agri (Gooty NH-44 Hub) supplies sortex-cleaned, moisture & lab-tested origin lots for {short_track} across {state}. "
        f"Aligned with the new US-India export corridor (zero middlemen, 5-25 MT truckloads). Share your current spec & weekly requirement?"
    )


def build_trade_supply_pitch(track: str, title: str, crops: str) -> str:
    clean_name = re.sub(r"\s+", " ", str(title or "").strip())[:34]
    short_track = track.split(": ", 1)[-1]
    return (
        f"Namaskaram {clean_name}! ONSFC Agri Hub is procuring 5-25 MT dry lots for {short_track} ({crops[:60]}) for export factories with digital weighbridge & same-day RTGS/UPI. Share ready stock & rate?"
    )


def style_table(ws, header_row: int, col_widths: Dict[int, int]) -> None:
    for col_idx, w in col_widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = w
    for cell in ws[header_row]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = THIN_BORDER
    ws.freeze_panes = f"A{header_row + 1}"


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
    text_blob = (
        raw["title"] + " " + raw["category"] + " " + raw.get("vertical", pd.Series("", index=raw.index))
    ).str.lower()

    # Drop consumer retail coffee shops/cafes/restaurants from B2B processor/exporter matching
    is_noise = text_blob.apply(lambda t: any(tok in t for tok in BUYER_RETAIL_CAFE_NOISE))
    raw["trade_deal_track"] = text_blob.apply(classify_track)
    df = raw[(raw["trade_deal_track"].ne("")) & (~is_noise)].copy()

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
        build_trade_buyer_pitch(tr, nm, st or "South India")
        for tr, nm, st in zip(df["trade_deal_track"], df["title"], df["state_region"])
    ]
    df["click_to_whatsapp_url"] = [
        bounded_wa_url(m, "Namaskaram! ONSFC Agri US-India Export Supply")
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
    sup["trade_deal_track"] = blob.apply(classify_track)
    df = sup[sup["trade_deal_track"].ne("")].copy()

    df["mobile_10_digit"] = df["mobile_10_digit"].apply(lambda x: x if re.match(r"^[6-9]\d{9}$", str(x)) else "")
    df["mx_verified_emails"] = df["mx_verified_emails"].apply(lambda e: "" if "%" in str(e) else str(e).strip())
    df = df[df["mobile_10_digit"].ne("") | df["mx_verified_emails"].ne("")].copy()

    df["has_mob"] = df["mobile_10_digit"].ne("").astype(int)
    df["has_mx"] = df["mx_status"].isin(["mx_valid", "a_only"]).astype(int)
    df["is_fpo_or_farm"] = df["supply_tier"].str.contains("Tier 1", na=False).astype(int)
    df = df.sort_values(by=["has_mob", "is_fpo_or_farm", "has_mx"], ascending=[False, False, False])
    df["trade_procurement_pitch"] = [
        build_trade_supply_pitch(tr, nm, cr)
        for tr, nm, cr in zip(df["trade_deal_track"], df["title"], df["primary_origin_crops"])
    ]
    df["click_to_whatsapp_url"] = [
        bounded_wa_url(m, "Namaskaram! ONSFC Direct Export Crop Procurement")
        for m in df["mobile_10_digit"]
    ]
    return df


def sample_balanced_300(df: pd.DataFrame, max_rows: int = 300) -> pd.DataFrame:
    """Pick top rows balanced cleanly across all 7 US-India trade tracks."""
    if len(df) <= max_rows:
        return df.copy()
    per_track = max(25, max_rows // len(TRADE_DEAL_TRACKS))
    chosen = []
    used_idx = set()
    for t in TRADE_DEAL_TRACKS:
        sub = df[df["trade_deal_track"] == t["track"]].head(per_track)
        chosen.append(sub)
        used_idx.update(sub.index)
    out = pd.concat(chosen)
    if len(out) < max_rows:
        rem = df[~df.index.isin(used_idx)].head(max_rows - len(out))
        out = pd.concat([out, rem])
    return out.head(max_rows).copy()


def build_workbook(buyers_all: pd.DataFrame, supply_all: pd.DataFrame) -> None:
    wb = Workbook()

    # Sheet 1: Strategy & Protected Sector Matrix
    ws1 = wb.active
    ws1.title = "US_India_TradeDeal_Strategy"
    ws1["A1"] = "ONSFC Agri Solutions — December 2026 US–India Trade Deal Procurement & EXIM Action Playbook"
    ws1["A1"].font = TITLE_FONT
    ws1.merge_cells("A1:G1")
    ws1["A2"] = "Live Execution Summary | Top 300 Export Buyers -> Export_Buyer_Queue_300 | Top 300 Supply Aggregators -> TradeDeal_Supply_Queue_300"
    ws1["A2"].font = Font(italic=True, color="475569", size=10)
    ws1.merge_cells("A2:G2")

    ws1.append([])
    ws1.append(["Metric", "Queued / Verified Count", "Notes"])
    ws1.append(["Export Buyers Queued (Top 300 Sheet)", "=COUNTA(Export_Buyer_Queue_300!C4:C303)", "Balanced across Spices, Turmeric, Coffee/Tea, Sesame/Castor, Copra, Cashew & Aquafeed"])
    ws1.append(["Origin Supply Partners Queued (Top 300 Sheet)", "=COUNTA(TradeDeal_Supply_Queue_300!C4:C303)", "4-State FPOs, Direct Commercial Farms, APMCs & Decorticators"])
    ws1.append(["Shielded Domestic Staples (India Tariff Protected)", "Protected (Zero US Import Cuts)", "Non-Basmati Sona Masoori, RNR 15048, Toor Dal, Bengal Gram, Urad, Ragi, Wheat"])
    ws1.append(["Watch-List Risk Items", "Quota US Cotton & DDG/Soy Oil", "Focus Cotton on verified mill contracts; prioritize Spices/Oilseeds/Coffee over raw feed corn"])

    ws1.append([])
    ws1.append(["Trade Track", "US–India Deal Tariff Edge", "Primary 4-State Procurement Belts", "Gooty Hub Grading Spec", "Target EXIM / Industrial Buyers"])
    hdr_row = ws1.max_row
    for item in TRADE_DEAL_TRACKS:
        ws1.append([item["track"], item["tariff_edge"], item["primary_belts"], item["hub_spec"], item["target_buyers"]])
    style_table(ws1, hdr_row, {1: 38, 2: 36, 3: 48, 4: 38, 5: 42})

    # Sheet 2: Export Buyer Queue 300
    ws2 = wb.create_sheet("Export_Buyer_Queue_300")
    ws2["A1"] = "Top 300 South India EXIM, Spice, Coffee/Tea, Cashew, Copra & Aquafeed Buyers Aligned With US–India Deal"
    ws2["A1"].font = TITLE_FONT
    ws2.merge_cells("A1:I1")
    ws2.append([])
    ws2.append(["Track", "Category", "Company / Processor", "Mobile (10d)", "Email", "Website", "Open WhatsApp Chat (<=255 chars)", "WhatsApp B2B Pitch", "Address"])
    style_table(ws2, 3, {1: 34, 2: 24, 3: 32, 4: 14, 5: 28, 6: 26, 7: 22, 8: 55, 9: 36})

    b300 = sample_balanced_300(buyers_all, 300)
    for row_idx, (_, r) in enumerate(b300.iterrows(), start=4):
        ws2.append([
            r["trade_deal_track"],
            r.get("category", ""),
            r.get("title", ""),
            r["mobile_10_digit"],
            r["email_clean"],
            r.get("website", ""),
            "WhatsApp Buyer" if r["click_to_whatsapp_url"] else "",
            r["whatsapp_pitch"],
            r.get("address", ""),
        ])
        if r["click_to_whatsapp_url"]:
            cell = ws2.cell(row_idx, 7)
            cell.hyperlink = r["click_to_whatsapp_url"]
            cell.font = Font(color="059669", bold=True, underline="single")

    # Sheet 3: Supply Queue 300
    ws3 = wb.create_sheet("TradeDeal_Supply_Queue_300")
    ws3["A1"] = "Top 300 4-State Farmers, FPOs, Mandis & Crop Processors for US–India Trade Deal Procurement"
    ws3["A1"].font = TITLE_FONT
    ws3.merge_cells("A1:J1")
    ws3.append([])
    ws3.append(["Track", "Supply Tier", "FPO / Farm / APMC Name", "State", "Crop Belt", "Mobile (10d)", "MX Email", "Open WhatsApp Chat (<=255 chars)", "Procurement Pitch", "Address"])
    style_table(ws3, 3, {1: 34, 2: 28, 3: 34, 4: 16, 5: 24, 6: 14, 7: 26, 8: 22, 9: 55, 10: 36})

    s300 = sample_balanced_300(supply_all, 300)
    for row_idx, (_, r) in enumerate(s300.iterrows(), start=4):
        ws3.append([
            r["trade_deal_track"],
            r.get("supply_tier", ""),
            r.get("title", ""),
            r.get("state_region", ""),
            r.get("origin_crop_belt", ""),
            r["mobile_10_digit"],
            r["mx_verified_emails"],
            "WhatsApp Supplier" if r["click_to_whatsapp_url"] else "",
            r["trade_procurement_pitch"],
            r.get("address", ""),
        ])
        if r["click_to_whatsapp_url"]:
            cell = ws3.cell(row_idx, 8)
            cell.hyperlink = r["click_to_whatsapp_url"]
            cell.font = Font(color="059669", bold=True, underline="single")

    # Sheet 4: Track Summary
    ws4 = wb.create_sheet("Track_Summary")
    ws4["A1"] = "ONSFC US–India Trade Deal — Full Matched Buyer & Supply Coverage by Commodity Track"
    ws4["A1"].font = TITLE_FONT
    ws4.merge_cells("A1:G1")
    ws4.append([])
    ws4.append(["Trade Track", "Total Buyers", "Buyers (Mobile)", "Buyers (Email)", "Total 4-State Supply Nodes", "Supply (Mobile)", "Supply (MX Email)"])
    style_table(ws4, 3, {1: 42, 2: 14, 3: 16, 4: 16, 5: 24, 6: 16, 7: 18})

    for item in TRADE_DEAL_TRACKS:
        tr = item["track"]
        bm = buyers_all[buyers_all["trade_deal_track"] == tr]
        sm = supply_all[supply_all["trade_deal_track"] == tr]
        ws4.append([
            tr,
            len(bm),
            int(bm["mobile_10_digit"].ne("").sum()) if len(bm) else 0,
            int(bm["email_clean"].ne("").sum()) if len(bm) else 0,
            len(sm),
            int(sm["mobile_10_digit"].ne("").sum()) if len(sm) else 0,
            int(sm["mx_verified_emails"].ne("").sum()) if len(sm) else 0,
        ])

    wb.save(OUT_XLSX)


def main() -> None:
    buyers = prepare_buyers()
    supply = prepare_suppliers()

    buyer_cols = [
        c for c in [
            "trade_deal_track", "state_region", "preferred_language", "title", "category",
            "mobile_10_digit", "whatsapp_e164", "email_clean", "website", "whatsapp_pitch",
            "click_to_whatsapp_url", "address", "review_count", "source_dataset", "link",
        ] if c in buyers.columns
    ]
    supply_cols = [
        c for c in [
            "trade_deal_track", "supply_tier", "state_region", "origin_crop_belt", "primary_origin_crops",
            "title", "category", "mobile_10_digit", "whatsapp_e164", "mx_verified_emails",
            "mx_status", "website", "trade_procurement_pitch", "click_to_whatsapp_url", "address", "link",
        ] if c in supply.columns
    ]

    buyers[buyer_cols].to_csv(OUT_BUYERS_CSV, index=False, encoding="utf-8-sig")
    supply[supply_cols].to_csv(OUT_SUPPLY_CSV, index=False, encoding="utf-8-sig")
    build_workbook(buyers, supply)

    with contextlib.closing(sqlite3.connect(DB_PATH)) as conn:
        buyers[buyer_cols].to_sql("trade_deal_exim_buyers", conn, if_exists="replace", index=False)
        supply[supply_cols].to_sql("trade_deal_supply_partners", conn, if_exists="replace", index=False)
        conn.commit()

    print(
        f"✓ Trade Deal Buyers: {len(buyers)} (mob={int(buyers['mobile_10_digit'].ne('').sum())}, email={int(buyers['email_clean'].ne('').sum())}) -> {OUT_BUYERS_CSV}"
    )
    print(
        f"✓ Trade Deal Supply: {len(supply)} (mob={int(supply['mobile_10_digit'].ne('').sum())}, mx={int(supply['mx_verified_emails'].ne('').sum())}) -> {OUT_SUPPLY_CSV}"
    )
    print(f"✓ Trade Deal Workbook -> {OUT_XLSX} [{os.path.getsize(OUT_XLSX)/1024:.1f} KB]")


if __name__ == "__main__":
    main()
