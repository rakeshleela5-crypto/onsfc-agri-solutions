#!/usr/bin/env python3
"""
ONSFC Global Trade Division - Multi-Sector Non-Agri & EXIM Trade Deal Pack Builder.

Reclaims & merges ALL non-agricultural + marine + IT/freight partners across:
- data/_multisector_non_agri_raw.csv (newly harvested EV, Aerospace, Gems, Furniture, Toys, Leather, Apparel, Freight, IT)
- data/_cepa_industrial_boom_buyers_raw.csv (Garment, Textile, Leather, Footwear, Furniture, Handicraft, Engineering factories)
- data/_us_india_trade_buyers_raw.csv (Pharma, Marine/Seafood, Apparel, Aerospace)
- data/ONSFC_Industrial_FoodProcessing_Exporters.csv (Port EXIM, Freight Forwarders, Textiles, Marine, Pharma)

Enriches uncached websites via extract_emails_from_websites + DNS MX verification,
keeps Agri CSVs completely separate/unbloated, and exports:
- data/launch_packs/ONSFC_MultiSector_TradeDeal_Partners.csv
- data/launch_packs/ONSFC_MultiSector_TradeDeal_Command_Book.xlsx
- SQLite table `multisector_trade_deal_partners` in data/onsfc_database.db
"""

from __future__ import annotations

import contextlib
import json
import os
import re
import sqlite3
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List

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

import build_us_india_trade_deal_pack as us_pack  # noqa: E402
import extract_emails_from_websites as eew  # noqa: E402
import prepare_multilingual_launch_kit as pml  # noqa: E402
from harvest_multisector_trade_deal import (  # noqa: E402
    MULTISECTOR_TRACK_DEFS,
    classify_multisector_track,
)

RAW_MULTI_CSV = os.path.join(DATA_DIR, "_multisector_non_agri_raw.csv")
RAW_CEPA_IND_CSV = os.path.join(DATA_DIR, "_cepa_industrial_boom_buyers_raw.csv")
RAW_US_CSV = os.path.join(DATA_DIR, "_us_india_trade_buyers_raw.csv")
IND_EXIM_CSV = os.path.join(DATA_DIR, "ONSFC_Industrial_FoodProcessing_Exporters.csv")
DB_PATH = os.path.join(DATA_DIR, "onsfc_database.db")

OUT_CSV = os.path.join(LAUNCH_DIR, "ONSFC_MultiSector_TradeDeal_Partners.csv")
OUT_XLSX = os.path.join(LAUNCH_DIR, "ONSFC_MultiSector_TradeDeal_Command_Book.xlsx")

