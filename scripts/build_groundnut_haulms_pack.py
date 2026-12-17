#!/usr/bin/env python3
"""
ONSFC Dry Groundnut Haulms & Peanut Shells Arbitrage Engine.

Unifies newly harvested Google Maps entities + SQLite database into two clean directories:
1. Demand Buyers (`data/launch_packs/ONSFC_Groundnut_Haulms_Buyers_All.csv` & Mobile-Only):
   - Tier 1A: Commercial Dairy Farms, Milk Unions & Co-Ops
   - Tier 1B: Gaushalas & Cattle Shelters
   - Tier 1C: Commercial Sheep & Goat Farms
   - Tier 1D: TMR Fodder Block Units & Dry Fodder Traders
   - Tier 2: Compounded Cattle Feed Mills & Pellet Plants
   - Tier 3: Biomass Briquette, Pellet & Boiler Fuel Plants
   - Tier 4: Mushroom Compost & Vermicompost / Organic Manure Units
2. Procurement Supply (`data/supply/ONSFC_Groundnut_Haulms_Origin_Supply.csv` & Mobile-Only):
   Groundnut Decorticators, Peanut Oil Mills, FPOs & Fodder/Straw Aggregators across
   Rayalaseema (Gooty/Anantapur), Chitradurga-Challakere (KA), TN & Saurashtra (Gujarat).
"""

from __future__ import annotations

import contextlib
import os
import re
import sqlite3
import sys
from typing import Tuple

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font

ROOT = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
SCRIPTS_DIR = os.path.join(ROOT, "scripts")
DATA_DIR = os.path.join(ROOT, "data")
LAUNCH_DIR = os.path.join(DATA_DIR, "launch_packs")
SUPPLY_DIR = os.path.join(DATA_DIR, "supply")
os.makedirs(LAUNCH_DIR, exist_ok=True)
os.makedirs(SUPPLY_DIR, exist_ok=True)
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import build_multisector_manufacturers_pack as mmp  # noqa: E402
import build_multisector_trade_deal_pack as msp  # noqa: E402
import build_us_india_trade_deal_pack as us_pack  # noqa: E402
import prepare_multilingual_launch_kit as pml  # noqa: E402

RAW_HARVEST_CSV = os.path.join(DATA_DIR, "_groundnut_haulms_raw.csv")
DB_PATH = os.path.join(DATA_DIR, "onsfc_database.db")

OUT_BUYERS_ALL = os.path.join(LAUNCH_DIR, "ONSFC_Groundnut_Haulms_Buyers_All.csv")
OUT_BUYERS_MOB = os.path.join(LAUNCH_DIR, "ONSFC_Groundnut_Haulms_Buyers_Mobile_Only.csv")
OUT_SUPPLY_ALL = os.path.join(SUPPLY_DIR, "ONSFC_Groundnut_Haulms_Origin_Supply.csv")
OUT_SUPPLY_MOB = os.path.join(SUPPLY_DIR, "ONSFC_Groundnut_Haulms_Origin_Supply_Mobile_Only.csv")
OUT_XLSX = os.path.join(LAUNCH_DIR, "ONSFC_Groundnut_Haulms_Command_Book.xlsx")

RETAIL_PARLOUR_NOISE = (
    r"ice cream|sweet\s*shop|sweets|bakery|cafe|tea\s*stall|hotel\b|restaurant|biryani|"
    r"milk\s*parlou?r|dairy\s*parlou?r|milk\s*booth|provision|kirana|supermarket|pet\s*shop|"
    r"dog\s*food|aquarium|veterinary\s*clinic|pet\s*clinic|salon|jewel|stationery|school|college"
)


