#!/usr/bin/env python3
"""
ONSFC Global Trade Division - South India Original Manufacturers Supply Pack Builder.

Compiles verified Original Makers, Factory Floors, Foundries, Mills, Tanneries,
Hatcheries, Peeling Sheds, CDMO Pharma Plants, Karigar Workshops & Service Producers across
South India so ONSFC staff can procure direct from source and fulfill Export Buyers in
ONSFC_MultiSector_TradeDeal_Partners.csv across all 9 Trade Deal items.

Reuses email/MX enrichment & table styling helpers without duplicating logic, writing:
- data/launch_packs/ONSFC_MultiSector_Original_Manufacturers_Supply.csv
- data/launch_packs/ONSFC_MultiSector_Original_Manufacturers_Command_Book.xlsx
- SQLite table `multisector_original_manufacturers` in data/onsfc_database.db
"""

from __future__ import annotations

import contextlib
import json
import os
import re
import sqlite3
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font

ROOT = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
SCRIPTS_DIR = os.path.join(ROOT, "scripts")
DATA_DIR = os.path.join(ROOT, "data")
LAUNCH_DIR = os.path.join(DATA_DIR, "launch_packs")
os.makedirs(LAUNCH_DIR, exist_ok=True)
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import build_multisector_trade_deal_pack as msp  # noqa: E402
import build_us_india_trade_deal_pack as us_pack  # noqa: E402
import extract_emails_from_websites as eew  # noqa: E402
import prepare_multilingual_launch_kit as pml  # noqa: E402
from harvest_multisector_manufacturers import classify_original_maker_track  # noqa: E402
from harvest_multisector_trade_deal import MULTISECTOR_TRACK_DEFS  # noqa: E402

RAW_MAKERS_CSV = os.path.join(DATA_DIR, "_multisector_original_makers_raw.csv")
RAW_MULTI_CSV = os.path.join(DATA_DIR, "_multisector_non_agri_raw.csv")
RAW_CEPA_IND_CSV = os.path.join(DATA_DIR, "_cepa_industrial_boom_buyers_raw.csv")
RAW_US_CSV = os.path.join(DATA_DIR, "_us_india_trade_buyers_raw.csv")
BUYER_PARTNERS_CSV = os.path.join(LAUNCH_DIR, "ONSFC_MultiSector_TradeDeal_Partners.csv")
MOBILE_SITE_CACHE = os.path.join(DATA_DIR, "_scanned_factory_mobile_urls.json")
DB_PATH = os.path.join(DATA_DIR, "onsfc_database.db")

OUT_CSV = os.path.join(LAUNCH_DIR, "ONSFC_MultiSector_Original_Manufacturers_Supply.csv")
OUT_XLSX = os.path.join(LAUNCH_DIR, "ONSFC_MultiSector_Original_Manufacturers_Command_Book.xlsx")
OUT_MOBILE_CSV = os.path.join(LAUNCH_DIR, "ONSFC_Original_Makers_Mobile_Only.csv")
OUT_MOBILE_XLSX = os.path.join(LAUNCH_DIR, "ONSFC_Original_Makers_Mobile_Command_Book.xlsx")

SOUTH_INDIA_STATES = {"Karnataka", "Tamil Nadu", "Puducherry", "Andhra Pradesh", "Telangana"}