TRACK_META: Dict[str, Dict[str, str]] = {
    "Track 1: Textiles, Apparel & Garments (Canada 18%->0% | US $111B Market)": {
        "tariff_win": "Canada 18%->0% immediate relief | US $10B->$111B market (Karnataka ~20% apparel share)",
        "hubs": "Tiruppur, Peenya, Bommasandra, Doddaballapur, Erode, Karur, Coimbatore, Hindupur",
        "trade_play": "Merchant-export knitwear, woven apparel, home textiles & uniform consolidations to North America",
    },
    "Track 2: Leather, Footwear & Tanneries (Canada 20%->0% | US $30B Basket)": {
        "tariff_win": "Canada 20%->0% immediate relief | US $30B labour-intensive tariff edge",
        "hubs": "Ambur, Ranipet, Vaniyambadi, Vellore, Chennai, Bengaluru, Coimbatore",
        "trade_play": "Export safety shoes, finished footwear uppers, leather bags & belts via partner factory contracts",
    },
    "Track 3: EV Parts, Batteries & Auto Components (Canada 25%->0% | US Auto Quota)": {
        "tariff_win": "Canada EV parts & batteries 25%->0% | US Auto parts preferential quota",
        "hubs": "Bidadi, Narasapura, Vemagal, Bommasandra, Jigani, Peenya, Tumakuru, Hosur, Sriperumbudur",
        "trade_play": "Aggregate Tier-2/3 CNC precision EV components, harnesses & aftermarket spares for North America",
    },
    "Track 4: Aerospace (US 0% KA 65%), Machinery & Electronics (Canada 9%/8%->0%)": {
        "tariff_win": "US 0% aerospace (KA 65% share), 16% electronics + Canada 9%/8%->0% on machinery & electricals",
        "hubs": "Devanahalli Aerospace SEZ, Belagavi, Peenya, Electronic City, Hoskote, Hosur, Chennai",
        "trade_play": "Contract aerospace/CNC sub-assemblies, switchgear, EMS electronics & machinery export fulfillment",
    },
    "Track 5: Gems & Jewellery Exporters (Canada 9%->0% $21.67B | US $44B)": {
        "tariff_win": "Canada 9%->0% ($21.67B market) | US $44B jewellery & diamond opening",
        "hubs": "Bengaluru, Chennai, Coimbatore, Hyderabad, Hosur, Mumbai, Surat, Jaipur, Thrissur",
        "trade_play": "Wholesale silver, gold & lab-grown diamond export aggregation with bonded courier/buying houses",
    },
    "Track 6: Furniture, Coir Decor, Wooden Toys & Sports (Canada 18%->0%)": {
        "tariff_win": "Canada Furniture, Decor & Sports 18%->0% | US $30B crafts & toy export push",
        "hubs": "Channapatna, Mysuru, Bengaluru, Pollachi, Coimbatore, Erode, Vijayawada, Chennai",
        "trade_play": "Aggregate wooden furniture, Channapatna lacquer toys, coir decor & sports gear for North America",
    },
    "Track 7: Generic Pharmaceuticals, APIs & Nutraceuticals (US Tariff-Free)": {
        "tariff_win": "US generic medicines stay tariff-free + 'Test Once' standards lower regulatory costs",
        "hubs": "Hyderabad (Pashamylaram, Jeedimetla, Bollaram), Bengaluru (Jigani, Bommasandra), Vizag (Parawada)",
        "trade_play": "Merchant-export licensed OTC/generic packs, surgicals & nutraceutical formulations under LUT/GDP",
    },
    "Track 8: Coastal Marine & Frozen Seafood Processing (Mangaluru/AP US & Canada)": {
        "tariff_win": "Advantageous US marine duties (KA & AP coast win) + Canada top India seafood import track",
        "hubs": "Mangaluru, Udupi, Malpe, Karwar, Kakinada, Bhimavaram, Nellore, Visakhapatnam, Kochi",
        "trade_play": "Broker EIA-certified frozen shrimp, prawn & marine containers to US/Canada cold-chain buyers",
    },
    "Track 9: IT, Engineering Services & EXIM Freight Forwarders (Canada 111 Sectors | BLR #1)": {
        "tariff_win": "Canada 111 services sectors opened (no ENT) | US digital trade (Bengaluru #1 state)",
        "hubs": "Bengaluru, Whitefield, Electronic City, Hyderabad, Chennai, Visakhapatnam, Mangaluru, Kochi",
        "trade_play": "Partner with customs brokers, CFS container liners, buying houses & IT/CAD service exporters",
    },
}


def scan_uncached_emails(df: pd.DataFrame) -> pd.DataFrame:
    """Scan uncached buyer/factory websites and resolve DNS MX cleanly reusing repo caches."""
    url_cache: Dict[str, str] = {}
    if os.path.exists(eew.SCANNED_CACHE):
        try:
            url_cache = json.load(open(eew.SCANNED_CACHE, encoding="utf-8"))
        except Exception:
            url_cache = {}

    to_scan = []
    for _, row in df.iterrows():
        w = str(row.get("website", "") or "").strip()
        existing = str(row.get("emails", "") or "").strip()
        if w.startswith("http") and existing:
            url_cache.setdefault(w, existing)
        elif w.startswith("http") and not existing and not any(h in w.lower() for h in eew.SKIP_HOSTS):
            if w not in url_cache:
                to_scan.append(w)

    unique_urls = list(dict.fromkeys(to_scan))
    if unique_urls:
        print(f"Scanning {len(unique_urls)} new Multi-Sector partner websites (32 threads)...", flush=True)
        with ThreadPoolExecutor(max_workers=32) as pool:
            futs = {pool.submit(eew.fetch_emails, u): u for u in unique_urls}
            done = 0
            for fut in as_completed(futs):
                u = futs[fut]
                url_cache[u] = fut.result()
                done += 1
                if done % 250 == 0 or done == len(unique_urls):
                    print(f"  Website email scan {done}/{len(unique_urls)}", flush=True)
        with open(eew.SCANNED_CACHE, "w", encoding="utf-8") as cf:
            json.dump(url_cache, cf)

    out = df.copy()
    emails_col = []
    for em, w in zip(out.get("emails", pd.Series("", index=out.index)), out.get("website", pd.Series("", index=out.index))):
        cur = pml.clean_email_token(em)
        if not cur and w in url_cache:
            cur = url_cache[w]
        emails_col.append(cur)
    out["email_raw"] = emails_col

    _, mx_df = pml.verify_domains_mx(out["email_raw"])
    out["email_clean"] = mx_df["mx_verified_emails"]
    out["mx_status"] = mx_df["mx_status"]
    return out


