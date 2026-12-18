#!/usr/bin/env python3
"""
ONSFC Targeted 4-State Niche Harvester: Groundnut Kernels/Oil/Chikki, Rice Husk,
Briquettes/Pellets, Solvent/Rice Bran Oil Refineries, Poha/Murmura Mills & Mushroom Compost.

Reuses ONSFC's lightweight pure-HTTP Google Maps extractor (`harvest_us_india_trade_buyers`
and `fast_gmaps_harvest`), merges newly discovered buyers cleanly into:
  1. `data/_groundnut_haulms_raw.csv` & `data/_rice_mills_and_husk_raw.csv` (downstream pack rebuilds)
  2. `data/onsfc_database.db` (`live_verified_leads`)
  3. `data/launch_packs/ONSFC_Div1_GroupC_Mills_Snacks_Bakeries_Mobile_Only.csv` (mobile buyers)
  4. `sellbird.db` (`camp_onsfc_div1_group_c_mills_bakeries`) for MX-verified websites/emails.
"""

from __future__ import annotations

import argparse
import contextlib
import csv
import datetime
import json
import os
import re
import sqlite3
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List, Set, Tuple

import pandas as pd

ROOT = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
SCRIPTS_DIR = ROOT / "scripts"
DATA_DIR = ROOT / "data"
LAUNCH_DIR = DATA_DIR / "launch_packs"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build_groundnut_haulms_pack as bgh  # noqa: E402
import build_multisector_trade_deal_pack as msp  # noqa: E402
import build_rice_husk_arbitrage_pack as brh  # noqa: E402
import fast_gmaps_harvest as fgh  # noqa: E402
import harvest_us_india_trade_buyers as us_h  # noqa: E402
from sync_multisector_trade_to_sellbird import (  # noqa: E402
    SELLBIRD_DB,
    clean_domain,
    pick_primary_email,
    upsert_campaign,
    upsert_company,
    upsert_prospect,
)

RAW_NICHE_CSV = DATA_DIR / "_niche_groundnut_husk_raw.csv"
STATE_FILE = DATA_DIR / "_niche_groundnut_husk_hashes.json"
GROUP_C_CSV = LAUNCH_DIR / "ONSFC_Div1_GroupC_Mills_Snacks_Bakeries_Mobile_Only.csv"
DB_PATH = DATA_DIR / "onsfc_database.db"

HUBS_4STATE: List[str] = [
    # Andhra Pradesh
    "Gooty", "Anantapur", "Kurnool", "Adoni", "Nandyal", "Kadiri", "Proddatur",
    "Vijayawada", "Guntur", "Ongole", "Rajahmundry", "Kakinada", "Tirupati",
    # Telangana
    "Hyderabad", "Karimnagar", "Warangal", "Suryapet", "Miryalaguda", "Nizamabad", "Mahbubnagar",
    # Karnataka
    "Bengaluru", "Tumakuru", "Chitradurga", "Challakere", "Davanagere", "Hubballi", "Mysuru", "Ballari",
    # Tamil Nadu
    "Chennai", "Coimbatore", "Erode", "Salem", "Madurai", "Tiruvannamalai", "Villupuram", "Kangeyam",
]

QUERY_TEMPLATES: List[str] = [
    "chikki manufacturer peanut bar in {loc}",
    "peanut butter manufacturer roasted peanut in {loc}",
    "groundnut oil mill chekku cold pressed oil in {loc}",
    "solvent extraction plant rice bran oil in {loc}",
    "poha murmura puffed rice mill in {loc}",
    "biomass briquette pellet white coal manufacturer in {loc}",
    "egg tray paper pulp manufacturing in {loc}",
    "mushroom farm oyster button mushroom compost in {loc}",
    "vermicompost organic manure manufacturer in {loc}",
    "fly ash brick manufacturer aac block plant in {loc}",
]

MOBILE_EXTRACT_RE = re.compile(r"^(?:\+91[\s-]*)?(?:0)?([6-9]\d{4})\s(\d{5})$|^(?:\+91[\s-]*)?([6-9]\d{9})$")
NICHE_KEEP_RE = re.compile(
    r"chikki|peanut|groundnut|oil\s*mill|chekku|expeller|solvent|bran\s*oil|"
    r"poha|murmura|puffed\s*rice|briquette|pellet|biomass|white\s*coal|egg\s*tray|"
    r"pulp|mushroom|vermicompost|compost|brick|aac\s*block|kiln|dal\s*mill|rice\s*mill",
    re.IGNORECASE,
)