def detect_haulm_state_lang(address: str) -> Tuple[str, str]:
    a = str(address or "").lower()
    st, lang = pml.detect_state_and_language(a)
    if st != "India / EXIM Partner":
        return st, lang
    if re.search(r"anantapur|gooty|kalyandurg|rayadurg|kadiri|penukonda|proddatur|pulivendula|madanapalle|chittoor|tirupati|nellore|ongole|vijayawada|guntur|kurnool", a):
        return "Andhra Pradesh", "Telugu + English"
    if re.search(r"hyderabad|secunderabad|shadnagar|medchal|sangareddy|siddipet|nalgonda|karimnagar|warangal|mahabubnagar|gadwal|nagarkurnool|wanaparthy", a):
        return "Telangana", "Telugu + English"
    if re.search(r"challakere|chitradurga|tumakuru|ramanagara|kanakapura|mandya|mysuru|dharwad|gokak|belagavi|hubballi|hassan|bengaluru|kolar|chikkaballapur", a):
        return "Karnataka", "Kannada + English"
    if re.search(r"tindivanam|villupuram|tiruvannamalai|palladam|coimbatore|pollachi|erode|salem|namakkal|karur|madurai|chennai|vellore|dindigul|tiruchirappalli", a):
        return "Tamil Nadu", "Tamil + English"
    if re.search(r"gujarat|rajkot|junagadh|gondal|amreli|jamnagar|anand|mehsana|palanpur|bhavnagar|ahmedabad|surat|\b3[6-9]\d{4}\b", a):
        return "Gujarat", "Hindi + Gujarati / English"
    return "Pan-India Fodder / Biofuel Partner", "Hindi + English"


def classify_haulm_buyer_tier(title: str, category: str) -> str:
    cat_l = str(category or "").strip().lower()
    tit_l = str(title or "").strip().lower()
    blob = f"{tit_l} | {cat_l}"
    if re.search(RETAIL_PARLOUR_NOISE, blob) and not re.search(r"dairy farm|gaushala|goshala|cattle feed|fodder|mushroom|vermicompost|briquette", blob):
        return ""
    if re.search(r"gaushala|goshala|gosala|cattle\s*shelter|cow\s*shelter|pinjrapole|kamadhenu", blob):
        return "Tier 1B: Gaushalas & Cattle Shelters"
    if re.search(r"goat\s*farm|sheep\s*farm|sheep\s*(?:&|and)\s*goat|boer\s*goat|small\s*ruminant", blob):
        return "Tier 1C: Commercial Sheep & Goat Farms"
    if re.search(r"fodder|forage|silage|tmr\b|total\s*mixed\s*ration|dry\s*grass|chaff|hay\s*(?:trader|supplier|dealer)|roughage", blob):
        return "Tier 1D: TMR Fodder Block Units & Dry Fodder Traders"
    if re.search(r"mushroom\s*(?:farm|cultiv|spawn|compost|agro)|button\s*mushroom|oyster\s*mushroom", blob):
        return "Tier 4A: Mushroom Compost Farms (Nitrogen Base)"
    if re.search(r"vermicompost|organic\s*fertilizer|organic\s*manure|bio\s*fertilizer|compost\s*plant|manure\s*supplier", blob):
        return "Tier 4B: Vermicompost & Organic Manure Units"
    if re.search(r"cattle\s*feed|animal\s*feed|livestock\s*feed|pashu\s*aahar|pellet\s*feed|feed\s*mill|feed\s*plant", blob) and "aquafeed" not in blob:
        return "Tier 2: Compounded Cattle Feed Mills & Pellet Plants"
    if re.search(r"briquette|biomass\s*(?:power|pellet|fuel|plant)|white\s*coal|bio-?coal|solvent\s*extract|co-?gen", blob):
        return "Tier 3: Biomass Briquette, Pellet & Boiler Plants"
    if re.search(r"dairy\s*farm|milk\s*farm|cattle\s*farm|livestock\s*farm|milk\s*union|milk\s*producers|dairy\s*co-?op|nandini|bamul|kmf|amul|dodla|heritage|thirumala", blob):
        return "Tier 1A: Commercial Dairy Farms & Milk Unions"
    return ""


