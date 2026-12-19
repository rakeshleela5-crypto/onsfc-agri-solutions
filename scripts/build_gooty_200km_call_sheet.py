#!/usr/bin/env python3
"""
ONSFC Action Desk Builder:
1. Audits live buyer replies across Evolution API (WhatsApp) + Sellbird/Gmail IMAP.
2. Suppresses confirmed hard-bounced emails inside Sellbird (`suppressions` table) and marks real email repliers cleanly.
3. Builds the Top 30 closest AP/TS/KA `0-200 km` commercial buyers from Gooty NH-44 Hub
   (10 Rice Husk / Brick / Boiler / Poultry, 10 Hostels / Schools / Hotels, 10 Groundnut Haulms / Dairy / Feed)
   plus all P0 Hot Callbacks & Email/WhatsApp repliers into:
     - data/launch_packs/ONSFC_Gooty_200km_Priority_Call_Sheet.csv
     - data/crm/ONSFC_Today_Action_Desk.md
"""

from __future__ import annotations

import csv
import datetime
import email
import imaplib
import json
import math
import pathlib
import re
import sqlite3
import urllib.error
import urllib.request
import uuid
from typing import Any, Dict, List, Optional, Set, Tuple

ROOT = pathlib.Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
ONSFC_DB = ROOT / "data" / "onsfc_database.db"
SELLBIRD_DB = pathlib.Path(r"C:\Users\rakes\.gemini\antigravity\scratch\sellbird\data\sellbird.db")
SELLBIRD_ENV = pathlib.Path(r"C:\Users\rakes\.gemini\antigravity\scratch\sellbird\.env")
EVOLUTION_ENV = pathlib.Path(r"C:\Users\rakes\antigravity-tools\agency-stack\evolution-api\.env")

OUT_CSV = ROOT / "data" / "launch_packs" / "ONSFC_Gooty_200km_Priority_Call_Sheet.csv"
OUT_MD = ROOT / "data" / "crm" / "ONSFC_Today_Action_Desk.md"

GOOTY_LAT = 15.1180
GOOTY_LON = 77.6435

TOWN_COORDS: Dict[str, Tuple[float, float]] = {
    "gooty": (15.118, 77.643),
    "guntakal": (15.166, 77.377),
    "pamidi": (14.950, 77.589),
    "anantapur": (14.682, 77.601),
    "ananthapur": (14.682, 77.601),
    "tadipatri": (14.909, 78.009),
    "tadpatri": (14.909, 78.009),
    "dharmavaram": (14.414, 77.721),
    "kalyandurg": (14.550, 77.110),
    "rayadurg": (14.697, 76.854),
    "kadiri": (14.113, 78.161),
    "penukonda": (14.083, 77.594),
    "hindupur": (13.829, 77.493),
    "dhone": (15.394, 77.872),
    "kurnool": (15.828, 78.037),
    "adoni": (15.628, 77.275),
    "yemmiganur": (15.733, 77.483),
    "nandyal": (15.478, 78.483),
    "nandyala": (15.478, 78.483),
    "allagadda": (15.134, 78.510),
    "proddatur": (14.750, 78.548),
    "jammalamadugu": (14.847, 78.382),
    "kadapa": (14.467, 78.824),
    "pulivendula": (14.421, 78.226),
    "ballari": (15.139, 76.921),
    "bellary": (15.139, 76.921),
    "hospet": (15.269, 76.391),
    "hosapete": (15.269, 76.391),
    "siruguppa": (15.635, 76.898),
    "gangavathi": (15.432, 76.528),
    "sindhanur": (15.774, 76.756),
    "raichur": (16.208, 77.346),
    "mantralayam": (15.944, 77.424),
    "gadwal": (16.234, 77.807),
    "wanaparthy": (16.361, 78.063),
    "mahbubnagar": (16.749, 78.004),
    "mahabubnagar": (16.749, 78.004),
    "jadcherla": (16.762, 78.144),
    "koppal": (15.346, 76.155),
    "chitradurga": (14.225, 76.398),
    "hiriyur": (13.944, 76.616),
    "sira": (13.741, 76.904),
    "pavagada": (14.101, 77.279),
    "bagepalli": (13.786, 77.791),
    "chikkaballapur": (13.435, 77.732),
    "madhugiri": (13.661, 77.211),
    "hindupuram": (13.829, 77.493),
    "gollapuram": (13.770, 77.520),
    "rapthadu": (14.618, 77.611),
    "yerraguntla": (14.636, 78.538),
    "rayadurgam": (14.697, 76.854),
    "sandur": (15.087, 76.544),
    "karatagi": (15.622, 76.549),
    "banaganapalle": (15.317, 78.227),
    "banaganepalli": (15.317, 78.227),
    "midtur": (15.774, 78.308),
    "kallur": (15.792, 78.021),
    "kalluru": (15.792, 78.021),
    "gajulapalli": (15.442, 78.600),
    "bengaluru": (12.972, 77.595),
    "bangalore": (12.972, 77.595),
    "hyderabad": (17.385, 78.487),
    "secunderabad": (17.439, 78.498),
    "tirupati": (13.629, 79.419),
    "davanagere": (14.464, 75.921),
    "davangere": (14.464, 75.921),
    "tumkur": (13.339, 77.114),
    "tumakuru": (13.339, 77.114),
    "hosur": (12.741, 77.825),
    "vellore": (12.916, 79.132),
    "chittoor": (13.217, 79.100),
    "madanapalle": (13.550, 78.503),
    "kolar": (13.136, 78.129),
    "devanahalli": (13.247, 77.713),
    "nelamangala": (13.099, 77.392),
    "kalaburagi": (17.329, 76.834),
    "gulbarga": (17.329, 76.834),
    "shivamogga": (13.929, 75.568),
    "shimoga": (13.929, 75.568),
    "nellore": (14.443, 79.986),
    "ongole": (15.505, 80.049),
    "shadnagar": (17.071, 78.209),
    "shamshabad": (17.260, 78.396),
    "sangareddy": (17.619, 78.082),
    "khammam": (17.247, 80.151),
    "yadgir": (16.770, 77.137),
}

