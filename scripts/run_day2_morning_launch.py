#!/usr/bin/env python3
"""
ONSFC Day 2 Morning Launch Manager (`9:30 AM IST`).

Modes:
  --prepare   Stage 50 verified Sellbird drafts (for 2026-12-18 09:30 IST),
              pre-verify 90 confirmed WhatsApp-active high-margin buyers (AAC/Brick,
              Paper Mills, Briquette Boilers, AP/KA Hostels & Wholesalers), and
              export a 52-row Staff Priority Calling & Hot-Callback Sheet.
  (default)   Safe dry-run verification of both the 90 WhatsApp queue and 50 Gmail drafts.
  --live      Execute live WhatsApp dispatch (90 buyers, 8-15s delay) + drain up to 50
              approved Sellbird emails via rakeshleela5@gmail.com.
"""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import csv
import datetime
import json
import re
import sqlite3
import sys
import uuid
from pathlib import Path
from typing import Dict, List

import pandas as pd

ROOT = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
SCRIPTS_DIR = ROOT / "scripts"
LAUNCH_DIR = ROOT / "data" / "launch_packs"
SELLBIRD_DIR = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\sellbird")

for p in (str(SCRIPTS_DIR), str(SELLBIRD_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

import send_whatsapp_evolution as swe  # noqa: E402
from sellbird.agents.sender import Sender  # noqa: E402
from sellbird.brain import Brain  # noqa: E402
from sellbird.config import compliance_footer_lines, compliance_of, live_do_not_contact, load_config, load_env  # noqa: E402
from sellbird.email_style import style_problems  # noqa: E402
from sellbird.gate import pre_send_check  # noqa: E402
from sellbird.state import StateManager  # noqa: E402

QUEUE_WA_CSV = LAUNCH_DIR / "ONSFC_Day2_930AM_90_WhatsApp_Queue.csv"
CALL_SHEET_CSV = LAUNCH_DIR / "ONSFC_Day2_Staff_Priority_Call_Sheet.csv"

SEND_AT_UTC_TOMORROW = "2026-12-18T04:00:00"  # 09:30 AM IST on 2026-12-18
BREW_EXCLUDE_RE = re.compile(
    r"brewer|microbrewer|\bpub\b|taproom|craft beer|cafe|coffee|bistro|\b(?:bar|bars|lounge|nightclub|liquor|wine\s*shop)\b|"
    r"wedding\s*venue|banquet|marriage\s*hall|function\s*hall|zoo\b|water\s*park|airport|"
    r"thermal\s*paper|billing\s*roll|stationery|xerox|book\s*stall|"
    r"shopping\s*mall|\bmall\b|parlour|ice\s*cream|texs|apparel|fashion|cinema|"
    r"lenskart|optician|eyewear|spectacle|eye\s*care|hospital|clinic|dental|pharmacy|"
    r"chicken\s*shop|tender\s*chicken|mutton|butcher|fish\s*shop",
    re.IGNORECASE,
)
PAPER_BOILER_INCLUDE_RE = re.compile(
    r"kraft|duplex|paper\s*mill|paper\s*board|briquette|pellet|biomass|boiler|co-?gen|power\s*plant|solvent|dyeing|bleaching|sizing|plywood|packaging",
    re.IGNORECASE,
)
WHOLESALE_CAT_KEEP_RE = re.compile(
    r"grocery|wholesal|rice|grain|dal|pulse|kirana|provision|supermarket|trading|commodity|seed|spice|oil|mill|merchant|provision|bazar|mart",
    re.IGNORECASE,
)
HOSTEL_CAT_KEEP_RE = re.compile(
    r"hostel|dormitory|pg|mess|cater|canteen|hotel|resort|choultry|mandapam|school|college|ashram|annadhanam|tiffin|lodge|dining",
    re.IGNORECASE,
)
RICE_INDUSTRIAL_TIERS = {
    "Tier 5: Brick Kilns, Fly Ash Bricks & AAC Block Plants",
    "Tier 4: Kraft Paper & Duplex Board Mills",
    "Tier 2: Rice Husk Briquette & Biomass Pellet Plants",
    "Tier 1: Biomass Power & Co-Gen Plants",
    "Tier 6: Textile Dyeing, Bleaching & Sizing Boilers",
}

SELLBIRD_TEMPLATES = {
    "camp_onsfc_rice_husk_destination_buyers": (
        "Daily bulk Rice Husk and biomass fuel loads from South India mills",
        "Namaskaram. ONSFC Logistics Desk aggregates daily dry Rice Husk and 90mm biomass briquettes directly from contracted paddy mills in AP, Karnataka, and Telangana. Steady factory gate delivery for brick kilns, AAC blocks, paper mills, and boilers with GST billing. Reply if you need current FOR tonnage pricing."
    ),
    "camp_onsfc_div1_group_b_hostels_hotels": (
        "Clean Aged Sona Masoori and Toor Dal direct from Gooty farmers",
        "Namaskaram. ONSFC supplies hostels, college messes, hotels, and caterers across Andhra Pradesh and Karnataka directly from our Gooty NH 44 pneumatic cleaning hub. We dispatch 12 month Aged Sona Masoori with high cooking yield, Unpolished Toor Dal, and Groundnut Oil below mandi middleman rates. Reply if you would like a 25kg trial lot or today wholesale rate list."
    ),
    "camp_onsfc_div1_group_a_wholesalers": (
        "Direct farm Sona Masoori Rice and Toor Dal lots from Gooty",
        "Namaskaram. ONSFC aggregates 12 month Aged Sona Masoori Rice, Sortex Toor Dal, Bengal Gram, and Groundnut Kernels directly from 5,000 Gooty Mandal dryland farmers. All bags are machine cleaned under 8.5 percent moisture with GST billing. Reply if you want a 25kg trial bag or today wholesale EXW Gooty rate."
    ),
}


def get_logged_phones(db_path: Path | None = None) -> set[str]:
    """Return phones already delivered or confirmed non-WhatsApp; keep 'failed' retryable."""
    target_db = db_path or swe.DEFAULT_DB
    with contextlib.closing(sqlite3.connect(str(target_db))) as conn:
        rows = conn.execute(
            "SELECT phone_e164 FROM whatsapp_dispatch_log WHERE status IN ('sent', 'no_whatsapp')"
        ).fetchall()
    return {r[0] for r in rows}


def select_verified_whatsapp_slice(
    client: swe.EvolutionClient,
    rows: List[Dict[str, str]],
    target_count: int,
    already_used: set[str],
    segment_label: str,
) -> List[Dict[str, str]]:
    """Filter candidates through live Evolution check_whatsapp_numbers until target_count active numbers are found."""
    selected: List[Dict[str, str]] = []
    ledger = swe.DispatchLedger(swe.DEFAULT_DB)
    pool = [r for r in rows if r["phone_e164"] not in already_used]
    idx = 0
    while len(selected) < target_count and idx < len(pool):
        batch = pool[idx : idx + 25]
        idx += 25
        wa_map = client.check_whatsapp_numbers("onsfc-gooty", [b["phone_e164"] for b in batch])
        for b in batch:
            ph = b["phone_e164"]
            if ph in already_used:
                continue
            already_used.add(ph)
            if wa_map.get(ph, False):
                b_out = dict(b)
                b_out["day2_segment"] = segment_label
                selected.append(b_out)
                if len(selected) >= target_count:
                    break
            else:
                ledger.record(
                    ph,
                    f"day2-precheck-{segment_label}",
                    b["title"],
                    b["message"],
                    "onsfc-gooty",
                    "no_whatsapp",
                    error_text="Pre-check: not on WhatsApp",
                )
    return selected


def build_whatsapp_queue_and_callsheet() -> Dict[str, object]:
    key = swe.load_evolution_api_key()
    client = swe.EvolutionClient("http://127.0.0.1:8080", key)
    code, state, _ = client.connection_state("onsfc-gooty")
    if state != "open":
        raise RuntimeError(f"Evolution instance onsfc-gooty is not open: {code} {state}")

    used_phones = get_logged_phones()

    # Load Rice Husk Tier 5 (Brick/AAC) & Tier 4/2/1/6 (Paper/Briquette/Biomass) excluding craft brewpubs
    rh_df = pd.read_csv(LAUNCH_DIR / "ONSFC_Rice_Husk_Destination_Buyers_Mobile_Only.csv", dtype=str).fillna("")
    rh_df = rh_df[rh_df["husk_buyer_tier"].isin(RICE_INDUSTRIAL_TIERS)].copy()
    rh_df = rh_df[~(rh_df["title"] + " " + rh_df["category"]).str.contains(BREW_EXCLUDE_RE)].copy()

    def df_to_targets(sub_df: pd.DataFrame, msg_col: str, group_col: str) -> List[Dict[str, str]]:
        out = []
        seen_local = set()
        for _, r in sub_df.iterrows():
            ph = swe.normalize_indian_e164_digits(r.get("whatsapp_e164") or r.get("mobile_10_digit") or "")
            msg = str(r.get(msg_col) or "").strip()
            if not ph or not msg or ph in seen_local:
                continue
            seen_local.add(ph)
            out.append({
                "phone_e164": ph,
                "mobile_10_digit": ph[2:],
                "whatsapp_e164": "+" + ph,
                "title": str(r.get("title") or "").strip(),
                "category": str(r.get("category") or "").strip(),
                "tier_or_group": str(r.get(group_col) or "").strip(),
                "state_region": str(r.get("state_region") or "").strip(),
                "preferred_language": str(r.get("preferred_language") or "").strip(),
                "address": str(r.get("address") or "").strip(),
                "message": msg,
                "whatsapp_message_bilingual": msg,
                "cold_call_opener_local": str(r.get("cold_call_opener_local") or msg).strip(),
            })
        return out

    brick_aac_rows = df_to_targets(
        rh_df[rh_df["husk_buyer_tier"].str.startswith("Tier 5:")],
        "whatsapp_pitch_bilingual",
        "husk_buyer_tier",
    )
    paper_bio_rows = df_to_targets(
        rh_df[
            (~rh_df["husk_buyer_tier"].str.startswith("Tier 5:"))
            & (rh_df["title"] + " " + rh_df["category"]).str.contains(PAPER_BOILER_INCLUDE_RE)
        ],
        "whatsapp_pitch_bilingual",
        "husk_buyer_tier",
    )

    gb_df = pd.read_csv(LAUNCH_DIR / "ONSFC_Div1_GroupB_Hostels_Hotels_Caterers_Mobile_Only.csv", dtype=str).fillna("")
    gb_df = gb_df[
        gb_df["state_region"].isin(["Andhra Pradesh", "Karnataka"])
        & gb_df["category"].str.contains(HOSTEL_CAT_KEEP_RE)
        & (~(gb_df["title"] + " " + gb_df["category"]).str.contains(BREW_EXCLUDE_RE))
    ].copy()
    gb_ap_ka = df_to_targets(gb_df, "whatsapp_message_bilingual", "onsfc_buyer_group")

    ga_df = pd.read_csv(LAUNCH_DIR / "ONSFC_Div1_GroupA_Wholesalers_Kirana_Mobile_Only.csv", dtype=str).fillna("")
    ga_df = ga_df[
        ga_df["state_region"].isin(["Andhra Pradesh", "Karnataka"])
        & ga_df["category"].str.contains(WHOLESALE_CAT_KEEP_RE)
        & (~(ga_df["title"] + " " + ga_df["category"]).str.contains(BREW_EXCLUDE_RE))
    ].copy()
    ga_ap_ka = df_to_targets(ga_df, "whatsapp_message_bilingual", "onsfc_buyer_group")

    s_brick = select_verified_whatsapp_slice(client, brick_aac_rows, 30, used_phones, "Brick_Kilns_and_AAC_Blocks")
    s_paper = select_verified_whatsapp_slice(client, paper_bio_rows, 25, used_phones, "Paper_Mills_and_Briquette_Boilers")
    s_gb = select_verified_whatsapp_slice(client, gb_ap_ka, 20, used_phones, "AP_KA_Hostels_and_Hotels")
    s_ga = select_verified_whatsapp_slice(client, ga_ap_ka, 15, used_phones, "AP_KA_Rice_Dal_Wholesalers")

    all_q = s_brick + s_paper + s_gb + s_ga
    q_cols = [
        "day2_segment",
        "tier_or_group",
        "state_region",
        "preferred_language",
        "title",
        "category",
        "mobile_10_digit",
        "whatsapp_e164",
        "whatsapp_message_bilingual",
        "cold_call_opener_local",
        "address",
    ]
    with QUEUE_WA_CSV.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=q_cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(all_q)

    # Build 52-row Staff Priority Calling & Callback Sheet (2 urgent hot WhatsApp callbacks + 50 near-Gooty/4-State callers)
    call_rows: List[Dict[str, str]] = [
        {
            "priority": "P0_HOT_CALLBACK",
            "segment": "Paper Mill Buyer (Replied on WhatsApp Today)",
            "state_region": "Karnataka",
            "company_name": "Bluecat Paper",
            "mobile_10_digit": "9742583228",
            "call_number": "+91 9742583228",
            "suggested_offer": "Daily Dry Rice Husk / Kraft Biomass Loads",
            "local_call_script": "Namaskara sir! This is Rakesh / ONSFC following up on your Kannada WhatsApp reply for Bluecat Paper. What daily tonnage of dry Rice Husk / biomass do you need at your plant?",
            "address": "Karnataka",
        },
        {
            "priority": "P0_HOT_CALLBACK",
            "segment": "Hotel Buyer (Replied 'Sure' Today)",
            "state_region": "Andhra Pradesh",
            "company_name": "Hotel Kamat Dwarakanagar",
            "mobile_10_digit": "9988646999",
            "call_number": "+91 9988646999",
            "suggested_offer": "12-Mo Aged Sona Masoori BPT 5204 (50kg trial @ Rs 3,150)",
            "local_call_script": "Namaskaram sir! ONSFC Gooty Hub నుండి మాట్లాడుతున్నాము - మీరే 50kg సోనా మసూరి ట్రయల్ బ్యాగ్ & రకాలకు Sure అని మెసేజ్ చేశారు కదా, మొదటి ట్రయల్ లాట్ ఎప్పుడు డిస్పాచ్ చేయమంటారు?",
            "address": "Dwarakanagar, Visakhapatnam, Andhra Pradesh",
        },
    ]

    # Add 50 genuine Rayalaseema & Ballari-corridor priority callers BEFORE distant metros
    local_ga = ga_df
    local_gb = gb_df
    near_re = re.compile(r"gooty|anantapur|kurnool|nandyal|tadepatri|tadipatri|guntakal|adoni|ballari|bellary|hindupur|dharmavaram|kadiri|penukonda|raichur", re.IGNORECASE)

    for lbl, src_df, col_g, n_take in (
        ("P1_NEAR_GOOTY_WHOLESALER", local_ga[local_ga["address"].str.contains(near_re)], "onsfc_buyer_group", 20),
        ("P1_NEAR_GOOTY_HOSTEL_HOTEL", local_gb[local_gb["address"].str.contains(near_re)], "onsfc_buyer_group", 15),
        ("P1_BRICK_AAC_PAPER_MILL", rh_df, "husk_buyer_tier", 15),
    ):
        taken = 0
        seen_c = {r["mobile_10_digit"] for r in call_rows}
        for _, r in src_df.iterrows():
            if taken >= n_take:
                break
            m10 = str(r.get("mobile_10_digit") or "").strip()
            if not m10 or m10 in seen_c:
                continue
            seen_c.add(m10)
            call_rows.append({
                "priority": lbl,
                "segment": str(r.get(col_g) or ""),
                "state_region": str(r.get("state_region") or ""),
                "company_name": str(r.get("title") or ""),
                "mobile_10_digit": m10,
                "call_number": "+91 " + m10,
                "suggested_offer": str(r.get("suggested_hero_commodities") or r.get("suggested_sku_needed") or "Direct Farm Dry Staples / Rice Husk"),
                "local_call_script": str(r.get("cold_call_opener_local") or r.get("whatsapp_message_bilingual") or r.get("whatsapp_pitch_bilingual") or ""),
                "address": str(r.get("address") or ""),
            })
            taken += 1

    with CALL_SHEET_CSV.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(call_rows[0].keys()))
        w.writeheader()
        w.writerows(call_rows)

    return {
        "whatsapp_queue_csv": str(QUEUE_WA_CSV),
        "whatsapp_queue_total": len(all_q),
        "whatsapp_breakdown": {
            "Brick_Kilns_and_AAC_Blocks": len(s_brick),
            "Paper_Mills_and_Briquette_Boilers": len(s_paper),
            "AP_KA_Hostels_and_Hotels": len(s_gb),
            "AP_KA_Rice_Dal_Wholesalers": len(s_ga),
        },
        "call_sheet_csv": str(CALL_SHEET_CSV),
        "call_sheet_total": len(call_rows),
    }


async def stage_tomorrow_50_sellbird() -> Dict[str, object]:
    cfg = load_config()
    footer = "\n".join(compliance_footer_lines(cfg))
    sc = sqlite3.connect(str(SELLBIRD_DIR / "data" / "sellbird.db"))
    cur = sc.cursor()

    existing_emails = {r[0].lower() for r in cur.execute("SELECT to_email FROM outbox").fetchall()}
    # Clear any earlier un-sent future drafts if re-prepared cleanly
    cur.execute("DELETE FROM outbox WHERE status = 'approved' AND send_at >= ?", (SEND_AT_UTC_TOMORROW,))

    staged_breakdown: Dict[str, int] = {}
    staged_ids: List[str] = []
    now_iso = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None).isoformat()

    # Stage target mix: 20 Industrial Rice Husk Buyers (no brewpubs), 15 AP/KA Group B, 15 AP/KA Group A Wholesalers
    targets = [
        ("camp_onsfc_rice_husk_destination_buyers", 20, True),
        ("camp_onsfc_div1_group_b_hostels_hotels", 15, False),
        ("camp_onsfc_div1_group_a_wholesalers", 15, False),
    ]

    for cid, limit_n, industrial_only in targets:
        subj, body_base = SELLBIRD_TEMPLATES[cid]
        cur.execute(
            "UPDATE campaigns SET sequence_json = ? WHERE id = ?",
            (json.dumps([{"step": 1, "delay_days": 0, "subject": subj, "body": body_base}]), cid),
        )
        row = cur.execute("SELECT prospect_ids_json FROM campaigns WHERE id = ?", (cid,)).fetchone()
        pids = json.loads(row[0]) if row else []

        added = 0
        for pid in pids:
            if added >= limit_n:
                break
            prow = cur.execute(
                "SELECT email, email_status, company, industry, personalization_notes, status FROM prospects WHERE id = ?",
                (pid,),
            ).fetchone()
            if not prow:
                continue
            em, em_st, comp, ind, notes, p_st = prow
            if em_st != "verified" or p_st not in ("new", "queued") or em.lower() in existing_emails:
                continue
            if industrial_only and BREW_EXCLUDE_RE.search(f"{comp} {ind} {notes}"):
                continue
            if cid.startswith("camp_onsfc_div1_") and not any(st in str(notes) for st in ("Andhra Pradesh", "Karnataka")):
                continue

            sp = style_problems(subj, body_base, kind="cold", names=(), shape=False)
            if sp:
                continue
            oid = f"obx_{uuid.uuid4().hex[:12]}"
            cur.execute(
                """
                INSERT INTO outbox (
                    id, campaign_id, prospect_id, conversation_id, step, kind,
                    to_email, subject, body, status, send_at, provider, created_at, updated_at, approved_by
                ) VALUES (?, ?, ?, NULL, 1, 'sequence', ?, ?, ?, 'approved', ?, 'smtp', ?, ?, 'you')
                """,
                (oid, cid, pid, em, subj, body_base, SEND_AT_UTC_TOMORROW, now_iso, now_iso),
            )
            existing_emails.add(em.lower())
            staged_ids.append(oid)
            added += 1
        staged_breakdown[cid] = added

    sc.commit()
    sc.close()

    # Verify every staged draft passes strict pre_send_check
    st = StateManager()
    await st.init_db()
    passed = 0
    for oid in staged_ids:
        it = await st.get_outbox_item(oid)
        pros = await st.get_prospect(it["prospect_id"])
        full = it["body"] + "\n\n" + footer
        if not style_problems(it["subject"], it["body"], kind="cold", names=(), shape=False) and pre_send_check(
            it["to_email"], it["subject"], full, prospect=pros, allow_risky=False, kind="sequence",
            postal_address=compliance_of(cfg).postal_address, do_not_contact=live_do_not_contact(cfg),
        ):
            passed += 1

    return {
        "sellbird_max_daily_sends": cfg.channels.email.max_daily_sends,
        "sellbird_staged_for_2026_12_18_0930_IST": len(staged_ids),
        "sellbird_gate_passed": passed,
        "sellbird_breakdown": staged_breakdown,
    }


