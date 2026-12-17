#!/usr/bin/env python3
"""
ONSFC Global Trade Division - Missed PIB US-India & India-Canada CEPA Tracks (10 to 15) Builder.

Compiles BOTH Procurement-Side Original Makers AND Demand-Side Pure Buyers / Importers across:
- Track 10: Ceramics, Porcelain/Vitrified Tiles, Sanitaryware & Glassware (Canada 0% | US $30B)
- Track 11: Natural Granite, Quartz, Marble & Engineered Stone (US/CA Construction & Decor)
- Track 12: Plastics, HDPE/FIBC Jumbo Export Packaging, Houseware & Safety/Optical Gear (CA 0%)
- Track 13: Specialty Chemicals, Textile Dyes, Pigments & Agrochemicals (Canada 15.5%->0%)
- Track 14: Iron/Steel Foundry Castings, Forgings & SS Kitchenware (US/CA Hardware & Cookware)
- Track 15: Herbal Extracts, Spice Oleoresins, Essential Oils, Coffee/Tea & Handloom Rugs (US BTA)
"""

from __future__ import annotations

import contextlib
import os
import re
import sqlite3
import sys
from typing import Dict, Tuple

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

import build_multisector_manufacturers_pack as mmp  # noqa: E402
import build_multisector_pure_buyers_pack as mp_buy  # noqa: E402
import build_multisector_trade_deal_pack as msp  # noqa: E402
import build_us_india_trade_deal_pack as us_pack  # noqa: E402
from harvest_tracks10_15_trade_deal import TRACK_10_15_DEFS  # noqa: E402

RAW_HARVEST_CSV = os.path.join(DATA_DIR, "_tracks10_15_raw.csv")
DB_PATH = os.path.join(DATA_DIR, "onsfc_database.db")

OUT_MAKERS_ALL = os.path.join(LAUNCH_DIR, "ONSFC_Tracks10_15_Original_Makers.csv")
OUT_MAKERS_MOB = os.path.join(LAUNCH_DIR, "ONSFC_Tracks10_15_Original_Makers_Mobile_Only.csv")
OUT_BUYERS_ALL = os.path.join(LAUNCH_DIR, "ONSFC_Tracks10_15_Pure_Buyers_India_US_Canada.csv")
OUT_BUYERS_MOB = os.path.join(LAUNCH_DIR, "ONSFC_Tracks10_15_Pure_Buyers_Mobile_Only.csv")
OUT_XLSX = os.path.join(LAUNCH_DIR, "ONSFC_Tracks10_15_TradeDeal_Command_Book.xlsx")

NOISE_DROP_RE = (
    r"salon|beauty|coaching|tuition|school|college|hospital|clinic|dental|restaurant|"
    r"hotel\b|bakery|cafe|tea\s*stall|kirana|grocery|supermarket|mobile\s*repair|car\s*wash|"
    r"real\s*estate|apartment|pg\s*hostel|temple|church|mosque|petrol|wine\s*shop|"
    r"pest\s*control|laundry|dry\s*clean|photocop|stationery\s*shop|hardware\s*repair"
)

MAKER_SIGNAL_RE = (
    r"manufactur|factory|factories|mill\b|mills\b|foundry|castings?|forging|"
    r"quarry|granite\s*polishing|extrusion|mould|woven\s*sack|industries|works\b|"
    r"plants?\b|producer|distiller|extracts?\b|oleoresin|craft|artisan|handloom|weaver"
)

BUYER_SIGNAL_RE = (
    r"export|import|exim|buying\s*house|buying\s*agent|sourcing|procurement|wholesal|"
    r"distribut|stockist|trader|trading|dealer|merchant|supplier|supply\b|"
    r"\binc\b|\bllc\b|ltd\b|\bcorp\b|enterprises|agencies|emporium"
)


def classify_track(title: str, category: str) -> str:
    cat_l = str(category or "").strip().lower()
    tit_l = str(title or "").strip().lower()
    blob = f"{tit_l} | {cat_l}"
    if re.search(NOISE_DROP_RE, blob):
        return ""
    if cat_l in ("tile store", "granite supplier", "plastic fabrication company", "carpet store") and not re.search(
        r"manufactur|factory|export|import|wholesal|distribut|quarry|industries|pvt|ltd|inc\b|llc\b",
        blob,
    ):
        # Allow explicit wholesale/supplier/export entities, skip small neighborhood retail shops
        if re.search(r"\bshop\b|\bstore\b", cat_l):
            return ""
    for track_name, pattern in TRACK_10_15_DEFS:
        if re.search(pattern, blob):
            return track_name
    return ""