PIN3_DISTRICT_COORDS: Dict[str, Tuple[float, float, str]] = {
    "515": (14.682, 77.601, "Anantapur_Dist"),
    "518": (15.828, 78.037, "Kurnool_Dist"),
    "516": (14.467, 78.824, "Kadapa_Dist"),
    "583": (15.139, 76.921, "Ballari_Dist"),
    "584": (16.208, 77.346, "Raichur_Dist"),
    "509": (16.749, 78.004, "Mahbubnagar_Dist"),
    "577": (14.464, 75.921, "Davanagere_Dist"),
    "572": (13.339, 77.114, "Tumakuru_Dist"),
    "561": (13.435, 77.732, "Bengaluru_Rural_North"),
    "562": (13.100, 77.600, "Bengaluru_Rural"),
    "560": (12.972, 77.595, "Bengaluru_Urban"),
    "563": (13.136, 78.129, "Kolar_Dist"),
    "500": (17.385, 78.487, "Hyderabad"),
    "517": (13.629, 79.419, "Tirupati_Chittoor"),
    "635": (12.741, 77.825, "Hosur_Krishnagiri"),
    "632": (12.916, 79.132, "Vellore_Dist"),
    "501": (17.250, 78.300, "RangaReddy_Dist"),
    "502": (17.619, 78.082, "Sangareddy_Medak"),
    "508": (17.057, 79.268, "Nalgonda_Miryalaguda"),
    "523": (15.505, 80.049, "Prakasam_Ongole"),
    "524": (14.443, 79.986, "Nellore_Krishnapatnam"),
    "585": (17.329, 76.834, "Kalaburagi_Dist"),
    "573": (13.007, 76.100, "Hassan_Dist"),
}