def classify_haulm_origin_belt(title: str, category: str, address: str) -> str:
    cat_l = str(category or "").strip().lower()
    tit_l = str(title or "").strip().lower()
    blob = f"{tit_l} | {cat_l}"
    if re.search(RETAIL_PARLOUR_NOISE, blob) or re.search(r"chikki|snack|bakery|namkeen|confection", blob):
        return ""
    is_origin_role = bool(
        re.search(
            r"groundnut|peanut|decorticator|sheller|oil\s*mill|fpo\b|fpc\b|farmer\s*producer|"
            r"pacs\b|cooperative\s*societ|fodder|hay\b|straw|agri(?:cultural)?\s*(?:coop|service|trader|broker)",
            blob,
        )
    )
    if not is_origin_role:
        return ""
    a = str(address or "").lower()
    if re.search(r"gooty|anantapur|kalyandurg|rayadurg|madakasira|uravakonda|dharmavaram|kadiri|hindupur|tadipatri|penukonda|kurnool|adoni|yemmiganur|proddatur|pulivendula|kadapa", a):
        return "Rayalaseema Groundnut Bowl (Anantapur-Gooty-Kurnool, AP)"
    if re.search(r"challakere|chitradurga|hiriyur|pavagada|sira|madhugiri|gadag|ballari|raichur|koppal|dharwad|gokak", a):
        return "Chitradurga-Challakere-Pavagada Groundnut Belt (KA)"
    if re.search(r"tiruvannamalai|villupuram|tindivanam|vellore|arni|pollachi|kangeyam|erode|salem", a):
        return "Northern TN Groundnut Belt (Tiruvannamalai-Tindivanam-Villupuram)"
    if re.search(r"junagadh|gondal|rajkot|amreli|jamnagar|bhavnagar|gujarat|\b3[6-9]\d{4}\b", a):
        return "Saurashtra Peanut Bowl (Junagadh-Gondal-Rajkot, GJ)"
    if re.search(r"gadwal|nagarkurnool|wanaparthy|mahabubnagar|shadnagar|telangana", a):
        return "Southern Telangana Groundnut Cluster (Gadwal-Nagarkurnool, TS)"
    return ""


