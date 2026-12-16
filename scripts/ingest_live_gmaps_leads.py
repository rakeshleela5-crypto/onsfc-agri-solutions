#!/usr/bin/env python3
"""
Ingests live Google Maps scraped CSV leads (from google-maps-scraper) into:
1. Call-ready clean CSV: data/ONSFC_CallReady_Phone_Verified_Buyers.csv
2. SQLite table `live_verified_leads` in data/onsfc_database.db

Enforces strict 100% dry-commodity buyer filtering (excludes pure vegetable/fruit/tomato/meat stalls)
and tags each lead into the 4 high-velocity commercial buyer groups.
"""

import os
import re
import sqlite3
import sys
import pandas as pd

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from harvest_cepa_industrial_boom_buyers import classify_cepa_industrial_track
from harvest_us_india_trade_buyers import is_us_india_b2b_row

DATA_DIR = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions\data"
RAW_CSV = os.path.join(DATA_DIR, "onsfc_5000_live_gmaps_verified.csv")
FAST_CSV = os.path.join(DATA_DIR, "onsfc_fast_gmaps_verified.csv")
TRADE_DEAL_BUYERS_RAW = os.path.join(DATA_DIR, "_us_india_trade_buyers_raw.csv")
CANADA_CEPA_BUYERS_RAW = os.path.join(DATA_DIR, "_india_canada_cepa_buyers_raw.csv")
CEPA_INDUSTRIAL_BUYERS_RAW = os.path.join(DATA_DIR, "_cepa_industrial_boom_buyers_raw.csv")
CALL_READY_CSV = os.path.join(DATA_DIR, "ONSFC_CallReady_Phone_Verified_Buyers.csv")
MOBILE_ONLY_CSV = os.path.join(DATA_DIR, "ONSFC_Mobile_Only_Buyers.csv")
DB_PATH = os.path.join(DATA_DIR, "onsfc_database.db")

NEEDED_COLS = {
    "input_id", "link", "title", "category", "address", "website", "phone",
    "plus_code", "review_count", "review_rating", "latitude", "longitude",
    "cid", "status", "timezone", "price_range", "data_id", "place_id", "emails",
}

MOBILE_RE = re.compile(r"^(?:\+91[\s-]*)?(?:0)?([6-9]\d{4})\s(\d{5})$|^(?:\+91[\s-]*)?([6-9]\d{9})$")

EXCLUDE_KEYWORDS = ["tomato", "vegetable", "fruit market", "fruits", "chicken center", "mutton stall", "fish market", "flower shop", "florist"]


def classify_group(row):
    text = f"{row.get('title', '')} {row.get('category', '')}".lower()
    if any(k in text for k in ["rice mill", "dal mill", "oil mill", "bakery", "roasting", "flour mill", "poha", "chakki", "expeller", "masala", "spice mill", "chikki", "sweets", "mithai", "namkeen", "snacks", "batter", "vermicelli", "sago", "ayurved", "corrugated", "box", "kraft", "packaging", "paper mill", "starch", "tapioca", "cotton mill", "textile mill", "spinning", "sizing", "ginning", "weaving", "dyeworks", "dyeing", "bleaching", "garment exporter", "textile exporter", "knitwear", "hosiery", "tannery", "leather exporter", "shoe factory", "footwear", "coir", "pharma", "nutraceutical", "capsule"]):
        return "Group C: Rice/Dal/Oil/Spice Mill, Snacks, Bhatti & Bakery"
    if any(k in text for k in ["poultry", "cattle feed", "animal feed", "feed", "brick", "cement", "kiln", "biomass", "briquette", "pellet", "dairy farm", "hatchery", "aqua feed", "aquafeed", "aquaculture", "solid fuel", "rice husk", "firewood", "coal supplier", "boiler"]):
        return "Group D: Poultry/Cattle/Dairy Feed, Hatchery & Biomass"
    if any(k in text for k in ["hostel", "pg", "paying guest", "mess", "boarding", "cater", "mandapam", "vedika", "kalyana", "wedding", "convention", "banquet", "function hall", "choultry", "hotel", "canteen", "cafeteria", "tiffin", "commissary", "dormitory", "student housing"]):
        return "Group B: Hostel, PG Mess, School, Hotel & Wedding Caterer"
    return "Group A: Wholesale Rice, Dal, Grain, Spice, Seeds & Kirana Stockist"