def build_trade_pitch(lang: str, track: str, title: str, state: str) -> tuple[str, str]:
    clean_name = re.sub(r"\s+", " ", str(title or "").strip())[:32]
    short_track = track.split(": ", 1)[-1].split(" (", 1)[0][:36]
    if "Kannada" in lang:
        wa = (
            f"ನಮಸ್ಕಾರ {clean_name} ಸರ್! ONSFC Global Trade Desk ({state}) - "
            f"Canada 0% & US $500B Trade Deal ಅಡಿಯಲ್ಲಿ {short_track} ರಫ್ತು ಮತ್ತು B2B ಖರೀದಿ ಸಹಭಾಗಿತ್ವಕ್ಕಾಗಿ ಸಂಪರ್ಕಿಸುತ್ತಿದ್ದೇವೆ. ನಿಮ್ಮ ಎಕ್ಸ್‌ಪೋರ್ಟ್/ಮ್ಯಾನುಫ್ಯಾಕ್ಚರಿಂಗ್ ಕ್ಯಾಟಲಾಗ್ ಹಂಚಿಕೊಳ್ಳಬಹುದೇ?"
        )
        call = f"ನಮಸ್ಕಾರ ಸರ್, ONSFC Global Trade Desk ನಿಂದ - Canada 0% ಮತ್ತು US ಡೀಲ್ ಅಡಿಯಲ್ಲಿ {short_track} ರಫ್ತು ಸಹಭಾಗಿತ್ವದ ಬಗ್ಗೆ ಮಾತನಾಡುತ್ತಿದ್ದೇವೆ, ವಿವರ ಕಳುಹಿಸಲೇ?"
    elif "Tamil" in lang:
        wa = (
            f"வணக்கம் சார் {clean_name}! ONSFC Global Trade Desk ({state}) - "
            f"கனடா 0% வரி & US $500B வர்த்தக ஒப்பந்தத்தின் கீழ் {short_track} ஏற்றுமதி / B2B சப்ளை கூட்டாண்மைக்காக தொடர்பு கொள்கிறோம். உங்கள் தயாரிப்பு விபரம் அனுப்பலாமா?"
        )
        call = f"வணக்கம் சார், ONSFC Global Trade Desk-லிருந்து பேசுகிறோம் - {short_track} கனடா/அமெரிக்கா ஏற்றுமதி கூட்டாண்மை பற்றி பேசலாமா?"
    elif "Telugu" in lang:
        wa = (
            f"నమస్కారం {clean_name} గారు! ONSFC Global Trade Desk ({state}) - "
            f"కెనడా 0% & US $500B ట్రేడ్ డీల్ క్రింద {short_track} ఎక్స్‌పోర్ట్ & B2B ట్రేడింగ్ పార్ట్‌నర్‌షిప్ కోసం సంప్రదిస్తున్నాము. మీ ప్రోడక్ట్ కేటలాగ్ షేర్ చేస్తారా?"
        )
        call = f"నమస్కారం అండీ, ONSFC Global Trade Desk నుండి - US-Canada ట్రేడ్ డీల్ లో {short_track} బిజినెస్ పార్ట్‌నర్‌షిప్ గురించి మాట్లాడుతున్నాము, వివరాలు పంపమంటారా?"
    else:
        wa = (
            f"Greetings {clean_name}! ONSFC Global Trade Desk ({state}) is expanding merchant-export & B2B consolidation for {short_track} "
            f"under the India-Canada (0% duty) & India-US Trade Deals. May we connect on export sourcing/fulfillment?"
        )
        call = f"Greetings from ONSFC Global Trade Desk - reaching out regarding US/Canada trade deal B2B partnership for {short_track}."
    return wa, call