def assign_role(title: str, category: str, buyer_market: str) -> str:
    if not buyer_market.startswith("India"):
        return "buyer"
    cat_l = str(category or "").strip().lower()
    tit_l = str(title or "").strip().lower()
    blob = f"{tit_l} | {cat_l}"
    has_maker = bool(re.search(MAKER_SIGNAL_RE, blob)) or "manufacturer" in cat_l or "foundry" in cat_l or "quarry" in cat_l
    has_buyer_only = bool(re.search(r"importer|wholesaler|distributor|buying house|buying agent|stockist|trader", blob)) and not re.search(
        r"manufactur|factory|foundry|quarry|mill\b", blob
    )
    if has_buyer_only:
        return "buyer"
    if has_maker:
        return "maker"
    if re.search(BUYER_SIGNAL_RE, blob):
        return "buyer"
    return ""


def build_pitch(role: str, market: str, lang: str, track: str, title: str, state: str, peer_count: int) -> Tuple[str, str]:
    clean = re.sub(r"\s+", " ", str(title or "").strip())[:32]
    short = track.split(": ", 1)[-1].split(" (", 1)[0][:36]
    if role == "maker":
        if "Kannada" in lang:
            wa = f"ನಮಸ್ಕಾರ {clean} ಸರ್! ONSFC Trade Desk ({state}) - US & Canada ರಫ್ತುದಾರರಿಗೆ ನೇರವಾಗಿ ಫ್ಯಾಕ್ಟರಿಯಿಂದ {short} ಖರೀದಿಸುತ್ತಿದ್ದೇವೆ. OEM ಹೋಲ್‌ಸೇಲ್ ರೇಟ್ & MOQ ಕಳುಹಿಸಿ!"
            call = f"ನಮಸ್ಕಾರ ಸರ್, ONSFC Trade Desk ನಿಂದ - US/Canada ರಫ್ತು ಆರ್ಡರ್‌ಗಳಿಗೆ ನಿಮ್ಮ ಫ್ಯಾಕ್ಟರಿಯಿಂದ {short} ಖರೀದಿಸುತ್ತೇವೆ, OEM ದರ ತಿಳಿಸಿ!"
        elif "Tamil" in lang:
            wa = f"வணக்கம் சார் {clean}! ONSFC Trade Desk ({state}) - US & Canada ஏற்றுமதியாளர்களுக்கு நேரடியாக தொழிற்சாலையிலிருந்து {short} வாங்குகிறோம். OEM மொத்த விலை & MOQ அனுப்பவும்!"
            call = f"வணக்கம் சார், ONSFC Trade Desk-லிருந்து - US/Canada ஏற்றுமதி ஆர்டர்களுக்கு {short} வாங்குகிறோம், விலை அனுப்பலாமா?"
        elif "Telugu" in lang:
            wa = f"నమస్కారం {clean} గారు! ONSFC Trade Desk ({state}) - US & Canada ఎక్స్‌పోర్టర్లకు మీ ఫ్యాక్టరీ నుండి {short} కొనుగోలు చేస్తున్నాము. OEM హోల్‌సేల్ రేట్ & MOQ పంపగలరా?"
            call = f"నమస్కారం అండీ, ONSFC నుండి - US/Canada ఎక్స్‌పోర్టర్లకు మీ ఫ్యాక్టరీ నుండి {short} కొంటాము, OEM రేటు చెప్పగలరా?"
        else:
            wa = f"Namaskaram {clean}! ONSFC Trade Desk procures factory-direct containers of {short} ({state}) to supply {max(25, peer_count)}+ verified India, US & Canada buyers. Share OEM catalog & FOB/ex-factory rate?"
            call = f"Namaskaram from ONSFC Trade Desk - procuring factory-direct {short} for US/Canada export buyers. Could you share OEM rates?"
        return wa, call

    if "Canada Direct Importer" in market:
        wa = f"Hello {clean} Team! ONSFC Global Trade supplies factory-direct India exports in {short} from {max(25, peer_count)}+ audited makers — benefitting from Canada CEPA 0% tariff cuts. May we share OEM catalog & CIF rates?"
        call = f"Hello from ONSFC Trade India — direct factory supply for {short} under Canada CEPA 0% tariff framework. Send catalog?"
        return wa, call
    if "USA Direct Importer" in market:
        wa = f"Hello {clean} Team! ONSFC Global Trade consolidates container-direct OEM sourcing in {short} from {max(25, peer_count)}+ audited India plants under the US-India Bilateral Deal. Share target SKUs for FOB/CIF pricing?"
        call = f"Hello from ONSFC Trade India — container-direct factory sourcing in {short} for US importers. Send our catalog?"
        return wa, call
    wa = f"Namaskaram {clean}! ONSFC Global Trade supplies container/wholesale lots in {short} from {max(25, peer_count)}+ audited Indian factories ({state}) built for India wholesale & US/Canada exports. Share current buying requirement?"
    call = f"Namaskaram from ONSFC Trade - factory-direct wholesale & export lots in {short}. May we send factory pricing?"
    return wa, call


