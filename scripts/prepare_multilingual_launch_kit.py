#!/usr/bin/env python3
"""
ONSFC Agri Solutions - DNS MX Email Verifier, Geo-Routed Multilingual Launch Kit Generator
& Sellbird CRM Sync Engine.

1. Performs real concurrent DNS MX resolution (via dnspython) across all unique domains
   in ONSFC_Email_Verified_Buyers.csv (marking valid MX-receiving business emails cleanly).
2. Classifies every buyer's preferred regional bilingual outreach language
   (Telugu+English for AP/Telangana, Kannada+English for Karnataka, Tamil+English for TN/PY).
3. Exports 4 UTF-8-BOM Excel/WhatsApp Launch Packs under data/launch_packs/:
   - ONSFC_Launch_Pack_1_Gooty_0_150km.csv (0-150 km from Gooty Mother Hub)
   - ONSFC_Launch_Pack_2_Bagepalli_Bengaluru_0_150km.csv (0-150 km from Bagepalli Hub)
   - ONSFC_Launch_Pack_3_4State_FoodProcessing_EXIM_Verified.csv (31,438 industrial/EXIM units)
   - ONSFC_Launch_Pack_4_Corridor_Spokes_Summary.csv (Hub network summary & metrics)
4. Syncs MX-verified Food Processing, Exporters, CFS/ICDs, Distilleries & Regional Hub
   buyers safely into sellbird/data/sellbird.db and sellbird/prospects.csv with draft
   bilingual/English outreach templates (pending_review).
"""

import csv
import datetime
import hashlib
import math
import os
import re
import sqlite3
import threading
import urllib.parse
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed

import dns.resolver
import numpy as np
import pandas as pd

ROOT = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
DATA_DIR = os.path.join(ROOT, "data")
LAUNCH_DIR = os.path.join(DATA_DIR, "launch_packs")
os.makedirs(LAUNCH_DIR, exist_ok=True)

SLIM_CSV = os.path.join(DATA_DIR, "ONSFC_CallReady_Slim_Verified.csv")
IND_CSV = os.path.join(DATA_DIR, "ONSFC_Industrial_FoodProcessing_Exporters.csv")
EMAIL_CSV = os.path.join(DATA_DIR, "ONSFC_Email_Verified_Buyers.csv")
MX_CACHE_FILE = os.path.join(DATA_DIR, "_dns_mx_cache.json")

SELLBIRD_DIR = r"C:\Users\rakes\.gemini\antigravity\scratch\sellbird"
SELLBIRD_DB = os.path.join(SELLBIRD_DIR, "data", "sellbird.db")
SELLBIRD_PROSPECTS_CSV = os.path.join(SELLBIRD_DIR, "prospects.csv")

GOOTY_COORDS = (15.1180, 77.6360)
BAGEPALLI_COORDS = (13.7820, 77.7910)

SPOKE_HUBS = [
    ("Gooty Central Mother Hub (Anantapur, AP)", 15.1180, 77.6360, "Type 1: Origin Processing & Mother Consolidation Hub"),
    ("Bagepalli Gateway Hub (NH-44 Border, KA)", 13.7820, 77.7910, "Type 2: Border Cross-Dock & Ragi/Maize Procurement Hub"),
    ("Kurnool-Adoni-Nandyal Mandi Hub (Rayalaseema)", 15.6500, 77.8500, "Type 1B: Sona Masoori, Chana, Cotton & Groundnut Spoke"),
    ("Jadcherla-Shamshabad Logistics Hub (NH-44, TS)", 17.0200, 78.2200, "Type 3: Telangana Maize Silos & Greater Hyderabad Spoke"),
    ("Guntur-Vijayawada Mirchi/Aqua/Rice Hub (Coastal AP)", 16.4000, 80.5500, "Type 1C+3: Chilli EXIM, Godavari Rice & Shrimp Aquafeed"),
    ("Gangavathi-Ballari-Raichur Rice/Oil Hub (KA)", 15.6500, 76.8500, "Type 1B: Boiled/Poha Rice, Husk Biomass & Oilseed Spoke"),
    ("Coimbatore-Salem-Namakkal Agri/Feed Hub (TN)", 11.2000, 77.7500, "Type 3: Poultry Maize/Broken Rice, Sago & Spinning Mill Spoke"),
    ("Chennai-Sriperumbudur-Sri City Port Hub (TN/AP)", 13.1000, 80.1000, "Type 3: Port EXIM, CFS Logistics & SEZ Industrial Spoke"),
]

BAD_EMAIL_HINTS = (
    "example.com", "mail.com", "email.com", "domain.com", "yoursite.com", "yourcompany.com",
    "sentry", "wixpress", "noreply", "no-reply", "donotreply",
    "u003e", "localhost", "127.0.0.1", "test@", "@domain.", ".png", ".jpg", ".webp",
)
VALID_EMAIL_RE = re.compile(r"^[a-z0-9][a-z0-9._+\-]*@[a-z0-9.\-]+\.[a-z]{2,}$")