MAKER_ORIGIN_CLUSTERS: Dict[str, str] = {
    "Track 1: Textiles, Apparel & Garments (Canada 18%->0% | US $111B Market)": "Tiruppur, Somanur, Palladam, Erode, Karur, Salem, Coimbatore, Rajapalayam, Peenya, Doddaballapur, Hindupur, Pochampally, Dharmavaram, Gadwal, Guntur, Adoni",
    "Track 2: Leather, Footwear & Tanneries (Canada 20%->0% | US $30B Basket)": "Ambur, Ranipet, Vaniyambadi, Pernambut, Chromepet, Pallavaram, Madhavaram, Peenya Bengaluru, Hyderabad",
    "Track 3: EV Parts, Batteries & Auto Components (Canada 25%->0% | US Auto Quota)": "Bidadi, Narasapura, Vemagal, Bommasandra, Jigani, Peenya, Tumakuru, Belagavi, Hosur, Sriperumbudur, Oragadam, Coimbatore, Patancheru",
    "Track 4: Aerospace (US 0% KA 65%), Machinery & Electronics (Canada 9%/8%->0%)": "Devanahalli, Peenya, Belagavi, Electronic City, Bommasandra, Ambattur, Guindy, Coimbatore, Balanagar, Kushaiguda, Cherlapally, Visakhapatnam",
    "Track 5: Gems & Jewellery Exporters (Canada 9%->0% $21.67B | US $44B)": "Coimbatore, Thrissur, Machilipatnam, Hyderabad, Chennai, Bengaluru, Hosur, Vijayawada, Tirupati, Madurai",
    "Track 6: Furniture, Coir Decor, Wooden Toys & Sports (Canada 18%->0%)": "Channapatna, Kondapalli, Etikoppaka, Mysuru, Bengaluru, Pollachi, Kangeyam, Alappuzha, Tumakuru, Tiptur, Nilambur, Coimbatore",
    "Track 7: Generic Pharmaceuticals, APIs & Nutraceuticals (US Tariff-Free)": "Pashamylaram, Bollaram, Gaddapotharam, Kazipally, Jeedimetla, Parawada, Atchutapuram, Pydibhimavaram, Jigani, Bommasandra, Alathur, Cuddalore",
    "Track 8: Coastal Marine & Frozen Seafood Processing (Mangaluru/AP US & Canada)": "Bhimavaram, Amalapuram, Kakinada, Machilipatnam, Narsapur, Ongole, Nellore, Mangaluru, Malpe, Udupi, Kundapura, Karwar, Bhatkal, Thoothukudi, Kochi, Kollam",
    "Track 9: IT, Engineering Services & EXIM Freight Forwarders (Canada 111 Sectors | BLR #1)": "Bengaluru, Whitefield, Electronic City, Mysuru, Hyderabad, Chennai, Coimbatore, Visakhapatnam, Mangaluru, Kochi",
}


def detect_maker_tier_and_region(title: str, category: str, address: str) -> tuple[str, str, str]:
    st, lang = pml.detect_state_and_language(address)
    low_a = str(address or "").lower()
    if st == "India / EXIM Partner" and re.search(r"kerala|kochi|ernakulam|thrissur|alappuzha|kollam|nilambur|kozhikode|trivandrum|6[7-9]\d{4}", low_a):
        st, lang = "Kerala", "English"

    blob = f"{title or ''} | {category or ''}".lower()
    if re.search(r"hatchery|peeling|karigar|artisan|handloom|weaver|coir|wooden toy|channapatna|kondapalli|etikoppaka|saw mill", blob):
        tier = "Tier 2: GI Craft / Karigar / Hatchery Origin Cluster"
    elif re.search(r"cha|customs|freight|cfs|software|cad|cam|embedded|consulting|design", blob):
        tier = "Tier 3: Engineering Delivery & Registered CHA/CFS Origin"
    else:
        tier = "Tier 1: Original Manufacturer / Factory / Mill / Tannery / Plant"
    return tier, st, lang


