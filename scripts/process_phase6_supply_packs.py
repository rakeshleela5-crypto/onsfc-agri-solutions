#!/usr/bin/env python3
"""
ONSFC Agri Solutions - Phase 6 Crop-Origin Supply Processor, Website Email & DNS MX Verifier,
Multilingual Procurement Pack Exporter & Supply SQLite Database Builder.

Combines:
1. Official 4-state SFAC FPOs (ONSFC_Supply_Pack_1_SFAC_Official_FPOs_4State.csv)
2. Phase 6 Google Maps 4-state supply-ecosystem harvest (data/_phase6_supply_raw.csv)
3. Supply-relevant rows already verified in ONSFC_CallReady_Slim_Verified.csv
   (FPOs, APMC yards, commission agents, decorticators, PACS co-ops, agri-input/seed shops)

Outputs UTF-8-BOM Excel & Click-to-WhatsApp supply packs under data/supply/ without altering
any B2B Buyer datasets.
"""

import json
import os
import re
import sqlite3
import sys
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
import pandas as pd

ROOT = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
SCRIPTS_DIR = os.path.join(ROOT, "scripts")
DATA_DIR = os.path.join(ROOT, "data")
SUPPLY_DIR = os.path.join(DATA_DIR, "supply")
os.makedirs(SUPPLY_DIR, exist_ok=True)
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import build_phase6_farmer_supply_grid as grid_cfg  # noqa: E402
import extract_emails_from_websites as web_em  # noqa: E402
import ingest_live_gmaps_leads as buyer_ing  # noqa: E402
import prepare_multilingual_launch_kit as kit  # noqa: E402

RAW_SUPPLY_CSV = os.path.join(DATA_DIR, "_phase6_supply_raw.csv")
SLIM_BUYERS_CSV = os.path.join(DATA_DIR, "ONSFC_CallReady_Slim_Verified.csv")
SFAC_CSV = os.path.join(SUPPLY_DIR, "ONSFC_Supply_Pack_1_SFAC_Official_FPOs_4State.csv")
DB_PATH = os.path.join(DATA_DIR, "onsfc_database.db")

PACK2_CSV = os.path.join(SUPPLY_DIR, "ONSFC_Supply_Pack_2_CropBelt_FPO_Mandi_Brokers_Verified.csv")
PACK3_MOB_CSV = os.path.join(SUPPLY_DIR, "ONSFC_Supply_Pack_3_Mobile_Only_Supply_Aggregators.csv")
PACK4_HUB_CSV = os.path.join(SUPPLY_DIR, "ONSFC_Supply_Pack_4_Gooty_Bagepalli_Origin_Supply_0_150km.csv")
PACK5_SUM_CSV = os.path.join(SUPPLY_DIR, "ONSFC_Supply_Pack_5_CropBelt_Summary.csv")

SUPPLY_STRICT_PATTERN = (
    r"\bfpo\b|\bfpc\b|farmer producer|producers company|producer co|producer company|farmer association|farmer welfare|farmers club|sangam|"
    r"pacs\b|cooperative|co-operative|sahakara|mutually aided|agricultural association|agricultural organization|"
    r"\bapmc\b|market yard|market committee|farmers' market|rythu bharosa|rythu seva|raitha samparka|uzhavarsanthai|"
    r"\bmandi\b|commission agent|adhatiya|food broker|grain broker|commodity broker|agri broker|produce broker|groundnut broker|cotton broker|chilli broker|pulse broker|agricultural product wholesaler|"
    r"decorticator|sheller|cotton ginning|ginning|"
    r"seed|fertilizer|pesticide|krishi|kendra|agro|agri|tractor|farm equipment|"
    r"agricultural farm|organic farm|seed farm|agro farm|model farm|horticulture farm|coconut farm|farm\b|orchard|estate|"
    r"weighbridge|dharmakanta|weigh bridge|collection cent|procurement|agricultural service|agricultural production"
)