def clean_email_token(raw: str) -> str:
    s = urllib.parse.unquote(urllib.parse.unquote(str(raw or ""))).strip().lower()
    if not s or "@" not in s:
        return ""
    em = s.split()[-1].strip("<>\"'.,;:()[]{}")
    if "%" in em or not VALID_EMAIL_RE.match(em) or any(b in em for b in BAD_EMAIL_HINTS):
        return ""
    return em


_DNS_LOCAL = threading.local()


def _get_dns_resolver() -> dns.resolver.Resolver:
    r = getattr(_DNS_LOCAL, "resolver", None)
    if r is None:
        r = dns.resolver.Resolver(configure=False)
        r.nameservers = ["1.1.1.1", "8.8.8.8", "9.9.9.9"]
        r.timeout = 2.5
        r.lifetime = 4.5
        _DNS_LOCAL.resolver = r
    return r


def check_mx_domain(domain: str) -> str:
    resolver = _get_dns_resolver()
    try:
        answers = resolver.resolve(domain, "MX")
        if answers and len(answers) > 0:
            return "mx_valid"
    except dns.resolver.NXDOMAIN:
        return "invalid_domain"
    except dns.resolver.NoAnswer:
        # Fallback check for A record (RFC fallback mail exchanger)
        try:
            a_ans = resolver.resolve(domain, "A")
            if a_ans and len(a_ans) > 0:
                return "a_only"
        except Exception:
            return "invalid_domain"
    except Exception:
        return "dns_timeout"
    return "invalid_domain"


def verify_domains_mx(df_emails: pd.Series) -> tuple[dict[str, str], pd.Series]:
    import json

    cache = {}
    if os.path.exists(MX_CACHE_FILE):
        try:
            cache = json.load(open(MX_CACHE_FILE, encoding="utf-8"))
        except Exception:
            cache = {}

    domains = set()
    for cell in df_emails.dropna():
        for raw_em in str(cell).split(";"):
            em = clean_email_token(raw_em)
            if em:
                dom = em.split("@", 1)[1].strip(".")
                if "." in dom and (dom not in cache or cache.get(dom) == "dns_timeout"):
                    domains.add(dom)

    todo = sorted(domains)
    print(f"Checking DNS MX records for {len(todo)} new/timed-out unique buyer email domains (cached {len(cache)})...", flush=True)
    if todo:
        with ThreadPoolExecutor(max_workers=24) as pool:
            futs = {pool.submit(check_mx_domain, d): d for d in todo}
            done = 0
            for fut in as_completed(futs):
                d = futs[fut]
                res = fut.result()
                if res != "dns_timeout":
                    cache[d] = res
                elif d not in cache:
                    cache[d] = res
                done += 1
                if done % 1000 == 0 or done == len(todo):
                    print(f"  DNS MX checked {done}/{len(todo)} domains", flush=True)
                    with open(MX_CACHE_FILE, "w", encoding="utf-8") as cf:
                        json.dump(cache, cf)

    def filter_row_emails(cell: str) -> tuple[str, str]:
        if not cell:
            return "", ""
        valid_ems = []
        a_ems = []
        for raw_em in str(cell).split(";"):
            em = clean_email_token(raw_em)
            if not em:
                continue
            dom = em.split("@", 1)[1].strip(".")
            st = cache.get(dom, "invalid_domain")
            if st == "mx_valid" and em not in valid_ems:
                valid_ems.append(em)
            elif st == "a_only" and em not in a_ems:
                a_ems.append(em)
        if valid_ems:
            return "; ".join(valid_ems[:3]), "mx_valid"
        if a_ems:
            return "; ".join(a_ems[:3]), "a_only"
        return "", "unverified_or_dead"

    results = df_emails.apply(filter_row_emails)
    clean_em = results.apply(lambda x: x[0])
    status = results.apply(lambda x: x[1])
    return cache, pd.DataFrame({"mx_verified_emails": clean_em, "mx_status": status})