def load_sources() -> pd.DataFrame:
    frames = []
    if os.path.exists(RAW_HARVEST_CSV):
        raw = pd.read_csv(RAW_HARVEST_CSV, dtype=str).fillna("")
        raw["source_dataset"] = "Harvest_Tracks10_15_2026"
        frames.append(raw)

    with contextlib.closing(sqlite3.connect(DB_PATH)) as conn:
        for tbl, label in (
            ("live_verified_leads", "SQLite_LiveVerified"),
            ("supply_verified_leads", "SQLite_SupplyVerified"),
        ):
            cols = [r[1] for r in conn.execute(f"PRAGMA table_info([{tbl}])").fetchall()]
            wanted = [c for c in ["title", "category", "mobile_10_digit", "phone", "emails", "website", "address", "review_rating", "review_count", "link"] if c in cols]
            sub = pd.read_sql_query(f"SELECT {', '.join(wanted)} FROM [{tbl}]", conn).fillna("")
            sub["source_dataset"] = label
            frames.append(sub)

    return pd.concat(frames, ignore_index=True).fillna("")


def finalize(df: pd.DataFrame, is_buyer: bool) -> pd.DataFrame:
    if df.empty:
        return df
    mob_re = re.compile(r"^(?:\+91[\s-]*)?(?:0)?([6-9]\d{4})\s(\d{5})$|^(?:\+91[\s-]*)?([6-9]\d{9})$")

    def extract_ind_mob(row) -> str:
        if "Canada" in row["buyer_market"] or "USA" in row["buyer_market"]:
            return ""
        cur = re.sub(r"\D", "", str(row.get("mobile_10_digit", "") or ""))
        if re.match(r"^[6-9]\d{9}$", cur):
            return cur
        ph = str(row.get("phone", "") or "").strip()
        if mob_re.match(ph):
            return re.sub(r"\D", "", ph)[-10:]
        return ""

    df["mobile_10_digit"] = [extract_ind_mob(r) for _, r in df.iterrows()]
    df["whatsapp_e164"] = df["mobile_10_digit"].apply(lambda m: f"+91{m}" if m else "")
    df["has_mob"] = df["mobile_10_digit"].ne("").astype(int)
    df["has_phone"] = df["phone"].str.strip().ne("").astype(int)
    df["rev_num"] = pd.to_numeric(df.get("review_count", 0), errors="coerce").fillna(0)
    df = df.sort_values(by=["has_mob", "has_phone", "rev_num"], ascending=[False, False, False]).copy()

    df["_dedup"] = (
        df["title"].str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
        + "_"
        + df["address"].str.lower().str.replace(r"[^a-z0-9]", "", regex=True).str[:40]
    )
    df = df.drop_duplicates(subset=["_dedup"]).drop(columns=["_dedup"]).copy()
    df = df[
        df["mobile_10_digit"].ne("")
        | df["phone"].str.strip().ne("")
        | df["website"].str.startswith("http")
        | df.get("emails", pd.Series("", index=df.index)).str.contains("@", na=False)
    ].copy()

    df = msp.scan_uncached_emails(df)
    india_mask = df["buyer_market"].str.startswith("India")
    if india_mask.any():
        ind_rescued = mmp.rescue_mobiles_from_factory_websites(df[india_mask].copy())
        df.loc[india_mask, "mobile_10_digit"] = ind_rescued["mobile_10_digit"].values
        df.loc[india_mask, "whatsapp_e164"] = ind_rescued["whatsapp_e164"].values

    return df[df["mobile_10_digit"].ne("") | df["phone"].str.strip().ne("") | df["email_clean"].ne("")].copy()


