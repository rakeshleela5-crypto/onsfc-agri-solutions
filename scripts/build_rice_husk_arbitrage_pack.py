#!/usr/bin/env python3
"""
ONSFC Rice Husk Dual-Side Arbitrage Engine (AP, Telangana, Karnataka & Tamil Nadu).

Unifies existing DB records with newly harvested Google Maps Rice Mills & Boiler Buyers:
1. Supply Side (`data/supply/ONSFC_Rice_Mills_Husk_Supply_4State.csv` & Mobile-Only):
   Raw & parboiled Rice Mills (to procure daily loose/bagged Rice Husk, Rice Bran & Husk Ash).
2. Buyer Side (`data/launch_packs/ONSFC_Rice_Husk_Destination_Buyers_4State.csv` & Mobile-Only):
   7 bulk industrial destinations (Biomass Power, Briquette/Pellet Mills, Solvent Extraction,
   Kraft Paper Mills, Brick/AAC Block Kilns, Textile Dyeing/Sizing Boilers, Distilleries & Poultry).
3. Enriches missing +91 mobiles & DNS MX emails, writes Excel Command Book & SQLite tables.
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
SUPPLY_DIR = os.path.join(DATA_DIR, "supply")
os.makedirs(LAUNCH_DIR, exist_ok=True)
os.makedirs(SUPPLY_DIR, exist_ok=True)
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import build_multisector_manufacturers_pack as mmp  # noqa: E402
import build_multisector_trade_deal_pack as msp  # noqa: E402
import build_us_india_trade_deal_pack as us_pack  # noqa: E402
import prepare_multilingual_launch_kit as pml  # noqa: E402

RAW_HARVEST_CSV = os.path.join(DATA_DIR, "_rice_mills_and_husk_raw.csv")
DB_PATH = os.path.join(DATA_DIR, "onsfc_database.db")

OUT_MILLS_ALL = os.path.join(SUPPLY_DIR, "ONSFC_Rice_Mills_Husk_Supply_4State.csv")
OUT_MILLS_MOB = os.path.join(SUPPLY_DIR, "ONSFC_Rice_Mills_Husk_Supply_Mobile_Only.csv")
OUT_BUYERS_ALL = os.path.join(LAUNCH_DIR, "ONSFC_Rice_Husk_Destination_Buyers_4State.csv")
OUT_BUYERS_MOB = os.path.join(LAUNCH_DIR, "ONSFC_Rice_Husk_Destination_Buyers_Mobile_Only.csv")
OUT_XLSX = os.path.join(LAUNCH_DIR, "ONSFC_Rice_Husk_Arbitrage_Command_Book.xlsx")

RETAIL_NOISE_RE = (
    r"restaurant|hotel\b|biryani|mess\b|tiffin|cater|bakery|sweet|cafe|tea stall|"
    r"kirana|provision|supermarket|hypermarket|department store|grocery store|"
    r"stationery|book\s*store|printing\s*press|xerox|clinic|hospital|pharmacy|"
    r"medical\s*shop|school|college|academy|tuition|coaching|hostel|temple|"
    r"salon|beauty|jewel|boutique|tailor|shoe\s*store|showroom|dealers?\s*furniture"
)


def detect_4state_region(address: str) -> Tuple[str, str]:
    a = str(address or "").lower()
    st, lang = pml.detect_state_and_language(a)
    if st != "India / EXIM Partner":
        return st, lang
    if re.search(
        r"bhimavaram|tadepalligudem|tanuku|eluru|palakollu|mandapeta|samalkot|"
        r"ramachandrapuram|rajahmundry|kakinada|gudivada|tenali|vijayawada|guntur|"
        r"nellore|nandyal|kurnool|adoni|srikakulam|vizianagaram|ongole|east godavari|west godavari",
        a,
    ):
        return "Andhra Pradesh", "Telugu + English"
    if re.search(
        r"miryalaguda|suryapet|kodad|huzurnagar|nalgonda|nizamabad|bodhan|kamareddy|"
        r"karimnagar|jagtial|peddapalli|warangal|khammam|siddipet|patancheru|sangareddy|mahabubnagar",
        a,
    ):
        return "Telangana", "Telugu + English"
    if re.search(
        r"gangavathi|gangavati|sindhanur|karatagi|koppal|raichur|manvi|siruguppa|ballari|bellary|"
        r"davanagere|harihar|mandya|maddur|shivamogga|hassan|hubballi|mysuru|doddaballapur|tumakuru",
        a,
    ):
        return "Karnataka", "Kannada + English"
    if re.search(
        r"thanjavur|tiruvarur|kumbakonam|mannargudi|nagapattinam|pattukkottai|kangeyam|kangayam|"
        r"arni|arani|vellore|villupuram|kallakurichi|tiruvannamalai|salem|erode|tiruppur|namakkal|"
        r"madurai|pudukkottai|coimbatore|palladam",
        a,
    ):
        return "Tamil Nadu", "Tamil + English"
    return st, lang


def classify_rice_mill_belt(title: str, category: str, address: str) -> str:
    cat_l = str(category or "").strip().lower()
    tit_l = str(title or "").strip().lower()
    blob = f"{tit_l} | {cat_l}"
    if re.search(RETAIL_NOISE_RE, blob) and "rice mill" not in cat_l and not re.search(r"\brice\s*mill", tit_l):
        return ""
    if not (
        "rice mill" in cat_l
        or re.search(r"\brice\s*mills?\b|\bmodern\s*rice|\bboiled\s*rice|\bparboiled|\bpaddy\s*(?:mill|hull|process)|\bsort[ex]+\s*rice", tit_l)
    ):
        return ""

    a = str(address or "").lower()
    if re.search(r"bhimavaram|tadepalligudem|tanuku|eluru|palakollu|west godavari", a):
        return "West Godavari Paddy Bowl (AP)"
    if re.search(r"kakinada|mandapeta|samalkot|ramachandrapuram|rajahmundry|amalapuram|east godavari", a):
        return "East Godavari Milling Belt (AP)"
    if re.search(r"vijayawada|gudivada|tenali|guntur|machilipatnam|narasaraopet|krishna", a):
        return "Krishna-Guntur Coastal Milling Belt (AP)"
    if re.search(r"nellore|srikakulam|vizianagaram|ongole|visakhapatnam", a):
        return "Nellore & North Coastal AP Milling Belt"
    if re.search(r"nandyal|kurnool|adoni|yemmiganur|allagadda|anantapur|gooty|tadipatri", a):
        return "Rayalaseema Kurnool-Nandyal Rice Belt (AP)"
    if re.search(r"miryalaguda|suryapet|kodad|huzurnagar|nalgonda", a):
        return "Miryalaguda-Suryapet-Nalgonda Mega Cluster (TS)"
    if re.search(r"nizamabad|bodhan|kamareddy|armoor|banswada", a):
        return "Nizamabad-Bodhan-Kamareddy Belt (TS)"
    if re.search(r"karimnagar|jagtial|peddapalli|warangal|khammam|siddipet|mancherial", a):
        return "Karimnagar-Warangal-Khammam Cluster (TS)"
    if re.search(r"gangavathi|gangavati|sindhanur|karatagi|koppal|raichur|manvi|siruguppa|ballari|bellary", a):
        return "Tungabhadra Gangavathi-Raichur Rice Bowl (KA)"
    if re.search(r"davanagere|harihar|mandya|maddur|mysuru|shivamogga|hassan|tumakuru", a):
        return "Central & Old Mysuru Milling Belt (KA)"
    if re.search(r"thanjavur|tiruvarur|kumbakonam|mannargudi|nagapattinam|pattukkottai|mayiladuthurai|pudukkottai", a):
        return "Cauvery Delta Milling Cluster (TN)"
    if re.search(r"kangeyam|kangayam|erode|salem|namakkal|karur|coimbatore|madurai", a):
        return "Kongu-Kangeyam Modern Boiled Rice Hub (TN)"
    if re.search(r"arni|arani|vellore|villupuram|kallakurichi|tiruvannamalai|chennai|kanchipuram", a):
        return "Northern Tamil Nadu Arni-Villupuram Belt (TN)"
    st, _ = detect_4state_region(address)
    return f"Regional Rice Mills ({st})"


def classify_husk_buyer_tier(title: str, category: str) -> str:
    cat_l = str(category or "").strip().lower()
    tit_l = str(title or "").strip().lower()
    blob = f"{tit_l} | {cat_l}"
    if re.search(RETAIL_NOISE_RE, blob):
        return ""
    # Skip rice mills from buyer list so mill and buyer channels remain cleanly separated
    if "rice mill" in cat_l or re.search(r"\brice\s*mills?\b", tit_l):
        return ""
    if re.search(r"biomass\s*power|power\s*plant|co-?gen|thermal\s*power|steam\s*boiler|boiler\s*fuel", blob):
        return "Tier 1: Biomass Power & Co-Gen Plants"
    if re.search(r"briquette|pellet|biomass\s*fuel|bio-?coal|white\s*coal|husk\s*supplier|rice\s*husk|activated\s*carbon|charcoal\s*(?:kiln|manuf|plant)", blob):
        return "Tier 2: Rice Husk Briquette & Biomass Pellet Plants"
    if re.search(r"solvent\s*extract|rice\s*bran\s*oil|bran\s*oil", blob):
        return "Tier 3: Solvent Extraction & Rice Bran Oil Refineries"
    if re.search(r"paper\s*mill|kraft\s*paper|duplex\s*board|cardboard\s*mill|pulp\s*mill|egg\s*tray|moulded\s*pulp|molded\s*fiber", blob):
        return "Tier 4: Kraft Paper & Duplex Board Mills"
    if re.search(r"brick\s*kiln|chamber\s*brick|clay\s*brick|fly\s*ash\s*brick|aac\s*block|brick\s*manufacturer|brick\s*works|bricks?\s*(?:ind|factory)", blob) or (
        "brick" in cat_l and "dealer" not in cat_l and "showroom" not in blob
    ):
        return "Tier 5: Brick Kilns, Fly Ash Bricks & AAC Block Plants"
    if re.search(r"dyeing|bleaching|textile\s*processing|sizing\s*mill|fabric\s*processing|laundry\s*boiler", blob):
        return "Tier 6: Textile Dyeing, Bleaching & Sizing Boilers"
    if re.search(r"distiller|ethanol|brewery|poultry\s*hatcher|poultry\s*farm|broiler|layer\s*farm|dairy\s*plant|poha|murmura|puffed\s*rice|parboiled|cashew\s*process", blob):
        return "Tier 7: Distilleries, Dairy Boilers & Poultry Farms"
    return ""


def build_mill_pitch(lang: str, belt: str, title: str, state: str) -> Tuple[str, str]:
    clean = re.sub(r"\s+", " ", str(title or "").strip())[:32]
    if "Kannada" in lang:
        wa = (
            f"ನಮಸ್ಕಾರ {clean} ಸರ್! ONSFC Agri Hub ({state}) ನಿಂದ - ನಿಮ್ಮ ರೈಸ್ ಮಿಲ್‌ನಿಂದ ದಿನನಿತ್ಯ ಭತ್ತದ ಹೊಟ್ಟು (Rice Husk), "
            f"ತೌಡು (Bran) ಮತ್ತು ನುಚ್ಚು ನೇರವಾಗಿ ಲಾರಿ ಲೋಡ್‌ಗಳಲ್ಲಿ ಸ್ಪಾಟ್ ಪೇಮೆಂಟ್‌ಗೆ ಖರೀದಿಸುತ್ತೇವೆ. ಇಂದಿನ ಮಿಲ್ ಗೇಟ್ ದರ ತಿಳಿಸಿ!"
        )
        call = f"ನಮಸ್ಕಾರ ಸರ್, ONSFC ನಿಂದ - ನಿಮ್ಮ ರೈಸ್ ಮಿಲ್‌ನಿಂದ ದಿನನಿತ್ಯ ರೈಸ್ ಹಸ್ಕ್ ಲಾರಿ ಲೋಡ್ ಖರೀದಿಗೆ ಸಂಪರ್ಕಿಸುತ್ತಿದ್ದೇವೆ, ದರ ತಿಳಿಸಿ!"
    elif "Tamil" in lang:
        wa = (
            f"வணக்கம் சார் {clean}! ONSFC Agri Hub ({state}) - உங்கள் ரைஸ் மில்லிலிருந்து தினமும் நெல் உமி (Rice Husk) & தவிடு "
            f"நேரடியாக லாரி லோடுகளில் ஸ்பாட் பேமெண்ட் மூலம் கொள்முதல் செய்கிறோம். இன்றைய மில் ரேட் அனுப்பவும்!"
        )
        call = f"வணக்கம் சார், ONSFC-லிருந்து - உங்கள் ரைஸ் மில்லிலிருந்து தினசரி உமி லோடு கொள்முதல் செய்ய பேசுகிறோம், இன்றைய விலை என்ன சார்?"
    elif "Telugu" in lang:
        wa = (
            f"నమస్కారం {clean} గారు! ONSFC Agri Hub ({state}) నుండి - మీ రైస్ మిల్ నుండి రోజువారీ వరి ఊక (Rice Husk), తౌడు & నూకలు "
            f"డైరెక్ట్ లారీ లోడులతో స్పాట్ పేమెంట్‌కు కొనుగోలు చేస్తాము. ఈరోజు మిల్ గేట్ రేట్ పంపగలరా?"
        )
        call = f"నమస్కారం అండీ, ONSFC నుండి - మీ రైస్ మిల్ నుండి రోజువారీ వరి ఊక (Rice Husk) లారీ లోడులు కొనుగోలు చేయడానికి కాల్ చేశాము, రేటు చెప్పగలరా?"
    else:
        wa = (
            f"Namaskaram {clean}! ONSFC Agri Logistics ({belt}) buys daily truckloads of raw/boiled Rice Husk (Chhilka), "
            f"Rice Bran & Husk Ash straight from mill gate on spot payment. Share today's ex-mill MT rate?"
        )
        call = f"Namaskaram from ONSFC Logistics - buying daily bulk Rice Husk lorry loads ex-mill ({state}). Could you share today's rate per MT?"
    return wa, call


def build_husk_buyer_pitch(lang: str, tier: str, title: str, state: str) -> Tuple[str, str]:
    clean = re.sub(r"\s+", " ", str(title or "").strip())[:32]
    sku = "90mm Biomass Briquettes & Dry Rice Husk" if "Tier 1" in tier or "Tier 4" in tier or "Tier 6" in tier else "Low-Moisture Loose/Bagged Rice Husk & Husk Ash"
    if "Kannada" in lang:
        wa = (
            f"ನಮಸ್ಕಾರ {clean} ಸರ್! ONSFC ({state}) ನಿಂದ - ಗಂಗಾವತಿ, ರಾಯಚೂರು, ಮಿರ್ಯಾಲಗೂಡ ರೈಸ್ ಮಿಲ್‌ಗಳಿಂದ ನೇರವಾಗಿ "
            f"ಕಡಿಮೆ ತೇವಾಂಶದ ರೈಸ್ ಹಸ್ಕ್ ({sku}) 10-30 MT ಲಾರಿ ಲೋಡ್ ಸಪ್ಲೈ ಮಾಡುತ್ತೇವೆ. ಇಂದಿನ ಡೆಲಿವರಿ ರೇಟ್ ಕಳುಹಿಸಲೇ?"
        )
        call = f"ನಮಸ್ಕಾರ ಸರ್, ONSFC ನಿಂದ - ಬಾಯ್ಲರ್/ಫ್ಯಾಕ್ಟರಿ ಬಳಕೆಗೆ ರೈಸ್ ಮಿಲ್‌ಗಳಿಂದ ನೇರವಾಗಿ ರೈಸ್ ಹಸ್ಕ್ ಲೋಡ್ ಪೂರೈಸುತ್ತೇವೆ, ದರ ತಿಳಿಸಲೇ?"
    elif "Tamil" in lang:
        wa = (
            f"வணக்கம் சார் {clean}! ONSFC ({state}) - தஞ்சாவூர், காங்கேயம் & ஆந்திரா ரைஸ் மில்களிலிருந்து நேரடியாக "
            f"தரமான நெல் உமி / பிரிக்வெட் ({sku}) 10-30 MT லாரி லோடுகளில் சப்ளை செய்கிறோம். இன்றைய விலை அனுப்பலாமா?"
        )
        call = f"வணக்கம் சார், ONSFC-லிருந்து - பாய்லர் & சூளை பயன்பாட்டிற்கு நேரடியாக நெல் உமி லோடு சப்ளை செய்கிறோம், விலை அனுப்பலாமா?"
    elif "Telugu" in lang:
        wa = (
            f"నమస్కారం {clean} గారు! ONSFC ({state}) నుండి - గోదావరి, మిర్యాలగూడ & రాయలసీమ రైస్ మిల్లుల నుండి నేరుగా "
            f"తక్కువ తేమతో నాణ్యమైన వరి ఊక ({sku}) 10-30 టన్నుల లారీ లోడులు సప్లై చేస్తాము. నేటి ఫ్యాక్టరీ డెలివరీ రేట్ పంపమంటారా?"
        )
        call = f"నమస్కారం అండీ, ONSFC నుండి - బాయిలర్లు / ప్లాంట్లకు డైరెక్ట్‌గా రైస్ మిల్లుల నుండి వరి ఊక (Rice Husk) లోడులు సప్లై చేస్తాము, రేట్ చెప్పమంటారా?"
    else:
        wa = (
            f"Namaskaram {clean}! ONSFC sources low-moisture bulk {sku} straight from AP, Telangana, Karnataka & TN Rice Mills "
            f"in 10-30 MT tipper/truck loads at mill-direct landed pricing. May we quote today's FOR plant delivery rate?"
        )
        call = f"Namaskaram from ONSFC Industrial Supply - supplying direct mill-gate Rice Husk truckloads for your boilers/plant ({state}). May we share today's FOR quote?"
    return wa, call


def load_unified_sources() -> pd.DataFrame:
    frames = []
    if os.path.exists(RAW_HARVEST_CSV):
        raw = pd.read_csv(RAW_HARVEST_CSV, dtype=str).fillna("")
        raw["source_dataset"] = "Harvest_RiceHusk_2026"
        frames.append(raw)

    with contextlib.closing(sqlite3.connect(DB_PATH)) as conn:
        for tbl, label in (("live_verified_leads", "SQLite_LiveVerified"), ("supply_verified_leads", "SQLite_SupplyVerified")):
            cols = [r[1] for r in conn.execute(f"PRAGMA table_info([{tbl}])").fetchall()]
            wanted = [c for c in ["title", "category", "mobile_10_digit", "phone", "emails", "website", "address", "review_rating", "review_count", "link"] if c in cols]
            sub = pd.read_sql_query(f"SELECT {', '.join(wanted)} FROM [{tbl}]", conn).fillna("")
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


def finalize_side(df: pd.DataFrame, is_mill: bool) -> pd.DataFrame:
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

    # Keep only South India 4 states + valid contact rows
    df = df[df["state_region"].isin(["Andhra Pradesh", "Telangana", "Karnataka", "Tamil Nadu"])].copy()
    df = df[
        df["mobile_10_digit"].ne("")
        | df["phone"].str.strip().ne("")
        | df["website"].str.startswith("http")
        | df.get("emails", pd.Series("", index=df.index)).str.contains("@", na=False)
    ].copy()

    df = msp.scan_uncached_emails(df)
    df = mmp.rescue_mobiles_from_factory_websites(df)
    df = df[df["mobile_10_digit"].ne("") | df["phone"].str.strip().ne("") | df["email_clean"].ne("")].copy()

    if is_mill:
        pitches = [
            build_mill_pitch(lg, belt, tit, st)
            for lg, belt, tit, st in zip(df["preferred_language"], df["milling_belt"], df["title"], df["state_region"])
        ]
        df["suggested_sku_byproducts"] = "Raw & Boiled Rice Husk (Chhilka), Rice Husk Ash (Silica), Rice Bran"
        df["recommended_destinations"] = df["state_region"].map(lambda s: f"{s} Biomass Power, Briquette, Paper, Brick & Solvent Plants")
    else:
        pitches = [
            build_husk_buyer_pitch(lg, tier, tit, st)
            for lg, tier, tit, st in zip(df["preferred_language"], df["husk_buyer_tier"], df["title"], df["state_region"])
        ]
        df["suggested_sku_needed"] = df["husk_buyer_tier"].map(
            lambda t: "90mm Biomass Briquettes & Dry Husk" if any(x in t for x in ("Tier 1", "Tier 4", "Tier 6")) else "Loose/Bagged Dry Rice Husk & Husk Ash"
        )
        df["matched_milling_origin"] = df["state_region"].map({
            "Andhra Pradesh": "West/East Godavari, Krishna-Guntur & Kurnool-Nandyal Rice Mills",
            "Telangana": "Miryalaguda, Suryapet, Nizamabad & Karimnagar Rice Mills",
            "Karnataka": "Gangavathi, Sindhanur, Raichur, Davanagere & Mandya Rice Mills",
            "Tamil Nadu": "Thanjavur-Tiruvarur Cauvery Delta, Kangeyam & Arni Rice Mills",
        })

    df["whatsapp_pitch_bilingual"] = [p[0] for p in pitches]
    df["cold_call_opener_local"] = [p[1] for p in pitches]
    df["click_to_whatsapp_url"] = [
        us_pack.bounded_wa_url(m, "Namaskaram! ONSFC Rice Husk Desk")
        for m in df["mobile_10_digit"]
    ]
    df["has_mob"] = df["mobile_10_digit"].ne("").astype(int)
    df["has_mx"] = df["mx_status"].isin(["mx_valid", "a_only"]).astype(int)
    return df.sort_values(by=["has_mob", "has_mx", "rev_num"], ascending=[False, False, False]).copy()


def build_workbook(mills: pd.DataFrame, buyers: pd.DataFrame) -> None:
    wb = Workbook()
    ws0 = wb.active
    ws0.title = "Executive_RiceHusk_Hub"
    ws0["A1"] = "ONSFC Rice Husk Arbitrage Command Book — Mill Procurement -> Industrial Destinations"
    ws0["A1"].font = us_pack.TITLE_FONT
    ws0.merge_cells("A1:D1")
    ws0.append([])
    ws0.append(["Metric", "Rice Mills (Supply Side)", "Husk Destination Buyers (Sell Side)", "Combined Channel Total"])
    us_pack.style_table(ws0, 3, {1: 38, 2: 26, 3: 32, 4: 26})
    ws0.append([
        "Total Verified Records (4 States)",
        int(len(mills)),
        int(len(buyers)),
        int(len(mills) + len(buyers)),
    ])
    ws0.append([
        "Unique 10-Digit +91 Mobiles",
        int(mills[mills["mobile_10_digit"].ne("")]["mobile_10_digit"].nunique()),
        int(buyers[buyers["mobile_10_digit"].ne("")]["mobile_10_digit"].nunique()),
        int(pd.concat([mills["mobile_10_digit"], buyers["mobile_10_digit"]]).loc[lambda s: s != ""].nunique()),
    ])
    ws0.append([
        "DNS MX Usable Business Emails",
        int(mills["mx_status"].isin(["mx_valid", "a_only"]).sum()),
        int(buyers["mx_status"].isin(["mx_valid", "a_only"]).sum()),
        int(mills["mx_status"].isin(["mx_valid", "a_only"]).sum() + buyers["mx_status"].isin(["mx_valid", "a_only"]).sum()),
    ])
    ws0.append([])
    ws0.append(["State Coverage", "Rice Mills", "Husk Destination Buyers", "State Combined"])
    for st in ("Andhra Pradesh", "Telangana", "Karnataka", "Tamil Nadu"):
        mc = int((mills["state_region"] == st).sum())
        bc = int((buyers["state_region"] == st).sum())
        ws0.append([st, mc, bc, mc + bc])

    ws1 = wb.create_sheet("Top_Rice_Mills_Mobile")
    ws1["A1"] = "Rice Mills for Rice Husk, Bran & Ash Procurement (Mobile-First Top 500)"
    ws1["A1"].font = us_pack.TITLE_FONT
    ws1.merge_cells("A1:I1")
    ws1.append([])
    ws1.append(["State", "Milling Belt", "Mill Name", "Mobile (+91)", "MX Email", "Byproducts Lifted", "Local Pitch", "WhatsApp Link", "Address"])
    us_pack.style_table(ws1, 3, {1: 16, 2: 34, 3: 32, 4: 15, 5: 26, 6: 32, 7: 48, 8: 28, 9: 42})
    for r_idx, (_, r) in enumerate(mills[mills["mobile_10_digit"].ne("")].head(500).iterrows(), start=4):
        ws1.append([
            r["state_region"], r["milling_belt"], r["title"], r["whatsapp_e164"], r["email_clean"],
            r["suggested_sku_byproducts"], r["whatsapp_pitch_bilingual"], r["click_to_whatsapp_url"], r["address"],
        ])
        if r["click_to_whatsapp_url"]:
            c = ws1.cell(row=r_idx, column=8)
            c.hyperlink = r["click_to_whatsapp_url"]
            c.font = Font(color="059669", bold=True, underline="single")

    ws2 = wb.create_sheet("Top_Husk_Buyers_Mobile")
    ws2["A1"] = "Industrial Rice Husk & Briquette Destination Buyers (Mobile-First Top 500)"
    ws2["A1"].font = us_pack.TITLE_FONT
    ws2.merge_cells("A1:I1")
    ws2.append([])
    ws2.append(["State", "Buyer Tier", "Company Name", "Mobile (+91)", "MX Email", "Origin Supply Match", "Local Pitch", "WhatsApp Link", "Address"])
    us_pack.style_table(ws2, 3, {1: 16, 2: 36, 3: 32, 4: 15, 5: 26, 6: 34, 7: 48, 8: 28, 9: 42})
    for r_idx, (_, r) in enumerate(buyers[buyers["mobile_10_digit"].ne("")].head(500).iterrows(), start=4):
        ws2.append([
            r["state_region"], r["husk_buyer_tier"], r["title"], r["whatsapp_e164"], r["email_clean"],
            r["matched_milling_origin"], r["whatsapp_pitch_bilingual"], r["click_to_whatsapp_url"], r["address"],
        ])
        if r["click_to_whatsapp_url"]:
            c = ws2.cell(row=r_idx, column=8)
            c.hyperlink = r["click_to_whatsapp_url"]
            c.font = Font(color="059669", bold=True, underline="single")

    wb.save(OUT_XLSX)


def main() -> None:
    raw = load_unified_sources()
    regs = [detect_4state_region(a) for a in raw["address"]]
    raw["state_region"] = [r[0] for r in regs]
    raw["preferred_language"] = [r[1] for r in regs]

    raw["milling_belt"] = [classify_rice_mill_belt(t, c, a) for t, c, a in zip(raw["title"], raw["category"], raw["address"])]
    raw["husk_buyer_tier"] = [classify_husk_buyer_tier(t, c) for t, c in zip(raw["title"], raw["category"])]

    mills = finalize_side(raw[raw["milling_belt"].ne("")].copy(), is_mill=True)
    buyers = finalize_side(raw[raw["husk_buyer_tier"].ne("")].copy(), is_mill=False)

    mill_cols = [
        c for c in [
            "milling_belt", "state_region", "preferred_language", "title", "category",
            "mobile_10_digit", "whatsapp_e164", "phone", "email_clean", "mx_status", "website",
            "suggested_sku_byproducts", "recommended_destinations",
            "whatsapp_pitch_bilingual", "cold_call_opener_local", "click_to_whatsapp_url",
            "address", "review_rating", "review_count", "source_dataset", "link",
        ] if c in mills.columns
    ]
    buyer_cols = [
        c for c in [
            "husk_buyer_tier", "state_region", "preferred_language", "title", "category",
            "mobile_10_digit", "whatsapp_e164", "phone", "email_clean", "mx_status", "website",
            "suggested_sku_needed", "matched_milling_origin",
            "whatsapp_pitch_bilingual", "cold_call_opener_local", "click_to_whatsapp_url",
            "address", "review_rating", "review_count", "source_dataset", "link",
        ] if c in buyers.columns
    ]

    mills[mill_cols].to_csv(OUT_MILLS_ALL, index=False, encoding="utf-8-sig")
    mills[mills["mobile_10_digit"].ne("")][mill_cols].to_csv(OUT_MILLS_MOB, index=False, encoding="utf-8-sig")
    buyers[buyer_cols].to_csv(OUT_BUYERS_ALL, index=False, encoding="utf-8-sig")
    buyers[buyers["mobile_10_digit"].ne("")][buyer_cols].to_csv(OUT_BUYERS_MOB, index=False, encoding="utf-8-sig")
    build_workbook(mills, buyers)

    with contextlib.closing(sqlite3.connect(DB_PATH)) as conn:
        mills[mill_cols].to_sql("rice_mills_husk_supply", conn, if_exists="replace", index=False)
        buyers[buyer_cols].to_sql("rice_husk_destination_buyers", conn, if_exists="replace", index=False)
        conn.commit()

    m_mob = int(mills[mills["mobile_10_digit"].ne("")]["mobile_10_digit"].nunique())
    b_mob = int(buyers[buyers["mobile_10_digit"].ne("")]["mobile_10_digit"].nunique())
    m_mx = int(mills["mx_status"].isin(["mx_valid", "a_only"]).sum())
    b_mx = int(buyers["mx_status"].isin(["mx_valid", "a_only"]).sum())
    print(f"✓ Rice Mills (4 States): {len(mills)} (unique 10d mobiles={m_mob}, MX emails={m_mx}) -> {OUT_MILLS_ALL}")
    print(f"✓ Rice Mills Mobile-Only -> {OUT_MILLS_MOB}")
    print("Mill Belts Breakdown:\n" + mills["milling_belt"].value_counts().to_string())
    print("\nMill States:\n" + mills["state_region"].value_counts().to_string())
    print(f"\n✓ Husk Destination Buyers (4 States): {len(buyers)} (unique 10d mobiles={b_mob}, MX emails={b_mx}) -> {OUT_BUYERS_ALL}")
    print(f"✓ Husk Buyers Mobile-Only -> {OUT_BUYERS_MOB}")
    print("Buyer Tiers Breakdown:\n" + buyers["husk_buyer_tier"].value_counts().to_string())
    print("\nBuyer States:\n" + buyers["state_region"].value_counts().to_string())
    print(f"✓ Command Book -> {OUT_XLSX} [{os.path.getsize(OUT_XLSX)/1024:.1f} KB]")


if __name__ == "__main__":
    main()