def prepare_partners() -> pd.DataFrame:
    frames = []
    for src, label in (
        (RAW_MULTI_CSV, "MultiSector_TradeDeal_Scrape"),
        (RAW_CEPA_IND_CSV, "CEPA_Industrial_Raw"),
        (RAW_US_CSV, "US_India_Raw"),
        (IND_EXIM_CSV, "Industrial_EXIM_Verified"),
    ):
        if os.path.exists(src):
            part = pd.read_csv(src, dtype=str).fillna("")
            part["source_dataset"] = label
            frames.append(part)
    if not frames:
        return pd.DataFrame()

    raw = pd.concat(frames, ignore_index=True).fillna("")
    raw["multisector_track"] = [
        classify_multisector_track(t, c) for t, c in zip(raw.get("title", ""), raw.get("category", ""))
    ]
    df = raw[raw["multisector_track"].ne("")].copy()

    # Extract clean 10-digit Indian mobiles
    mob_re = re.compile(r"^(?:\+91[\s-]*)?(?:0)?([6-9]\d{4})\s(\d{5})$|^(?:\+91[\s-]*)?([6-9]\d{9})$")

    def to_mob10(row) -> str:
        cur = str(row.get("mobile_10_digit", "") or "").strip()
        if re.match(r"^[6-9]\d{9}$", cur):
            return cur
        ph = str(row.get("phone", "") or "").strip()
        if mob_re.match(ph):
            return re.sub(r"\D", "", ph)[-10:]
        return ""

    df["mobile_10_digit"] = [to_mob10(r) for _, r in df.iterrows()]
    df["whatsapp_e164"] = df["mobile_10_digit"].apply(lambda m: f"+91{m}" if m else "")
    df["email_initial"] = df.get("emails", pd.Series("", index=df.index)).apply(
        lambda e: "" if "%" in str(e) else str(e).strip()
    )
    df = df[df["mobile_10_digit"].ne("") | df["email_initial"].ne("") | df.get("website", pd.Series("", index=df.index)).str.startswith("http")].copy()

    # Deduplicate prior to website email scan so we never scan the same business twice
    df["has_mob"] = df["mobile_10_digit"].ne("").astype(int)
    df["has_em_init"] = df["email_initial"].ne("").astype(int)
    df["rev_num"] = pd.to_numeric(df.get("review_count", 0), errors="coerce").fillna(0)
    df = df.sort_values(by=["has_em_init", "has_mob", "rev_num"], ascending=[False, False, False])
    df["_dedup"] = (
        df["title"].str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
        + "_"
        + df["address"].str.lower().str.replace(r"[^a-z0-9]", "", regex=True).str[:40]
    )
    df = df.drop_duplicates(subset=["_dedup"]).drop(columns=["_dedup"]).copy()

    df = scan_uncached_emails(df)
    df = df[df["mobile_10_digit"].ne("") | df["email_clean"].ne("")].copy()

    st_lang = df["address"].apply(pml.detect_state_and_language)
    df["state_region"] = st_lang.apply(lambda x: x[0])
    df["preferred_language"] = st_lang.apply(lambda x: x[1])
    df["tariff_advantage"] = df["multisector_track"].map(lambda tr: TRACK_META[tr]["tariff_win"])
    df["trade_action_model"] = df["multisector_track"].map(lambda tr: TRACK_META[tr]["trade_play"])
    df["suggested_hero_commodities"] = df["multisector_track"].map(
        lambda tr: tr.split(": ", 1)[-1].split(" (", 1)[0]
    )

    pitches = [
        build_trade_pitch(lg, tr, t, st)
        for lg, tr, t, st in zip(df["preferred_language"], df["multisector_track"], df["title"], df["state_region"])
    ]
    df["whatsapp_pitch_bilingual"] = [p[0] for p in pitches]
    df["cold_call_opener_local"] = [p[1] for p in pitches]
    df["click_to_whatsapp_url"] = [
        us_pack.bounded_wa_url(m, "Namaskaram! ONSFC Global US-Canada Trade Desk")
        for m in df["mobile_10_digit"]
    ]
    df["has_mx"] = df["mx_status"].isin(["mx_valid", "a_only"]).astype(int)
    df = df.sort_values(by=["has_mx", "has_mob", "rev_num"], ascending=[False, False, False]).copy()
    return df