def detect_state_and_language(addr: str) -> tuple[str, str]:
    a = str(addr or "").lower()
    if re.search(r"\bkarnataka\b|\bbengaluru\b|\bbangalore\b|\bbagepalli\b|\bchikkaballapur\b|\btumakuru\b|\bkolar\b|\bhoskote\b|\bdevanahalli\b|\bhubballi\b|\bmysuru\b|\bmangaluru\b|\bballari\b|\bbelagavi\b|\braichur\b|\b5[6-9]\d{4}\b", a):
        return "Karnataka", "Kannada + English"
    if re.search(r"\btamil nadu\b|\bchennai\b|\bcoimbatore\b|\bmadurai\b|\bsalem\b|\berode\b|\bnamakkal\b|\btiruppur\b|\bhosur\b|\bkrishnagiri\b|\b6[0-4]\d{4}\b", a):
        return "Tamil Nadu", "Tamil + English"
    if re.search(r"\bpuducherry\b|\bpondicherry\b|\b605\d{3}\b", a):
        return "Puducherry", "Tamil + English"
    if re.search(r"\bandhra pradesh\b|\bgooty\b|\banantapur\b|\bhindupur\b|\bpenukonda\b|\btadipatri\b|\bkurnool\b|\bguntur\b|\bvijayawada\b|\bvisakhapatnam\b|\btirupati\b|\bnellore\b|\bkadapa\b|\bbhimavaram\b|\b5[1-3]\d{4}\b", a):
        return "Andhra Pradesh", "Telugu + English"
    if re.search(r"\btelangana\b|\bhyderabad\b|\bsecunderabad\b|\bwarangal\b|\bkarimnagar\b|\bnizamabad\b|\bkhammam\b|\bmiryalaguda\b|\b50\d{4}\b", a):
        return "Telangana", "Telugu + English"
    return "India / EXIM Partner", "English"


def hero_commodities_for_row(group: str, vert: str, title_cat: str) -> str:
    spec = f"{vert} {title_cat}".lower()
    if any(k in spec for k in ("biomass", "briquette", "pellet", "brick", "kiln", "paper mill", "boiler")):
        return "Crushed Groundnut Shells, Dry Rice Husk, Cotton Stalk Briquettes, RHA Silica"
    if any(k in spec for k in ("aquafeed", "shrimp", "prawn", "fish feed", "poultry", "cattle feed", "feed mill", "hatchery", "dairy")):
        return "Yellow Maize, Broken Rice, Groundnut DOC 45%, Pulse Chunni, Cottonseed Cake"
    if any(k in spec for k in ("oil refinery", "oil mill", "expeller", "solvent extraction", "edible oil", "oilseed")):
        return "Raw Groundnut Pods & Bold Kernels, Cottonseed, Rice Bran, Sesame"
    if any(k in spec for k in ("export", "exim", "cfs", "container", "spice", "chilli", "mirchi", "masala", "oleoresin", "turmeric")):
        return "Export Sortex Sona Masoori, Guntur Teja/Byadgi Chillies, Turmeric, HPS 50/60 Groundnuts"
    if any(k in spec for k in ("ginning", "spinning", "textile", "sizing", "starch", "corrugated", "distiller", "ethanol", "brewery")):
        return "Raw Kapas Cotton, Corn/Maize Starch Grade, Broken Grain (Ethanol), Adhesive Starch"
    if any(k in spec for k in ("pharma", "nutraceutical", "capsule", "excipient", "pullulan", "biotech")):
        return "Pharma-Grade Maize Starch, Dextrose/Sorbitol Feedstock, Pullulan Tapioca, Steam-Boiler Rice Husk"
    if any(k in spec for k in ("mandakki", "poha", "murmura", "puffed rice", "batter", "papad", "vermicelli", "noodle", "flour", "chakki", "atta")):
        return "High-Starch Broken Rice (Mandakki/Poha/Idli), Dry Chana, Wheat/Ragi/Jowar, Desi Corn"
    if any(k in spec for k in ("hostel", "mess", "pg ", " pg", "school", "college", "cater", "hotel", "restaurant", "mandapam", "canteen", "bakery", "sweet", "snacks", "chikki")):
        return "Aged Sona Masoori BPT 5204 (1:2.8 yield), Idli Broken Rice, Unpolished Toor Dal, Desi Chana/Putnalu, Pure Groundnut Oil"

    if "Group D" in group:
        return "Yellow Maize, Broken Rice, Groundnut DOC 45%, Pulse Chunni, Biomass Husk/Shells"
    if "Group B" in group:
        return "Aged Sona Masoori BPT 5204 (1:2.8 yield), Idli Broken Rice, Unpolished Toor Dal, Desi Chana/Putnalu, Pure Groundnut Oil"
    if "Group C" in group:
        return "Sortex Raw Paddy/Rice, Raw Toor/Chana Pulses, Bold Groundnuts, Broken Rice, Spices"
    return "Aged Sona Masoori Rice, Sortex Toor/Urad/Bengal Gram Dal, Ragi, Bold Groundnuts, Filtered Groundnut Oil"