def build_workbook(makers: pd.DataFrame, buyers: pd.DataFrame) -> None:
    wb = Workbook()
    ws0 = wb.active
    ws0.title = "Executive_Tracks10_15"
    ws0["A1"] = "ONSFC Tracks 10-15 Missed PIB Trade Deal Expansion (Makers + Pure Buyers)"
    ws0["A1"].font = us_pack.TITLE_FONT
    ws0.merge_cells("A1:E1")
    ws0.append([])
    ws0.append(["Track (Missed PIB US & Canada Sectors)", "Original Makers", "Makers Mobiles", "Pure Buyers (IN/US/CA)", "Buyers MX Emails"])
    us_pack.style_table(ws0, 3, {1: 54, 2: 18, 3: 18, 4: 24, 5: 18})
    for tr, _ in TRACK_10_15_DEFS:
        mk = makers[makers["trade_track"] == tr]
        by = buyers[buyers["trade_track"] == tr]
        ws0.append([
            tr,
            int(len(mk)),
            int(mk[mk["mobile_10_digit"].ne("")]["mobile_10_digit"].nunique()),
            int(len(by)),
            int(by["mx_status"].isin(["mx_valid", "a_only"]).sum()),
        ])

    ws1 = wb.create_sheet("Buyers_IN_US_CA_Top500")
    ws1["A1"] = "Tracks 10-15 Pure Buyers, Buying Houses & US/Canada Direct Importers"
    ws1["A1"].font = us_pack.TITLE_FONT
    ws1.merge_cells("A1:I1")
    ws1.append([])
    ws1.append(["Market", "Trade Track", "Buyer Name", "Phone / Mobile", "MX Email", "Website", "Pitch", "WhatsApp Link", "Address"])
    us_pack.style_table(ws1, 3, {1: 28, 2: 40, 3: 32, 4: 18, 5: 26, 6: 26, 7: 48, 8: 28, 9: 42})
    for r_idx, (_, r) in enumerate(buyers.head(500).iterrows(), start=4):
        ws1.append([
            r["buyer_market"], r["trade_track"], r["title"],
            r["whatsapp_e164"] or r["phone"], r["email_clean"], r["website"],
            r["whatsapp_pitch_bilingual"], r["click_to_whatsapp_url"], r["address"],
        ])
        if r["click_to_whatsapp_url"]:
            c = ws1.cell(row=r_idx, column=8)
            c.hyperlink = r["click_to_whatsapp_url"]
            c.font = Font(color="059669", bold=True, underline="single")

    ws2 = wb.create_sheet("Makers_Procurement_Top500")
    ws2["A1"] = "Tracks 10-15 Original Manufacturers & Factories (Mobile-First Top 500)"
    ws2["A1"].font = us_pack.TITLE_FONT
    ws2.merge_cells("A1:I1")
    ws2.append([])
    ws2.append(["State", "Trade Track", "Factory Name", "Mobile (+91)", "MX Email", "Website", "Procurement Pitch", "WhatsApp Link", "Address"])
    us_pack.style_table(ws2, 3, {1: 20, 2: 40, 3: 32, 4: 15, 5: 26, 6: 26, 7: 48, 8: 28, 9: 42})
    for r_idx, (_, r) in enumerate(makers[makers["mobile_10_digit"].ne("")].head(500).iterrows(), start=4):
        ws2.append([
            r["state_region"], r["trade_track"], r["title"], r["whatsapp_e164"],
            r["email_clean"], r["website"], r["whatsapp_pitch_bilingual"],
            r["click_to_whatsapp_url"], r["address"],
        ])
        if r["click_to_whatsapp_url"]:
            c = ws2.cell(row=r_idx, column=8)
            c.hyperlink = r["click_to_whatsapp_url"]
            c.font = Font(color="059669", bold=True, underline="single")

    wb.save(OUT_XLSX)