def build_buyer_pitch(lang: str, tier: str, title: str, state: str) -> Tuple[str, str]:
    clean = re.sub(r"\s+", " ", str(title or "").strip())[:32]
    is_fuel = "Tier 3" in tier
    is_compost = "Tier 4" in tier
    if is_fuel:
        sku_en = "Grade-B Weathered Groundnut Haulms, Peanut Shells & 90mm Briquettes"
    elif is_compost:
        sku_en = "Sun-Dried Nitrogen-Rich Groundnut Haulm Compost Feedstock (<12% moisture)"
    else:
        sku_en = "Grade-A Sun-Dried Hydraulic-Baled Groundnut Haulms (<12% moisture, Zero Aflatoxin)"

    if "Kannada" in lang:
        wa = (
            f"ನಮಸ್ಕಾರ {clean} ಸರ್! ಗೂತಿ/ಅನಂತಪುರ ಶೇಂಗಾ ಬೆಲ್ಟ್‌ನಿಂದ ONSFC Agri Hub ನೇರವಾಗಿ "
            f"{'<12% ತೇವಾಂಶದ ಶುಭ್ರ ಶೇಂಗಾ ಹುಲ್ಲು (Groundnut Haulms) ಹೈಡ್ರಾಲಿಕ್ ಬೇಲ್‌ಗಳಲ್ಲಿ' if not is_fuel else 'ಶೇಂಗಾ ಹೊಟ್ಟು & ಬಯೋಮಾಸ್ ಬೇಲ್‌ಗಳನ್ನು'} "
            f"ನಿಮ್ಮ ಫಾರ್ಮ್/ಫ್ಯಾಕ್ಟರಿಗೆ ಪೂರೈಸುತ್ತದೆ ({state}). ಇಂದಿನ ಟನ್ ದರ ಕಳುಹಿಸಲೇ?"
        )
        call = f"ನಮಸ್ಕಾರ ಸರ್, ಗೂತಿ ONSFC ಹಬ್‌ನಿಂದ - ನಿಮ್ಮ {'ಡೈರಿ/ಫೀಡ್' if not is_fuel else 'ಬಾಯ್ಲರ್'} ಬಳಕೆಗೆ ಶೇಂಗಾ ಹುಲ್ಲು ಬೇಲ್ ಪೂರೈಕೆ ಬಗ್ಗೆ ಮಾತನಾಡುತ್ತಿದ್ದೇವೆ, ದರ ತಿಳಿಸಲೇ?"
    elif "Tamil" in lang:
        wa = (
            f"வணக்கம் சார் {clean}! அனந்தப்பூர்/கூட்டி வேர்க்கடலை பெல்டிலிருந்து ONSFC Agri Hub நேரடியாக "
            f"{'<12% ஈரப்பதம் கொண்ட சுத்தமான வேர்க்கடலை கொடி (Groundnut Haulms) பேல்கள்' if not is_fuel else 'வேர்க்கடலை தோல் & பயோமாஸ் லோடுகள்'} "
            f"உங்கள் பண்ணை/ஆலைக்கு சப்ளை செய்கிறது ({state}). இன்றைய டன்னேஜ் விலை அனுப்பலாமா?"
        )
        call = f"வணக்கம் சார், ONSFC-லிருந்து - <12% ஈரப்பதம் கொண்ட வேர்க்கடலை கொடி பேல்கள் டன் கணக்கில் சப்ளை செய்கிறோம், விலை அனுப்பலாமா?"
    elif "Telugu" in lang:
        wa = (
            f"నమస్కారం {clean} గారు! అనంతపురం/గుత్తి వేరుశనగ హబ్ నుండి ONSFC నేరుగా "
            f"{'<12% తేమతో కూడిన నాణ్యమైన వేరుశనగ కట్టలు (Dry Groundnut Haulms) హైడ్రాలిక్ బేల్స్' if not is_fuel else 'వేరుశనగ పొట్టు & బయోమాస్ బేల్స్'} "
            f"మీ ఫారం/ఫ్యాక్టరీకి లారీ లోడులలో సప్లై చేస్తాము ({state}). నేటి టన్ను రేట్ పంపమంటారా?"
        )
        call = f"నమస్కారం అండీ, గుత్తి ONSFC నుండి - డైరెక్ట్‌గా ఎండిన వేరుశనగ కట్టలు (Groundnut Haulms <12% తేమ) సప్లై చేస్తాము, రేటు చెప్పమంటారా?"
    else:
        wa = (
            f"Namaskaram {clean}! ONSFC Gooty Hub (Anantapur Groundnut Bowl) supplies {sku_en} in bulk truckloads across {state}. "
            f"May we share today's baled / chopped FOR quote?"
        )
        call = f"Namaskaram from ONSFC Gooty Hub - supplying sun-dried baled Groundnut Haulms (<12% moisture) in bulk lorries ({state}). Share today's MT quote?"
    return wa, call