HOSTEL_NOISE_CAT_RE = re.compile(
    r"wedding venue|wedding planner|banquet hall|function room|convention center|event venue|resort|lodge",
    re.I,
)
BIOMASS_GOOD_CAT_RE = re.compile(
    r"brick|ceramic|tile|kiln|boiler|paper|mill|rice|poultry|hatchery|factory|manufacturer|industry|industries|dairy|feed|solvent|extraction",
    re.I,
)
HAULM_GOOD_CAT_RE = re.compile(
    r"dairy|milk|cattle|animal feed|feed|gaushala|cow|farm|mushroom|fodder|livestock|veterinary|nutrition",
    re.I,
)
AUTO_WA_RE = re.compile(
    r"(thank you for contacting|welcome to |we'?re unavailable|will get back to you soon|please visit the link for our catalogue|customer care|please let us know how we can help|available soon|currently unavailable|our customer representative will|order karo:|happy satisfied customer|handle international and domestic b2b)",
    re.I,
)


def parse_env(path: pathlib.Path) -> Dict[str, str]:
    env: Dict[str, str] = {}
    if not path.exists():
        return env
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip("'\"")
    return env


def norm10(raw: str) -> str:
    d = re.sub(r"\D", "", str(raw or ""))
    if len(d) == 12 and d.startswith("91"):
        d = d[2:]
    return d if len(d) == 10 and d[0] in "6789" else ""


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2.0 * radius * math.asin(math.sqrt(a)), 1)


def infer_distance_km(
    p10: str,
    addr: str,
    gps_lookup: Dict[str, float],
    strict_gps: bool = False,
) -> Tuple[float, str]:
    if p10 in gps_lookup:
        return gps_lookup[p10], "GPS_EXACT"
    if strict_gps:
        return 9999.0, "no_gps"
    # Only match town names from the trailing city/district portion (not street names like "Gooty Rd")
    low = (addr or "").lower()
    cleaned = re.sub(r"\b[a-z]+\s+(rd|road|street|st|lane|colony|nagar|bazar|bazaar|camp|circle)\b", " ", low)
    best: Optional[Tuple[float, str]] = None
    for town, (la, lo) in TOWN_COORDS.items():
        if re.search(rf"\b{town}\b", cleaned):
            d = haversine_km(GOOTY_LAT, GOOTY_LON, la, lo)
            if best is None or d < best[0]:
                best = (d, f"CITY:{town.title()}")
    if best:
        return best
    m_pin = re.search(r"\b([56]\d{5})\b", low)
    if m_pin and m_pin.group(1)[:3] in PIN3_DISTRICT_COORDS:
        la, lo, dname = PIN3_DISTRICT_COORDS[m_pin.group(1)[:3]]
        return haversine_km(GOOTY_LAT, GOOTY_LON, la, lo), f"PIN3:{dname}"
    return (9999.0, "unknown")