NOISE_SUPPLY_EXCLUDE = (
    "chicken", "mutton", "fish market", "aquarium", "pet shop", "poultry", "hatchery", "dairy farm",
    "cattle farm", "aquaculture", "fish farm", "shrimp farm", "prawn farm", "sheep farm", "goat farm",
    "pig farm", "emu farm", "duck farm", "quail farm", "stud farm", "livestock", "kennel", "dog ",
    "florist", "flower shop", "beauty", "salon", "hospital", "medical", "pharmacy",
    "restaurant", "biryani", "fast food", "pizza", "ice cream", "tea stall", "cafe", "coffee shop",
    "bakery", "bar and", "wine shop", "liquor", "jewellery", "footwear", "mobile shop",
    "hindu temple", "temple", "church", "mosque", "masjid", "dargah", "gurudwara", "religious",
    "school", "college", "university", "bank", "atm", "petrol pump", "fuel station", "loan agency",
    "real estate", "electronics", "garments", "clothing", "boutique", "car wash", "auto parts",
    "stock broker", "customs broker", "business broker", "insurance", "angel one", "sharekhan",
    "zerodha", "motilal", "geojit", "iifl", "packers", "movers", "courier", "freight forward",
    "marketing consultant", "industrial consultant", "software", "technologies",
    "shopping mall", "department store", "grocery store", "indian grocery", "general store",
    "hardware store", "home goods", "countertop", "craft store", "tool store", "dairy store",
    "frozen food", "organic food store",
    "farmhouse", "farm house", "farm stay", "farmstay", "resort", "homestay", "cottage",
    "villa", "swimming pool", "banquet", "function hall", "wedding", "water park", "amusement",
    "hotel", "lodge", "guest house", "tourism", "picnic", "camping",
    "farmland", "farm land", "plots", "ventures", "promoters", "developers", "realty",
    "properties", "landscaping", "terrace garden", "terrace farm",
)

CROP_BELT_LOOKUP = [
    (loc.split(" ")[0].lower(), loc, crops)
    for loc, crops in grid_cfg.CROP_BELTS
]


def extract_mobile_10(raw: str) -> str:
    s = str(raw or "").strip()
    if buyer_ing.MOBILE_RE.match(s):
        return re.sub(r"\D", "", s)[-10:]
    return ""


def classify_supply_tier(title: str, cat: str, src: str) -> tuple[int, str]:
    txt = f"{title} {cat} {src}".lower()
    if any(k in txt for k in ("fpo", "fpc", "farmer producer", "producers company", "producer organization")):
        return (1, "Tier 1A: Farmer Producer Organization (FPO / FPC)")
    if any(k in txt for k in ("organic farm", "seed farm", "agricultural farm", "agro farm", "model farm", "horticulture farm", "farmer association", "farmer welfare", "farmers club", "sangam", "agricultural production")) or (cat.lower().strip() in ("farm", "organic farm", "agricultural service", "agricultural organization", "agricultural association") and "poultry" not in txt and "dairy farm" not in txt):
        return (2, "Tier 1B: Direct Commercial Farm, Seed Farm & Grower Association")
    if any(k in txt for k in ("apmc", "market yard", "market committee", "commission agent", "mandi", "adhatiya", "broker")):
        return (3, "Tier 2: APMC Mandi Yard & Commission Agent / Origin Broker")
    if any(k in txt for k in ("decorticator", "sheller", "ginning", "drying", "hull", "thresher", "turmeric")):
        return (4, "Tier 3: Decorticator, Ginning & Primary Crop Processor")
    if any(k in txt for k in ("pacs", "cooperative", "sahakara", "mutually aided", "rythu", "raitha", "velaanmai", "uzhavar")):
        return (5, "Tier 4: PACS, Agri Cooperative & Village Kendra")
    if any(k in txt for k in ("seed", "fertilizer", "pesticide", "krishi", "agro", "agri")):
        return (6, "Tier 5: Seed, Fertilizer & Krishi Seva Kendra (Farmer Touchpoint)")
    return (7, "Tier 6: Rural Weighbridge, Collection Center & Procurement Hub")


