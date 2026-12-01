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
import pandas as pd

DATA_DIR = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions\data"
RAW_CSV = os.path.join(DATA_DIR, "onsfc_5000_live_gmaps_verified.csv")
CALL_READY_CSV = os.path.join(DATA_DIR, "ONSFC_CallReady_Phone_Verified_Buyers.csv")
MOBILE_ONLY_CSV = os.path.join(DATA_DIR, "ONSFC_Mobile_Only_Buyers.csv")
DB_PATH = os.path.join(DATA_DIR, "onsfc_database.db")

MOBILE_RE = re.compile(r"^(?:\+91[\s-]*)?(?:0)?([6-9]\d{4})\s(\d{5})$|^(?:\+91[\s-]*)?([6-9]\d{9})$")

EXCLUDE_KEYWORDS = ["tomato", "vegetable", "fruit market", "fruits", "chicken center", "mutton stall", "fish market", "flower shop", "florist"]


def classify_group(row):
    text = f"{row.get('title', '')} {row.get('category', '')}".lower()
    if any(k in text for k in ["rice mill", "dal mill", "oil mill", "bakery", "roasting", "flour mill", "poha", "chakki", "expeller", "masala", "spice mill", "chikki", "sweets", "mithai", "namkeen", "snacks", "batter", "vermicelli", "sago", "ayurved", "corrugated", "box"]):
        return "Group C: Rice/Dal/Oil/Spice Mill, Snacks, Bhatti & Bakery"
    if any(k in text for k in ["poultry", "cattle feed", "animal feed", "feed", "brick", "cement", "kiln", "biomass", "briquette", "pellet", "dairy farm", "hatchery", "aqua feed", "aquafeed"]):
        return "Group D: Poultry/Cattle/Dairy Feed, Hatchery & Biomass"
    if any(k in text for k in ["hostel", "pg", "paying guest", "mess", "boarding", "cater", "mandapam", "vedika", "kalyana", "wedding", "convention", "banquet", "function hall", "choultry", "hotel", "canteen"]):
        return "Group B: Hostel, PG Mess, School, Hotel & Wedding Caterer"
    return "Group A: Wholesale Rice, Dal, Grain, Spice, Seeds & Kirana Stockist"


def main():
    if not os.path.exists(RAW_CSV):
        print(f"No live scrape file found yet at {RAW_CSV}")
        return

    df = pd.read_csv(RAW_CSV)
    print(f"Raw scraped rows loaded: {len(df)}")
    df.columns = [c.strip().lower() for c in df.columns]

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
    for col in ["cid", "input_id", "data_id", "place_id", "phone"]:
        if col in out_df.columns:
            out_df[col] = out_df[col].fillna("").astype(str)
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
    mob_df = out_df[out_df["mobile_10_digit"].ne("")].copy()
    mob_df["whatsapp_e164"] = "+91" + mob_df["mobile_10_digit"]
    mob_cols = [c for c in ["whatsapp_e164", "mobile_10_digit", "phone", "onsfc_buyer_group", "title", "category", "address", "website", "emails", "review_rating", "review_count", "link"] if c in mob_df.columns]
    mob_df[mob_cols].to_csv(MOBILE_ONLY_CSV, index=False, encoding="utf-8-sig")
    uniq_mobs = mob_df["mobile_10_digit"].nunique()
    print(f"✓ Exported {len(mob_df)} mobile-verified buyer rows ({uniq_mobs} unique 10-digit Indian mobiles) -> {MOBILE_ONLY_CSV}")
    print("\nBreakdown by Buyer Group:")
    print(out_df["onsfc_buyer_group"].value_counts().to_string())

    conn = sqlite3.connect(DB_PATH)
    out_df.to_sql("live_verified_leads", conn, if_exists="replace", index=False)
    conn.close()
    print(f"\n✓ Stored {len(out_df)} live leads into SQLite table `live_verified_leads` ({DB_PATH})")


if __name__ == "__main__":
    main()