def build_bilingual_whatsapp(lang: str, title: str, crops: str, hub_label: str) -> tuple[str, str]:
    clean_name = re.sub(r"\s+", " ", str(title or "").strip())[:36]
    short_hub = "Gooty Hub" if "Gooty" in hub_label else ("Bagepalli Hub" if "Bagepalli" in hub_label else "NH-44 Hub")
    short_crops = ",".join([c.strip() for c in crops.split(",")[:4]])
    if "Kannada" in lang:
        wa = (
            f"ನಮಸ್ಕಾರ {clean_name} ಸರ್! ONSFC Agri ({short_hub}) - "
            f"ರೈತರಿಂದ ನೇರ {short_crops} (Sortex, <8.5% ತೇವಾಂಶ) ಹೋಲ್‌ಸೇಲ್ ದರದಲ್ಲಿ. "
            f"25kg ಟ್ರಯಲ್ ಬ್ಯಾಗ್ / ರೇಟ್ ಲಿಸ್ಟ್ ಬೇಕೇ? (Direct farm supply)"
        )
        call = f"ನಮಸ್ಕಾರ ಸರ್, ONSFC {short_hub} ನಿಂದ - ರೈತರಿಂದ ನೇರ {short_crops} Sortex ದರ್ಜೆಯಲ್ಲಿ ಸಪ್ಲೈ ಮಾಡುತ್ತೇವೆ, ರೇಟ್ ವಾಟ್ಸಾಪ್ ಮಾಡಲೇ?"
    elif "Tamil" in lang:
        wa = (
            f"வணக்கம் சார் {clean_name}! ONSFC Agri ({short_hub}) - "
            f"விவசாயிகளிடமிருந்து நேரடியாக {short_crops} (Sortex, <8.5% ஈரம்) மொத்த விலையில். "
            f"25kg சாம்பிள் / இன்றைய விலை அனுப்பலாமா? (Direct farm supply)"
        )
        call = f"வணக்கம் சார், ONSFC {short_hub}-லிருந்து பேசுகிறோம் - விவசாயிகளிடமிருந்து நேரடி {short_crops} மொத்த விலையில் சப்ளை செய்கிறோம், விலை அனுப்பலாமா?"
    elif "Telugu" in lang:
        wa = (
            f"నమస్కారం {clean_name} గారు! ONSFC Agri ({short_hub}) - "
            f"రైతుల నుండి నేరుగా {short_crops} (Sortex, <8.5% తేమ) హోల్‌సేల్ ధరలకు. "
            f"25kg ట్రయల్ బ్యాగ్ / రేట్ పంపించమంటారా? (Direct farm supply)"
        )
        call = f"నమస్కారం అండీ, ONSFC {short_hub} నుండి - రైతుల నుండి నేరుగా {short_crops} Sortex క్వాలిటీలో సప్ಲై చేస్తాము, రేట్ వాట్సాప్ చేయమంటారా?"
    else:
        wa = (
            f"Greetings {clean_name}! ONSFC Agri ({short_hub}) supplies direct farm-origin "
            f"{short_crops} (0% stones Sortex, <8.5% moisture, GST billed). "
            f"May we send a 25kg trial bag or today's EXW/FOR rate card?"
        )
        call = f"Greetings from ONSFC {short_hub} - direct farm-origin bulk {short_crops}. May we WhatsApp today's rate card?"
    return wa, call