def build_procurement_pitch(lang: str, track: str, title: str, state: str) -> tuple[str, str]:
    clean_name = re.sub(r"\s+", " ", str(title or "").strip())[:32]
    short_item = track.split(": ", 1)[-1].split(" (", 1)[0][:38]
    if "Kannada" in lang:
        wa = (
            f"ನಮಸ್ಕಾರ {clean_name} ಸರ್! ONSFC Global Trade Desk ({state}) - US & Canada ರಫ್ತುದಾರರಿಗೆ "
            f"ನೇರವಾಗಿ ಫ್ಯಾಕ್ಟರಿಯಿಂದ {short_item} ಖರೀದಿಸುತ್ತಿದ್ದೇವೆ. ದಯವಿಟ್ಟು ನಿಮ್ಮ OEM ಹೋಲ್‌ಸೇಲ್ ರೇಟ್ & MOQ ಕಳುಹಿಸಿ!"
        )
        call = f"ನಮಸ್ಕಾರ ಸರ್, ONSFC Trade Desk ನಿಂದ - US/Canada ರಫ್ತುದಾರರಿಗೆ ನೇರವಾಗಿ ನಿಮ್ಮ ಫ್ಯಾಕ್ಟರಿಯಿಂದ {short_item} ಖರೀದಿ ಮಾಡುತ್ತೇವೆ, ರೇಟ್ & MOQ ತಿಳಿಸಿ!"
    elif "Tamil" in lang:
        wa = (
            f"வணக்கம் சார் {clean_name}! ONSFC Global Trade Desk ({state}) - US & Canada ஏற்றுமதியாளர்களுக்கு "
            f"நேரடியாக தொழிற்சாலையிலிருந்து {short_item} கொள்முதல் செய்கிறோம். உங்கள் OEM மொத்த விலை & MOQ அனுப்பவும்!"
        )
        call = f"வணக்கம் சார், ONSFC Trade Desk-லிருந்து - US/Canada ஏற்றுமதி ஆர்டர்களுக்கு நேரடியாக உங்கள் தொழிற்சாலையிலிருந்து {short_item} வாங்குகிறோம், விலை அனுப்பலாமா?"
    elif "Telugu" in lang:
        wa = (
            f"నమస్కారం {clean_name} గారు! ONSFC Global Trade Desk ({state}) - US & Canada ఎక్స్‌పోర్టర్లకు "
            f"నేరుగా మీ ఫ్యాక్టరీ నుండి {short_item} కొనుగోలు చేస్తున్నాము. మీ OEM హోల్‌సేల్ రేట్ & MOQ షేర్ చేయగలరా?"
        )
        call = f"నమస్కారం అండీ, ONSFC Trade Desk నుండి - US/Canada ఎక్స్‌పోర్టర్లకు మీ ఫ్యాక్టరీ నుండి నేరుగా {short_item} కొంటాము, OEM రేట్ & MOQ పంపగలరా?"
    else:
        wa = (
            f"Namaskaram {clean_name}! ONSFC Global Trade Desk is procuring factory-direct lots of {short_item} ({state}) "
            f"to fulfill US & Canada Trade Deal export buyers. Please share your OEM wholesale catalog, ex-factory rate & MOQ?"
        )
        call = f"Namaskaram from ONSFC Trade Desk - procuring factory-direct {short_item} for US/Canada export buyers. Could you share OEM rates & MOQ?"
    return wa, call


SITE_MOB_RE = re.compile(
    r"(?:tel:|wa\.me/91|whatsapp|mob(?:ile)?|cell|call|contact|phone|\+91)[^\d\n]{0,18}(?:\+?91[\s\-]*)?0?([6-9]\d{4}[\s\-]?\d{5}|[6-9]\d{9})(?!\d)",
    re.IGNORECASE,
)


def fetch_factory_mobile(url: str) -> str:
    """Safely extract explicit Indian 10-digit mobile contact from a factory homepage/contact page."""
    u = str(url or "").strip()
    if not u.startswith("http") or any(h in u.lower() for h in eew.SKIP_HOSTS):
        return ""
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    for candidate in (u, u.rstrip("/") + "/contact", u.rstrip("/") + "/contact-us"):
        try:
            req = urllib.request.Request(candidate, headers=headers)
            with urllib.request.urlopen(req, timeout=4) as resp:
                ctype = resp.headers.get("Content-Type", "")
                if ctype and "text" not in ctype and "html" not in ctype:
                    continue
                body = resp.read(250000).decode("utf-8", errors="ignore")
                for m in SITE_MOB_RE.finditer(body):
                    cand = re.sub(r"\D", "", m.group(1))
                    if re.match(r"^[6-9]\d{9}$", cand) and len(set(cand)) > 3:
                        return cand
        except Exception:
            continue
    return ""