def build_queries() -> List[str]:
    seen: Set[str] = set()
    out: List[str] = []
    for loc in HUBS_4STATE:
        for tmpl in QUERY_TEMPLATES:
            q = tmpl.format(loc=loc)
            if q.lower() not in seen:
                seen.add(q.lower())
                out.append(q)
    return out


def normalize_mobile_10(raw_phone: str) -> str:
    s = str(raw_phone or "").strip()
    if MOBILE_EXTRACT_RE.match(s):
        digits = re.sub(r"\D", "", s)[-10:]
        if re.match(r"^[6-9]\d{9}$", digits):
            return digits
    return ""


def build_group_c_pitch(lang: str, title: str, state: str) -> str:
    clean = re.sub(r"\s+", " ", str(title or "").strip())[:30]
    if "Kannada" in lang:
        return (
            f"ನಮಸ್ಕಾರ {clean} ಸರ್! ONSFC Agri Hub (Gooty NH-44) ನಿಂದ - ರೈತರಿಂದ ನೇರ ಬೋಲ್ಡ್ ಕಡಲೆಕಾಯಿ ಬೀಜ (Groundnut Kernels), "
            f"ತೊಗರಿ ಬೇಳೆ, ಸೋನಾ ಮಸೂರಿ ಮತ್ತು ಭತ್ತದ ಹೊಟ್ಟು Sortex ಗ್ರೇಡ್ (<8.5% ತೇವಾಂಶ) ಹೋಲ್‌ಸೇಲ್ ದರದಲ್ಲಿ ಲಭ್ಯ. ಇಂದಿನ ರೇಟ್ ಕಳುಹಿಸಬೇಕೇ?"
        )
    if "Tamil" in lang:
        return (
            f"வணக்கம் சார் {clean}! ONSFC Agri Hub (Gooty NH-44) - விவசாயிகளிடமிருந்து நேரடியாக Sortex வேர்க்கடலை பருப்பு (Groundnut Kernels), "
            f"துவரம் பருப்பு மற்றும் நெல் உமி (<8.5% ஈரப்பதம்) மொத்த விலையில் வழங்குகிறோம். இன்றைய விலை அனுப்பலாமா?"
        )
    if "Telugu" in lang:
        return (
            f"నమస్కారం {clean} గారు! ONSFC Agri Hub (గుత్తి NH-44) నుండి - రైతుల నుండి డైరెక్ట్‌గా Sortex వేరుశనగ గింజలు (Groundnut Kernels), "
            f"కందిపప్పు, సోనా మసూరి & వరి ఊక (<8.5% తేమ) హోల్‌సేల్ రేటుకు సప్లై చేస్తాము. ఈరోజు రేట్ కార్డు పంపమంటారా?"
        )
    return (
        f"Namaskaram {clean}! ONSFC Gooty Hub supplies farm-direct bold Groundnut Kernels, Sortex Dal, Rice & dry Biomass "
        f"across {state} (<8.5% moisture, GST bill, zero middlemen). Share today's EXW/delivered wholesale rate card?"
    )


def append_dedup_raw(target_csv: Path, new_df: pd.DataFrame) -> int:
    if new_df.empty:
        return 0
    cols = fgh.CSV_HEADERS
    for col in cols:
        if col not in new_df.columns:
            new_df[col] = ""
    new_df = new_df[cols].copy()

    seen: Set[Tuple[str, str, str]] = set()
    need_header = not target_csv.exists() or target_csv.stat().st_size == 0
    if not need_header:
        prev = pd.read_csv(target_csv, usecols=["title", "phone", "address"], dtype=str).fillna("")
        seen = set(zip(prev["title"].str.lower(), prev["phone"], prev["address"].str.lower()))

    rows_to_add = []
    for _, r in new_df.iterrows():
        key = (str(r["title"]).lower(), str(r["phone"]), str(r["address"]).lower())
        if key not in seen:
            seen.add(key)
            rows_to_add.append({c: r[c] for c in cols})

    if not rows_to_add:
        return 0

    mode = "w" if need_header else "a"
    enc = "utf-8-sig" if need_header else "utf-8"
    with target_csv.open(mode, newline="", encoding=enc) as fh:
        writer = csv.DictWriter(fh, fieldnames=cols)
        if need_header:
            writer.writeheader()
        writer.writerows(rows_to_add)
    return len(rows_to_add)