def build_supply_pitch(lang: str, belt: str, title: str) -> Tuple[str, str]:
    clean = re.sub(r"\s+", " ", str(title or "").strip())[:32]
    if "Telugu" in lang:
        wa = (
            f"నమస్కారం {clean} గారు! గుత్తి NH-44 ONSFC హబ్ నుండి - మీ వేరుశనగ డికార్టికేటర్/రైతుల వద్ద నుండి "
            f"<12% తేమతో ఎండిన వేరుశనగ కట్టలు (Groundnut Haulms) & వేరుశనగ పొట్టు (Shells) రోజూ డైరెక్ట్‌గా కొనుగోలు చేస్తాము. నేటి రేట్ పంపగలరా?"
        )
        call = f"నమస్కారం అండీ, గుత్తి ONSFC నుండి - ఎండిన వేరుశనగ కట్టలు & పొట్టు బల్క్‌లో కొనుగోలు చేయడానికి కాల్ చేశాము, రేటు తెలుపుతారా?"
    elif "Kannada" in lang:
        wa = (
            f"ನಮಸ್ಕಾರ {clean} ಸರ್! ಗೂತಿ ONSFC ಹಬ್‌ನಿಂದ - ನಿಮ್ಮ ಶೇಂಗಾ ಬೆಲ್ಟ್‌ನಿಂದ ಒಣಗಿದ ಶೇಂಗಾ ಹುಲ್ಲು (Groundnut Haulms <12% moisture) "
            f"ಮತ್ತು ಶೇಂಗಾ ಸಿಪ್ಪೆ (Shells) ಲಾರಿ ಲೋಡ್‌ಗಳಲ್ಲಿ ನೇರವಾಗಿ ಖರೀದಿಸುತ್ತೇವೆ. ದರ ತಿಳಿಸಿ!"
        )
        call = f"ನಮಸ್ಕಾರ ಸರ್, ONSFC ನಿಂದ - ಒಣ ಶೇಂಗಾ ಹುಲ್ಲು ಮತ್ತು ಸಿಪ್ಪೆ ಬಲ್ಕ್ ಖರೀದಿಗೆ ಸಂಪರ್ಕಿಸುತ್ತಿದ್ದೇವೆ, ದರ ತಿಳಿಸಿ!"
    elif "Tamil" in lang:
        wa = (
            f"வணக்கம் சார் {clean}! ONSFC Agri Hub - உங்கள் பகுதியிலிருந்து நன்கு உலர்ந்த வேர்க்கடலை கொடி (<12% ஈரப்பதம்) "
            f"மற்றும் கடலைத் தோல் மொத்தமாக ஸ்பாட் பேமெண்டிற்கு கொள்முதல் செய்கிறோம். இன்றைய விலை அனுப்பவும்!"
        )
        call = f"வணக்கம் சார், ONSFC-லிருந்து - உலர்ந்த வேர்க்கடலை கொடி மற்றும் தோல் மொத்தமாக வாங்க பேசுகிறோம், இன்றைய விலை என்ன?"
    else:
        wa = (
            f"Namaskaram {clean}! ONSFC Gooty Hub procures bulk truckloads of <12% sun-dried Groundnut Haulms & Peanut Shells "
            f"across {belt} on spot weighbridge settlement. Share today's MT supply rate?"
        )
        call = f"Namaskaram from ONSFC - procuring sun-dried Groundnut Haulms & Shells in {belt}. Could you share today's MT rate?"
    return wa, call


def load_sources() -> pd.DataFrame:
    frames = []
    if os.path.exists(RAW_HARVEST_CSV):
        raw = pd.read_csv(RAW_HARVEST_CSV, dtype=str).fillna("")
        raw["source_dataset"] = "Harvest_GroundnutHaulms_2026"
        frames.append(raw)

    with contextlib.closing(sqlite3.connect(DB_PATH)) as conn:
        for tbl, label in (
            ("live_verified_leads", "SQLite_LiveVerified"),
            ("supply_verified_leads", "SQLite_SupplyVerified"),
            ("rice_husk_destination_buyers", "SQLite_RiceHuskBuyers"),
        ):
            cols = [r[1] for r in conn.execute(f"PRAGMA table_info([{tbl}])").fetchall()]
            wanted = [c for c in ["title", "category", "mobile_10_digit", "phone", "emails", "email_clean", "website", "address", "review_rating", "review_count", "link"] if c in cols]
            sub = pd.read_sql_query(f"SELECT {', '.join(wanted)} FROM [{tbl}]", conn).fillna("")
            if "email_clean" in sub.columns and "emails" not in sub.columns:
                sub["emails"] = sub["email_clean"]
            sub["source_dataset"] = label
            frames.append(sub)

    df = pd.concat(frames, ignore_index=True).fillna("")
    mob_re = re.compile(r"^(?:\+91[\s-]*)?(?:0)?([6-9]\d{4})\s(\d{5})$|^(?:\+91[\s-]*)?([6-9]\d{9})$")

    def norm_mob(r) -> str:
        cur = re.sub(r"\D", "", str(r.get("mobile_10_digit", "") or ""))
        if re.match(r"^[6-9]\d{9}$", cur):
            return cur
        ph = str(r.get("phone", "") or "").strip()
        if mob_re.match(ph):
            c2 = re.sub(r"\D", "", ph)[-10:]
            if re.match(r"^[6-9]\d{9}$", c2):
                return c2
        return ""

    df["mobile_10_digit"] = [norm_mob(r) for _, r in df.iterrows()]
    df["whatsapp_e164"] = df["mobile_10_digit"].apply(lambda m: f"+91{m}" if m else "")
    return df


