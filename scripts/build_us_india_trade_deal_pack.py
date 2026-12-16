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
SCRIPTS_DIR = os.path.join(ROOT, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from harvest_us_india_trade_buyers import is_us_india_b2b_row  # noqa: E402
import prepare_multilingual_launch_kit as pml  # noqa: E402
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
        "pattern": r"turmeric|haldi|curcumin|oleoresin",
        "tariff_edge": "Preferential US Spice Access + Test-Once Mutual Standard Recognition (Dec 15, 2026)",
        "primary_belts": "Nizamabad, Armoor, Korutla (TG); Duggirala, Kadapa, Proddatur (AP); Erode, Gobichettipalayam (TN); Chamarajanagar (KA)",
        "hub_spec": "Moisture < 10%, ETO-Free, Curcumin 3.0%–5.5%+",
        "target_buyers": "Oleoresin Extractors, Clean-Label Spice Exporters, Pharma/Nutraceutical Houses",
    },
    {
        "track": "Track 2: Oilseeds Basket (Sesame, Groundnut & Castor)",
        "pattern": r"\bsesame\b|\bgingelly\b|\btil\b|\bcastor\b|groundnut|oil mill|oil refinery|solvent extraction",
        "tariff_edge": "New US Export Opening for Oilseeds + Reduced FDA Double-Testing",
        "primary_belts": "Jagtial, Gadwal (TG); Anantapur, Kadiri, Kalyandurg, Srikakulam (AP); Challakere, Pavagada (KA); Kangeyam, Erode (TN)",
        "hub_spec": "99.95% Optical Sortex White/Black Sesame; Aflatoxin-Negative HPS Peanuts; >47% Castor",
        "target_buyers": "Tahini & US Sesame Exporters, Groundnut/Gingelly Expellers, Castor Oil Plants",
    },
    {
        "track": "Track 3: Export Spices Basket (Chillies, Pepper, Coriander, Ginger)",
        "pattern": r"chilli|chili|\bpepper\b|cardamom|coriander|fenugreek|cumin|byadgi|\bteja\b|ginger|\bspice\b|masala",
        "tariff_edge": "Preferred US Whole/Ground Spice Opening + Mutual Standards Recognition",
        "primary_belts": "Guntur, Warangal, Byadgi (Chillies); Coorg, Hassan, Chikmagalur, Theni (Pepper/Ginger/Cardamom); Jammalamadugu (Coriander)",
        "hub_spec": "Teja 70k-90k SHU; Byadgi 120-160 ASTA; Pepper 550-600 GL; Destoned & Metal Checked",
        "target_buyers": "Masala Conglomerates, US Spice Packagers, Oleoresin & Volatile Oil Processors",
    },
    {
        "track": "Track 4: Dry Milling/Ball Copra & Coconut Oilseeds",
        "pattern": r"copra|coconut|desiccated",
        "tariff_edge": "US Preferential Coconut Products, Agroforestry & Virgin Oil Track",
        "primary_belts": "Tiptur, Arsikere, Tumakuru, Mysuru (KA); Pollachi, Kangeyam, Udumalpet (TN); Konaseema / Amalapuram (AP)",
        "hub_spec": "Sulfur-Free, Moisture < 6.0%, >65% Virgin Oil Recovery",
        "target_buyers": "Virgin Coconut Oil Plants, Desiccated Powder Mills, US Agroforestry Importers",
    },
    {
        "track": "Track 5: Raw Cashew (RCN) & Dry Seedless Tamarind",
        "pattern": r"cashew|kaju|tamarind",
        "tariff_edge": "Preferential Access for Value-Added Tree Nuts, Dried/Tamarind Extracts",
        "primary_belts": "Panruti, Ariyalur (TN) & Palasa, Srikakulam, Kakinada (AP) [Cashew]; Kadiri, Hindupur, Madakasira, Bagepalli (Tamarind)",
        "hub_spec": "48-52 lbs KOR RCN (<9% Moist); Fiber/Seed-Free Clean Tamarind Slab",
        "target_buyers": "W240/W320 Cashew Processors, Tamarind Concentrate & Dried Fruit/Nut Exporters",
    },
    {
        "track": "Track 6: Karnataka Coffee (70%+ Share) & Nilgiri Tea",
        "pattern": r"\bcoffee\b|\btea\b|arabica|robusta|\baraku\b|nilgiri|coonoor|chikkamagaluru|chikmagalur",
        "tariff_edge": "Karnataka grows 70%+ of India's Coffee; preferential US entry for Coffee, Tea & Extracts",
        "primary_belts": "Chikkamagaluru, Coorg/Madikeri, Hassan, Sakleshpur (KA); Araku Valley (AP); Nilgiris, Coonoor, Valparai (TN)",
        "hub_spec": "Plantation A / Cherry AB Parchment < 11% Moisture; Orthodox/CTC Export Lots",
        "target_buyers": "Specialty Roasters, Instant Coffee Spray-Dry Plants, Beverage EXIM Houses",
    },
    {
        "track": "Track 7: Marine (Karnataka/AP Coast) & Non-GM Shrimp Feed",
        "pattern": r"\bsoy\b|soybean|soyabean|\bsoya\b|moringa|protein concentrate|de-oiled|oilcake|oil meal|aquafeed|aqua feed|shrimp|prawn|seafood|marine|fishery|fish feed|fish meal|aquaculture",
        "tariff_edge": "Advantageous US Marine Duties (Mangaluru/Udupi/Karwar + Coastal AP) + GM Feed Ban",
        "primary_belts": "Mangaluru, Udupi, Karwar, Malpe (KA Coast); Kakinada, Bhimavaram, Nellore (AP); Bidar/Adilabad Non-GM Soy",
        "hub_spec": "Identity-Preserved Non-GM Certified Lots; Feed Maize (<13.5% Moist); Aflatoxin < 20 ppb",
        "target_buyers": "Coastal Shrimp & Fish Feed Mills, Marine Seafood Exporters, Non-GM Soy Extractors",
    },
    {
        "track": "Track 8: Basmati & Export Sortex Rice Mills",
        "pattern": r"basmati|rice exporter|sona masoori|parboiled|\bmodern rice mill\b|rice mill|rice wholesaler",
        "tariff_edge": "New US Opening for Basmati + Indian Non-Basmati Farmers Protected",
        "primary_belts": "Kurnool, Nandyal, Gangavathi, Sindhanur, Miryalaguda, Nellore, Thanjavur, Karnal, Amritsar",
        "hub_spec": "12–14M Aged Sona Masoori BPT 5204 & Long-Grain Sortex (<12% Moist, 0.00% Stones)",
        "target_buyers": "US Ethnic Rice Exporters, Modern Sortex Rice Mills, Wholesale Rice Super-Stockists",
    },
    {
        "track": "Track 9: Processed Foods, RTE, Dry Fruits & US EXIM",
        "pattern": r"ready to eat|processed food|food processing|food product|food manufacturer|food factory|agro food|instant mix|papad|pickle|vermicelli|namkeen|sweets|snacks|chikki|dry fruit|bakery|apeda|agricultural commodities|exim|export|import",
        "tariff_edge": "US Processed Food Opening + Mutual Standard Recognition ('Test Once') Cuts Compliance Cost",
        "primary_belts": "Bengaluru, Hyderabad, Chennai, Guntur, Vijayawada, Coimbatore, Madurai, Pune, Mumbai",
        "hub_spec": "Triple-Screened 1.2mm Idli Broken, Desi Chana/Besan, Roasted Dalia, HPS Kernels, Clean Spices",
        "target_buyers": "RTE Meal Factories, Snack/Namkeen Exporters, Dry Fruit/Nut Packers & APEDA EXIM Houses",
    },
    {
        "track": "Track 10: Generic Pharma Maize-Starch, Aerospace/Apparel Canteens",
        "pattern": r"pharma|nutraceutical|capsule|excipient|starch|tapioca|sizing|textile mill|garment|corrugated|kraft|canteen|cater|cafeteria|hostel|\bmess\b|biomass|briquette",
        "tariff_edge": "Tariff-Free Generic Medicines + Karnataka 65% Aerospace, 16% Electronics & 20% Apparel Boom",
        "primary_belts": "Bagepalli/Devanahalli/Belagavi Aerospace Corridor; Jigani/Pashamylaram/Parawada Pharma SEZs; Peenya/Tiruppur",
        "hub_spec": "Pharma/Sizing Maize Starch, Corrugated Carton Maize, Bulk Hostel Rice/Dal/Ragi & Boiler Briquettes",
        "target_buyers": "API/Capsule Pharma Plants, Aerospace/SEZ Factory Canteens, Apparel Mills & Corrugated Packagers",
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


def build_trade_buyer_pitch(track: str, title: str, state: str, lang: str = "English") -> str:
    clean_name = re.sub(r"\s+", " ", str(title or "").strip())[:32]
    short_track = track.split(": ", 1)[-1][:44]
    if "Kannada" in lang:
        return (
            f"ನಮಸ್ಕಾರ {clean_name} ಸರ್! ONSFC Agri (ಬಾಗೇಪಲ್ಲಿ-ಗುತ್ತಿ NH-44 ಹಬ್) - {short_track} ಗಾಗಿ ನೇರ 5-25 ಟನ್ Sortex ಮಾಲು ({state}). "
            f"US-India Deal 'Test-Once' ದರ್ಜೆ! ರೇಟ್ ಲಿಸ್ಟ್ ಕಳುಹಿಸಲೇ?"
        )
    if "Tamil" in lang:
        return (
            f"வணக்கம் சார் {clean_name}! ONSFC Agri (NH-44 ஹப்) - {short_track} ({state}) 5-25 டன் நேரடி Sortex சப்ளை (US-India Export தரத்தில்). "
            f"இன்றைய விலை பட்டியல் அனுப்பலாமா?"
        )
    if "Telugu" in lang:
        return (
            f"నమస్కారం {clean_name} గారు! ONSFC Agri (గుత్తి NH-44 హబ్) - {short_track} ({state}) కోసం నేరుగా 5-25 టన్నుల Sortex సరుకు (US-India Deal). "
            f"ఈరోజు రేట్ షీట్ పంపమంటారా?"
        )
    return (
        f"Namaskaram {clean_name}! ONSFC Agri (Gooty/Bagepalli NH-44 Hubs) supplies lab-tested 5-25 MT origin lots for {short_track} ({state}) — "
        f"built for US-India $500B Trade Deal ('Test Once' quality). Share weekly off-take rate?"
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
    ind_v = raw.get("industrial_vertical", pd.Series("", index=raw.index))
    text_blob = (raw["title"] + " " + raw["category"] + " " + ind_v).str.lower()

    # Keep genuine US-India B2B off-takers (exclude retail cafes/wet fish stalls/medical shops/plumbers)
    is_valid_b2b = [
        is_us_india_b2b_row(t, c) for t, c in zip(raw["title"], raw["category"])
    ]
    raw["trade_deal_track"] = text_blob.apply(classify_track)
    df = raw[raw["trade_deal_track"].ne("") & pd.Series(is_valid_b2b, index=raw.index)].copy()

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
    st_lang = df["address"].apply(pml.detect_state_and_language)
    df["state_region"] = st_lang.apply(lambda x: x[0])
    df["preferred_language"] = st_lang.apply(lambda x: x[1])
    df["whatsapp_pitch"] = [
        build_trade_buyer_pitch(tr, nm, st, lg)
        for tr, nm, st, lg in zip(df["trade_deal_track"], df["title"], df["state_region"], df["preferred_language"])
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
    ws1.append(["Export & Industrial Buyers Queued (Top 300 Sheet)", "=COUNTA(Export_Buyer_Queue_300!C4:C303)", "10 Tracks: Marine, Coffee/Tea, Spices, Oilseeds, Basmati, Processed Foods, Pharma Starch & SEZ Canteens"])
    ws1.append(["Origin Supply Partners Queued (Top 300 Sheet)", "=COUNTA(TradeDeal_Supply_Queue_300!C4:C303)", "4-State FPOs, Direct Commercial Farms, APMCs & Decorticators"])
    ws1.append(["Shielded Farm Sectors (Zero US/GM Imports)", "Dairy, Maize, Ragi, Millets, Poultry, Cereals, Ethanol", "Karnataka milk, ragi & maize + AP cereals/poultry feed markets stay 100% protected"])
    ws1.append(["Mutual Standards Win ('Test Once')", "Lower Double-Testing Costs", "Boosts Spices, Oilseeds, Basmati, Coffee & Processed Foods entering $3T US import market"])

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