def haversine_vec(lat_arr, lon_arr, tlat, tlon):
    rlat = np.radians(lat_arr)
    rlon = np.radians(lon_arr)
    trlat, trlon = math.radians(tlat), math.radians(tlon)
    dlat = rlat - trlat
    dlon = rlon - trlon
    a = np.sin(dlat / 2) ** 2 + math.cos(trlat) * np.cos(rlat) * np.sin(dlon / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def enrich_action_columns(df: pd.DataFrame, hub_label: str) -> pd.DataFrame:
    out = df.copy()
    st_lang = out["address"].apply(detect_state_and_language)
    out["state_region"] = st_lang.apply(lambda x: x[0])
    out["preferred_language"] = st_lang.apply(lambda x: x[1])
    if "industrial_vertical" not in out.columns:
        out["industrial_vertical"] = ""

    out["suggested_hero_commodities"] = [
        hero_commodities_for_row(g, v, f"{t} {c}")
        for g, v, t, c in zip(out["onsfc_buyer_group"], out["industrial_vertical"], out["title"], out["category"])
    ]
    msgs = [
        build_bilingual_whatsapp(lang, t, crops, hub_label)
        for lang, t, crops in zip(out["preferred_language"], out["title"], out["suggested_hero_commodities"])
    ]
    out["whatsapp_message_bilingual"] = [m[0] for m in msgs]
    out["cold_call_opener_local"] = [m[1] for m in msgs]
    out["click_to_whatsapp_url"] = [
        f"https://wa.me/{wa.lstrip('+')}?text={urllib.parse.quote(msg)}" if wa else ""
        for wa, msg in zip(out["whatsapp_e164"], out["whatsapp_message_bilingual"])
    ]
    return out


FREE_MAIL_DOMAINS = {
    "gmail.com", "yahoo.com", "yahoo.co.in", "yahoo.in", "rediffmail.com",
    "hotmail.com", "outlook.com", "live.com", "ymail.com", "icloud.com",
    "aol.com", "protonmail.com", "proton.me", "zoho.com", "zohomail.in",
    "gmx.com", "msn.com", "mail.com",
}
DIRECTORY_DOMAINS = {
    "facebook.com", "instagram.com", "linkedin.com", "youtube.com",
    "justdial.com", "indiamart.com", "tradeindia.com", "wa.me", "google.com",
}


def sync_to_sellbird(ind_enriched: pd.DataFrame) -> tuple[int, int, int]:
    """Safely insert ONLY DNS-MX-verified industrial/EXIM & hub buyers into Sellbird CRM."""
    conn = sqlite3.connect(SELLBIRD_DB)
    cur = conn.cursor()

    # Idempotent refresh of Phase 5 records (preserves all baseline & approved rows untouched)
    cur.execute("DELETE FROM proposals WHERE status = 'draft' AND prospect_id IN (SELECT id FROM prospects WHERE source = 'ONSFC_Phase5_MX_Verified')")
    cur.execute("DELETE FROM prospects WHERE source = 'ONSFC_Phase5_MX_Verified'")
    cur.execute("DELETE FROM companies WHERE source = 'ONSFC_Phase5_GMaps_Verified'")

    existing_emails = {r[0].lower() for r in cur.execute("SELECT LOWER(email) FROM prospects WHERE email != ''").fetchall()}
    existing_comps = {r[0].lower(): r[1] for r in cur.execute("SELECT LOWER(name), id FROM companies").fetchall()}
    existing_domains = {r[0].lower(): r[1] for r in cur.execute("SELECT LOWER(domain), id FROM companies WHERE domain != ''").fetchall()}
    existing_prop_comps = {r[0] for r in cur.execute("SELECT company_id FROM proposals").fetchall()}

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    verified_ind = ind_enriched[ind_enriched["mx_status"].isin(["mx_valid", "a_only"]) & ind_enriched["mx_verified_emails"].ne("")].copy()

    # Prioritize Exporters, Food Processors, Distilleries, Cold Storage, Aquafeed & Cotton
    verified_ind["rev_num"] = pd.to_numeric(verified_ind["review_count"], errors="coerce").fillna(0)
    verified_ind = verified_ind.sort_values(by=["mx_status", "rev_num"], ascending=[False, False])

    added_comp = 0
    added_pros = 0
    added_prop = 0

    for _, row in verified_ind.iterrows():
        comp_name = row["title"].strip()
        em = row["mx_verified_emails"].split(";")[0].strip().lower()
        if not comp_name or not em or em in existing_emails:
            continue

        comp_key = comp_name.lower()
        if comp_key in existing_comps:
            comp_id = existing_comps[comp_key]
        else:
            comp_id = f"comp_{uuid.uuid4().hex[:12]}"
            email_dom = em.split("@", 1)[1].lower().strip(".")
            site_url = str(row.get("website", "") or "").strip()
            dom_candidate = ""
            if email_dom not in FREE_MAIL_DOMAINS:
                dom_candidate = email_dom
            elif site_url.startswith("http"):
                parsed_host = urllib.parse.urlparse(site_url).netloc.lower().removeprefix("www.")
                if parsed_host and "." in parsed_host and not any(d in parsed_host for d in DIRECTORY_DOMAINS):
                    dom_candidate = parsed_host

            # Respect uq_companies_domain: store domain only if unique and non-free; else '' (allowed by partial unique index)
            dom_to_store = dom_candidate if (dom_candidate and dom_candidate not in existing_domains) else ""
            cur.execute(
                """
                INSERT INTO companies (id, name, domain, website, description, industry, location, source, source_url, notes, phone, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'ONSFC_Phase5_GMaps_Verified', ?, ?, ?, ?, ?)
                """,
                (
                    comp_id, comp_name, dom_to_store, site_url,
                    row["suggested_hero_commodities"], row.get("industrial_vertical", "") or row.get("category", ""),
                    row["state_region"], row.get("link", ""),
                    f"Language: {row['preferred_language']} | Address: {row.get('address', '')}",
                    row.get("whatsapp_e164", "") or row.get("phone", ""), now, now,
                ),
            )
            existing_comps[comp_key] = comp_id
            if dom_to_store:
                existing_domains[dom_to_store] = comp_id
            added_comp += 1

        pros_id = f"pros_{uuid.uuid4().hex[:12]}"
        phone_val = row.get("whatsapp_e164", "") or row.get("phone", "")
        phone_ver = 1 if row.get("mobile_10_digit", "") else 0
        notes = (
            f"Vertical: {row.get('industrial_vertical', '')} | State: {row['state_region']} ({row['preferred_language']}) "
            f"| Target Commodities: {row['suggested_hero_commodities']} | Address: {row.get('address', '')} "
            f"| DNS_Check: {row['mx_status']}"
        )
        # Map DNS-MX-only domain verification honestly to Sellbird's canonical writable 'risky' status
        # (since live SMTP mailbox port-25 checks were blocked locally; 'send_to_risky: false' prevents unapproved blast)
        sb_email_status = "risky" if row["mx_status"] in ("mx_valid", "a_only") else "invalid"
        cur.execute(
            """
            INSERT INTO prospects (
                id, company_id, first_name, last_name, email, email_verified, email_status,
                phone, phone_verified, title, department, company, industry, status, score,
                personalization_notes, timezone, source, source_url, created_at, updated_at
            ) VALUES (?, ?, 'Procurement', 'Lead', ?, ?, ?, ?, ?, 'Procurement / Supply Chain Lead', 'Procurement', ?, ?, 'new', 85, ?, 'Asia/Kolkata', 'ONSFC_Phase5_MX_Verified', ?, ?, ?)
            """,
            (
                pros_id, comp_id, em, 1 if row["mx_status"] == "mx_valid" else 0, sb_email_status,
                phone_val, phone_ver, comp_name, row.get("industrial_vertical", "") or row.get("category", ""),
                notes, row.get("link", ""), now, now,
            ),
        )
        existing_emails.add(em)
        added_pros += 1

        # Stage draft proposal cleanly (status='draft', never auto-sent)
        if comp_id not in existing_prop_comps and added_prop < 1000:
            prop_id = f"prop_{uuid.uuid4().hex[:12]}"
            subj = f"Direct Farm-Origin {row['suggested_hero_commodities'].split(',')[0]} & Dry Agri Supply for {comp_name}"
            body = (
                f"Dear Procurement Team at {comp_name},\n\n"
                f"Greetings from ONSFC Agri Solutions Private Limited (Gooty NH-44 Origin Hub, AP & Bagepalli Gateway Corridor).\n\n"
                f"We noticed your operations in {row['state_region']} ({row.get('industrial_vertical', row.get('category', 'Agro Trade'))}) and supply "
                f"100% dry staples & industrial raw produce aggregated directly from 5,000+ dryland farmers: "
                f"{row['suggested_hero_commodities']}.\n\n"
                f"Quality Guarantee: Pneumatic de-stoning (0.00% stones), Sortex grading, <8.5%-12% digital moisture verification, "
                f"and transparent GST invoicing.\n\n"
                f"May we dispatch a 25-50 kg trial sample bag or share today's EXW/FOR rate sheet for your upcoming procurement cycle?\n\n"
                f"Warm regards,\nONSFC Commercial Procurement Desk | Gooty Hub, Ananthapuramu, AP 515401\n\n"
                f"---\nRegional Quick Pitch ({row['preferred_language']}):\n{row['whatsapp_message_bilingual']}"
            )
            cur.execute(
                """
                INSERT INTO proposals (id, prospect_id, company_id, subject, body, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, 'draft', ?, ?)
                """,
                (prop_id, pros_id, comp_id, subj, body, now, now),
            )
            existing_prop_comps.add(comp_id)
            added_prop += 1

    # Also sanitize & DNS-MX-classify all earlier non-Phase5 Sellbird prospects cleanly
    import json
    cache = json.load(open(MX_CACHE_FILE, encoding="utf-8")) if os.path.exists(MX_CACHE_FILE) else {}
    legacy_rows = cur.execute("SELECT id, email, email_status FROM prospects WHERE source != 'ONSFC_Phase5_MX_Verified'").fetchall()
    new_legacy_doms = set()
    for _, raw_em, _ in legacy_rows:
        ce = clean_email_token(raw_em)
        if ce:
            dom = ce.split("@", 1)[1]
            if dom not in cache:
                new_legacy_doms.add(dom)
    if new_legacy_doms:
        with ThreadPoolExecutor(max_workers=60) as pool:
            futs = {pool.submit(check_mx_domain, d): d for d in sorted(new_legacy_doms)}
            for fut in as_completed(futs):
                cache[futs[fut]] = fut.result()
        with open(MX_CACHE_FILE, "w", encoding="utf-8") as cf:
            json.dump(cache, cf)

    for pid, raw_em, _ in legacy_rows:
        ce = clean_email_token(raw_em)
        if not ce:
            cur.execute("UPDATE prospects SET email_status='invalid', email_verified=0 WHERE id=?", (pid,))
        else:
            st = cache.get(ce.split("@", 1)[1], "invalid_domain")
            sb_st = "risky" if st in ("mx_valid", "a_only") else "invalid"
            cur.execute(
                "UPDATE prospects SET email_status=?, email_verified=? WHERE id=?",
                (sb_st, 1 if st == "mx_valid" else 0, pid),
            )

    # Populate draft pilot campaign with a crisp 3-step sequence & MX-clean corporate prospect IDs (status='draft')
    pilot_ids = [
        r[0] for r in cur.execute(
            "SELECT id FROM prospects WHERE email_verified=1 AND email_status='risky' AND email != '' ORDER BY score DESC LIMIT 500"
        ).fetchall()
    ]
    seq_steps = [
        {
            "step": 1,
            "delay_days": 0,
            "subject": "Direct Farm-Origin BPT 5204 Rice, Dals & Groundnut Trial Lot — ONSFC Agri",
            "body": "Direct farm-gate supply (<8.5%-12% moisture, 0% stones Sortex) from our AP & Karnataka hubs. May we send today's EXW/FOR rate sheet & a 25kg sample lot?",
        },
        {
            "step": 2,
            "delay_days": 3,
            "subject": "Re: Quick 25kg Sortex Sample Dispatch Check",
            "body": "Following up briefly — we have Gooty & Bagepalli corridor dispatches running this week if your team wants to evaluate sample grain expansion & moisture recovery.",
        },
        {
            "step": 3,
            "delay_days": 7,
            "subject": "Closing note — ONSFC Monthly Commodity Rate Sheet",
            "body": "Happy to send our weekly EXW/FOR procurement quote sheet whenever your next staple cycle opens. Reply 'RATE' anytime.",
        },
    ]
    cur.execute(
        """
        INSERT INTO campaigns (id, name, channel, status, sequence_json, prospect_ids_json, created_at)
        VALUES ('camp_onsfc_exim_mx_verified', 'ONSFC 4-State Food Processing & EXIM MX-Verified Pilot', 'email', 'draft', ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET sequence_json=excluded.sequence_json, prospect_ids_json=excluded.prospect_ids_json
        """,
        (json.dumps(seq_steps), json.dumps(pilot_ids), now),
    )

    conn.commit()
    rows_exp = cur.execute(
        "SELECT first_name, last_name, email, title, company, industry, department, status, personalization_notes FROM prospects"
    ).fetchall()
    conn.close()

    with open(SELLBIRD_PROSPECTS_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["first_name", "last_name", "email", "title", "company", "industry", "department", "status", "personalization_notes"])
        w.writerows(rows_exp)

    return added_comp, added_pros, added_prop


def main():
    print("Loading verified buyers & industrial dataset...", flush=True)
    slim = pd.read_csv(SLIM_CSV, dtype=str).fillna("")
    ind = pd.read_csv(IND_CSV, dtype=str).fillna("")
    em_df = pd.read_csv(EMAIL_CSV, dtype=str).fillna("")

    # 1. Real DNS MX verification across all 18,375 email-bearing rows
    _, mx_res = verify_domains_mx(em_df["emails"])
    em_df["mx_verified_emails"] = mx_res["mx_verified_emails"]
    em_df["mx_status"] = mx_res["mx_status"]
    print("MX Audit on 18,375 Email-Verified Records:", em_df["mx_status"].value_counts().to_dict(), flush=True)

    # Map verified MX emails back to slim & ind by link
    mx_map = dict(zip(em_df["link"], zip(em_df["mx_verified_emails"], em_df["mx_status"])))

    def map_mx(df_in: pd.DataFrame) -> pd.DataFrame:
        m_vals = [mx_map.get(lk, ("", "none")) for lk in df_in["link"]]
        df_in = df_in.copy()
        df_in["mx_verified_emails"] = [x[0] for x in m_vals]
        df_in["mx_status"] = [x[1] for x in m_vals]
        return df_in

    slim = map_mx(slim)
    ind = map_mx(ind)

    # Merge industrial_vertical tag into slim via link where applicable
    ind_vert_map = dict(zip(ind["link"], ind["industrial_vertical"]))
    slim["industrial_vertical"] = slim["link"].map(lambda l: ind_vert_map.get(l, ""))

    # 2. Export Launch Pack 1 (Gooty 0-150 km) & Launch Pack 2 (Bagepalli 0-150 km)
    slim["lat"] = pd.to_numeric(slim["latitude"], errors="coerce")
    slim["lon"] = pd.to_numeric(slim["longitude"], errors="coerce")
    geo = slim.dropna(subset=["lat", "lon"]).copy()
    geo = geo[(geo["lat"] > 7) & (geo["lat"] < 21) & (geo["lon"] > 73) & (geo["lon"] < 86)].copy()
    geo = geo[geo["mobile_10_digit"].str.strip().ne("")].copy()

    def build_radius_pack(hub_name: str, hlat: float, hlon: float, out_name: str, max_km: float = 150.0):
        dists = haversine_vec(geo["lat"].values, geo["lon"].values, hlat, hlon)
        sub = geo[dists <= max_km].copy()
        sub["distance_km"] = np.round(dists[dists <= max_km], 1)
        sub["route_zone"] = pd.cut(
            sub["distance_km"],
            bins=[-0.1, 50.0, 100.0, 150.1],
            labels=["0-50km Same-Day Local", "50-100km Express Corridor", "100-150km Overnight Route"],
        ).astype(str)
        sub["rev_num"] = pd.to_numeric(sub["review_count"], errors="coerce").fillna(0)
        sub = sub.sort_values(by=["distance_km", "rev_num"], ascending=[True, False])
        sub = enrich_action_columns(sub, hub_name)
        cols = [
            "route_zone", "distance_km", "state_region", "preferred_language",
            "onsfc_buyer_group", "industrial_vertical", "title", "category",
            "whatsapp_e164", "mobile_10_digit", "phone", "mx_verified_emails", "mx_status",
            "website", "suggested_hero_commodities", "whatsapp_message_bilingual",
            "cold_call_opener_local", "click_to_whatsapp_url",
            "address", "review_rating", "review_count", "link",
        ]
        out_p = os.path.join(LAUNCH_DIR, out_name)
        sub[cols].to_csv(out_p, index=False, encoding="utf-8-sig")
        sz = os.path.getsize(out_p) / (1024 * 1024)
        print(f"✓ Saved {len(sub)} mobile buyers ({sub['mobile_10_digit'].nunique()} unique) [{sz:.2f} MB] -> {out_p}", flush=True)
        return sub

    gooty_pack = build_radius_pack("Gooty NH-44 Mother Hub", *GOOTY_COORDS, "ONSFC_Launch_Pack_1_Gooty_0_150km.csv")
    bagepalli_pack = build_radius_pack("Bagepalli-Bengaluru NH-44 Hub", *BAGEPALLI_COORDS, "ONSFC_Launch_Pack_2_Bagepalli_Bengaluru_0_150km.csv")

    # 3. Export Launch Pack 3 (All 31,438 4-State Food Processing, Exporters, CFS & Industrial Buyers)
    ind_enriched = enrich_action_columns(ind, "NH-44 South India Hub")
    ind_enriched["rev_num"] = pd.to_numeric(ind_enriched["review_count"], errors="coerce").fillna(0)
    ind_enriched["has_mx"] = ind_enriched["mx_status"].isin(["mx_valid", "a_only"]).astype(int)
    ind_enriched["has_mob"] = ind_enriched["mobile_10_digit"].str.strip().ne("").astype(int)
    ind_enriched = ind_enriched.sort_values(by=["has_mx", "has_mob", "rev_num"], ascending=[False, False, False])
    ind_cols = [
        "industrial_vertical", "state_region", "preferred_language",
        "title", "category", "whatsapp_e164", "mobile_10_digit", "phone",
        "mx_verified_emails", "mx_status", "website",
        "suggested_hero_commodities", "whatsapp_message_bilingual",
        "cold_call_opener_local", "click_to_whatsapp_url",
        "address", "review_rating", "review_count", "link",
    ]
    ind_out = os.path.join(LAUNCH_DIR, "ONSFC_Launch_Pack_3_4State_FoodProcessing_EXIM_Multilingual.csv")
    ind_enriched[ind_cols].to_csv(ind_out, index=False, encoding="utf-8-sig")
    print(f"✓ Saved {len(ind_enriched)} multilingual EXIM/Food Processing buyers [{os.path.getsize(ind_out)/(1024*1024):.2f} MB] -> {ind_out}", flush=True)

    # 4. Export Launch Pack 4 (Corridor Hub Network Master Plan Summary CSV)
    slim_all_geo = slim.dropna(subset=["lat", "lon"]).copy()
    slim_all_geo = slim_all_geo[(slim_all_geo["lat"] > 7) & (slim_all_geo["lat"] < 21) & (slim_all_geo["lon"] > 73) & (slim_all_geo["lon"] < 86)].copy()
    all_mob_flag = slim_all_geo["mobile_10_digit"].str.strip().ne("").values
    all_mx_flag = slim_all_geo["mx_status"].isin(["mx_valid", "a_only"]).values
    hub_rows = []
    for hname, hlat, hlon, hrole in SPOKE_HUBS:
        d = haversine_vec(slim_all_geo["lat"].values, slim_all_geo["lon"].values, hlat, hlon)
        hub_rows.append({
            "hub_name": hname,
            "network_role": hrole,
            "lat": hlat,
            "lon": hlon,
            "buyers_within_50km": int((d <= 50).sum()),
            "buyers_within_100km": int((d <= 100).sum()),
            "buyers_within_150km": int((d <= 150).sum()),
            "verified_mobiles_within_150km": int(((d <= 150) & all_mob_flag).sum()),
            "mx_verified_emails_within_150km": int(((d <= 150) & all_mx_flag).sum()),
        })
    hub_out = os.path.join(LAUNCH_DIR, "ONSFC_Launch_Pack_4_Hub_Corridor_Summary.csv")
    pd.DataFrame(hub_rows).to_csv(hub_out, index=False, encoding="utf-8-sig")
    print(f"✓ Saved 8-Hub Network Supply Chain Summary -> {hub_out}", flush=True)

    # 5. Sync verified Food Processing / EXIM prospects into Sellbird CRM
    comp_add, pros_add, prop_add = sync_to_sellbird(ind_enriched)
    print(f"✓ Synced to Sellbird CRM ({SELLBIRD_DB}): +{comp_add} companies, +{pros_add} MX-verified prospects, +{prop_add} staged draft proposals (status=draft/pending approval).", flush=True)


if __name__ == "__main__":
    main()