def enrich_side(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    df["has_mob"] = df["mobile_10_digit"].ne("").astype(int)
    df["rev_num"] = pd.to_numeric(df.get("review_count", 0), errors="coerce").fillna(0)
    df = df.sort_values(by=["has_mob", "rev_num"], ascending=[False, False]).copy()
    df["_dedup"] = (
        df["title"].str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
        + "_"
        + df["address"].str.lower().str.replace(r"[^a-z0-9]", "", regex=True).str[:35]
    )
    df = df.drop_duplicates(subset=["_dedup"]).drop(columns=["_dedup"]).copy()
    df = df[
        df["mobile_10_digit"].ne("")
        | df["phone"].str.strip().ne("")
        | df["website"].str.startswith("http")
        | df.get("emails", pd.Series("", index=df.index)).str.contains("@", na=False)
    ].copy()
    df = msp.scan_uncached_emails(df)
    df = mmp.rescue_mobiles_from_factory_websites(df)
    return df[df["mobile_10_digit"].ne("") | df["phone"].str.strip().ne("") | df["email_clean"].ne("")].copy()


def build_workbook(buyers: pd.DataFrame, supply: pd.DataFrame) -> None:
    wb = Workbook()
    ws0 = wb.active
    ws0.title = "Executive_GroundnutHaulms"
    ws0["A1"] = "ONSFC Dry Groundnut Haulms & Shells Command Book (Gooty Hub)"
    ws0["A1"].font = us_pack.TITLE_FONT
    ws0.merge_cells("A1:D1")
    ws0.append([])
    ws0.append(["Sector / Metric", "Verified Buyers", "Origin Supply Partners", "Quality & Packaging Standard"])
    us_pack.style_table(ws0, 3, {1: 42, 2: 20, 3: 24, 4: 48})
    ws0.append([
        "Total Verified Contacts",
        int(len(buyers)),
        int(len(supply)),
        "Sun-dried <12% moisture (Zero Aflatoxin) | Gooty NH-44 Baling & Aggregation",
    ])
    ws0.append([
        "Unique 10-Digit +91 Mobiles",
        int(buyers[buyers["mobile_10_digit"].ne("")]["mobile_10_digit"].nunique()),
        int(supply[supply["mobile_10_digit"].ne("")]["mobile_10_digit"].nunique()),
        "Hydraulic Bales (Dairy/Gaushala/Goat) or Loose/Pellet Feedstock",
    ])
    ws0.append([])
    ws0.append(["Buyer Tier Breakdown", "Account Count", "Unique Mobiles", "Recommended Haulm Grade"])
    for tier, sub in buyers.groupby("groundnut_haulm_tier"):
        grade = "Grade-B Weathered + Peanut Shells" if "Tier 3" in tier else ("Nitrogen Compost Base" if "Tier 4" in tier else "Grade-A Leafy <12% Hydraulic Bale")
        ws0.append([tier, int(len(sub)), int(sub[sub["mobile_10_digit"].ne("")]["mobile_10_digit"].nunique()), grade])

    ws1 = wb.create_sheet("Top_Fodder_Biofuel_Buyers")
    ws1["A1"] = "Top 600 Verified Groundnut Haulm Buyers (Dairy, Gaushala, Goat, Fodder, Feed, Biofuel, Compost)"
    ws1["A1"].font = us_pack.TITLE_FONT
    ws1.merge_cells("A1:I1")
    ws1.append([])
    ws1.append(["Tier", "State", "Buyer Name", "Mobile (+91)", "MX Email", "SKU Recommended", "Regional Pitch", "WhatsApp Link", "Address"])
    us_pack.style_table(ws1, 3, {1: 36, 2: 16, 3: 32, 4: 15, 5: 26, 6: 34, 7: 48, 8: 28, 9: 42})
    for r_idx, (_, r) in enumerate(buyers[buyers["mobile_10_digit"].ne("")].head(600).iterrows(), start=4):
        ws1.append([
            r["groundnut_haulm_tier"], r["state_region"], r["title"], r["whatsapp_e164"],
            r["email_clean"], r["recommended_haulm_sku"], r["whatsapp_pitch_bilingual"],
            r["click_to_whatsapp_url"], r["address"],
        ])
        if r["click_to_whatsapp_url"]:
            c = ws1.cell(row=r_idx, column=8)
            c.hyperlink = r["click_to_whatsapp_url"]
            c.font = Font(color="059669", bold=True, underline="single")

    ws2 = wb.create_sheet("Rayalaseema_Origin_Supply")
    ws2["A1"] = "Groundnut Belt Origin Supply (Decorticators, FPOs & Fodder Aggregators)"
    ws2["A1"].font = us_pack.TITLE_FONT
    ws2.merge_cells("A1:I1")
    ws2.append([])
    ws2.append(["Origin Belt", "State", "Partner Name", "Mobile (+91)", "MX Email", "Material Lifted", "Procurement Pitch", "WhatsApp Link", "Address"])
    us_pack.style_table(ws2, 3, {1: 38, 2: 16, 3: 32, 4: 15, 5: 26, 6: 32, 7: 48, 8: 28, 9: 42})
    for r_idx, (_, r) in enumerate(supply[supply["mobile_10_digit"].ne("")].head(500).iterrows(), start=4):
        ws2.append([
            r["haulm_origin_belt"], r["state_region"], r["title"], r["whatsapp_e164"],
            r["email_clean"], r["procured_byproducts"], r["whatsapp_pitch_bilingual"],
            r["click_to_whatsapp_url"], r["address"],
        ])
        if r["click_to_whatsapp_url"]:
            c = ws2.cell(row=r_idx, column=8)
            c.hyperlink = r["click_to_whatsapp_url"]
            c.font = Font(color="059669", bold=True, underline="single")

    wb.save(OUT_XLSX)


def main() -> None:
    raw = load_sources()
    regs = [detect_haulm_state_lang(a) for a in raw["address"]]
    raw["state_region"] = [r[0] for r in regs]
    raw["preferred_language"] = [r[1] for r in regs]

    raw["groundnut_haulm_tier"] = [classify_haulm_buyer_tier(t, c) for t, c in zip(raw["title"], raw["category"])]
    raw["haulm_origin_belt"] = [classify_haulm_origin_belt(t, c, a) for t, c, a in zip(raw["title"], raw["category"], raw["address"])]

    buyers = enrich_side(raw[raw["groundnut_haulm_tier"].ne("")].copy())
    supply = enrich_side(raw[raw["haulm_origin_belt"].ne("") & raw["groundnut_haulm_tier"].eq("")].copy())

    buyers["recommended_haulm_sku"] = buyers["groundnut_haulm_tier"].map(
        lambda tr: "Grade-B Weathered Haulms + Peanut Shells & Briquettes"
        if "Tier 3" in tr
        else ("Dry Nitrogen-Rich Groundnut Haulm Compost Base" if "Tier 4" in tr else "Grade-A Sun-Dried Hydraulic-Baled Groundnut Haulms (<12% moisture)")
    )
    bp = [build_buyer_pitch(lg, tr, tit, st) for lg, tr, tit, st in zip(buyers["preferred_language"], buyers["groundnut_haulm_tier"], buyers["title"], buyers["state_region"])]
    buyers["whatsapp_pitch_bilingual"] = [x[0] for x in bp]
    buyers["cold_call_opener_local"] = [x[1] for x in bp]
    buyers["click_to_whatsapp_url"] = [us_pack.bounded_wa_url(m, "Namaskaram! ONSFC Gooty Groundnut Haulms") for m in buyers["mobile_10_digit"]]
    buyers["has_mob"] = buyers["mobile_10_digit"].ne("").astype(int)
    buyers["has_mx"] = buyers["mx_status"].isin(["mx_valid", "a_only"]).astype(int)
    buyers = buyers.sort_values(by=["has_mob", "has_mx", "rev_num"], ascending=[False, False, False]).copy()

    supply["procured_byproducts"] = "Sun-Dried Groundnut Haulms (<12% Moisture) & Peanut Decorticator Shells"
    sp = [build_supply_pitch(lg, blt, tit) for lg, blt, tit in zip(supply["preferred_language"], supply["haulm_origin_belt"], supply["title"])]
    supply["whatsapp_pitch_bilingual"] = [x[0] for x in sp]
    supply["cold_call_opener_local"] = [x[1] for x in sp]
    supply["click_to_whatsapp_url"] = [us_pack.bounded_wa_url(m, "Namaskaram! ONSFC Gooty Groundnut Procurement") for m in supply["mobile_10_digit"]]
    supply["has_mob"] = supply["mobile_10_digit"].ne("").astype(int)
    supply["has_mx"] = supply["mx_status"].isin(["mx_valid", "a_only"]).astype(int)
    supply = supply.sort_values(by=["has_mob", "has_mx", "rev_num"], ascending=[False, False, False]).copy()

    b_cols = [
        c for c in [
            "groundnut_haulm_tier", "state_region", "preferred_language", "title", "category",
            "mobile_10_digit", "whatsapp_e164", "phone", "email_clean", "mx_status", "website",
            "recommended_haulm_sku", "whatsapp_pitch_bilingual", "cold_call_opener_local",
            "click_to_whatsapp_url", "address", "review_rating", "review_count", "source_dataset", "link",
        ] if c in buyers.columns
    ]
    s_cols = [
        c for c in [
            "haulm_origin_belt", "state_region", "preferred_language", "title", "category",
            "mobile_10_digit", "whatsapp_e164", "phone", "email_clean", "mx_status", "website",
            "procured_byproducts", "whatsapp_pitch_bilingual", "cold_call_opener_local",
            "click_to_whatsapp_url", "address", "review_rating", "review_count", "source_dataset", "link",
        ] if c in supply.columns
    ]

    buyers[b_cols].to_csv(OUT_BUYERS_ALL, index=False, encoding="utf-8-sig")
    buyers[buyers["mobile_10_digit"].ne("")][b_cols].to_csv(OUT_BUYERS_MOB, index=False, encoding="utf-8-sig")
    supply[s_cols].to_csv(OUT_SUPPLY_ALL, index=False, encoding="utf-8-sig")
    supply[supply["mobile_10_digit"].ne("")][s_cols].to_csv(OUT_SUPPLY_MOB, index=False, encoding="utf-8-sig")
    build_workbook(buyers, supply)

    with contextlib.closing(sqlite3.connect(DB_PATH)) as conn:
        buyers[b_cols].to_sql("groundnut_haulms_buyers", conn, if_exists="replace", index=False)
        supply[s_cols].to_sql("groundnut_haulms_supply", conn, if_exists="replace", index=False)
        conn.commit()

    bm = int(buyers[buyers["mobile_10_digit"].ne("")]["mobile_10_digit"].nunique())
    sm = int(supply[supply["mobile_10_digit"].ne("")]["mobile_10_digit"].nunique())
    bmx = int(buyers["mx_status"].isin(["mx_valid", "a_only"]).sum())
    smx = int(supply["mx_status"].isin(["mx_valid", "a_only"]).sum())
    print(f"✓ Groundnut Haulms Buyers: {len(buyers)} (unique 10d mobiles={bm}, MX emails={bmx}) -> {OUT_BUYERS_ALL}")
    print(f"✓ Groundnut Haulms Buyers Mobile-Only -> {OUT_BUYERS_MOB}")
    print("Buyer Tiers:\n" + buyers["groundnut_haulm_tier"].value_counts().to_string())
    print("\nBuyer States:\n" + buyers["state_region"].value_counts().to_string())
    print(f"\n✓ Groundnut Origin Supply: {len(supply)} (unique 10d mobiles={sm}, MX emails={smx}) -> {OUT_SUPPLY_ALL}")
    print(f"✓ Groundnut Origin Supply Mobile-Only -> {OUT_SUPPLY_MOB}")
    print("Supply Belts:\n" + supply["haulm_origin_belt"].value_counts().to_string())
    print(f"✓ Command Book -> {OUT_XLSX} [{os.path.getsize(OUT_XLSX)/1024:.1f} KB]")


if __name__ == "__main__":
    main()
