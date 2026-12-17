#!/usr/bin/env python3
"""
ONSFC Full South India 4-Core Makers + EU FTA / GCC Gulf + High-Margin Byproducts +
Pick-and-Shovel Factory Consumables + Port CFS & Solar EPC Pack Builder.

Produces cleanly separated, deduplicated, MX-verified & mobile-rescued operational directories:
1. ONSFC_SouthIndia_4Core_TradeDeal_Makers_All.csv & Mobile-Only (TN, KA, AP, TS, KL)
2. ONSFC_EU_GCC_Direct_Importers.csv (EU 27 + UK FTA & UAE CEPA / GCC Importers)
3. ONSFC_Byproducts_RHA_DOC_Coir_TKP_Network.csv & Mobile-Only
4. ONSFC_B2B_FactoryConsumables_CFS_Solar_Directory.csv & Mobile-Only
5. ONSFC_All5_Global_Expansion_Command_Book.xlsx + SQLite tables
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
os.makedirs(LAUNCH_DIR, exist_ok=True)
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import build_multisector_manufacturers_pack as mmp  # noqa: E402
import build_multisector_trade_deal_pack as msp  # noqa: E402
import build_us_india_trade_deal_pack as us_pack  # noqa: E402
import prepare_multilingual_launch_kit as pml  # noqa: E402

RAW_SOUTH_EU_GCC = os.path.join(DATA_DIR, "_south_makers_eu_gcc_raw.csv")
RAW_BYPROD_B2B = os.path.join(DATA_DIR, "_byproducts_b2b_solar_cfs_raw.csv")
DB_PATH = os.path.join(DATA_DIR, "onsfc_database.db")

OUT_SOUTH_MAKERS_ALL = os.path.join(LAUNCH_DIR, "ONSFC_SouthIndia_4Core_TradeDeal_Makers_All.csv")
OUT_SOUTH_MAKERS_MOB = os.path.join(LAUNCH_DIR, "ONSFC_SouthIndia_4Core_TradeDeal_Makers_Mobile_Only.csv")
OUT_EU_GCC = os.path.join(LAUNCH_DIR, "ONSFC_EU_GCC_Direct_Importers.csv")
OUT_BYPROD_ALL = os.path.join(LAUNCH_DIR, "ONSFC_Byproducts_RHA_DOC_Coir_TKP_Network.csv")
OUT_BYPROD_MOB = os.path.join(LAUNCH_DIR, "ONSFC_Byproducts_RHA_DOC_Mobile_Only.csv")
OUT_B2B_CFS_ALL = os.path.join(LAUNCH_DIR, "ONSFC_B2B_FactoryConsumables_CFS_Solar_Directory.csv")
OUT_B2B_CFS_MOB = os.path.join(LAUNCH_DIR, "ONSFC_B2B_FactoryConsumables_CFS_Solar_Mobile_Only.csv")
OUT_XLSX = os.path.join(LAUNCH_DIR, "ONSFC_All5_Global_Expansion_Command_Book.xlsx")

SOUTH_STATES = {"Tamil Nadu", "Karnataka", "Andhra Pradesh", "Telangana", "Kerala", "Puducherry"}

MAKER_NOISE_RE = (
    r"petrol\s*pump|petrol\s*bunk|gas\s*station|cng\s*station|fuel\s*station|diesel\s*station|ev\s*charg|"
    r"indianoil|indian\s*oil|bharat\s*petroleum|hindustan\s*petroleum|\bbpcl\b|\bhpcl\b|\biocl\b|"
    r"lenskart|optician|eyewear|spectacle|eye\s*care|"
    r"tire\s*shop|tyre\s*shop|puncture\s*shop|wheel\s*alignment|"
    r"salon|beauty|coaching|tuition|school|college|hospital|clinic|restaurant|hotel\b|"
    r"bakery|cafe|tea\s*stall|kirana|grocery|supermarket|dry\s*clean|laundry|cobbler|"
    r"shoe\s*repair|tailor\s*shop|mobile\s*repair|car\s*wash|boutique\b|bridal|"
    r"aquarium\b|pet\s*shop|fish\s*market\b|meat\s*shop|butcher"
)

SOUTH_IND_MOB_RE = re.compile(r"^(?:\+91[\s-]*)?(?:0)?([6-9]\d{4})\s(\d{5})$|^(?:\+91[\s-]*)?([6-9]\d{9})$")


def detect_geo_market(address: str, phone: str) -> Tuple[str, str, str]:
    """Classify India (5 South States / Other India) BEFORE checking EU/UK or GCC Gulf."""
    a = str(address or "").lower()
    p = str(phone or "").strip()

    is_ind_pin = bool(re.search(r"\b[1-8]\d{5}\b", a))
    is_ind_ph = p.startswith("+91") or (p.startswith("0") and not p.startswith("00"))
    if is_ind_pin or is_ind_ph or any(
        s in a for s in ("india", "karnataka", "tamil nadu", "andhra pradesh", "telangana", "kerala", "puducherry", "bengaluru", "chennai", "hyderabad", "tiruppur", "coimbatore", "kochi", "mangaluru", "visakhapatnam", "vijayawada")
    ):
        st, lang = pml.detect_state_and_language(a)
        if st == "India / EXIM Partner":
            if re.search(r"kerala|kochi|ernakulam|aroor|alappuzha|kollam|neendakara|kannur|kozhikode|thrissur|kalamassery|\b6[7-9]\d{4}\b", a):
                st, lang = "Kerala", "English + Malayalam"
            elif re.search(r"tiruppur|avinashi|palladam|coimbatore|kurichi|erode|salem|karur|ambur|ranipet|vaniyambadi|vellore|chromepet|pallavaram|madhavaram|sriperumbudur|oragadam|thoothukudi|rameswaram|nagapattinam|cuddalore|dindigul|sivakasi|rajapalayam|tiruchirappalli|kasimedu|ennore|pollachi|kangeyam", a):
                st, lang = "Tamil Nadu", "Tamil + English"
            elif re.search(r"bhimavaram|amalapuram|kakinada|narsapur|machilipatnam|visakhapatnam|gajuwaka|ongole|chirala|nellore|gudur|kavali|srikakulam|vijayawada|guntur|nagari|adoni|gooty|anantapur|kurnool|hindupur", a):
                st, lang = "Andhra Pradesh", "Telugu + English"
            elif re.search(r"hyderabad|balanagar|jeedimetla|patancheru|cherlapally|kushaiguda|nacharam|sircilla|warangal|pochampally|gadwal|miryalaguda", a):
                st, lang = "Telangana", "Telugu + English"
            elif re.search(r"peenya|bommasandra|jigani|bidadi|narasapura|vemagal|hoskote|devanahalli|belagavi|hubballi|dharwad|shivamogga|tumakuru|harihar|mysuru|doddaballapur|mangaluru|malpe|udupi|kundapura|bhatkal|honnavar|karwar|arsikere|tiptur|raichur|ballari", a):
                st, lang = "Karnataka", "Kannada + English"
        return "India Domestic / Origin", st, lang

    if p.startswith(("+971", "+966", "+974", "+968", "+965", "+973")) or re.search(
        r"united arab emirates|\buae\b|\bdubai\b|jebel ali|abu dhabi|sharjah|saudi arabia|\briyadh\b|\bjeddah\b|\bdammam\b|\bqatar\b|\bdoha\b|\boman\b|\bmuscat\b|\bkuwait\b|bahrain",
        a,
    ):
        country = "UAE" if any(k in a for k in ("dubai", "jebel", "abu dhabi", "sharjah", "uae", "emirates")) else (
            "Saudi Arabia" if any(k in a for k in ("saudi", "riyadh", "jeddah", "dammam")) else "GCC Gulf"
        )
        return "GCC Gulf Importer (UAE CEPA / Re-Export)", country, "English + Arabic Trade"

    if p.startswith(("+44", "+49", "+31", "+32", "+33", "+39", "+34", "+48")) or re.search(
        r"united kingdom|\buk\b|\blondon\b|\bbirmingham\b|\bmanchester\b|germany|deutschland|\bfrankfurt\b|\bhamburg\b|\bmunich\b|m[uü]nchen|d[uü]sseldorf|netherlands|\brotterdam\b|\bamsterdam\b|belgium|belgi[eë]|\bantwerp\b|\bbrussels\b|france|\bparis\b|italy|italia|\bmilan\b|\bmilano\b|\brome\b|spain|espa[nñ]a|\bmadrid\b|\bbarcelona\b|poland|polska|\bwarsaw\b",
        a,
    ):
        return "EU + UK Direct Importer (Dec 2026 FTA)", "Europe / UK", "English"

    return "Other International", "International", "English"


def classify_4core_south_maker(title: str, category: str, market: str, state: str) -> str:
    if not market.startswith("India") or state not in SOUTH_STATES:
        return ""
    cat_l = str(category or "").strip().lower()
    tit_l = str(title or "").strip().lower()
    blob = f"{tit_l} | {cat_l}"
    if re.search(MAKER_NOISE_RE, blob):
        return ""
    if re.search(r"\bshop\b|\bstore\b|\bboutique\b|\bshowroom\b", cat_l) and not re.search(
        r"manufactur|factory|mill|tannery|processing|foundry|cnc|forging|industries|pvt|ltd|export",
        blob,
    ):
        return ""
    has_maker = bool(
        re.search(
            r"manufactur|factory|factories|mill\b|mills\b|tannery|foundry|castings?|forging|"
            r"\bcnc\b|machining|processing\s*plant|cold\s*storage|seafood\s*exporter|"
            r"marine\s*export|knitwear|garment\s*export|apparel|footwear\s*mak|shoe\s*upper|"
            r"industries|engineering\s*works|switchgear|valves?|pumps?|precision|metal\s*works",
            blob,
        )
    )
    if not has_maker:
        return ""
    if re.search(r"seafood|shrimp|prawn|lobster|crab|marine|aquaculture|fish\s*process|cold\s*storage.*fish", blob):
        return "Core 3: Coastal Marine & Frozen Seafood Processors (EU 26%->0% | US/CA)"
    if re.search(r"leather|tannery|footwear|shoe|boot|sandal|safety\s*shoe|shoe\s*upper", blob):
        return "Core 2: Leather, Tanneries & Footwear Makers (EU 17%->0% | CA 20%->0%)"
    if re.search(r"garment|apparel|textile|knitwear|hosiery|cotton\s*mill|spinning|weaving|fabric|home\s*textile|dyeing|clothing\s*manufactur", blob):
        return "Core 1: Textiles, Knitwear & Apparel Makers (EU 12%->0% | CA 18%->0%)"
    if re.search(r"cnc|foundry|casting|forging|aerospace|aircraft|precision|machine|valve|pump|switchgear|transformer|gear|auto\s*(?:part|component)|ev\s*part|engineering", blob):
        return "Core 4: Engineering Goods, CNC, Foundries & Auto/Aero Makers (EU 72% 0% | CA/US)"
    return ""


def classify_eu_gcc_buyer(title: str, category: str, market: str) -> str:
    if market.startswith("India"):
        return ""
    cat_l = str(category or "").strip().lower()
    tit_l = str(title or "").strip().lower()
    blob = f"{tit_l} | {cat_l}"
    if re.search(MAKER_NOISE_RE, blob):
        return ""
    if re.search(r"textile|garment|apparel|clothing|fashion|fabric|knitwear", blob):
        return "EU/GCC Apparel & Textiles Importer"
    if re.search(r"leather|footwear|shoe|boot", blob):
        return "EU/GCC Leather & Footwear Importer"
    if re.search(r"seafood|shrimp|prawn|fish|marine", blob):
        return "EU/GCC Marine & Seafood Importer"
    if re.search(r"granite|marble|quartz|ceramic|tile|building\s*material|stone", blob):
        return "EU/GCC Granite, Tiles & Stone Importer"
    if re.search(r"machinery|hardware|engineering|auto\s*part|metal|steel|casting|tool|chemical|pharma", blob):
        return "EU/GCC Engineering, Hardware & Chemicals Importer"
    if re.search(r"rice|spice|pulse|fodder|hay|alfalfa|foodstuff|food|agro|feed|trading|import|wholesal|distribut", blob):
        return "EU/GCC Food, Spices & Fodder Importer"
    return "EU/GCC Multi-Sector Wholesale Importer"


def classify_byproduct_segment(title: str, category: str) -> Tuple[str, str]:
    blob = f"{title} | {category}".lower()
    if re.search(MAKER_NOISE_RE, blob):
        return "", ""
    if re.search(r"coconut\s*shell|charcoal|activated\s*carbon", blob):
        return "Byproduct 2: Coconut Shell Charcoal & Activated Carbon", ("Carbon / Filter Buyer" if "water" in blob or "filter" in blob else "Origin Maker / Charcoal Kiln")
    if re.search(r"coir\s*pith|coco\s*peat|coir\s*fiber|coir\s*mill", blob):
        return "Byproduct 3: Coir Pith & Coco Peat Export Blocks", "Coir Block / Pith Producer & Exporter"
    if re.search(r"tamarind\s*seed|tamarind\s*kernel|\btkp\b", blob):
        return "Byproduct 4: Tamarind Seed & TKP Textile Sizing Starch", "TKP / Sizing Powder Origin & Buyer"
    if re.search(r"cottonseed|cotton\s*seed|oil\s*cake|de-?oiled\s*cake|\bdoc\b|groundnut\s*cake|oil\s*mill", blob):
        return "Byproduct 1: Oilseed DOC (Cottonseed & Groundnut Cake)", "Oil Mill DOC Producer & Feed Buyer"
    if re.search(r"rice\s*husk\s*ash|silica|precipitated\s*silica|tyre|retread|cement|aac\s*block|rubber", blob):
        return "Byproduct 5: Rice Husk Ash (RHA) Silica, Rubber & AAC Buyers", "High-Margin RHA / Silica Industrial Buyer"
    if re.search(r"aquafeed|shrimp\s*feed|fish\s*feed", blob):
        return "Byproduct 6: Coastal Aquafeed & High-Protein DOC Buyers", "High-Protein DOC Buyer"
    return "", ""


def classify_b2b_cfs_solar(title: str, category: str) -> str:
    blob = f"{title} | {category}".lower()
    if re.search(MAKER_NOISE_RE, blob):
        return ""
    if re.search(r"container\s*freight|\bcfs\b|inland\s*container|\bicd\b|customs|freight\s*forward|port\s*logistics|shipping", blob):
        return "Service A: Port CFS / ICD Container Consolidation & EXIM Desk"
    if re.search(r"solar\s*mounting|solar\s*structure|solar\s*cable|galvanized\s*structure|solar\s*epc", blob):
        return "Sector B: Solar Mounting Structures, Cables & EPC Supply"
    if re.search(r"corrugated\s*box|carton|packaging\s*box", blob):
        return "Consumable C1: Export Corrugated Boxes & Master Cartons"
    if re.search(r"wooden\s*pallet|pallet\s*manufactur|euro\s*pallet", blob):
        return "Consumable C2: Heat-Treated Export Wooden Pallets"
    if re.search(r"bopp\s*tape|stretch\s*wrap|stretch\s*film|strapping", blob):
        return "Consumable C3: Pallet Stretch Wrap, Strapping & BOPP Tapes"
    if re.search(r"safety\s*shoe|helmet|work\s*glove|\bppe\b|protective\s*wear|industrial\s*safety", blob):
        return "Consumable C4: Industrial PPE, Helmets & Factory Workwear"
    return ""


def enrich_and_clean(df: pd.DataFrame, rescue_india_mobs: bool = True) -> pd.DataFrame:
    if df.empty:
        return df

    def norm_ind_mob(r) -> str:
        if not str(r.get("buyer_market", "")).startswith("India"):
            return ""
        cur = re.sub(r"\D", "", str(r.get("mobile_10_digit", "") or ""))
        if re.match(r"^[6-9]\d{9}$", cur):
            return cur
        ph = str(r.get("phone", "") or "").strip()
        if SOUTH_IND_MOB_RE.match(ph):
            c2 = re.sub(r"\D", "", ph)[-10:]
            if re.match(r"^[6-9]\d{9}$", c2):
                return c2
        return ""

    df["mobile_10_digit"] = [norm_ind_mob(r) for _, r in df.iterrows()]
    df["whatsapp_e164"] = df["mobile_10_digit"].apply(lambda m: f"+91{m}" if m else "")
    df["has_mob"] = df["mobile_10_digit"].ne("").astype(int)
    df["has_phone"] = df["phone"].str.strip().ne("").astype(int)
    df["rev_num"] = pd.to_numeric(df.get("review_count", 0), errors="coerce").fillna(0)
    df = df.sort_values(by=["has_mob", "has_phone", "rev_num"], ascending=[False, False, False]).copy()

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
    if rescue_india_mobs:
        ind = df["buyer_market"].str.startswith("India")
        if ind.any():
            res = mmp.rescue_mobiles_from_factory_websites(df[ind].copy())
            df.loc[ind, "mobile_10_digit"] = res["mobile_10_digit"].values
            df.loc[ind, "whatsapp_e164"] = res["whatsapp_e164"].values

    df = df[df["mobile_10_digit"].ne("") | df["phone"].str.strip().ne("") | df["email_clean"].ne("")].copy()
    df["has_mob"] = df["mobile_10_digit"].ne("").astype(int)
    df["has_mx"] = df["mx_status"].isin(["mx_valid", "a_only"]).astype(int)
    return df.sort_values(by=["has_mob", "has_mx", "rev_num"], ascending=[False, False, False]).copy()


def load_all_pool() -> pd.DataFrame:
    frames = []
    for path, lbl in ((RAW_SOUTH_EU_GCC, "Harvest_SouthEU_GCC"), (RAW_BYPROD_B2B, "Harvest_Byprod_B2B_CFS")):
        if os.path.exists(path):
            sub = pd.read_csv(path, dtype=str).fillna("")
            sub["source_dataset"] = lbl
            frames.append(sub)
    with contextlib.closing(sqlite3.connect(DB_PATH)) as conn:
        for tbl, lbl in (
            ("live_verified_leads", "SQLite_LiveVerified"),
            ("supply_verified_leads", "SQLite_SupplyVerified"),
            ("multisector_original_manufacturers", "SQLite_MultiMakers"),
        ):
            cols = [r[1] for r in conn.execute(f"PRAGMA table_info([{tbl}])").fetchall()]
            wanted = [c for c in ["title", "category", "mobile_10_digit", "phone", "emails", "email_clean", "website", "address", "review_rating", "review_count", "link"] if c in cols]
            sub = pd.read_sql_query(f"SELECT {', '.join(wanted)} FROM [{tbl}]", conn).fillna("")
            if "email_clean" in sub.columns and "emails" not in sub.columns:
                sub["emails"] = sub["email_clean"]
            sub["source_dataset"] = lbl
            frames.append(sub)
    return pd.concat(frames, ignore_index=True).fillna("")


def build_workbook(makers: pd.DataFrame, eu_gcc: pd.DataFrame, byprod: pd.DataFrame, b2b_cfs: pd.DataFrame) -> None:
    wb = Workbook()
    ws0 = wb.active
    ws0.title = "Executive_All5_Expansion"
    ws0["A1"] = "ONSFC Whole South India Makers + EU FTA / GCC + Byproducts + B2B/CFS Command Book"
    ws0["A1"].font = us_pack.TITLE_FONT
    ws0.merge_cells("A1:D1")
    ws0.append([])
    ws0.append(["Division / Expansion Pack", "Total Records", "Unique +91 Mobiles", "MX-Usable Emails"])
    us_pack.style_table(ws0, 3, {1: 52, 2: 18, 3: 22, 4: 20})
    for lbl, df_x in (
        ("1. Whole South India 4-Core Makers (TN/KA/AP/TS/KL)", makers),
        ("2. EU 27/UK FTA & GCC Gulf Direct Importers", eu_gcc),
        ("3. High-Margin Agro-Byproducts (DOC/RHA/Charcoal/Coir/TKP)", byprod),
        ("4. Factory Consumables (Cartons/Pallets/PPE) + Port CFS + Solar", b2b_cfs),
    ):
        mobs = int(df_x[df_x["mobile_10_digit"].ne("")]["mobile_10_digit"].nunique()) if not df_x.empty else 0
        mxs = int(df_x["mx_status"].isin(["mx_valid", "a_only"]).sum()) if not df_x.empty else 0
        ws0.append([lbl, int(len(df_x)), mobs, mxs])

    for title_sh, df_sh, col_cat, header_cols in (
        ("SouthIndia_4Core_Makers", makers[makers["mobile_10_digit"].ne("")].head(600), "core_maker_vertical", ["Vertical", "State", "Factory Name", "Mobile (+91)", "MX Email", "Website", "Pitch", "WhatsApp Link", "Address"]),
        ("EU_GCC_Importers", eu_gcc.head(600), "eu_gcc_sector", ["Sector", "Market / Region", "Importer Name", "Intl Phone", "MX Email", "Website", "Pitch", "Link", "Address"]),
        ("Byproducts_RHA_DOC_Coir", byprod[byprod["mobile_10_digit"].ne("")].head(500), "byproduct_track", ["Byproduct Track", "State", "Partner Name", "Mobile (+91)", "MX Email", "Website", "Pitch", "WhatsApp Link", "Address"]),
        ("Packaging_PPE_CFS_Solar", b2b_cfs[b2b_cfs["mobile_10_digit"].ne("")].head(500), "b2b_cfs_solar_segment", ["Segment", "State", "Company Name", "Mobile (+91)", "MX Email", "Website", "Pitch", "WhatsApp Link", "Address"]),
    ):
        ws = wb.create_sheet(title_sh)
        ws["A1"] = title_sh.replace("_", " ")
        ws["A1"].font = us_pack.TITLE_FONT
        ws.merge_cells("A1:I1")
        ws.append([])
        ws.append(header_cols)
        us_pack.style_table(ws, 3, {1: 36, 2: 20, 3: 32, 4: 18, 5: 26, 6: 24, 7: 48, 8: 26, 9: 42})
        for r_idx, (_, r) in enumerate(df_sh.iterrows(), start=4):
            link_val = r.get("click_to_whatsapp_url", "") or r.get("link", "")
            ws.append([
                r.get(col_cat, ""), r.get("state_region", ""), r.get("title", ""),
                r.get("whatsapp_e164", "") or r.get("phone", ""), r.get("email_clean", ""),
                r.get("website", ""), r.get("whatsapp_pitch_bilingual", ""), link_val, r.get("address", ""),
            ])
            if str(link_val).startswith("http"):
                c = ws.cell(row=r_idx, column=8)
                c.hyperlink = link_val
                c.font = Font(color="059669", bold=True, underline="single")

    wb.save(OUT_XLSX)


def main() -> None:
    pool = load_all_pool()
    geo = [detect_geo_market(a, p) for a, p in zip(pool["address"], pool["phone"])]
    pool["buyer_market"] = [g[0] for g in geo]
    pool["state_region"] = [g[1] for g in geo]
    pool["preferred_language"] = [g[2] for g in geo]

    pool["core_maker_vertical"] = [
        classify_4core_south_maker(t, c, bm, st)
        for t, c, bm, st in zip(pool["title"], pool["category"], pool["buyer_market"], pool["state_region"])
    ]
    pool["eu_gcc_sector"] = [
        classify_eu_gcc_buyer(t, c, bm)
        for t, c, bm in zip(pool["title"], pool["category"], pool["buyer_market"])
    ]
    byp = [classify_byproduct_segment(t, c) for t, c in zip(pool["title"], pool["category"])]
    pool["byproduct_track"] = [b[0] for b in byp]
    pool["byproduct_role"] = [b[1] for b in byp]
    pool["b2b_cfs_solar_segment"] = [classify_b2b_cfs_solar(t, c) for t, c in zip(pool["title"], pool["category"])]

    makers = enrich_and_clean(pool[pool["core_maker_vertical"].ne("")].copy(), rescue_india_mobs=True)
    eu_gcc = enrich_and_clean(pool[pool["eu_gcc_sector"].ne("")].copy(), rescue_india_mobs=False)
    byprod = enrich_and_clean(pool[pool["byproduct_track"].ne("") & pool["buyer_market"].str.startswith("India")].copy(), rescue_india_mobs=True)
    b2b_cfs = enrich_and_clean(pool[pool["b2b_cfs_solar_segment"].ne("") & pool["buyer_market"].str.startswith("India")].copy(), rescue_india_mobs=True)

    # Localized Pitches + Click-to-WhatsApp
    def add_pitch(df_x: pd.DataFrame, col: str, mode: str) -> pd.DataFrame:
        was = []
        calls = []
        urls = []
        for _, r in df_x.iterrows():
            nm = re.sub(r"\s+", " ", str(r["title"])).strip()[:32]
            seg = str(r[col]).split(": ", 1)[-1].split(" (", 1)[0][:36]
            lg = str(r["preferred_language"])
            st = str(r["state_region"])
            if mode == "south_maker":
                if "Tamil" in lg:
                    wa = f"வணக்கம் சார் {nm}! ONSFC EXIM Desk ({st}) - EU/US/Canada ஏற்றுமதியாளர்களுக்கு நேரடியாக உங்கள் தொழிற்சாலையிலிருந்து {seg} கொள்முதல் செய்கிறோம். OEM மொத்த விலை & MOQ அனுப்பவும்!"
                    cl = f"வணக்கம் சார், ONSFC EXIM - ஏற்றுமதி ஆர்டர்களுக்கு உங்கள் தொழிற்சாலையிலிருந்து {seg} வாங்குகிறோம், OEM விலை அனுப்பலாமா?"
                elif "Kannada" in lg:
                    wa = f"ನಮಸ್ಕಾರ {nm} ಸರ್! ONSFC EXIM Desk ({st}) - EU/US/Canada ರಫ್ತುದಾರರಿಗೆ ನೇರವಾಗಿ ನಿಮ್ಮ ಫ್ಯಾಕ್ಟರಿಯಿಂದ {seg} ಖರೀದಿಸುತ್ತಿದ್ದೇವೆ. OEM ಹೋಲ್‌ಸೇಲ್ ರೇಟ್ & MOQ ಕಳುಹಿಸಿ!"
                    cl = f"ನಮಸ್ಕಾರ ಸರ್, ONSFC EXIM - ರಫ್ತು ಆರ್ಡರ್‌ಗಳಿಗೆ ನಿಮ್ಮ ಫ್ಯಾಕ್ಟರಿಯಿಂದ {seg} ಖರೀದಿಸುತ್ತೇವೆ, OEM ರೇಟ್ ತಿಳಿಸಿ!"
                elif "Telugu" in lg:
                    wa = f"నమస్కారం {nm} గారు! ONSFC EXIM Desk ({st}) - EU/US/Canada ఎక్స్‌పోర్టర్లకు మీ ఫ్యాక్టరీ నుండి {seg} కొనుగోలు చేస్తున్నాము. OEM హోల్‌సేల్ రేట్ & MOQ షేర్ చేయగలరా?"
                    cl = f"నమస్కారం అండీ, ONSFC EXIM నుండి - ఎక్స్‌పోర్టర్లకు మీ ఫ్యాక్టరీ నుండి {seg} కొంటాము, OEM రేటు చెప్పగలరా?"
                else:
                    wa = f"Namaskaram {nm}! ONSFC EXIM Desk ({st}) procures factory-direct OEM lots of {seg} to supply EU FTA, US & Canada exporters. Please share factory rate card & MOQ!"
                    cl = f"Namaskaram from ONSFC EXIM ({st}) - procuring direct factory {seg} for export buyers. Share OEM rates?"
            elif mode == "eu_gcc":
                wa = f"Hello {nm} Team! ONSFC India Global Export Desk consolidates audited factory-direct container lots in {seg} (EU FTA 0% / UAE CEPA duty advantage). May we send FOB/CIF pricing?"
                cl = f"Hello from ONSFC India — factory-direct container sourcing in {seg}. Send catalog & FOB quote?"
            elif mode == "byprod":
                wa = f"Namaskaram {nm}! ONSFC Agri Byproducts Desk ({st}) connects oilseed DOC, RHA silica, coconut shell charcoal, coir pith & TKP lots directly with industrial & aquafeed plants. Share today's MT quote?"
                cl = f"Namaskaram from ONSFC Byproducts - bulk {seg} sourcing/supply in {st}. Share today's MT rate?"
            else:
                wa = f"Namaskaram {nm}! ONSFC Industrial & EXIM Desk ({st}) coordinates bulk corrugated cartons, wooden pallets, PPE & CFS container consolidation across South India factories. Share specs/rates?"
                cl = f"Namaskaram from ONSFC Industrial Desk ({st}) - B2B {seg} partnership. May we connect?"
            was.append(wa)
            calls.append(cl)
            urls.append(us_pack.bounded_wa_url(r["mobile_10_digit"], "Namaskaram! ONSFC Global EXIM"))
        df_x["whatsapp_pitch_bilingual"] = was
        df_x["cold_call_opener_local"] = calls
        df_x["click_to_whatsapp_url"] = urls
        return df_x

    makers = add_pitch(makers, "core_maker_vertical", "south_maker")
    eu_gcc = add_pitch(eu_gcc, "eu_gcc_sector", "eu_gcc")
    byprod = add_pitch(byprod, "byproduct_track", "byprod")
    b2b_cfs = add_pitch(b2b_cfs, "b2b_cfs_solar_segment", "b2b_cfs")

    common_tail = ["whatsapp_pitch_bilingual", "cold_call_opener_local", "click_to_whatsapp_url", "address", "review_rating", "review_count", "source_dataset", "link"]
    m_cols = ["core_maker_vertical", "state_region", "preferred_language", "title", "category", "mobile_10_digit", "whatsapp_e164", "phone", "email_clean", "mx_status", "website"] + common_tail
    eg_cols = ["eu_gcc_sector", "buyer_market", "state_region", "title", "category", "phone", "email_clean", "mx_status", "website"] + common_tail
    by_cols = ["byproduct_track", "byproduct_role", "state_region", "preferred_language", "title", "category", "mobile_10_digit", "whatsapp_e164", "phone", "email_clean", "mx_status", "website"] + common_tail
    cf_cols = ["b2b_cfs_solar_segment", "state_region", "preferred_language", "title", "category", "mobile_10_digit", "whatsapp_e164", "phone", "email_clean", "mx_status", "website"] + common_tail

    makers[m_cols].to_csv(OUT_SOUTH_MAKERS_ALL, index=False, encoding="utf-8-sig")
    makers[makers["mobile_10_digit"].ne("")][m_cols].to_csv(OUT_SOUTH_MAKERS_MOB, index=False, encoding="utf-8-sig")
    eu_gcc[eg_cols].to_csv(OUT_EU_GCC, index=False, encoding="utf-8-sig")
    byprod[by_cols].to_csv(OUT_BYPROD_ALL, index=False, encoding="utf-8-sig")
    byprod[byprod["mobile_10_digit"].ne("")][by_cols].to_csv(OUT_BYPROD_MOB, index=False, encoding="utf-8-sig")
    b2b_cfs[cf_cols].to_csv(OUT_B2B_CFS_ALL, index=False, encoding="utf-8-sig")
    b2b_cfs[b2b_cfs["mobile_10_digit"].ne("")][cf_cols].to_csv(OUT_B2B_CFS_MOB, index=False, encoding="utf-8-sig")
    build_workbook(makers, eu_gcc, byprod, b2b_cfs)

    with contextlib.closing(sqlite3.connect(DB_PATH)) as conn:
        makers[m_cols].to_sql("south_india_4core_makers", conn, if_exists="replace", index=False)
        eu_gcc[eg_cols].to_sql("eu_gcc_direct_importers", conn, if_exists="replace", index=False)
        byprod[by_cols].to_sql("agro_byproducts_rha_doc_coir", conn, if_exists="replace", index=False)
        b2b_cfs[cf_cols].to_sql("factory_consumables_cfs_solar", conn, if_exists="replace", index=False)
        conn.commit()

    print(f"1. South India 4-Core Makers: {len(makers)} (uniq mobs={makers[makers['mobile_10_digit'].ne('')]['mobile_10_digit'].nunique()}, MX={int(makers['mx_status'].isin(['mx_valid','a_only']).sum())})")
    print(makers["core_maker_vertical"].value_counts().to_string())
    print("South States:\n" + makers["state_region"].value_counts().to_string())
    print(f"\n2. EU & GCC Importers: {len(eu_gcc)} (MX={int(eu_gcc['mx_status'].isin(['mx_valid','a_only']).sum())})")
    print(eu_gcc["buyer_market"].value_counts().to_string())
    print(f"\n3. Agro Byproducts (DOC/RHA/Coir/TKP): {len(byprod)} (uniq mobs={byprod[byprod['mobile_10_digit'].ne('')]['mobile_10_digit'].nunique()}, MX={int(byprod['mx_status'].isin(['mx_valid','a_only']).sum())})")
    print(byprod["byproduct_track"].value_counts().to_string())
    print(f"\n4. Factory Consumables / CFS / Solar: {len(b2b_cfs)} (uniq mobs={b2b_cfs[b2b_cfs['mobile_10_digit'].ne('')]['mobile_10_digit'].nunique()}, MX={int(b2b_cfs['mx_status'].isin(['mx_valid','a_only']).sum())})")
    print(b2b_cfs["b2b_cfs_solar_segment"].value_counts().to_string())
    print(f"\n✓ Command Book -> {OUT_XLSX} [{os.path.getsize(OUT_XLSX)/1024:.1f} KB]")


if __name__ == "__main__":
    main()