def rescue_mobiles_from_factory_websites(df: pd.DataFrame) -> pd.DataFrame:
    """Rescue verified 10-digit mobile numbers for landline-only factories from their own websites."""
    cache: Dict[str, str] = {}
    if os.path.exists(MOBILE_SITE_CACHE):
        try:
            cache = json.load(open(MOBILE_SITE_CACHE, encoding="utf-8"))
        except Exception:
            cache = {}

    need_mask = df["mobile_10_digit"].eq("") & df["website"].str.startswith("http")
    to_scan = [
        u for u in df.loc[need_mask, "website"].unique()
        if not any(h in u.lower() for h in eew.SKIP_HOSTS) and u not in cache
    ]
    if to_scan:
        print(f"Rescuing factory owner/sales mobiles from {len(to_scan)} landline-only websites (32 threads)...", flush=True)
        with ThreadPoolExecutor(max_workers=32) as pool:
            futs = {pool.submit(fetch_factory_mobile, u): u for u in to_scan}
            done = 0
            for fut in as_completed(futs):
                cache[futs[fut]] = fut.result()
                done += 1
                if done % 200 == 0 or done == len(to_scan):
                    hits = sum(1 for v in cache.values() if v)
                    print(f"  Mobile website scan {done}/{len(to_scan)} -> rescued sites: {hits}", flush=True)
        with open(MOBILE_SITE_CACHE, "w", encoding="utf-8") as cf:
            json.dump(cache, cf)

    out = df.copy()
    rescued = 0
    new_mobs = []
    new_wa = []
    for cur_m, w in zip(out["mobile_10_digit"], out["website"]):
        m = cur_m or cache.get(w, "")
        if not cur_m and m:
            rescued += 1
        new_mobs.append(m)
        new_wa.append(f"+91{m}" if m else "")
    out["mobile_10_digit"] = new_mobs
    out["whatsapp_e164"] = new_wa
    print(f"✓ Rescued +{rescued} verified factory mobile numbers from manufacturer websites.", flush=True)
    return out


def prepare_original_makers() -> pd.DataFrame:
    frames = []
    for src, label in (
        (RAW_MAKERS_CSV, "SouthIndia_Original_Makers_Harvest"),
        (RAW_MULTI_CSV, "MultiSector_Factory_Reclaim"),
        (RAW_CEPA_IND_CSV, "CEPA_Factory_Reclaim"),
        (RAW_US_CSV, "US_India_Factory_Reclaim"),
    ):
        if os.path.exists(src):
            part = pd.read_csv(src, dtype=str).fillna("")
            part["source_dataset"] = label
            frames.append(part)
    if not frames:
        return pd.DataFrame()

    raw = pd.concat(frames, ignore_index=True).fillna("")
    raw["maker_track"] = [
        classify_original_maker_track(t, c) for t, c in zip(raw.get("title", ""), raw.get("category", ""))
    ]
    df = raw[raw["maker_track"].ne("")].copy()

    # Focus on South India manufacturing & origin belts cleanly
    meta = [
        detect_maker_tier_and_region(t, c, a)
        for t, c, a in zip(df["title"], df["category"], df["address"])
    ]
    df["maker_tier"] = [m[0] for m in meta]
    df["state_region"] = [m[1] for m in meta]
    df["preferred_language"] = [m[2] for m in meta]
    df = df[df["state_region"].isin(SOUTH_INDIA_STATES | {"Kerala"})].copy()

    mob_re = re.compile(r"^(?:\+91[\s-]*)?(?:0)?([6-9]\d{4})\s(\d{5})$|^(?:\+91[\s-]*)?([6-9]\d{9})$")

    def extract_mob(ph: str) -> str:
        s = str(ph or "").strip()
        if mob_re.match(s):
            return re.sub(r"\D", "", s)[-10:]
        return ""

    df["mobile_10_digit"] = df["phone"].apply(extract_mob)
    df["whatsapp_e164"] = df["mobile_10_digit"].apply(lambda m: f"+91{m}" if m else "")
    df["email_initial"] = df.get("emails", pd.Series("", index=df.index)).apply(
        lambda e: "" if "%" in str(e) else str(e).strip()
    )
    df = df[
        df["mobile_10_digit"].ne("")
        | df["phone"].str.strip().ne("")
        | df["email_initial"].ne("")
        | df.get("website", pd.Series("", index=df.index)).str.startswith("http")
    ].copy()

    df["has_mob"] = df["mobile_10_digit"].ne("").astype(int)
    df["has_em_init"] = df["email_initial"].ne("").astype(int)
    df["is_direct_maker"] = df["maker_tier"].str.contains("Tier 1|Tier 2", regex=True).astype(int)
    df["rev_num"] = pd.to_numeric(df.get("review_count", 0), errors="coerce").fillna(0)
    df = df.sort_values(by=["is_direct_maker", "has_mob", "has_em_init", "rev_num"], ascending=[False, False, False, False])

    df["_dedup"] = (
        df["title"].str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
        + "_"
        + df["address"].str.lower().str.replace(r"[^a-z0-9]", "", regex=True).str[:40]
    )
    df = df.drop_duplicates(subset=["_dedup"]).drop(columns=["_dedup"]).copy()

    df = msp.scan_uncached_emails(df)
    df = rescue_mobiles_from_factory_websites(df)
    df = df[df["mobile_10_digit"].ne("") | df["phone"].str.strip().ne("") | df["email_clean"].ne("")].copy()

    buyer_counts: Dict[str, int] = {}
    if os.path.exists(BUYER_PARTNERS_CSV):
        bdf = pd.read_csv(BUYER_PARTNERS_CSV, usecols=["multisector_track"], dtype=str).fillna("")
        buyer_counts = bdf["multisector_track"].value_counts().to_dict()

    df["matched_export_buyers"] = df["maker_track"].map(lambda tr: str(buyer_counts.get(tr, 0)))
    df["suggested_hero_commodities"] = df["maker_track"].map(
        lambda tr: tr.split(": ", 1)[-1].split(" (", 1)[0]
    )
    pitches = [
        build_procurement_pitch(lg, tr, t, st)
        for lg, tr, t, st in zip(df["preferred_language"], df["maker_track"], df["title"], df["state_region"])
    ]
    df["procurement_whatsapp_bilingual"] = [p[0] for p in pitches]
    df["procurement_call_opener_local"] = [p[1] for p in pitches]
    df["click_to_whatsapp_url"] = [
        us_pack.bounded_wa_url(m, "Namaskaram! ONSFC Trade Desk Factory Sourcing")
        for m in df["mobile_10_digit"]
    ]
    df["has_mx"] = df["mx_status"].isin(["mx_valid", "a_only"]).astype(int)
    df = df.sort_values(by=["is_direct_maker", "has_mob", "has_mx", "rev_num"], ascending=[False, False, False, False]).copy()
    return df