INDUSTRIAL_RULES = [
    ("Exporters, EXIM, Ports & CFS/ICD Logistics", ("export", "exim", "importer", "overseas", "international trade", "apeda", "merchandise", "container freight", "inland container", "customs house", "customs broker", "freight forward", "spices board", "commodity trade", "rice exporter", "basmati exporter")),
    ("Distillery, Ethanol, Brewery & Maize/Tapioca Starch", ("distiller", "ethanol", "brewery", "breweries", "starch", "glucose", "malting", "tapioca", "corn product")),
    ("Cotton Ginning, Pressing, Spinning & Sizing Mills", ("ginning", "pressing", "spinning mill", "textile mill", "cotton mill", "sizing", "textile exporter", "garment exporter", "clothing manufacturer", "weaving mill", "threads & yarns", "dyeworks", "dyeing", "bleaching", "knitwear", "hosiery", "jute mill", "fabric product")),
    ("Corrugated Box, Kraft Paper & Starch Packaging", ("corrugated", "kraft paper", "packaging box", "carton box", "paper mill", "packaging company", "packaging supply", "paper bag", "coir", "coco pith")),
    ("Biomass Pellet, Briquette & Fly Ash Brick Kilns", ("briquette", "biomass", "biofuel", "pellet", "brick", "kiln", "boiler", "rice husk", "solid fuel", "firewood", "tannery", "leather exporter", "leather products manufacturer", "shoe factory")),
    ("Cold Storage, Agro Warehouses, Sortex & APMCs", ("cold storage", "warehouse", "godown", "silo", "apmc", "mandi", "market yard", "commission agent", "sortex", "grading", "ice supplier", "ice plant")),
    ("Aquafeed, Shrimp, Poultry & Cattle Feed Mills", ("aquafeed", "aqua feed", "shrimp feed", "prawn feed", "seafood", "prawn", "shrimp", "fish feed", "fish processing", "fishery", "aquaculture", "poultry feed", "cattle feed", "animal feed", "feed mill", "hatchery")),
    ("Edible Oil Refinery, VCO, Sesame & Castor Oil Extraction", ("solvent extraction", "oil refinery", "oil industry", "edible oil", "oil mill", "expeller", "groundnut oil", "rice bran", "cottonseed oil", "sesame oil", "gingelly", "castor oil", "coconut oil", "virgin coconut", "copra")),
    ("Food Processing, Cashew, Tamarind, Flour, Soy & Seeds", ("food processing", "agro food", "food product", "food industries", "food factory", "foods pvt", "food manufacturer", "ready to eat", "instant mix", "dehydrat", "roller flour", "wheat mill", "fried gram", "dalia", "putnalu", "roasted gram", "bengal gram", "peanut butter", "groundnut", "millet", "cashew", "tamarind", "papad", "appalam", "vermicelli", "semiya", "sago", "sabudana", "poha", "puffed rice", "murmura", "mandakki", "besan", "namkeen", "snacks", "chikki", "batter", "seed company", "hybrid seed", "seed processing", "soy", "protein", "pickle", "chutney", "modern rice mill", "rice mill", "dal mill", "pulse mill", "basmati", "sona masoori", "dry fruit")),
    ("Spice, Turmeric, Oleoresin, Moringa, Coffee & Tea Processing", ("oleoresin", "curcumin", "spice", "masala", "chilli", "turmeric", "pepper", "cardamom", "coriander", "coffee", "chicory", "tea factory", "tea estate", "moringa", "herbal extract", "nutraceutical")),
    ("Pharma, Nutraceutical, Excipient Starch & Steam Boilers", ("pharmaceutical", "pharma ", "bulk drug", "api manufacturer", "capsule", "excipient", "pullulan", "biotech")),
    ("Industrial, Corporate & Factory Canteen Contractors", ("industrial catering", "corporate catering", "factory canteen", "canteen contractor", "canteen", "cafeteria", "commissary", "workforce", "office catering", "compass group", "sodexo", "elior", "railway cater", "flight cater")),
]