def main() -> None:
    raw = load_sources()
    raw["trade_track"] = [classify_track(t, c) for t, c in zip(raw["title"], raw["category"])]
    raw = raw[raw["trade_track"].ne("")].copy()

    mkt = [mp_buy.detect_buyer_market(a, p) for a, p in zip(raw["address"], raw["phone"])]
    raw["buyer_market"] = [m[0] for m in mkt]
    raw["state_region"] = [m[1] for m in mkt]
    raw["preferred_language"] = [m[2] for m in mkt]
    raw["entity_role"] = [assign_role(t, c, bm) for t, c, bm in zip(raw["title"], raw["category"], raw["buyer_market"])]
    raw = raw[raw["entity_role"].ne("")].copy()

    makers = finalize(raw[raw["entity_role"] == "maker"].copy(), is_buyer=False)
    buyers = finalize(raw[raw["entity_role"] == "buyer"].copy(), is_buyer=True)

    maker_counts = makers["trade_track"].value_counts().to_dict()
    buyer_counts = buyers["trade_track"].value_counts().to_dict()

    for df_side, is_b in ((makers, False), (buyers, True)):
        role_lbl = "buyer" if is_b else "maker"
        pitches = [
            build_pitch(role_lbl, bm, lg, tr, tit, st, buyer_counts.get(tr, 30) if not is_b else maker_counts.get(tr, 30))
            for bm, lg, tr, tit, st in zip(df_side["buyer_market"], df_side["preferred_language"], df_side["trade_track"], df_side["title"], df_side["state_region"])
        ]
        df_side["whatsapp_pitch_bilingual"] = [x[0] for x in pitches]
        df_side["cold_call_opener_local"] = [x[1] for x in pitches]
        df_side["click_to_whatsapp_url"] = [us_pack.bounded_wa_url(m, "Namaskaram! ONSFC Global Trade") for m in df_side["mobile_10_digit"]]
        df_side["suggested_hero_commodities"] = df_side["trade_track"].map(lambda t: t.split(": ", 1)[-1].split(" (", 1)[0])
        df_side["has_mob"] = df_side["mobile_10_digit"].ne("").astype(int)
        df_side["has_mx"] = df_side["mx_status"].isin(["mx_valid", "a_only"]).astype(int)

    makers = makers.sort_values(by=["has_mob", "has_mx", "rev_num"], ascending=[False, False, False]).copy()
    buyers = buyers.sort_values(by=["has_mob", "has_mx", "rev_num"], ascending=[False, False, False]).copy()

    cols = [
        "trade_track", "buyer_market", "state_region", "preferred_language", "title", "category",
        "mobile_10_digit", "whatsapp_e164", "phone", "email_clean", "mx_status", "website",
        "suggested_hero_commodities", "whatsapp_pitch_bilingual", "cold_call_opener_local",
        "click_to_whatsapp_url", "address", "review_rating", "review_count", "source_dataset", "link",
    ]
    m_cols = [c for c in cols if c in makers.columns]
    b_cols = [c for c in cols if c in buyers.columns]

    makers[m_cols].to_csv(OUT_MAKERS_ALL, index=False, encoding="utf-8-sig")
    makers[makers["mobile_10_digit"].ne("")][m_cols].to_csv(OUT_MAKERS_MOB, index=False, encoding="utf-8-sig")
    buyers[b_cols].to_csv(OUT_BUYERS_ALL, index=False, encoding="utf-8-sig")
    buyers[buyers["mobile_10_digit"].ne("")][b_cols].to_csv(OUT_BUYERS_MOB, index=False, encoding="utf-8-sig")
    build_workbook(makers, buyers)

    with contextlib.closing(sqlite3.connect(DB_PATH)) as conn:
        makers[m_cols].to_sql("tracks10_15_original_makers", conn, if_exists="replace", index=False)
        buyers[b_cols].to_sql("tracks10_15_pure_buyers", conn, if_exists="replace", index=False)
        conn.commit()

    print(f"✓ Tracks 10-15 Makers: {len(makers)} (uniq 10d mobs={makers[makers['mobile_10_digit'].ne('')]['mobile_10_digit'].nunique()}, MX={int(makers['mx_status'].isin(['mx_valid','a_only']).sum())}) -> {OUT_MAKERS_ALL}")
    print("Makers By Track:\n" + makers["trade_track"].value_counts().to_string())
    print(f"\n✓ Tracks 10-15 Pure Buyers: {len(buyers)} (IN mobs={buyers[buyers['mobile_10_digit'].ne('')]['mobile_10_digit'].nunique()}, CA={int(buyers['buyer_market'].str.contains('Canada').sum())}, US={int(buyers['buyer_market'].str.contains('USA').sum())}, MX={int(buyers['mx_status'].isin(['mx_valid','a_only']).sum())}) -> {OUT_BUYERS_ALL}")
    print("Buyers By Track:\n" + buyers["trade_track"].value_counts().to_string())
    print("\nBuyers By Market:\n" + buyers["buyer_market"].value_counts().to_string())
    print(f"✓ Command Book -> {OUT_XLSX} [{os.path.getsize(OUT_XLSX)/1024:.1f} KB]")


if __name__ == "__main__":
    main()