def sample_balanced(df: pd.DataFrame, max_rows: int = 450) -> pd.DataFrame:
    if len(df) <= max_rows:
        return df.copy()
    per_track = max(35, max_rows // len(MULTISECTOR_TRACK_DEFS))
    chosen = []
    used = set()
    for tr, _ in MULTISECTOR_TRACK_DEFS:
        sub = df[df["maker_track"] == tr].head(per_track)
        chosen.append(sub)
        used.update(sub.index)
    out = pd.concat(chosen)
    if len(out) < max_rows:
        rem = df[~df.index.isin(used)].head(max_rows - len(out))
        out = pd.concat([out, rem])
    return out.head(max_rows).copy()


def build_workbook(makers: pd.DataFrame) -> None:
    wb = Workbook()

    ws1 = wb.active
    ws1.title = "Procurement_Vs_Buyer_Matrix"
    ws1["A1"] = "ONSFC Global Trade Division — South India Original Manufacturers Procurement Directory (9 Trade Deal Items)"
    ws1["A1"].font = us_pack.TITLE_FONT
    ws1.merge_cells("A1:E1")
    ws1["A2"] = "Procure Factory-Direct Across Karnataka, TN, AP, TS & Kerala -> Fulfill Ready US & Canada Export Buyers"
    ws1["A2"].font = Font(italic=True, color="475569", size=10)
    ws1.merge_cells("A2:E2")

    ws1.append([])
    ws1.append(["Trade Item Track", "South India Origin Manufacturing Belts", "Original Makers Found", "Verified 10d Mobiles", "Ready Export Buyers Waiting"])
    hdr_row = ws1.max_row
    buyer_counts: Dict[str, int] = {}
    if os.path.exists(BUYER_PARTNERS_CSV):
        bdf = pd.read_csv(BUYER_PARTNERS_CSV, usecols=["multisector_track"], dtype=str).fillna("")
        buyer_counts = bdf["multisector_track"].value_counts().to_dict()

    for tr, _ in MULTISECTOR_TRACK_DEFS:
        sub = makers[makers["maker_track"] == tr]
        um = int(sub["mobile_10_digit"].replace("", pd.NA).dropna().nunique()) if len(sub) else 0
        ws1.append([tr, MAKER_ORIGIN_CLUSTERS[tr], len(sub), um, buyer_counts.get(tr, 0)])
    us_pack.style_table(ws1, hdr_row, {1: 44, 2: 48, 3: 20, 4: 20, 5: 24})

    ws2 = wb.create_sheet("Top450_Original_Makers_Queue")
    ws2["A1"] = "Top 450 Verified South India Original Factories, Mills, Tanneries, Hatcheries & Workshops"
    ws2["A1"].font = us_pack.TITLE_FONT
    ws2.merge_cells("A1:K1")
    ws2.append([])
    ws2.append(["Trade Item", "Maker Tier", "State", "Factory / Origin Maker", "Category", "Mobile (10d)", "Phone", "MX Email", "Open WhatsApp Chat", "Procurement Pitch (Local Script)", "Full Address"])
    us_pack.style_table(ws2, 3, {1: 38, 2: 32, 3: 15, 4: 34, 5: 24, 6: 14, 7: 16, 8: 26, 9: 20, 10: 56, 11: 42})

    for row_idx, (_, r) in enumerate(sample_balanced(makers, 450).iterrows(), start=4):
        ws2.append([
            r["maker_track"], r["maker_tier"], r["state_region"], r.get("title", ""), r.get("category", ""),
            r["mobile_10_digit"], r.get("phone", ""), r["email_clean"],
            "WhatsApp Maker" if r["click_to_whatsapp_url"] else "",
            r["procurement_whatsapp_bilingual"], r.get("address", ""),
        ])
        if r["click_to_whatsapp_url"]:
            cell = ws2.cell(row_idx, 9)
            cell.hyperlink = r["click_to_whatsapp_url"]
            cell.font = Font(color="059669", bold=True, underline="single")

    ws3 = wb.create_sheet("State_Maker_Coverage")
    ws3["A1"] = "South India Origin Manufacturers by State & Track"
    ws3["A1"].font = us_pack.TITLE_FONT
    ws3.merge_cells("A1:E1")
    ws3.append([])
    ws3.append(["State", "Trade Item", "Total Original Makers", "Unique 10d Mobiles", "MX-Valid Emails"])
    us_pack.style_table(ws3, 3, {1: 18, 2: 46, 3: 20, 4: 18, 5: 18})
    for (st, tr), grp in makers.groupby(["state_region", "maker_track"]):
        um = int(grp["mobile_10_digit"].replace("", pd.NA).dropna().nunique())
        em = int(grp["mx_status"].isin(["mx_valid", "a_only"]).sum())
        ws3.append([st, tr, len(grp), um, em])

    wb.save(OUT_XLSX)


def main() -> None:
    makers = prepare_original_makers()
    cols = [
        c for c in [
            "maker_track", "maker_tier", "state_region", "preferred_language",
            "title", "category", "mobile_10_digit", "whatsapp_e164", "phone",
            "email_clean", "mx_status", "website", "suggested_hero_commodities",
            "matched_export_buyers", "procurement_whatsapp_bilingual",
            "procurement_call_opener_local", "click_to_whatsapp_url",
            "address", "review_rating", "review_count", "source_dataset", "link",
        ] if c in makers.columns
    ]
    makers[cols].to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    build_workbook(makers)

    mobile_only = makers[makers["mobile_10_digit"].str.strip().ne("")].copy()
    # Deduplicate purely by unique mobile + track keeping best factory tier at top
    mobile_only = mobile_only.drop_duplicates(subset=["maker_track", "mobile_10_digit"]).copy()
    mobile_only[cols].to_csv(OUT_MOBILE_CSV, index=False, encoding="utf-8-sig")

    # Also build dedicated Mobile-Only Command Book containing up to 900 balanced Mobile Makers
    wb_mob = Workbook()
    ws_m1 = wb_mob.active
    ws_m1.title = "Mobile_Only_Summary"
    ws_m1["A1"] = "ONSFC Global Trade — 100% Mobile-Only South India Original Manufacturers Calling Directory"
    ws_m1["A1"].font = us_pack.TITLE_FONT
    ws_m1.merge_cells("A1:E1")
    ws_m1["A2"] = "Every row has a verified 10-digit Indian Mobile Number (6-9XXXXXXXXX) + WhatsApp link + local OEM sourcing script"
    ws_m1["A2"].font = Font(italic=True, color="475569", size=10)
    ws_m1.merge_cells("A2:E2")
    ws_m1.append([])
    ws_m1.append(["Trade Deal Item", "Unique 10d Maker Mobiles", "Strict Tier 1-2 Factory Mobiles", "MX Emails Also Verified", "Top Origin Hubs"])
    us_pack.style_table(ws_m1, 4, {1: 46, 2: 24, 3: 26, 4: 22, 5: 48})
    for tr, _ in MULTISECTOR_TRACK_DEFS:
        sub = mobile_only[mobile_only["maker_track"] == tr]
        u_m = int(sub["mobile_10_digit"].nunique())
        t12 = int(sub["maker_tier"].str.contains("Tier 1|Tier 2", regex=True).sum())
        em = int(sub["mx_status"].isin(["mx_valid", "a_only"]).sum())
        ws_m1.append([tr, u_m, t12, em, MAKER_ORIGIN_CLUSTERS[tr]])

    ws_m2 = wb_mob.create_sheet("All_900_Priority_Mobile_Makers")
    ws_m2["A1"] = "Top 900 Verified Mobile-Only Makers (100 per Track, Strict Factories First)"
    ws_m2["A1"].font = us_pack.TITLE_FONT
    ws_m2.merge_cells("A1:J1")
    ws_m2.append([])
    ws_m2.append(["Trade Item", "Maker Tier", "State", "Factory / Origin Maker", "Category", "Mobile (10d)", "MX Email", "Open WhatsApp Chat", "Procurement Pitch", "Address"])
    us_pack.style_table(ws_m2, 3, {1: 38, 2: 30, 3: 15, 4: 34, 5: 24, 6: 14, 7: 26, 8: 20, 9: 56, 10: 42})
    for row_idx, (_, r) in enumerate(sample_balanced(mobile_only, 900).iterrows(), start=4):
        ws_m2.append([
            r["maker_track"], r["maker_tier"], r["state_region"], r.get("title", ""), r.get("category", ""),
            r["mobile_10_digit"], r["email_clean"],
            "WhatsApp Maker" if r["click_to_whatsapp_url"] else "",
            r["procurement_whatsapp_bilingual"], r.get("address", ""),
        ])
        if r["click_to_whatsapp_url"]:
            cell = ws_m2.cell(row_idx, 8)
            cell.hyperlink = r["click_to_whatsapp_url"]
            cell.font = Font(color="059669", bold=True, underline="single")
    wb_mob.save(OUT_MOBILE_XLSX)

    with contextlib.closing(sqlite3.connect(DB_PATH)) as conn:
        makers[cols].to_sql("multisector_original_manufacturers", conn, if_exists="replace", index=False)
        mobile_only[cols].to_sql("multisector_original_makers_mobile_only", conn, if_exists="replace", index=False)
        conn.commit()

    uniq_mobs = int(makers["mobile_10_digit"].replace("", pd.NA).dropna().nunique())
    mx_ems = int(makers["mx_status"].isin(["mx_valid", "a_only"]).sum())
    print(f"✓ South India Original Manufacturers: {len(makers)} ({uniq_mobs} unique mobiles, {mx_ems} MX-valid emails) -> {OUT_CSV}")
    print(f"✓ 100% Mobile-Only Original Makers: {len(mobile_only)} rows ({int(mobile_only['mobile_10_digit'].nunique())} unique 10d mobiles) -> {OUT_MOBILE_CSV}")
    print(f"✓ Original Manufacturers Command Books -> {OUT_XLSX} & {OUT_MOBILE_XLSX}")
    print("\n100% Mobile-Only Breakdown by Trade Item:")
    print(mobile_only["maker_track"].value_counts().to_string())
    print("\n100% Mobile-Only Breakdown by State:")
    print(mobile_only["state_region"].value_counts().to_string())


if __name__ == "__main__":
    main()