async def run_live_emails() -> Dict[str, object]:
    cfg = load_config()
    env = load_env()
    st = StateManager()
    await st.init_db()
    brain = Brain(st, cfg.brain)
    sender = Sender(brain, st, cfg, env)
    before = await st.count_outbox_sent_today()
    for _ in range(10):
        cur_sent = await st.count_outbox_sent_today()
        if cur_sent >= cfg.channels.email.max_daily_sends:
            break
        await sender._drain_due()
        after_cycle = await st.count_outbox_sent_today()
        if after_cycle == cur_sent:
            break
    after = await st.count_outbox_sent_today()
    return {"emails_sent_today_total": after, "emails_sent_this_run": after - before, "daily_cap": cfg.channels.email.max_daily_sends}


def main() -> int:
    parser = argparse.ArgumentParser(description="ONSFC Day 2 9:30 AM IST Multi-Channel Launcher")
    parser.add_argument("--prepare", action="store_true", help="Prepare & verify tomorrow 9:30 AM WhatsApp + Sellbird + Call batches")
    parser.add_argument("--live", action="store_true", help="Execute live Day 2 WhatsApp + Sellbird email sends (default is dry-run)")
    args = parser.parse_args()

    if args.prepare:
        wa_res = build_whatsapp_queue_and_callsheet()
        sb_res = asyncio.run(stage_tomorrow_50_sellbird())
        print(json.dumps({"prepare": {**wa_res, **sb_res}}, indent=2))
        return 0

    key = swe.load_evolution_api_key()
    client = swe.EvolutionClient("http://127.0.0.1:8080", key)
    ledger = swe.DispatchLedger(swe.DEFAULT_DB)
    wa_summary = swe.dispatch_campaign(
        csv_path=QUEUE_WA_CSV,
        pack_label="day2-highmargin-930am",
        client=client,
        ledger=ledger,
        instance_name="onsfc-gooty",
        limit=100,
        live=args.live,
        check_whatsapp=False,  # already pre-verified cleanly during --prepare
        strict_dry=True,
        min_delay=8.0,
        max_delay=15.0,
    )
    if args.live:
        email_summary = asyncio.run(run_live_emails())
    else:
        email_summary = {"dry_run": "Ready in Sellbird outbox for 2026-12-18 09:30 AM IST"}
    print(json.dumps({"whatsapp": wa_summary, "sellbird_email": email_summary}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