def map_origin_crop_belt(addr: str, src_query: str, title: str, existing_crops: str) -> tuple[str, str]:
    if existing_crops:
        return ("Official SFAC Belt", existing_crops)
    blob = f"{src_query} {addr} {title}".lower()
    for token, loc, crops in CROP_BELT_LOOKUP:
        if re.search(rf"\b{re.escape(token)}\b", blob):
            return (loc, crops)
    if "karnataka" in blob:
        return ("Karnataka Mixed Origin", "Ragi, Maize, Groundnut, Toor Dal, Bengal Gram")
    if "tamil nadu" in blob or "puducherry" in blob:
        return ("Tamil Nadu Mixed Origin", "Paddy, Maize, Groundnut, Turmeric, Black Gram")
    if "telangana" in blob:
        return ("Telangana Mixed Origin", "Fine Paddy, Maize, Cotton, Toor Dal, Turmeric")
    if "andhra pradesh" in blob:
        return ("Andhra Pradesh Mixed Origin", "Groundnut, Sona Masoori Paddy, Bengal Gram, Chillies")
    return ("South India Crop Belt", "Groundnut, Sona Masoori Paddy, Pulses, Maize")


def build_procurement_whatsapp(lang: str, title: str, crops: str) -> tuple[str, str]:
    name = re.sub(r"\s+", " ", str(title or "").strip())[:36]
    short_crops = ",".join([c.strip() for c in crops.split(",")[:4]])
    if "Kannada" in lang:
        wa = (
            f"ನಮಸ್ಕಾರ {name} ಸರ್! ONSFC Agri (ಬಾಗೇಪಲ್ಲಿ-ಗುತ್ತಿ ಹಬ್) ನಿಂದ - "
            f"ರೈತರು/FPO ನಿಂದ {short_crops} (5-25 ಟನ್) ನೇರ ಖರೀದಿ: ಡಿಜಿಟಲ್ ತೂಕ & ಅದೇ ದಿನ RTGS/UPI ಪಾವತಿ. "
            f"ಇಂದಿನ ಸ್ಟಾಕ್ & ರೇಟ್ ತಿಳಿಸಿ! (Direct procurement)"
        )
        call = f"ನಮಸ್ಕಾರ ಸರ್, ONSFC Agri ನಿಂದ - ನಿಮ್ಮ ಭಾಗದ ರೈತರಿಂದ {short_crops} ನೇರವಾಗಿ ಖರೀದಿ ಮಾಡುತ್ತೇವೆ, ಡಿಜಿಟಲ್ ತೂಕ & ಅದೇ ದಿನ RTGS ಪಾವತಿ - ಲೋಡ್ ಇದೆಯೇ?"
    elif "Tamil" in lang:
        wa = (
            f"வணக்கம் சார் {name}! ONSFC Agri Hub-லிருந்து - "
            f"விவசாயிகள்/FPO-விடமிருந்து {short_crops} (5-25 டன்) நேரடி கொள்முதல்: டிஜிட்டல் எடை & அதே நாள் RTGS/UPI பணம். "
            f"இருப்பு & விலை அனுப்பவும்! (Direct procurement)"
        )
        call = f"வணக்கம் சார், ONSFC Agri-லிருந்து பேசுகிறோம் - உங்கள் பகுதி விவசாயிகளிடமிருந்து {short_crops} 5-25 டன் நேரடி கொள்முதல் செய்கிறோம், உடனடி RTGS பணம் உண்டு!"
    elif "Telugu" in lang:
        wa = (
            f"నమస్కారం {name} గారు! ONSFC Agri (గుత్తి హబ్) నుండి - "
            f"రైతులు/FPO నుండి {short_crops} (5-25 టన్నులు) నేరుగా కొనుగోలు: డిజిటల్ తూకం & అదే రోజు Instant RTGS/UPI. "
            f"రెడీ సరుకు & రేటు పంపగలరా? (Direct procurement)"
        )
        call = f"నమస్కారం అండీ, ONSFC Agri గుత్తి నుండి - మీ ప్రాంత రైతుల నుండి {short_crops} నేరుగా కొనుగోలు చేస్తాము, అదే రోజు RTGS పేమెంట్ ఉంటుంది, సరుకు రెడీగా ఉందా?"
    else:
        wa = (
            f"Greetings {name}! ONSFC Agri Solutions procures {short_crops} (5-25 MT lots) "
            f"directly from FPOs, APMC yards & farmers with digital weighbridge & same-day RTGS/UPI settlement. Please share ready stock."
        )
        call = f"Greetings from ONSFC Agri Solutions - direct origin procurement of {short_crops} with same-day RTGS settlement. Do you have ready lots?"
    return wa, call