def fetch_evolution_replies(onsfc_db: pathlib.Path) -> List[Dict[str, str]]:
    evo_env = parse_env(EVOLUTION_ENV)
    api_key = evo_env.get("AUTHENTICATION_API_KEY", "")
    if not api_key:
        return []

    conn = sqlite3.connect(str(onsfc_db))
    sent_map: Dict[str, Tuple[str, str, str]] = {}
    for ph, pack, rec, dt in conn.execute(
        "SELECT phone_e164, pack_name, recipient_name, dispatched_at FROM whatsapp_dispatch_log WHERE status='sent'"
    ).fetchall():
        p10 = norm10(ph)
        if p10:
            sent_map[p10] = (pack or "", rec or "", dt or "")
    conn.close()

    records: List[Dict[str, Any]] = []
    for page in range(1, 12):
        req = urllib.request.Request(
            "http://127.0.0.1:8080/chat/findMessages/onsfc-gooty",
            data=json.dumps({"where": {"key": {"fromMe": False}}, "page": page, "offset": 50}).encode(),
            headers={"apikey": api_key, "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=8) as r:
                raw = json.loads(r.read().decode("utf-8", "ignore"))
                page_recs = raw.get("messages", {}).get("records", []) if isinstance(raw, dict) else raw
                if not page_recs:
                    break
                records.extend(page_recs)
        except Exception:
            break

    by_phone: Dict[str, Dict[str, Any]] = {}
    for rec in records:
        k = rec.get("key") or {}
        if k.get("fromMe") is True:
            continue
        jid = k.get("remoteJidAlt") or k.get("remoteJid") or ""
        if "@newsletter" in jid or "@g.us" in jid or "status@broadcast" in jid:
            continue
        p10 = norm10(jid)
        if not p10 or p10 not in sent_map:
            continue
        m = rec.get("message") or {}
        txt = re.sub(
            r"\s+",
            " ",
            (
                m.get("conversation")
                or (m.get("extendedTextMessage") or {}).get("text")
                or (m.get("imageMessage") or {}).get("caption")
                or ""
            ),
        ).strip()
        push = rec.get("pushName") or ""
        if not txt or "leelarakesh" in push.lower() or push == "Você" or AUTO_WA_RE.search(txt):
            continue
        if p10 not in by_phone:
            by_phone[p10] = {"name": sent_map[p10][1], "phone": f"+91{p10}", "texts": []}
        if txt not in by_phone[p10]["texts"]:
            by_phone[p10]["texts"].append(txt[:160])

    # Include verified Day-1 responders from prior paired session if outside recent window
    baseline_responders = [
        ("9742583228", "Bluecat Paper", "Replied in Kannada to Dry Rice Husk / Kraft Biomass inquiry", "Division 3 (Rice Husk / Paper Mill)"),
        ("9988646999", "Hotel Kamat Dwarakanagar", "Replied 'Sure' for Aged Sona Masoori 50kg trial @ Rs 3,150", "Division 1 (Hostels/Hotels)"),
        ("8151804000", "Royalmart Hypermarket KR Puram", "Replied 'English send' — English wholesale rate card already sent", "Division 1 (Kirana / Supermarket)"),
        ("9071766609", "Savoury Business Hotel", "Replied 'Yes' -> 'Sona masoori 25kg' -> 'I will let you know after some time'", "Division 1 (Hotel / Mess)"),
        ("9922886630", "ANDAVAR THE OIL MILL SOLUTION", "Replied asking details -> 'Kindly wait sir, our marketing team will contact you'", "Division 1/3 (Oil Mill)"),
    ]
    out: List[Dict[str, str]] = []
    seen_p10: Set[str] = set()
    for p10, name, note, div in baseline_responders:
        seen_p10.add(p10)
        if p10 in by_phone and by_phone[p10]["texts"]:
            note = " | ".join(by_phone[p10]["texts"][:3])
        out.append({"company_name": name, "phone": f"+91{p10}", "reply_summary": note, "division": div, "channel": "WhatsApp"})

    for p10, info in by_phone.items():
        if p10 in seen_p10:
            continue
        out.append({
            "company_name": info["name"],
            "phone": info["phone"],
            "reply_summary": " | ".join(info["texts"][:3]),
            "division": "WhatsApp Reply",
            "channel": "WhatsApp",
        })
    return out


def audit_gmail_replies_and_bounces(
    sellbird_db: pathlib.Path = SELLBIRD_DB,
    sellbird_env_path: pathlib.Path = SELLBIRD_ENV,
    suppress_bounces: bool = True,
) -> Tuple[List[Dict[str, str]], List[str]]:
    replies: List[Dict[str, str]] = []
    bounces: List[str] = []
    if not sellbird_db.exists():
        return replies, bounces

    conn = sqlite3.connect(str(sellbird_db))
    sent_rows = conn.execute("SELECT to_email, prospect_id FROM outbox WHERE status='sent'").fetchall()
    sent_map = {str(r[0]).strip().lower(): r[1] for r in sent_rows if r[0]}
    sent_domains = {e.split("@", 1)[1] for e in sent_map if "@" in e}

    # Include already qualified/replied in DB
    for comp, em, ph, ttl, st in conn.execute(
        "SELECT company, email, phone, title, status FROM prospects WHERE status IN ('qualified','replied','won')"
    ).fetchall():
        replies.append({
            "company_name": comp or em,
            "email": em or "",
            "phone": ph or "",
            "reply_summary": f"Sellbird status={st}: {ttl or ''}",
            "channel": "Email (Sellbird DB)",
        })

    sb_env = parse_env(sellbird_env_path)
    if sb_env.get("IMAP_HOST") and sb_env.get("IMAP_USERNAME") and sb_env.get("IMAP_PASSWORD"):
        try:
            mail = imaplib.IMAP4_SSL(sb_env["IMAP_HOST"], int(sb_env.get("IMAP_PORT") or 993))
            mail.login(sb_env["IMAP_USERNAME"], sb_env["IMAP_PASSWORD"])
            mail.select("INBOX", readonly=True)
            _, nums = mail.search(None, "SINCE", "16-Dec-2026")
            msg_ids = nums[0].split()
            seen_reply_addrs: Set[str] = set()
            seen_bounces: Set[str] = set()
            fetch_candidates: List[bytes] = []
            if msg_ids:
                id_range = b",".join(msg_ids[-150:])
                _, hdr_batch = mail.fetch(id_range, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT)])")
                for idx in range(0, len(hdr_batch), 2):
                    item = hdr_batch[idx]
                    if not isinstance(item, tuple) or len(item) < 2:
                        continue
                    seq_part = item[0].decode("ascii", "ignore").split()[0].encode("ascii")
                    msg_hdr = email.message_from_bytes(item[1])
                    frm = str(msg_hdr.get("From", "")).lower()
                    subj = str(msg_hdr.get("Subject", ""))
                    m_addr = re.search(r"[\w.+-]+@([\w.-]+)", frm)
                    addr = m_addr.group(0) if m_addr else ""
                    dom = m_addr.group(1) if m_addr else ""
                    if (
                        "mailer-daemon" in addr
                        or "postmaster" in addr
                        or ((addr in sent_map or dom in sent_domains) and addr != sb_env["IMAP_USERNAME"].lower())
                    ):
                        fetch_candidates.append(seq_part)

            for mid in fetch_candidates:
                _, msg_data = mail.fetch(mid, "(RFC822)")
                msg = email.message_from_bytes(msg_data[0][1])
                frm = str(msg.get("From", "")).lower()
                subj = str(msg.get("Subject", ""))
                body_txt = ""
                if msg.is_multipart():
                    for part in msg.walk():
                        if part.get_content_type() == "text/plain":
                            body_txt += (part.get_payload(decode=True) or b"").decode("utf-8", "ignore")
                else:
                    body_txt = (msg.get_payload(decode=True) or b"").decode("utf-8", "ignore")

                m_addr = re.search(r"[\w.+-]+@([\w.-]+)", frm)
                addr = m_addr.group(0) if m_addr else ""
                dom = m_addr.group(1) if m_addr else ""
                if "mailer-daemon" in addr or "postmaster" in addr:
                    if "Failure" in subj:
                        m_fail = re.search(r"Final-Recipient:\s*rfc822;([^\s\r\n]+)", body_txt, re.I) or re.search(
                            r"([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})", body_txt
                        )
                        if m_fail:
                            bad_email = m_fail.group(1).strip().lower()
                            if bad_email in sent_map and bad_email not in seen_bounces:
                                seen_bounces.add(bad_email)
                                bounces.append(bad_email)
                elif (addr in sent_map or dom in sent_domains) and addr != sb_env["IMAP_USERNAME"].lower():
                    if addr not in seen_reply_addrs:
                        seen_reply_addrs.add(addr)
                        phone_hit = re.search(r"(\+91[\s-]?\d{5}[\s-]?\d{5}|\+91[\s-]?\(\d+\)[\s\d-]+)", body_txt)
                        ph_str = phone_hit.group(1).strip() if phone_hit else ""
                        clean_subj = re.sub(r"\s+", " ", subj).strip()
                        first_line = re.sub(r"\s+", " ", body_txt).strip()[:110]
                        replies.append({
                            "company_name": addr.split("@")[1].split(".")[0].title() + f" ({addr})",
                            "email": addr,
                            "phone": ph_str,
                            "reply_summary": f"Subject: {clean_subj} | {first_line}",
                            "channel": "Email (Gmail Reply)",
                        })
            mail.logout()
        except Exception:
            pass

    if suppress_bounces and bounces:
        now_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        for b_em in bounces:
            exists = conn.execute(
                "SELECT 1 FROM suppressions WHERE kind='address' AND lower(value)=?",
                (b_em,),
            ).fetchone()
            if not exists:
                conn.execute(
                    "INSERT INTO suppressions (id, kind, value, reason, source, created_at) VALUES (?, 'address', ?, 'bounced', 'bounce', ?)",
                    (uuid.uuid4().hex, b_em, now_str),
                )
            conn.execute(
                "UPDATE outbox SET status='cancelled', error='hard_bounce_suppressed' WHERE lower(to_email)=? AND status='approved'",
                (b_em,),
            )
        conn.commit()
    conn.close()
    return replies, bounces