def sample_balanced(df: pd.DataFrame, max_rows: int = 450) -> pd.DataFrame:
    if len(df) <= max_rows:
        return df.copy()
    per_track = max(35, max_rows // len(MULTISECTOR_TRACK_DEFS))
    chosen = []
    used = set()
    for tr, _ in MULTISECTOR_TRACK_DEFS:
        sub = df[df["multisector_track"] == tr].head(per_track)
        chosen.append(sub)
        used.update(sub.index)
    out = pd.concat(chosen)
    if len(out) < max_rows:
        rem = df[~df.index.isin(used)].head(max_rows - len(out))
        out = pd.concat([out, rem])
    return out.head(max_rows).copy()


def build_workbook(partners: pd.DataFrame) -> None:
    wb = Workbook()

    ws1 = wb.active
    ws1.title = "MultiSector_Trade_Strategy"
    ws1["A1"] = "ONSFC Global Trade Division — India–Canada (0%) & India–USA ($500B) Multi-Sector Expansion Book"
    ws1["A1"].font = us_pack.TITLE_FONT
    ws1.merge_cells("A1:E1")
    ws1["A2"] = "Merchant Export, B2B Consolidation & Container Brokerage across ALL 9 Non-Agri & Marine Trade Deal Product Verticals"
    ws1["A2"].font = Font(italic=True, color="475569", size=10)
    ws1.merge_cells("A2:E2")

    ws1.append([])
    ws1.append(["Trade Deal Vertical", "Bilateral Tariff Edge (Canada + US)", "South India Factory Clusters", "ONSFC Merchant Export Play", "Verified Partners"])
    hdr_row = ws1.max_row
    for tr, meta in TRACK_META.items():
        cnt = int((partners["multisector_track"] == tr).sum())
        ws1.append([tr, meta["tariff_win"], meta["hubs"], meta["trade_play"], cnt])
    us_pack.style_table(ws1, hdr_row, {1: 42, 2: 44, 3: 40, 4: 44, 5: 18})

    ws2 = wb.create_sheet("Top450_Factory_EXIM_Queue")
    ws2["A1"] = "Top 450 Multi-Sector Manufacturing Plants, EXIM Buying Houses & Marine/Pharma Partners"
    ws2["A1"].font = us_pack.TITLE_FONT
    ws2.merge_cells("A1:J1")
    ws2.append([])
    ws2.append(["Trade Vertical", "State", "Company / Factory", "Category", "Mobile (10d)", "MX Email", "MX Status", "Open WhatsApp Chat", "Bilingual Trade Pitch", "Address"])
    us_pack.style_table(ws2, 3, {1: 38, 2: 16, 3: 34, 4: 24, 5: 14, 6: 28, 7: 12, 8: 20, 9: 56, 10: 36})

    for row_idx, (_, r) in enumerate(sample_balanced(partners, 450).iterrows(), start=4):
        ws2.append([
            r["multisector_track"], r["state_region"], r.get("title", ""), r.get("category", ""),
            r["mobile_10_digit"], r["email_clean"], r["mx_status"],
            "WhatsApp Partner" if r["click_to_whatsapp_url"] else "",
            r["whatsapp_pitch_bilingual"], r.get("address", ""),
        ])
        if r["click_to_whatsapp_url"]:
            cell = ws2.cell(row_idx, 8)
            cell.hyperlink = r["click_to_whatsapp_url"]
            cell.font = Font(color="059669", bold=True, underline="single")

    ws3 = wb.create_sheet("Track_Coverage_Summary")
    ws3["A1"] = "ONSFC Multi-Sector Non-Agri & EXIM Trade Deal — Audited Partner Coverage"
    ws3["A1"].font = us_pack.TITLE_FONT
    ws3.merge_cells("A1:E1")
    ws3.append([])
    ws3.append(["Trade Deal Vertical", "Total Verified Partners", "Unique 10d Mobiles", "MX-Valid Emails", "Top Focus Hubs"])
    us_pack.style_table(ws3, 3, {1: 46, 2: 20, 3: 18, 4: 18, 5: 44})
    for tr, meta in TRACK_META.items():
        sub = partners[partners["multisector_track"] == tr]
        mobs = int(sub["mobile_10_digit"].replace("", pd.NA).dropna().nunique())
        ems = int(sub["mx_status"].isin(["mx_valid", "a_only"]).sum())
        ws3.append([tr, len(sub), mobs, ems, meta["hubs"]])

    ws4 = wb.create_sheet("US_Canada_Port_Logistics_IT")
    ws4["A1"] = "Freight Forwarders, Customs Brokers, Buying Houses & IT/Engineering Services Partners (US & Canada Corridors)"
    ws4["A1"].font = us_pack.TITLE_FONT
    ws4.merge_cells("A1:H1")
    ws4.append([])
    ws4.append(["State", "Company Name", "Category", "Mobile (10d)", "MX Email", "Open WhatsApp Chat", "Website", "Address"])
    us_pack.style_table(ws4, 3, {1: 16, 2: 34, 3: 24, 4: 14, 5: 28, 6: 20, 7: 28, 8: 38})
    t9_name = MULTISECTOR_TRACK_DEFS[-1][0]
    t9 = partners[partners["multisector_track"] == t9_name].head(250)
    for row_idx, (_, r) in enumerate(t9.iterrows(), start=4):
        ws4.append([
            r["state_region"], r.get("title", ""), r.get("category", ""),
            r["mobile_10_digit"], r["email_clean"],
            "WhatsApp Partner" if r["click_to_whatsapp_url"] else "",
            r.get("website", ""), r.get("address", ""),
        ])
        if r["click_to_whatsapp_url"]:
            cell = ws4.cell(row_idx, 6)
            cell.hyperlink = r["click_to_whatsapp_url"]
            cell.font = Font(color="059669", bold=True, underline="single")

    wb.save(OUT_XLSX)


def main() -> None:
    partners = prepare_partners()
    cols = [
        c for c in [
            "multisector_track", "state_region", "preferred_language", "tariff_advantage",
            "trade_action_model", "title", "category", "mobile_10_digit", "whatsapp_e164",
            "email_clean", "mx_status", "website", "suggested_hero_commodities",
            "whatsapp_pitch_bilingual", "cold_call_opener_local", "click_to_whatsapp_url",
            "address", "review_rating", "review_count", "source_dataset", "link",
        ] if c in partners.columns
    ]
    partners[cols].to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    build_workbook(partners)

    with contextlib.closing(sqlite3.connect(DB_PATH)) as conn:
        partners[cols].to_sql("multisector_trade_deal_partners", conn, if_exists="replace", index=False)
        conn.commit()

    uniq_mobs = int(partners["mobile_10_digit"].replace("", pd.NA).dropna().nunique())
    mx_ems = int(partners["mx_status"].isin(["mx_valid", "a_only"]).sum())
    print(f"✓ Multi-Sector Trade Deal Partners: {len(partners)} ({uniq_mobs} unique mobiles, {mx_ems} MX-valid emails) -> {OUT_CSV}")
    print(f"✓ Multi-Sector Command Book -> {OUT_XLSX} [{os.path.getsize(OUT_XLSX)/1024:.1f} KB]")
    print("\nBreakdown across all 9 Non-Agri & Marine Trade Deal Verticals:")
    print(partners["multisector_track"].value_counts().to_string())


if __name__ == "__main__":
    main()