def crawl_missing_emails(websites: list[str]) -> dict[str, str]:
    url_cache = {}
    if os.path.exists(web_em.SCANNED_CACHE):
        try:
            url_cache = json.load(open(web_em.SCANNED_CACHE, encoding="utf-8"))
        except Exception:
            url_cache = {}

    todo = []
    for w in websites:
        w = str(w or "").strip()
        if w.startswith("http") and w not in url_cache and not any(h in w.lower() for h in web_em.SKIP_HOSTS):
            todo.append(w)
    todo = sorted(set(todo))
    print(f"Scanning {len(todo)} new Supply-Aggregator websites for business emails (cached {len(url_cache)})...", flush=True)
    if todo:
        with ThreadPoolExecutor(max_workers=32) as pool:
            futs = {pool.submit(web_em.fetch_emails, u): u for u in todo}
            done = 0
            for fut in as_completed(futs):
                u = futs[fut]
                try:
                    url_cache[u] = fut.result()
                except Exception:
                    url_cache[u] = ""
                done += 1
                if done % 250 == 0 or done == len(todo):
                    print(f"  Website emails scanned {done}/{len(todo)}", flush=True)
        with open(web_em.SCANNED_CACHE, "w", encoding="utf-8") as cf:
            json.dump(url_cache, cf)
    return url_cache