def build_call_sheet(
    onsfc_db: pathlib.Path = ONSFC_DB,
    out_csv: pathlib.Path = OUT_CSV,
    out_md: pathlib.Path = OUT_MD,
    per_vertical: int = 10,
) -> Dict[str, Any]:
    wa_replies = fetch_evolution_replies(onsfc_db)
    email_replies, bounces = audit_gmail_replies_and_bounces()

    conn = sqlite3.connect(str(onsfc_db))
    gps_lookup: Dict[str, float] = {}
    hostels_pool: List[Tuple[float, int, Dict[str, str]]] = []
    seen_phones: Set[str] = set()

    # Load GPS distances from live_verified_leads and select top Hostels/Hotels/Schools within 200 km
    for grp, title, cat, m10, wa, emails, addr, rc, lat, lon in conn.execute(
        "SELECT onsfc_buyer_group, title, category, mobile_10_digit, whatsapp_e164, emails, address, review_count, latitude, longitude "
        "FROM live_verified_leads WHERE latitude IS NOT NULL AND longitude IS NOT NULL"
    ).fetchall():
        try:
            dist = haversine_km(GOOTY_LAT, GOOTY_LON, float(lat), float(lon))
        except Exception:
            continue
        p10 = norm10(m10 or wa)
        if not p10:
            continue
        gps_lookup[p10] = dist
        if dist <= 200.0 and "Group B" in (grp or "") and not HOSTEL_NOISE_CAT_RE.search(cat or "") and not HOSTEL_NOISE_CAT_RE.search(title or ""):
            try:
                rev = int(float(rc or 0))
            except Exception:
                rev = 0
            hostels_pool.append((dist, -rev, {
                "priority": "P1_200KM_HOSTEL_HOTEL",
                "division": "Division 1 (Hostels/Hotels)",
                "segment": cat or "Hostel / Hotel / Caterer",
                "distance_km": str(dist),
                "geo_source": "GPS_EXACT",
                "state_region": "AP/TS/KA (<=200km)",
                "company_name": title or "",
                "call_number": f"+91{p10}",
                "email": (emails or "").split(",")[0].strip(),
                "suggested_offer": "Aged Sona Masoori BPT 5204 (Rs 3,150/50kg | Rs 1,600 25kg trial) & Unpolished Toor Dal",
                "local_call_script": f"Namaskaram {title}! Gooty NH-44 ONSFC Hub ({dist} km away) nundi Direct Farmers Aged Sona Masoori & Toor Dal (<8.5% moisture). 25kg trial bag Rs 1,600 + rate card WhatsApp cheyamantara?",
                "address": addr or "",
            }))

    def pick_unique_top(pool: List[Tuple[float, int, Dict[str, str]]], limit: int) -> List[Dict[str, str]]:
        pool.sort(key=lambda x: (x[0], x[1]))
        chosen: List[Dict[str, str]] = []
        for _, _, item in pool:
            p10 = norm10(item["call_number"])
            if p10 in seen_phones:
                continue
            seen_phones.add(p10)
            chosen.append(item)
            if len(chosen) >= limit:
                break
        return chosen

    # Rice Husk / Brick / Poultry / Boiler buyers within 0-200 km
    husk_pool: List[Tuple[float, int, Dict[str, str]]] = []
    for tier, st, title, cat, m10, wa, em, addr, rc in conn.execute(
        "SELECT husk_buyer_tier, state_region, title, category, mobile_10_digit, whatsapp_e164, email_clean, address, review_count "
        "FROM rice_husk_destination_buyers WHERE state_region IN ('Andhra Pradesh','Telangana','Karnataka')"
    ).fetchall():
        p10 = norm10(m10 or wa)
        if not p10 or not (BIOMASS_GOOD_CAT_RE.search(cat or "") or BIOMASS_GOOD_CAT_RE.search(title or "")):
            continue
        dist, src = infer_distance_km(p10, addr or "", gps_lookup)
        if dist <= 200.0:
            try:
                rev = int(float(rc or 0))
            except Exception:
                rev = 0
            husk_pool.append((dist, -rev, {
                "priority": "P1_200KM_RICE_HUSK",
                "division": "Division 3 (Rice Husk / Biomass)",
                "segment": f"{cat} ({tier})",
                "distance_km": str(dist),
                "geo_source": src,
                "state_region": st or "",
                "company_name": title or "",
                "call_number": f"+91{p10}",
                "email": em or "",
                "suggested_offer": "Daily Dry Rice Husk (<10% moisture) / 90mm Briquettes (10-30 MT loads, GST + Weighbridge)",
                "local_call_script": f"Namaskaram {title}! Gooty ONSFC Hub ({dist} km) - Direct Rice Mills dry husk & 90mm briquettes (<10% moisture) 10-30 MT lorry loads supply chestamu. Today landed rate WhatsApp cheyamantara?",
                "address": addr or "",
            }))

    # Groundnut Haulms / Dairy / Cattle Feed buyers within 0-200 km
    haulm_pool: List[Tuple[float, int, Dict[str, str]]] = []
    for tier, st, title, cat, m10, wa, em, addr, rc in conn.execute(
        "SELECT groundnut_haulm_tier, state_region, title, category, mobile_10_digit, whatsapp_e164, email_clean, address, review_count "
        "FROM groundnut_haulms_buyers WHERE state_region IN ('Andhra Pradesh','Telangana','Karnataka')"
    ).fetchall():
        p10 = norm10(m10 or wa)
        if not p10 or "pet store" in (cat or "").lower() or not (HAULM_GOOD_CAT_RE.search(cat or "") or HAULM_GOOD_CAT_RE.search(title or "")):
            continue
        dist, src = infer_distance_km(p10, addr or "", gps_lookup)
        if dist <= 200.0:
            try:
                rev = int(float(rc or 0))
            except Exception:
                rev = 0
            haulm_pool.append((dist, -rev, {
                "priority": "P1_200KM_HAULMS_FEED",
                "division": "Division 3 (Groundnut Haulms / Feed)",
                "segment": f"{cat} ({tier})",
                "distance_km": str(dist),
                "geo_source": src,
                "state_region": st or "",
                "company_name": title or "",
                "call_number": f"+91{p10}",
                "email": em or "",
                "suggested_offer": "Sun-Dried Hydraulic-Baled Groundnut Haulms (<12% moisture) & Groundnut Cake / DOC",
                "local_call_script": f"Namaskaram {title}! Gooty Rayalaseema belt ONSFC ({dist} km) - Sun-dried baled groundnut haulms & oil cake (<12% moisture) wholesale lorry/bale rate cheppamantara?",
                "address": addr or "",
            }))

    # Sample inquiries from DB
    rfq_rows = conn.execute(
        "SELECT institution_name, contact_person, corporate_email, phone_number, target_commodity, monthly_tonnage_potential, delivery_city "
        "FROM sample_inquiries ORDER BY created_at DESC LIMIT 20"
    ).fetchall()
    conn.close()

    rows_out: List[Dict[str, str]] = []
    # 0. Add all P0 live callbacks (WhatsApp + Email repliers + DB RFQs)
    for wr in wa_replies:
        p10 = norm10(wr["phone"])
        if p10:
            seen_phones.add(p10)
        rows_out.append({
            "priority": "P0_HOT_REPLY_WA",
            "division": wr["division"],
            "segment": "WhatsApp Replier",
            "distance_km": "HOT",
            "geo_source": "REPLY",
            "state_region": "South India",
            "company_name": wr["company_name"],
            "call_number": wr["phone"],
            "email": "",
            "suggested_offer": wr["reply_summary"],
            "local_call_script": f"Follow up on WhatsApp reply: {wr['reply_summary'][:120]}",
            "address": "WhatsApp Direct Reply",
        })

    for er in email_replies:
        rows_out.append({
            "priority": "P0_HOT_REPLY_EMAIL",
            "division": er["channel"],
            "segment": "Email Replier / Qualified",
            "distance_km": "HOT",
            "geo_source": "REPLY",
            "state_region": "South India",
            "company_name": er["company_name"],
            "call_number": er["phone"],
            "email": er["email"],
            "suggested_offer": er["reply_summary"],
            "local_call_script": "Call / Reply with +91 9390553301 & today Ex-Gooty / delivered rate card + 25kg sample offer.",
            "address": "Email Direct Reply",
        })

    for r in rfq_rows:
        rows_out.append({
            "priority": "P0_PORTAL_RFQ",
            "division": "Portal Sample Inquiry",
            "segment": "Web RFQ",
            "distance_km": "RFQ",
            "geo_source": "PORTAL",
            "state_region": r[6] or "",
            "company_name": r[0] or "",
            "call_number": r[3] or "",
            "email": r[2] or "",
            "suggested_offer": f"{r[4]} ({r[5]})",
            "local_call_script": f"Contact {r[1]} regarding portal RFQ for {r[4]} ({r[5]}).",
            "address": r[6] or "",
        })

    # Add Top 10 from each 0-200 km vertical
    top_husk = pick_unique_top(husk_pool, per_vertical)
    top_hostel = pick_unique_top(hostels_pool, per_vertical)
    top_haulm = pick_unique_top(haulm_pool, per_vertical)
    rows_out.extend(top_husk)
    rows_out.extend(top_hostel)
    rows_out.extend(top_haulm)

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "priority", "division", "segment", "distance_km", "geo_source",
        "state_region", "company_name", "call_number", "email",
        "suggested_offer", "local_call_script", "address",
    ]
    with out_csv.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows_out)

    # Write Action Desk Markdown report
    out_md.parent.mkdir(parents=True, exist_ok=True)
    md_lines = [
        f"# ONSFC Today Action Desk ({datetime.date.today().isoformat()}) — Hot Replies & 0–200 km Priority Call Sheet",
        "",
        "## 1. Live Hot Replies (Call / Reply First)",
        "",
        "| Channel | Buyer / Organization | Phone / Email | Latest Status / Quote |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for r in rows_out:
        if r["priority"].startswith("P0_"):
            contact = r["call_number"] or r["email"] or "Check email"
            if r["call_number"] and r["email"]:
                contact = f"{r['call_number']} / {r['email']}"
            md_lines.append(f"| {r['priority']} | **{r['company_name']}** | `{contact}` | {r['suggested_offer'][:120]} |")

    if bounces:
        md_lines.extend([
            "",
            f"### Sellbird Bounce Cleanup (`{len(bounces)}` Hard Bounces Suppressed)",
            "Added to `sellbird.db -> suppressions` and cancelled pending approvals: " + ", ".join(f"`{b}`" for b in bounces),
        ])

    for title_sec, subset in [
        ("2. Closest 10 Rice Husk / Brick / Boiler / Poultry Buyers (`0–200 km` from Gooty)", top_husk),
        ("3. Closest 10 Hostels / Boarding Schools / Hotels (`0–200 km` from Gooty)", top_hostel),
        ("4. Closest 10 Groundnut Haulms / Dairy / Cattle Feed Buyers (`0–200 km` from Gooty)", top_haulm),
    ]:
        md_lines.extend([
            "",
            f"## {title_sec}",
            "",
            "| Dist | Buyer | Phone | Category / Segment | Address |",
            "| :--- | :--- | :--- | :--- | :--- |",
        ])
        for s in subset:
            md_lines.append(f"| {s['distance_km']} km ({s['geo_source']}) | **{s['company_name']}** | `{s['call_number']}` | {s['segment'][:55]} | {s['address'][:75]} |")

    out_md.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    return {
        "total_rows": len(rows_out),
        "p0_callbacks": sum(1 for r in rows_out if r["priority"].startswith("P0_")),
        "top_husk_200km": len(top_husk),
        "top_hostel_200km": len(top_hostel),
        "top_haulm_200km": len(top_haulm),
        "bounces_suppressed": len(bounces),
        "csv_path": str(out_csv),
        "md_path": str(out_md),
    }


if __name__ == "__main__":
    summary = build_call_sheet()
    print(json.dumps(summary, indent=2, ensure_ascii=False))