def merge_niches_downstream() -> Dict[str, int]:
    if not RAW_NICHE_CSV.exists():
        return {"raw_total": 0}

    df = pd.read_csv(RAW_NICHE_CSV, dtype=str).fillna("")
    blob_match = [
        bool(NICHE_KEEP_RE.search(f"{t} {c}"))
        and not bool(re.search(bgh.RETAIL_PARLOUR_NOISE, f"{t} {c}", re.I))
        for t, c in zip(df["title"], df["category"])
    ]
    df = df[blob_match].copy()
    regs = [brh.detect_4state_region(a) for a in df["address"]]
    df["state_region"] = [r[0] for r in regs]
    df["preferred_language"] = [r[1] for r in regs]
    df = df[df["state_region"].isin(["Andhra Pradesh", "Telangana", "Karnataka", "Tamil Nadu"])].copy()

    df["mobile_10_digit"] = [normalize_mobile_10(p) for p in df["phone"]]
    df["whatsapp_e164"] = df["mobile_10_digit"].apply(lambda m: f"+91{m}" if m else "")

    # 1) Feed into Groundnut Haulms & Rice Husk raw pools cleanly
    is_haulm = [
        bool(bgh.classify_haulm_buyer_tier(t, c) or bgh.classify_haulm_origin_belt(t, c, a))
        for t, c, a in zip(df["title"], df["category"], df["address"])
    ]
    is_husk = [
        bool(brh.classify_husk_buyer_tier(t, c) or brh.classify_rice_mill_belt(t, c, a))
        for t, c, a in zip(df["title"], df["category"], df["address"])
    ]
    added_haulm_raw = append_dedup_raw(DATA_DIR / "_groundnut_haulms_raw.csv", df[is_haulm])
    added_husk_raw = append_dedup_raw(DATA_DIR / "_rice_mills_and_husk_raw.csv", df[is_husk])

    # 2) Scan uncached websites for MX emails (for new Group C / niche leads)
    df_mx = msp.scan_uncached_emails(df.copy())

    # 3) Merge Groundnut / Oil / Chikki / Poha / Snacks / Solvent into Group C Mobile CSV & SQLite live_verified_leads
    is_gc = [
        bool(re.search(r"chikki|peanut|groundnut|oil\s*mill|chekku|expeller|solvent|poha|murmura|puffed\s*rice|dal\s*mill", f"{t} {c}", re.I))
        for t, c in zip(df_mx["title"], df_mx["category"])
    ]
    gc_sub = df_mx[is_gc].copy()

    gc_existing = pd.read_csv(GROUP_C_CSV, dtype=str).fillna("")
    gc_seen_mob = set(gc_existing["mobile_10_digit"].astype(str))
    gc_new_rows = []
    for _, r in gc_sub[gc_sub["mobile_10_digit"].ne("")].iterrows():
        m10 = r["mobile_10_digit"]
        if m10 in gc_seen_mob:
            continue
        gc_seen_mob.add(m10)
        gc_new_rows.append({
            "onsfc_buyer_group": "Group C: Rice/Dal/Oil/Spice Mill, Snacks, Bhatti & Bakery",
            "state_region": r["state_region"],
            "preferred_language": r["preferred_language"],
            "title": r["title"],
            "category": r["category"],
            "mobile_10_digit": m10,
            "whatsapp_e164": r["whatsapp_e164"],
            "whatsapp_message_bilingual": build_group_c_pitch(r["preferred_language"], r["title"], r["state_region"]),
            "suggested_hero_commodities": "Groundnut Kernels, Chikki/Oil Grade Nuts, Unpolished Dal & Biomass Fuel",
            "address": r["address"],
        })
    if gc_new_rows:
        gc_combined = pd.concat([pd.DataFrame(gc_new_rows), gc_existing], ignore_index=True)
        gc_combined.to_csv(GROUP_C_CSV, index=False, encoding="utf-8-sig")

    # 4) Insert unique new rows into onsfc_database.db (live_verified_leads)
    db_inserted = 0
    with contextlib.closing(sqlite3.connect(str(DB_PATH))) as conn:
        existing_cids = {str(x[0]) for x in conn.execute("SELECT coalesce(cid,'') FROM live_verified_leads").fetchall() if x[0]}
        existing_mobs = {str(x[0]) for x in conn.execute("SELECT coalesce(mobile_10_digit,'') FROM live_verified_leads").fetchall() if x[0]}
        for _, r in df_mx.iterrows():
            cid = str(r.get("cid") or "").strip()
            m10 = str(r.get("mobile_10_digit") or "").strip()
            em = str(r.get("email_clean") or r.get("emails") or "").strip()
            if (not m10 and not em) or (cid and cid in existing_cids) or (m10 and m10 in existing_mobs):
                continue
            if cid:
                existing_cids.add(cid)
            if m10:
                existing_mobs.add(m10)
            grp = (
                "Group C: Rice/Dal/Oil/Spice Mill, Snacks, Bhatti & Bakery"
                if re.search(r"chikki|peanut|groundnut|oil|chekku|expeller|solvent|poha|murmura|dal", f"{r['title']} {r['category']}", re.I)
                else "Group D: Poultry/Cattle/Dairy Feed, Hatchery & Biomass"
            )
            conn.execute(
                """
                INSERT INTO live_verified_leads (
                    whatsapp_e164, mobile_10_digit, phone, emails, onsfc_buyer_group,
                    title, category, address, website, review_rating, review_count,
                    latitude, longitude, link, plus_code, cid, status, timezone, price_range
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    r["whatsapp_e164"], m10, r["phone"], em, grp,
                    r["title"], r["category"], r["address"], r["website"],
                    r.get("review_rating", ""), r.get("review_count", ""),
                    r.get("latitude", ""), r.get("longitude", ""),
                    r.get("link", ""), r.get("plus_code", ""), cid,
                    r.get("status", "NicheScrape_2026"), r.get("timezone", "Asia/Kolkata"),
                    r.get("price_range", ""),
                ),
            )
            db_inserted += 1
        conn.commit()

    # 5) Sync MX-verified Group C niche leads straight into Sellbird
    sb_added = 0
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    with contextlib.closing(sqlite3.connect(str(SELLBIRD_DB))) as sc:
        cur = sc.cursor()
        new_gc_pids: List[str] = []
        row = cur.execute("SELECT prospect_ids_json FROM campaigns WHERE id = ?", ("camp_onsfc_div1_group_c_mills_bakeries",)).fetchone()
        existing_gc_pids: List[str] = json.loads(row[0]) if row and row[0] else []
        existing_pid_set = set(existing_gc_pids)

        for _, r in df_mx.iterrows():
            mx = str(r.get("mx_status") or "").strip().lower()
            if mx not in ("mx_valid", "a_only"):
                continue
            em = pick_primary_email(r.get("email_clean", ""))
            if not em or not r["title"]:
                continue
            comp_id, _ = upsert_company(
                cur,
                name=r["title"],
                domain=clean_domain(r["website"], em),
                website=r["website"],
                industry=r["category"],
                location=f"{r['state_region']} — {r['address']}",
                description="4-State Groundnut/Oil/Chikki/Poha/Byproduct Niche Buyer",
                notes=f"[{r['state_region']}] {r['category']} | {r['address']}",
                phone=r["whatsapp_e164"] or r["phone"],
                source="onsfc_niche_scrape_2026",
                now=now_iso,
            )
            pid, p_new = upsert_prospect(
                cur,
                company_id=comp_id,
                email=em,
                email_status="verified" if mx == "mx_valid" else "risky",
                phone=r["whatsapp_e164"] or r["phone"],
                title_role="Procurement / Mill Proprietor",
                company_name=r["title"],
                industry=r["category"],
                personalization_notes=f"[{r['state_region']}] {r['category']}",
                timezone_str="Asia/Kolkata",
                source="onsfc_niche_scrape_2026",
                now=now_iso,
            )
            if p_new:
                sb_added += 1
            if pid not in existing_pid_set:
                existing_pid_set.add(pid)
                new_gc_pids.append(pid)

        merged_pids = new_gc_pids + existing_gc_pids
        cur.execute(
            "UPDATE campaigns SET prospect_ids_json = ? WHERE id = ?",
            (json.dumps(merged_pids), "camp_onsfc_div1_group_c_mills_bakeries"),
        )
        sc.commit()

    return {
        "niche_filtered_4state": int(len(df)),
        "added_haulm_raw": added_haulm_raw,
        "added_husk_raw": added_husk_raw,
        "added_group_c_mobile": len(gc_new_rows),
        "db_live_verified_inserted": db_inserted,
        "sellbird_new_prospects": sb_added,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="ONSFC 4-State Niche Groundnut & Rice Husk Harvester")
    parser.add_argument("--workers", type=int, default=12)
    parser.add_argument("--batch-size", type=int, default=90)
    parser.add_argument("--max-queries", type=int, default=0)
    parser.add_argument("--merge-only", action="store_true", help="Skip live HTTP harvest and merge existing CSV")
    args = parser.parse_args()

    if not args.merge_only:
        completed: Set[str] = set()
        if STATE_FILE.exists():
            try:
                completed = set(json.loads(STATE_FILE.read_text(encoding="utf-8")))
            except Exception:
                completed = set()

        all_qs = build_queries()
        queue = [q for q in all_qs if fgh.query_hash(q) not in completed]
        if args.max_queries > 0:
            queue = queue[: args.max_queries]

        print(f"Niche 4-State Scrape -> Grid={len(all_qs)} | Completed={len(completed)} | Pending={len(queue)}", flush=True)
        if queue:
            fields = fgh.CSV_HEADERS
            need_header = not RAW_NICHE_CSV.exists() or RAW_NICHE_CSV.stat().st_size == 0
            seen_keys: Set[Tuple[str, str, str]] = set()
            if not need_header:
                prev = pd.read_csv(RAW_NICHE_CSV, usecols=["title", "phone", "address"], dtype=str).fillna("")
                seen_keys = set(zip(prev["title"].str.lower(), prev["phone"], prev["address"].str.lower()))

            total_batches = (len(queue) + args.batch_size - 1) // args.batch_size
            for b_idx in range(total_batches):
                batch = queue[b_idx * args.batch_size : (b_idx + 1) * args.batch_size]
                if not fgh.wait_for_maps_https():
                    print("Maps HTTPS unreachable. Saving checkpoint.", flush=True)
                    break
                t0 = time.time()
                batch_rows = []
                ok_cnt = 0
                fail_cnt = 0
                with ThreadPoolExecutor(max_workers=args.workers) as pool:
                    futs = [pool.submit(us_h.fetch_buyer_query, q) for q in batch]
                    for fut in as_completed(futs):
                        _, qid, rows, ok = fut.result()
                        if ok:
                            ok_cnt += 1
                            completed.add(qid)
                        else:
                            fail_cnt += 1
                        for r in rows:
                            key = (r["title"].lower(), r["phone"], r["address"].lower())
                            if key not in seen_keys:
                                seen_keys.add(key)
                                batch_rows.append(r)

                if batch_rows:
                    mode = "w" if need_header else "a"
                    enc = "utf-8-sig" if need_header else "utf-8"
                    with RAW_NICHE_CSV.open(mode, newline="", encoding=enc) as cf:
                        w = csv.DictWriter(cf, fieldnames=fields)
                        if need_header:
                            w.writeheader()
                            need_header = False
                        w.writerows(batch_rows)
                STATE_FILE.write_text(json.dumps(sorted(completed)), encoding="utf-8")
                print(
                    f"[NicheBatch {b_idx+1}/{total_batches} | {len(batch)}q] {time.time()-t0:.1f}s "
                    f"| ok={ok_cnt} fail={fail_cnt} | +{len(batch_rows)} unique (Total={len(seen_keys)})",
                    flush=True,
                )
                time.sleep(0.8)

    summary = merge_niches_downstream()
    print("MERGE_SUMMARY:", json.dumps(summary, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