def main():
    frames = []

    # 1. Raw harvested Phase 6 supply records
    if os.path.exists(RAW_SUPPLY_CSV):
        r6 = pd.read_csv(RAW_SUPPLY_CSV, dtype=str).fillna("")
        r6["data_origin"] = "Phase6_CropBelt_GMaps"
        r6["existing_crops"] = ""
        frames.append(r6)
        print(f"Loaded raw Phase 6 supply places: {len(r6)}", flush=True)

    # 2. Supply-relevant rows already present in verified GMaps master
    if os.path.exists(SLIM_BUYERS_CSV):
        sl = pd.read_csv(SLIM_BUYERS_CSV, dtype=str).fillna("")
        tc = (sl["title"] + " " + sl["category"]).str.lower()
        sl_sub = sl[tc.str.contains(SUPPLY_STRICT_PATTERN, regex=True)].copy()
        sl_sub["data_origin"] = "Master_Verified_SupplySubset"
        sl_sub["source_query"] = ""
        sl_sub["existing_crops"] = ""
        frames.append(sl_sub)
        print(f"Loaded supply-ecosystem rows from existing dataset: {len(sl_sub)}", flush=True)

    # 3. Official 4-State SFAC FPO registry entries
    if os.path.exists(SFAC_CSV):
        sf = pd.read_csv(SFAC_CSV, dtype=str).fillna("")
        sf_mapped = pd.DataFrame({
            "title": sf["fpo_name"],
            "category": "Official SFAC Farmer Producer Organization",
            "phone": sf["all_phones"],
            "mobile_10_digit": sf["mobile_10_digit"],
            "whatsapp_e164": sf["whatsapp_e164"],
            "emails": sf["email"],
            "address": sf["block_or_mandal"] + ", " + sf["district"] + ", " + sf["state_region"],
            "website": "",
            "review_rating": "",
            "review_count": "0",
            "latitude": "",
            "longitude": "",
            "link": "",
            "source_query": sf["district"] + " " + sf["state_region"],
            "data_origin": sf["source_registry"],
            "existing_crops": sf["primary_crops"],
        })
        frames.append(sf_mapped)
        print(f"Loaded official SFAC FPOs: {len(sf_mapped)}", flush=True)

    if not frames:
        print("No supply inputs found.")
        return

    df = pd.concat(frames, ignore_index=True).fillna("")

    # Clean strictly to supply entities & drop irrelevant retail noise
    tc_all = (df["title"] + " " + df["category"]).str.lower()
    df = df[~tc_all.apply(lambda t: any(n in t for n in NOISE_SUPPLY_EXCLUDE))].copy()

    # Keep only clean supply rows; verify category/title exclude religious/retail/finance noise properly
    df = df.reset_index(drop=True)
    tc_clean = (df["title"] + " " + df["category"]).str.lower()
    df = df[tc_clean.str.contains(SUPPLY_STRICT_PATTERN + r"|decorticator|sheller|ginning|warehouse|godown", regex=True)].copy()
    df = df.reset_index(drop=True)

    # Normalize mobile numbers cleanly
    if "mobile_10_digit" not in df.columns:
        df["mobile_10_digit"] = ""
    df["mobile_10_digit"] = [
        m if re.match(r"^[6-9]\d{9}$", m) else extract_mobile_10(ph)
        for m, ph in zip(df["mobile_10_digit"], df["phone"])
    ]
    df["whatsapp_e164"] = df["mobile_10_digit"].apply(lambda m: "+91" + m if m else "")

    # Extract missing emails from websites & run DNS MX check
    url_cache = crawl_missing_emails(df["website"].tolist())
    df["emails"] = [
        "; ".join(dict.fromkeys(
            c for c in (
                kit.clean_email_token(p)
                for p in re.split(r"[;,]+", str(em if em else url_cache.get(w, "")))
            )
            if c
        ))
        for em, w in zip(df["emails"], df["website"])
    ]
    _, mx_res = kit.verify_domains_mx(df["emails"])
    df["mx_verified_emails"] = mx_res["mx_verified_emails"]
    df["mx_status"] = mx_res["mx_status"]

    # State, language, tier & origin crop belt classification
    st_lang = df["address"].apply(kit.detect_state_and_language)
    df["state_region"] = st_lang.apply(lambda x: x[0])
    df["preferred_language"] = st_lang.apply(lambda x: x[1])
    # Fallback state from source_query when address lacks explicit state
    for i, (st, sq) in enumerate(zip(df["state_region"], df["source_query"])):
        if st == "India / EXIM Partner" and sq:
            st2, l2 = kit.detect_state_and_language(sq)
            if st2 != "India / EXIM Partner":
                df.iat[i, df.columns.get_loc("state_region")] = st2
                df.iat[i, df.columns.get_loc("preferred_language")] = l2

    tiers = [classify_supply_tier(t, c, o) for t, c, o in zip(df["title"], df["category"], df["data_origin"])]
    df["tier_rank"] = [x[0] for x in tiers]
    df["supply_tier"] = [x[1] for x in tiers]

    belts = [map_origin_crop_belt(a, sq, t, ec) for a, sq, t, ec in zip(df["address"], df["source_query"], df["title"], df["existing_crops"])]
    df["origin_crop_belt"] = [b[0] for b in belts]
    df["primary_origin_crops"] = [b[1] for b in belts]

    # Deduplicate cleanly keeping highest-quality contact record
    df["has_mob"] = df["mobile_10_digit"].ne("").astype(int)
    df["has_mx"] = df["mx_status"].isin(["mx_valid", "a_only"]).astype(int)
    df["rev_num"] = pd.to_numeric(df["review_count"], errors="coerce").fillna(0)
    df = df.sort_values(by=["has_mob", "tier_rank", "has_mx", "rev_num"], ascending=[False, True, False, False])
    df["_dedup"] = (
        df["title"].str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
        + "_"
        + df["mobile_10_digit"]
        + "_"
        + df["state_region"].str.lower()
    )
    df = df.drop_duplicates(subset=["_dedup"]).drop(columns=["_dedup"]).copy()

    # Build multilingual WhatsApp / Calling procurement messages
    msgs = [build_procurement_whatsapp(l, t, cr) for l, t, cr in zip(df["preferred_language"], df["title"], df["primary_origin_crops"])]
    df["procurement_whatsapp_bilingual"] = [m[0] for m in msgs]
    df["procurement_call_opener_local"] = [m[1] for m in msgs]
    df["click_to_whatsapp_url"] = [
        f"https://wa.me/{wa.lstrip('+')}?text={urllib.parse.quote(msg)}" if wa else ""
        for wa, msg in zip(df["whatsapp_e164"], df["procurement_whatsapp_bilingual"])
    ]

    export_cols = [
        "supply_tier", "state_region", "preferred_language", "origin_crop_belt", "primary_origin_crops",
        "title", "category", "whatsapp_e164", "mobile_10_digit", "phone",
        "mx_verified_emails", "mx_status", "website",
        "procurement_whatsapp_bilingual", "procurement_call_opener_local", "click_to_whatsapp_url",
        "address", "review_rating", "review_count", "latitude", "longitude", "data_origin", "link",
    ]
    df[export_cols].to_csv(PACK2_CSV, index=False, encoding="utf-8-sig")
    print(f"✓ Saved {len(df)} verified 4-State Supply Aggregators -> {PACK2_CSV} [{os.path.getsize(PACK2_CSV)/(1024*1024):.2f} MB]", flush=True)

    # Mobile-only calling & WhatsApp sheet
    mob = df[df["mobile_10_digit"].ne("")].copy()
    mob[export_cols].to_csv(PACK3_MOB_CSV, index=False, encoding="utf-8-sig")
    print(f"✓ Saved {len(mob)} mobile supply rows ({mob['mobile_10_digit'].nunique()} unique 10-digit Indian mobiles) -> {PACK3_MOB_CSV} [{os.path.getsize(PACK3_MOB_CSV)/(1024*1024):.2f} MB]", flush=True)

    # Nearest 0-150km Origin Supply around Gooty Mother Hub & Bagepalli Gateway Hub
    mob["lat"] = pd.to_numeric(mob["latitude"], errors="coerce")
    mob["lon"] = pd.to_numeric(mob["longitude"], errors="coerce")
    geo_m = mob.dropna(subset=["lat", "lon"]).copy()
    geo_m = geo_m[(geo_m["lat"] > 7) & (geo_m["lat"] < 21) & (geo_m["lon"] > 73) & (geo_m["lon"] < 86)].copy()
    d_gooty = kit.haversine_vec(geo_m["lat"].values, geo_m["lon"].values, *kit.GOOTY_COORDS)
    d_bag = kit.haversine_vec(geo_m["lat"].values, geo_m["lon"].values, *kit.BAGEPALLI_COORDS)
    geo_m["km_from_gooty"] = np.round(d_gooty, 1)
    geo_m["km_from_bagepalli"] = np.round(d_bag, 1)
    geo_m["nearest_hub"] = np.where(d_gooty <= d_bag, "Gooty Mother Hub", "Bagepalli Gateway Hub")
    geo_m["nearest_hub_km"] = np.minimum(geo_m["km_from_gooty"], geo_m["km_from_bagepalli"])
    near_hubs = geo_m[geo_m["nearest_hub_km"] <= 150.0].sort_values(by=["nearest_hub_km", "tier_rank"]).copy()
    near_cols = ["nearest_hub", "nearest_hub_km", "km_from_gooty", "km_from_bagepalli"] + export_cols
    near_hubs[near_cols].to_csv(PACK4_HUB_CSV, index=False, encoding="utf-8-sig")
    print(f"✓ Saved {len(near_hubs)} origin supply contacts within 0-150km of Gooty/Bagepalli -> {PACK4_HUB_CSV}", flush=True)

    # Summary Table
    sum_rows = []
    for (st, tier), grp in df.groupby(["state_region", "supply_tier"]):
        sum_rows.append({
            "state_region": st,
            "supply_tier": tier,
            "total_records": len(grp),
            "unique_10digit_mobiles": grp.loc[grp["mobile_10_digit"].ne(""), "mobile_10_digit"].nunique(),
            "mx_verified_emails": int(grp["mx_status"].isin(["mx_valid", "a_only"]).sum()),
        })
    pd.DataFrame(sum_rows).sort_values(by=["state_region", "supply_tier"]).to_csv(PACK5_SUM_CSV, index=False, encoding="utf-8-sig")
    print(f"✓ Saved Supply Network Summary -> {PACK5_SUM_CSV}", flush=True)

    # Save cleanly into dedicated SQLite table `supply_verified_leads`
    conn = sqlite3.connect(DB_PATH)
    df[export_cols].to_sql("supply_verified_leads", conn, if_exists="replace", index=False)
    conn.close()
    print(f"✓ Stored {len(df)} records in SQLite table `supply_verified_leads` ({DB_PATH})", flush=True)


if __name__ == "__main__":
    main()
