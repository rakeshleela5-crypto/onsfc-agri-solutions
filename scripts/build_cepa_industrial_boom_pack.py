#!/usr/bin/env python3
"""
ONSFC Agri Solutions - India-Canada CEPA Industrial Boom Alignment Builder.

Creates the dedicated actionable launch pack for downstream growth sectors highlighted in
the Dec 2026 India-Canada CEPA rollout:
- Track 1: EV, Machinery & IT Industrial Canteens, Caterers & Staff Hostels (Karnataka 0% / 111 IT sectors)
- Track 2: Corrugated Box, Kraft Paper & Maize/Tapioca Starch Packaging
- Track 3: Textiles & Apparel (18% -> 0%): Sizing Starch, Spinning & Dyeing Boilers
- Track 4: Leather & Footwear (20% -> 0%): Tanneries, Shoe Factories & Biomass Boilers
- Track 5: Furniture, Coir & Craft Exporters (18% -> 0%)

Outputs:
- data/launch_packs/ONSFC_CEPA_Industrial_Boom_Buyers.csv
- data/launch_packs/ONSFC_CEPA_Industrial_Boom_Command_Book.xlsx
- SQLite table `cepa_industrial_boom_buyers` in data/onsfc_database.db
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
import prepare_multilingual_launch_kit as pml  # noqa: E402
from harvest_cepa_industrial_boom_buyers import (  # noqa: E402
    CEPA_INDUSTRIAL_TRACK_DEFS,
    classify_cepa_industrial_track,
)

SLIM_BUYERS_CSV = os.path.join(DATA_DIR, "ONSFC_CallReady_Slim_Verified.csv")
IND_BUYERS_CSV = os.path.join(DATA_DIR, "ONSFC_Industrial_FoodProcessing_Exporters.csv")
SUPPLY_HUB_CSV = os.path.join(SUPPLY_DIR, "ONSFC_Supply_Pack_4_Gooty_Bagepalli_Origin_Supply_0_150km.csv")
DB_PATH = os.path.join(DATA_DIR, "onsfc_database.db")

OUT_CSV = os.path.join(LAUNCH_DIR, "ONSFC_CEPA_Industrial_Boom_Buyers.csv")
OUT_XLSX = os.path.join(LAUNCH_DIR, "ONSFC_CEPA_Industrial_Boom_Command_Book.xlsx")

CLUSTER_HUB_PATTERNS: List[tuple[str, str]] = [
    ("Peenya-Dabaspet-Nelamangala (BLR North-West)", r"peenya|dabaspet|nelamangala|yeshwanthpur"),
    ("Bommasandra-Jigani-Electronic City (BLR South)", r"bommasandra|jigani|electronic city|electronics city|attibele|chandapura"),
    ("Whitefield-ITPL-Hoskote (BLR East)", r"whitefield|itpl|mahadevapura|hoskote|marathahalli|bellandur"),
    ("Karnataka EV-Auto Belt (Bidadi-Kolar-Tumakuru-Doddaballapur)", r"bidadi|kolar|narasapura|vemagal|malur|tumakuru|tumkur|doddaballapur|devanahalli|channapatna"),
    ("Hosur-Krishnagiri SIPCOT EV Corridor", r"hosur|krishnagiri|sipcot"),
    ("Leather & Footwear Tannery Belt (Ambur-Ranipet-Vaniyambadi)", r"ambur|ranipet|vaniyambadi|vellore|pernambut"),
    ("South India Textile & Apparel Belt (Tiruppur-Erode-Coimbatore-Adoni)", r"tiruppur|tirupur|erode|coimbatore|palladam|perundurai|karur|adoni|hindupur"),
    ("Chennai-Sriperumbudur-Oragadam-Sri City Industrial", r"sriperumbudur|oragadam|sri city|ambattur|guindy|chennai"),
]

TRACK_PLAYBOOK: Dict[str, Dict[str, str]] = {
    CEPA_INDUSTRIAL_TRACK_DEFS[0][0]: {
        "cepa_edge": "Karnataka EV parts (25%->0%), Machinery (9%/8%->0%) & 111 IT sectors drive 3-shift canteen & PG food volume",
        "onsfc_pitch_crops": "Aged Sona Masoori BPT 5204 Rice (1:2.8 yield), Unpolished Toor Dal, Idli Broken Rice, Groundnut Oil, Ragi",
        "origin_hub": "Bagepalli Gateway Hub -> NH-44 (1-2.5 hrs to Peenya / Whitefield / E-City / Narasapura)",
    },
    CEPA_INDUSTRIAL_TRACK_DEFS[1][0]: {
        "cepa_edge": "Every 0%-duty EV/Machinery/Garment/Footwear/Decor container ships in corrugated cartons bonded with maize/tapioca starch",
        "onsfc_pitch_crops": "Industrial Maize Grain / Corn & Tapioca Sizing/Adhesive Starch, Unbleached Agro Pulp",
        "origin_hub": "Gooty Mother Hub & Bagepalli Gateway Hub -> NH-44 Corrugators (Peenya, Bommasandra, Hosur)",
    },
    CEPA_INDUSTRIAL_TRACK_DEFS[2][0]: {
        "cepa_edge": "Canadian duty 18% -> 0% on Textiles & Apparel -> higher cotton spinning, yarn sizing starch & dyeing boiler shifts",
        "onsfc_pitch_crops": "Maize Sizing Starch Grade, Raw Kapas/Cottonseed, Rice Husk & Groundnut Shell Steam-Boiler Fuel",
        "origin_hub": "Gooty/Adoni/Guntur & Bagepalli -> Tiruppur, Erode, Doddaballapur, Peenya & Coimbatore",
    },
    CEPA_INDUSTRIAL_TRACK_DEFS[3][0]: {
        "cepa_edge": "Canadian duty 20% -> 0% on Leather & Footwear -> higher tannery steam drum & shoe-factory canteen demand",
        "onsfc_pitch_crops": "Crushed Groundnut Shell & Rice Husk Boiler Briquettes + Factory Mess Bulk Rice/Dal/Groundnut Oil",
        "origin_hub": "Gooty/Chittoor/Bagepalli Corridor -> Ambur, Ranipet, Vaniyambadi, Vellore & Chennai",
    },
    CEPA_INDUSTRIAL_TRACK_DEFS[4][0]: {
        "cepa_edge": "Canadian duty 18% -> 0% on Furniture, Decor & Crafts -> Karnataka Coir/Matting, Coco Pith & Wood Exporters",
        "onsfc_pitch_crops": "Coir Fiber, Dried Copra Shells, Tamarind Industrial Gum & Biomass Pellets",
        "origin_hub": "Bagepalli-Tumakuru-Tiptur-Pollachi Origin Agroforestry Loop",
    },
}


def detect_cluster_hub(address: str) -> str:
    low = str(address or "").lower()
    for label, pat in CLUSTER_HUB_PATTERNS:
        if re.search(pat, low):
            return label
    st, _ = pml.detect_state_and_language(low)
    return f"{st} Industrial Zone"


def build_cepa_boom_pitch(lang: str, track: str, title: str, crops: str) -> tuple[str, str]:
    clean_name = re.sub(r"\s+", " ", str(title or "").strip())[:34]
    short_crops = ", ".join([c.strip() for c in crops.split(",")[:3]])
    is_canteen = "Track 1:" in track
    if "Kannada" in lang:
        if is_canteen:
            wa = f"ನಮಸ್ಕಾರ {clean_name} ಸರ್! ONSFC Agri (ಬಾಗೇಪಲ್ಲಿ-ಗುತ್ತಿ NH-44 ಹಬ್) - ನಿಮ್ಮ ಕ್ಯಾಂಟೀನ್/ಹಾಸ್ಟೆಲ್‌ಗೆ ರೈತರಿಂದ ನೇರ {short_crops} (Sortex, 0% ಕಲ್ಲು) ಸಪ್ಲೈ. 25kg ಟ್ರಯಲ್ / ರೇಟ್ ಲಿಸ್ಟ್ ಕಳುಹಿಸಲೇ?"
            call = f"ನಮಸ್ಕಾರ ಸರ್, ONSFC ಬಾಗೇಪಲ್ಲಿ ಹಬ್ ನಿಂದ - ಕಾರ್ಖಾನೆ ಕ್ಯಾಂಟೀನ್‌ಗೆ ನೇರ {short_crops} ಸಪ್ಲೈ ಮಾಡುತ್ತೇವೆ, ರೇಟ್ ಕಳುಹಿಸಲೇ?"
        else:
            wa = f"ನಮಸ್ಕಾರ {clean_name} ಸರ್! ONSFC Agri (NH-44 ಹಬ್) - Canada 0% ರಫ್ತು ಶಿಫ್ಟ್‌ಗಳಿಗೆ ನೇರ {short_crops} (5-25 ಟನ್) ಬಲ್ಕ್ ಸಪ್ಲೈ. ಇಂದಿನ ರೇಟ್ ಲಿಸ್ಟ್ ಬೇಕೇ?"
            call = f"ನಮಸ್ಕಾರ ಸರ್, ONSFC Agri ನಿಂದ - ಫ್ಯಾಕ್ಟರಿ/ಬಾಯ್ಲರ್‌ಗೆ ನೇರ {short_crops} ಬಲ್ಕ್ ಸಪ್ಲೈ ಮಾಡುತ್ತೇವೆ, ಇಂದಿನ ರೇಟ್ ಕಳುಹಿಸಲೇ?"
    elif "Tamil" in lang:
        if is_canteen:
            wa = f"வணக்கம் சார் {clean_name}! ONSFC Agri (NH-44 ஹப்) - உங்கள் தொழிற்சாலை கேன்டீன்/ஹாஸ்டலுக்கு விவசாயிகளிடமிருந்து நேரடி {short_crops} (Sortex, கல் இல்லாதது) மொத்த சப்ளை. இன்றைய விலை பட்டியல் அனுப்பலாமா?"
            call = f"வணக்கம் சார், ONSFC Agri-லிருந்து - கேன்டீனுக்கு நேரடி {short_crops} மொத்த விலையில் சப்ளை செய்கிறோம், விலை அனுப்பலாமா?"
        else:
            wa = f"வணக்கம் சார் {clean_name}! ONSFC Agri - கனடா 0% வரி ஏற்றுமதி யூனிட்களுக்கு {short_crops} (5-25 டன் நேரடி சப்ளை: ஸ்டார்ச்/ஹஸ்க்/பாய்லர் எரிபொருள்). இன்றைய விலை அனுப்பலாமா?"
            call = f"வணக்கம் சார், ONSFC Agri-லிருந்து - தொழிற்சாலை/பாய்லருக்கு நேரடி {short_crops} சப்ளை செய்கிறோம், விலை அனுப்பலாமா?"
    elif "Telugu" in lang:
        wa = f"నమస్కారం {clean_name} గారు! ONSFC Agri (గుత్తి NH-44 హబ్) - మీ ఫ్యాక్టరీ/క్యాంటీన్‌కు రైతుల నుండి నేరుగా {short_crops} (Sortex 5-25 టన్లు) సప్లై. ఈరోజు రేట్ పంపమంటారా?"
        call = f"నమస్కారం అండీ, ONSFC గుత్తి హబ్ నుండి - నేరుగా {short_crops} బల్క్ సప్లై చేస్తాము, రేట్ పంపమంటారా?"
    else:
        wa = f"Namaskaram {clean_name}! ONSFC Agri (Gooty/Bagepalli NH-44 Hubs) supplies direct farm-origin 5-25 MT {short_crops} for India-Canada CEPA growth facilities. May we WhatsApp today's rate card?"
        call = f"Namaskaram from ONSFC Agri - direct origin {short_crops} for your facility. May we share today's FOR rate sheet?"
    return wa, call


def prepare_boom_buyers() -> pd.DataFrame:
    frames = []
    for src, label in ((IND_BUYERS_CSV, "Industrial_EXIM"), (SLIM_BUYERS_CSV, "Slim_Master")):
        if os.path.exists(src):
            part = pd.read_csv(src, dtype=str).fillna("")
            part["source_dataset"] = label
            frames.append(part)
    if not frames:
        return pd.DataFrame()

    raw = pd.concat(frames, ignore_index=True).fillna("")
    # Keep businesses matching our 5 CEPA Industrial Boom tracks
    raw["cepa_boom_track"] = [
        classify_cepa_industrial_track(t, c) for t, c in zip(raw["title"], raw["category"])
    ]
    df = raw[raw["cepa_boom_track"].ne("")].copy()

    # Keep only valid mobile or clean email contacts
    df["mobile_10_digit"] = df["mobile_10_digit"].apply(
        lambda x: x if re.match(r"^[6-9]\d{9}$", str(x)) else ""
    )
    df["email_clean"] = df.get("emails", pd.Series("", index=df.index)).apply(
        lambda e: "" if "%" in str(e) else str(e).strip()
    )
    df = df[df["mobile_10_digit"].ne("") | df["email_clean"].ne("")].copy()

    # Focus on our industrial boom geographies & all explicit industrial catering/packaging/tannery/textile matches
    st_lang = df["address"].apply(pml.detect_state_and_language)
    df["state_region"] = st_lang.apply(lambda x: x[0])
    df["preferred_language"] = st_lang.apply(lambda x: x[1])
    df["industrial_cluster"] = df["address"].apply(detect_cluster_hub)
    is_target_cluster = df["industrial_cluster"].str.contains(
        r"Peenya|Bommasandra|Whitefield|Karnataka EV|Hosur|Leather|Textile|Chennai-Sriperumbudur",
        regex=True,
    )
    is_strong_b2b_vert = (
        df["cepa_boom_track"].ne(CEPA_INDUSTRIAL_TRACK_DEFS[0][0])
        | df["title"].str.lower().str.contains(r"canteen|cater|corporate|industrial|mess|hostel|cafeteria|compass|sodexo", regex=True)
        | df["category"].str.lower().str.contains(r"cater|dormitory|hostel|cafeteria", regex=True)
    )
    df = df[is_target_cluster | is_strong_b2b_vert].copy()

    df["has_mob"] = df["mobile_10_digit"].ne("").astype(int)
    df["has_email"] = df["email_clean"].ne("").astype(int)
    df["priority_cluster"] = df["industrial_cluster"].str.contains(
        r"Peenya|Bommasandra|Whitefield|Karnataka EV|Hosur|Leather|Textile", regex=True
    ).astype(int)
    df["rev_num"] = pd.to_numeric(df.get("review_count", 0), errors="coerce").fillna(0)

    df = df.sort_values(
        by=["priority_cluster", "has_email", "has_mob", "rev_num"],
        ascending=[False, False, False, False],
    )
    df["_dedup"] = (
        df["title"].str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
        + "_"
        + df["mobile_10_digit"]
        + "_"
        + df["email_clean"].str.lower()
    )
    df = df.drop_duplicates(subset=["_dedup"]).drop(columns=["_dedup"]).copy()

    df["suggested_hero_commodities"] = [
        TRACK_PLAYBOOK[tr]["onsfc_pitch_crops"] for tr in df["cepa_boom_track"]
    ]
    pitches = [
        build_cepa_boom_pitch(lang, tr, t, cr)
        for lang, tr, t, cr in zip(
            df["preferred_language"], df["cepa_boom_track"], df["title"], df["suggested_hero_commodities"]
        )
    ]
    df["whatsapp_pitch_bilingual"] = [p[0] for p in pitches]
    df["cold_call_opener_local"] = [p[1] for p in pitches]
    df["click_to_whatsapp_url"] = [
        us_pack.bounded_wa_url(m, "Namaskaram! ONSFC Agri CEPA Industrial Desk")
        for m in df["mobile_10_digit"]
    ]
    return df


def sample_balanced(df: pd.DataFrame, max_rows: int = 300) -> pd.DataFrame:
    if len(df) <= max_rows:
        return df.copy()
    per_track = max(35, max_rows // len(CEPA_INDUSTRIAL_TRACK_DEFS))
    chosen = []
    used = set()
    for tr, _ in CEPA_INDUSTRIAL_TRACK_DEFS:
        sub = df[df["cepa_boom_track"] == tr].head(per_track)
        chosen.append(sub)
        used.update(sub.index)
    out = pd.concat(chosen)
    if len(out) < max_rows:
        rem = df[~df.index.isin(used)].head(max_rows - len(out))
        out = pd.concat([out, rem])
    return out.head(max_rows).copy()


def build_workbook(buyers_all: pd.DataFrame) -> None:
    wb = Workbook()

    ws1 = wb.active
    ws1.title = "CEPA_Industrial_Strategy"
    ws1["A1"] = "ONSFC Agri Solutions — India-Canada CEPA Industrial Boom & Karnataka Duty-Free Playbook"
    ws1["A1"].font = us_pack.TITLE_FONT
    ws1.merge_cells("A1:E1")
    ws1["A2"] = "Targets 0%-duty EV/Machinery/IT Factory Canteens, Corrugated Packaging, Textiles (18%->0%), Leather (20%->0%) & Coir/Furniture (18%->0%)"
    ws1["A2"].font = Font(italic=True, color="475569", size=10)
    ws1.merge_cells("A2:E2")

    ws1.append([])
    ws1.append(["Track", "Canada CEPA Growth Catalyst", "ONSFC Agro-Inputs / Bulk Ration Pitch", "Nearest ONSFC Origin Corridor", "Total Matched Buyers"])
    hdr_row = ws1.max_row
    for tr, _ in CEPA_INDUSTRIAL_TRACK_DEFS:
        info = TRACK_PLAYBOOK[tr]
        cnt = int((buyers_all["cepa_boom_track"] == tr).sum())
        ws1.append([tr, info["cepa_edge"], info["onsfc_pitch_crops"], info["origin_hub"], cnt])
    us_pack.style_table(ws1, hdr_row, {1: 42, 2: 46, 3: 44, 4: 42, 5: 18})

    ws2 = wb.create_sheet("Top300_Priority_Buyers")
    ws2["A1"] = "Top 300 Priority Karnataka EV/IT Canteens, Textile Sizing, Leather Boilers & Corrugated Packaging Buyers"
    ws2["A1"].font = us_pack.TITLE_FONT
    ws2.merge_cells("A1:J1")
    ws2.append([])
    ws2.append(["Track", "Industrial Cluster", "Company / Factory / Caterer", "Language", "Mobile (10d)", "Email", "Open WhatsApp Chat", "Bilingual Pitch (KN/TA/TE/EN)", "Cold-Call Opener", "Address"])
    us_pack.style_table(ws2, 3, {1: 38, 2: 34, 3: 32, 4: 18, 5: 14, 6: 26, 7: 20, 8: 56, 9: 46, 10: 36})

    for row_idx, (_, r) in enumerate(sample_balanced(buyers_all, 300).iterrows(), start=4):
        ws2.append([
            r["cepa_boom_track"], r["industrial_cluster"], r.get("title", ""), r["preferred_language"],
            r["mobile_10_digit"], r["email_clean"],
            "WhatsApp Buyer" if r["click_to_whatsapp_url"] else "",
            r["whatsapp_pitch_bilingual"], r["cold_call_opener_local"], r.get("address", ""),
        ])
        if r["click_to_whatsapp_url"]:
            cell = ws2.cell(row_idx, 7)
            cell.hyperlink = r["click_to_whatsapp_url"]
            cell.font = Font(color="059669", bold=True, underline="single")

    ws3 = wb.create_sheet("Cluster_Track_Summary")
    ws3["A1"] = "Coverage Summary by CEPA Track & Industrial Belt"
    ws3["A1"].font = us_pack.TITLE_FONT
    ws3.merge_cells("A1:E1")
    ws3.append([])
    ws3.append(["CEPA Industrial Track", "Total Buyers", "Unique 10d Mobiles", "Email-Enriched Buyers", "Karnataka / TN Priority Cluster Hits"])
    us_pack.style_table(ws3, 3, {1: 48, 2: 16, 3: 18, 4: 20, 5: 28})
    for tr, _ in CEPA_INDUSTRIAL_TRACK_DEFS:
        sub = buyers_all[buyers_all["cepa_boom_track"] == tr]
        mobs = int(sub["mobile_10_digit"].replace("", pd.NA).dropna().nunique())
        ems = int(sub["email_clean"].ne("").sum())
        pri = int(sub["priority_cluster"].sum())
        ws3.append([tr, len(sub), mobs, ems, pri])

    if os.path.exists(SUPPLY_HUB_CSV):
        ws4 = wb.create_sheet("Origin_Supply_Gooty_Bagepalli")
        ws4["A1"] = "Gooty Mother Hub & Bagepalli Gateway (0-150 km Origin Supply Feeding Industrial Demand)"
        ws4["A1"].font = us_pack.TITLE_FONT
        ws4.merge_cells("A1:G1")
        ws4.append([])
        ws4.append(["Nearest Hub", "Distance km", "Supply Tier", "State", "Crops", "Entity Name", "Mobile (10d)"])
        us_pack.style_table(ws4, 3, {1: 24, 2: 14, 3: 34, 4: 16, 5: 34, 6: 34, 7: 14})
        sup = pd.read_csv(SUPPLY_HUB_CSV, dtype=str).fillna("").head(250)
        for _, r in sup.iterrows():
            ws4.append([
                r.get("nearest_hub", ""), r.get("nearest_hub_km", ""), r.get("supply_tier", ""),
                r.get("state_region", ""), r.get("primary_origin_crops", ""),
                r.get("title", ""), r.get("mobile_10_digit", ""),
            ])

    wb.save(OUT_XLSX)


def main() -> None:
    buyers = prepare_boom_buyers()
    cols = [
        c for c in [
            "cepa_boom_track", "industrial_cluster", "state_region", "preferred_language",
            "title", "category", "mobile_10_digit", "whatsapp_e164", "email_clean", "website",
            "suggested_hero_commodities", "whatsapp_pitch_bilingual", "cold_call_opener_local",
            "click_to_whatsapp_url", "address", "review_rating", "review_count", "source_dataset", "link",
        ] if c in buyers.columns
    ]
    buyers[cols].to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    build_workbook(buyers)

    with contextlib.closing(sqlite3.connect(DB_PATH)) as conn:
        buyers[cols].to_sql("cepa_industrial_boom_buyers", conn, if_exists="replace", index=False)
        conn.commit()

    uniq_mobs = int(buyers["mobile_10_digit"].replace("", pd.NA).dropna().nunique())
    ems = int(buyers["email_clean"].ne("").sum())
    print(f"✓ CEPA Industrial Boom Buyers: {len(buyers)} ({uniq_mobs} unique mobiles, {ems} with email) -> {OUT_CSV}")
    print(f"✓ CEPA Industrial Boom Workbook -> {OUT_XLSX} [{os.path.getsize(OUT_XLSX)/1024:.1f} KB]")


if __name__ == "__main__":
    main()