def classify_industrial_vertical(row):
    text = f"{row.get('title', '')} {row.get('category', '')}".lower()
    for vertical, keywords in INDUSTRIAL_RULES:
        if any(k in text for k in keywords):
            return vertical
    return ""


def main():
    frames = []
    for src in (RAW_CSV, FAST_CSV, TRADE_DEAL_BUYERS_RAW, CANADA_CEPA_BUYERS_RAW, CEPA_INDUSTRIAL_BUYERS_RAW):
        if os.path.exists(src):
            part = pd.read_csv(
                src,
                low_memory=False,
                usecols=lambda c: c.strip().lower() in NEEDED_COLS,
            )
            part.columns = [c.strip().lower() for c in part.columns]
            if src == TRADE_DEAL_BUYERS_RAW:
                keep_mask = [
                    is_us_india_b2b_row(t, c)
                    for t, c in zip(part.get("title", ""), part.get("category", ""))
                ]
                dropped = len(part) - sum(keep_mask)
                part = part[keep_mask].copy()
                print(f"Filtered US-India raw leads: kept {len(part)} verified B2B off-takers (dropped {dropped} non-B2B retail/noise rows).")
            if src == CEPA_INDUSTRIAL_BUYERS_RAW:
                keep_mask = [
                    bool(classify_cepa_industrial_track(t, c))
                    for t, c in zip(part.get("title", ""), part.get("category", ""))
                ]
                dropped = len(part) - sum(keep_mask)
                part = part[keep_mask].copy()
                print(f"Filtered CEPA Industrial raw leads: kept {len(part)} verified B2B off-takers (dropped {dropped} retail/equipment noise rows).")
            frames.append(part)

    if not frames:
        print(f"No live scrape files found yet under {DATA_DIR}")
        return

    df = pd.concat(frames, ignore_index=True)
    print(f"Raw scraped rows loaded: {len(df)}")

    # Deduplicate by title + phone + address
    subset_cols = [c for c in ["title", "phone", "address"] if c in df.columns]
    if subset_cols:
        df = df.drop_duplicates(subset=subset_cols)

    # Filter out non-dry perishable/vegetable/fruit stalls
    title_cat = (df.get("title", pd.Series("", index=df.index)).fillna("").astype(str) + " " +
                 df.get("category", pd.Series("", index=df.index)).fillna("").astype(str)).str.lower()
    mask_exclude = title_cat.apply(lambda t: any(k in t for k in EXCLUDE_KEYWORDS))
    excluded = int(mask_exclude.sum())
    df = df[~mask_exclude].copy()

    df["onsfc_buyer_group"] = df.apply(classify_group, axis=1)

    if "phone" in df.columns:
        df["has_phone"] = df["phone"].fillna("").astype(str).str.strip().ne("")
    else:
        df["has_phone"] = False

    sort_cols = ["has_phone"]
    asc = [False]
    if "review_count" in df.columns:
        df["review_count"] = pd.to_numeric(df["review_count"], errors="coerce").fillna(0)
        sort_cols.append("review_count")
        asc.append(False)

    df = df.sort_values(by=sort_cols, ascending=asc)
    phone_count = int(df["has_phone"].sum())

    out_df = df.drop(columns=["has_phone"]).copy()
    for col in ["cid", "input_id", "data_id", "place_id", "phone", "emails", "website", "link"]:
        if col in out_df.columns:
            out_df[col] = out_df[col].fillna("").astype(str)

    # Preserve previously extracted website emails so incremental scrapes never lose email data
    email_cache_csv = os.path.join(DATA_DIR, "ONSFC_Email_Verified_Buyers.csv")
    if os.path.exists(email_cache_csv):
        try:
            prev_em = pd.read_csv(email_cache_csv, dtype=str).fillna("")
            link_map = dict(zip(prev_em.get("link", ""), prev_em.get("emails", "")))
            web_map = {w: e for w, e in zip(prev_em.get("website", ""), prev_em.get("emails", "")) if w and e}
            if "emails" not in out_df.columns:
                out_df["emails"] = ""
            def restore_email(row):
                cur = str(row.get("emails", "")).strip()
                if cur:
                    return cur
                em = link_map.get(str(row.get("link", "")).strip(), "")
                if not em:
                    em = web_map.get(str(row.get("website", "")).strip(), "")
                return em
            out_df["emails"] = out_df.apply(restore_email, axis=1)
        except Exception as exc:
            print(f"Warning: could not merge cached emails: {exc}")

    out_df.to_csv(CALL_READY_CSV, index=False, encoding="utf-8-sig")
    print(f"✓ Excluded {excluded} perishable/noise rows.")
    print(f"✓ Saved {len(out_df)} unique dry-commodity live leads ({phone_count} with phone numbers) -> {CALL_READY_CSV}")

    # Export clean Mobile-Only WhatsApp/Telecalling CSV
    def extract_mobile_10(raw):
        s = str(raw or "").strip()
        if MOBILE_RE.match(s):
            return re.sub(r"\D", "", s)[-10:]
        return ""

    out_df["mobile_10_digit"] = out_df["phone"].apply(extract_mobile_10) if "phone" in out_df.columns else ""
    out_df["whatsapp_e164"] = out_df["mobile_10_digit"].apply(lambda m: "+91" + m if m else "")
    mob_df = out_df[out_df["mobile_10_digit"].ne("")].copy()
    mob_cols = [c for c in ["whatsapp_e164", "mobile_10_digit", "phone", "onsfc_buyer_group", "title", "category", "address", "website", "emails", "review_rating", "review_count", "link"] if c in mob_df.columns]
    mob_df[mob_cols].to_csv(MOBILE_ONLY_CSV, index=False, encoding="utf-8-sig")
    uniq_mobs = mob_df["mobile_10_digit"].nunique()
    print(f"✓ Exported {len(mob_df)} mobile-verified buyer rows ({uniq_mobs} unique 10-digit Indian mobiles) -> {MOBILE_ONLY_CSV}")

    slim_csv = os.path.join(DATA_DIR, "ONSFC_CallReady_Slim_Verified.csv")
    slim_cols = [c for c in ["whatsapp_e164", "mobile_10_digit", "phone", "emails", "onsfc_buyer_group", "title", "category", "address", "website", "review_rating", "review_count", "latitude", "longitude", "link"] if c in out_df.columns]
    out_df[slim_cols].to_csv(slim_csv, index=False, encoding="utf-8-sig")
    print(f"✓ Exported {len(out_df)} slim full-network records -> {slim_csv}")

    out_df["industrial_vertical"] = out_df.apply(classify_industrial_vertical, axis=1)
    ind_df = out_df[out_df["industrial_vertical"].ne("")].copy()
    ind_csv = os.path.join(DATA_DIR, "ONSFC_Industrial_FoodProcessing_Exporters.csv")
    ind_cols = ["industrial_vertical"] + [c for c in slim_cols if c != "industrial_vertical"]
    ind_df[ind_cols].to_csv(ind_csv, index=False, encoding="utf-8-sig")
    ind_mobs = ind_df["mobile_10_digit"].replace("", pd.NA).dropna().nunique()
    print(f"✓ Exported {len(ind_df)} industrial/food-processing/exporter destination buyers ({ind_mobs} unique mobiles) -> {ind_csv}")

    print("\nBreakdown by Buyer Group:")
    print(out_df["onsfc_buyer_group"].value_counts().to_string())

    db_cols = [c for c in slim_cols + ["plus_code", "cid", "status", "timezone", "price_range"] if c in out_df.columns]
    compact_df = out_df[db_cols].copy()
    compact_df.to_csv(CALL_READY_CSV, index=False, encoding="utf-8-sig")

    conn = sqlite3.connect(DB_PATH)
    compact_df.to_sql("live_verified_leads", conn, if_exists="replace", index=False)
    conn.execute("VACUUM")
    conn.close()
    print(f"\n✓ Stored {len(compact_df)} compact live leads into SQLite table `live_verified_leads` ({DB_PATH})")


if __name__ == "__main__":
    main()
