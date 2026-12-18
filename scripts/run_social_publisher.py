#!/usr/bin/env python3
"""
ONSFC Automated 6-Platform + Meta/Google Ads Content Engine, Quick-Post Board & Web Feed Publisher.

Zero-cost AI/deterministic drafting across:
  - 6 Social Channels: Instagram, LinkedIn, YouTube (45s Shorts & 68s Standard), Threads, Reddit, X
  - Paid/Organic Ad Copy Specs: Meta Ads (Primary/Headline/Description/Audiences) & Google Ads (30c/90c)
  - Alternative B: Interactive 1-Click Copy & Post Launch Board (`quick_post_board.html`)
  - Alternative A: Public JSON + RSS Trade Updates Feed (`web/public/social-updates.json`, `web/public/rss.xml`)
"""

from __future__ import annotations

import argparse
import datetime
import html
import json
import os
import re
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
SOCIAL_DIR = ROOT / "data" / "social"
WEB_PUBLIC_DIR = ROOT / "web" / "public"
POSTIZ_ENV = Path(r"C:\Users\rakes\antigravity-tools\agency-stack\postiz\.env")
PORTAL_URL = "https://onsfc-agri-solutions.rakeshleela5.workers.dev"
WHATSAPP_NUM = "+91 9390553301"

DIVISION_TRACKS: List[Dict[str, Any]] = [
    {
        "track_id": "div1_staples",
        "division": "Division 1 - Core 4-State Agri & Institutional Food (231,285 buyers)",
        "headline": "Farm-Direct 12-Month Aged Sona Masoori Rice, Unpolished Toor Dal & Bold Groundnut Kernels from Gooty",
        "proof_points": (
            "Contracted across 5,000 Gooty & Bagepalli dryland farmers; <8.5% moisture pneumatic Sortex grading; "
            "25kg hostel/kirana trial bags and 10-25 MT wholesale lorry dispatches with GST invoice."
        ),
        "cta": f"Request today EXW Gooty rate card or 25kg trial bag on WhatsApp {WHATSAPP_NUM} or {PORTAL_URL}",
        "subreddit": "r/india",
        "ad_headline_40": "Farm-Direct Sona Masoori & Dal",
        "google_headlines": [
            "Farm-Direct Sona Masoori",
            "Gooty 1st-Mile Agro Hub",
            "25kg Hostel Trial Bags",
            "<8.5% Sortex Graded Dal",
            "10-25 MT Lorry + GST Bill",
        ],
        "google_keywords": [
            "wholesale sona masoori rice supplier andhra pradesh",
            "bulk toor dal distributor bangalore hyderabad",
            "hostel mess rice supplier bulk 25kg",
            "gooty groundnut kernels wholesale mill supplier",
        ],
        "meta_audiences": "Wholesale Grocery, Hostels & Catering Messes, Rice & Dal Mill Buyers (AP, TS, KA, TN)",
    },
    {
        "track_id": "div2_exim",
        "division": "Division 2 - US, Canada, EU & GCC Bilateral Trade Deals (10,365 buyers | 9,169 makers)",
        "headline": "Direct South India Factory & Agri-Spice Exports Under India-US, Canada CEPA & EU/GCC Trade Access",
        "proof_points": (
            "Consolidating Apparel & Textiles (CA 18%->0%), Leather Footwear, Coastal Seafood, Precision Auto Components, "
            "Granite, and Curcumin/Rice/Pulses directly from 9,169 audited South India makers to Chennai, Krishnapatnam & Mangaluru ports."
        ),
        "cta": f"Share active FOB/CIF specs or RFQ on {PORTAL_URL} or WhatsApp {WHATSAPP_NUM}",
        "subreddit": "r/IndiaBusiness",
        "ad_headline_40": "South India 0%-Tariff EXIM Desk",
        "google_headlines": [
            "0% Duty South India EXIM",
            "9,169 Audited Makers Desk",
            "US Canada EU Export Lots",
            "Apparel Leather Auto Cargo",
            "FOB Chennai Mangaluru Port",
        ],
        "google_keywords": [
            "india canada cepa zero tariff apparel exporter",
            "south india merchant exporter factory sourcing",
            "bulk curcumin turmeric rice exporter chennai",
            "direct leather auto components supplier india",
        ],
        "meta_audiences": "Indian Merchant Exporters, Importers, Buying Houses, Freight Forwarders (BLR, Chennai, Hyd, Global)",
    },
    {
        "track_id": "div3_byproducts",
        "division": "Division 3 - Industrial Biomass & Mill Byproducts (9,187 industrial buyers)",
        "headline": "Daily Bulk Dry Rice Husk, 90mm Briquettes, Baled Groundnut Haulms, RHA Silica & Oilseed DOC",
        "proof_points": (
            "Steady factory-gate FOR lorry loads from contracted AP, Karnataka & Telangana rice and groundnut mills "
            "serving brick kilns, AAC block plants, paper mills, cattle feed mills, and dairy farms."
        ),
        "cta": f"Book daily FOR tonnage loads via WhatsApp {WHATSAPP_NUM} or {PORTAL_URL}",
        "subreddit": "r/AgriBusinessIndia",
        "ad_headline_40": "Daily Dry Rice Husk & Briquettes",
        "google_headlines": [
            "Bulk Dry Rice Husk Supply",
            "90mm Biomass Briquettes",
            "Baled Groundnut Haulms",
            "Daily FOR Lorry Delivery",
            "Paper AAC Brick Fuel Hub",
        ],
        "google_keywords": [
            "bulk rice husk supplier for boiler brick kiln",
            "90mm biomass briquettes supplier south india",
            "dry groundnut haulms cattle feed fodder supplier",
            "rice husk ash silica exporter karnataka ap",
        ],
        "meta_audiences": "AAC Block Plants, Paper Mills, Brick Kilns, Solvent Boilers, Commercial Dairy & Feed Mills",
    },
]


def load_postiz_env(env_path: Path = POSTIZ_ENV) -> Dict[str, str]:
    vals: Dict[str, str] = {}
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = line.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, v = s.split("=", 1)
            vals[k.strip()] = v.strip().strip("'\"")
    return vals


def load_drive_links(date_str: str, base_dir: Path = SOCIAL_DIR) -> Dict[str, Any]:
    for cand in (base_dir / date_str / "drive_manifest.json", base_dir / "latest_drive_share.json"):
        if cand.exists():
            try:
                return json.loads(cand.read_text(encoding="utf-8"))
            except Exception:
                pass
    return {}


def _clip_words(text: str, limit: int) -> str:
    s = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(s) <= limit:
        return s
    cut = s[: max(1, limit - 1)].rsplit(" ", 1)[0].rstrip(",;:-")
    return cut if len(cut) >= limit // 2 else s[:limit].strip()


def build_fallback_pack(track: Dict[str, Any], date_str: str) -> Dict[str, Any]:
    """Deterministic verified 6-platform + Meta/Google Ads copy using exact ONSFC facts."""
    h = str(track["headline"])
    p = str(track["proof_points"])
    cta = str(track["cta"])

    li = (
        f"{h}\n\n"
        f"{p}\n\n"
        f"ONSFC bridges origin farmers and South India factories straight to wholesale & export desks "
        f"across Andhra Pradesh, Telangana, Karnataka, Tamil Nadu, and global buyer lanes.\n\n"
        f"{cta}\n\n"
        f"#ONSFC #AgriExports #IndiaTradeDeal #WholesaleProcurement #SouthIndiaManufacturing #B2BIndia"
    )
    ig = (
        f"{h}\n\n"
        f"Reel / Carousel Hook (0-3s): Skip 3 layers of mandi middlemen.\n"
        f"Core Proof: {p}\n"
        f"Action: {cta}\n\n"
        f"#ONSFC #GootyAgri #SonaMasoori #RiceHusk #IndianExporters #WholesaleIndia #B2BSourcing"
    )
    yt_title = _clip_words(h, 95)
    yt_short_script = (
        f"[0:00-0:05 Hook] Buying bulk commodities or factory exports in South India? Look at today's ONSFC dispatch.\n"
        f"[0:05-0:28 Value] {h}. {p}\n"
        f"[0:28-0:45 CTA] {cta}."
    )
    yt_long_title = _clip_words(f"Full Supply Walkthrough (>60s) | {h}", 98)
    yt_long_script = (
        f"[0:00-0:08 Problem Hook] Why wholesale buyers, hostels, factories & exporters lose 12-18% to mandi broker chains.\n"
        f"[0:08-0:20 Origin Scale] Inside ONSFC's NH-44 Gooty Hub: 5,000+ dryland farmers & 9,169 audited South India makers.\n"
        f"[0:20-0:36 Spec & Quality] {h}. {p}\n"
        f"[0:36-0:52 Commercial Reliability] Start with a 25kg trial bag or book 10-25 MT lorries & port containers with full GST & QC documentation.\n"
        f"[0:52-1:08 Direct Response CTA] {cta}."
    )
    threads_cta = f"\n\nWhatsApp {WHATSAPP_NUM} | {PORTAL_URL}"
    threads_budget = 490 - len(threads_cta)
    threads_body = _clip_words(f"{_clip_words(h, 175)}. {p}", threads_budget)
    threads_txt = f"{threads_body}{threads_cta}"
    x_suffix = f" Dispatch info: WhatsApp {WHATSAPP_NUM}"
    x_txt = f"{_clip_words(h, 275 - len(x_suffix))}{x_suffix}"
    reddit_title = _clip_words(f"[Trade Supply Update] {h}", 190)
    reddit_body = f"{p}\n\nDirect hub details & verified product catalog: {PORTAL_URL} | WhatsApp: {WHATSAPP_NUM}"

    meta_ads = {
        "primary_text": f"Stop paying 12-18% extra across middlemen.\n\n{h}.\n{p}\n\n{cta}",
        "headline": _clip_words(str(track["ad_headline_40"]), 40),
        "description": _clip_words(f"Verified Gooty NH-44 hub. Trial bags, 10-25 MT lorries & GST export lots. WhatsApp {WHATSAPP_NUM}.", 90),
        "cta_button": "Get Quote",
        "audiences": str(track["meta_audiences"]),
        "recommended_media": "45s (<60s) 9:16 Reels Video + 1080x1080 Ad Poster PNG",
    }

    g_headlines = [_clip_words(x, 30) for x in track["google_headlines"]]
    g_descriptions = [
        _clip_words(f"{p}", 90),
        _clip_words(f"{h}. WhatsApp {WHATSAPP_NUM} for today's EXW/FOB rate card.", 90),
        _clip_words(f"Direct Gooty AP farm & factory dispatch across AP, TS, KA, TN & ports. GST ready.", 90),
    ]
    google_ads = {
        "headlines_30c": g_headlines,
        "descriptions_90c": g_descriptions,
        "keywords": list(track["google_keywords"]),
        "recommended_videos": "45s (<60s) YouTube Shorts / Demand Gen + 68s (>60s) In-Stream Explainer",
        "final_url": PORTAL_URL,
    }

    return {
        "track_id": track["track_id"],
        "division": track["division"],
        "generated_by": "deterministic_verified_template",
        "platforms": {
            "linkedin": {"text": li, "url": PORTAL_URL},
            "instagram": {"caption": ig, "reel_script": yt_short_script},
            "youtube_shorts": {
                "title": yt_title,
                "script": yt_short_script,
                "description": f"{h}\n\n{p}\n\n{cta}",
                "tags": ["ONSFC", "AgriBusinessIndia", "IndiaExports", "WholesaleAgri"],
            },
            "youtube_long": {
                "title": yt_long_title,
                "script": yt_long_script,
                "description": f"{h}\n\n{p}\n\nFull specs & quote desk: {cta}\n\nChapters:\n0:00 Problem\n0:08 Origin Scale\n0:20 Product & QC\n0:36 Commercial Terms\n0:52 Quote Desk",
            },
            "reddit": {
                "subreddit": track["subreddit"],
                "title": reddit_title,
                "body": reddit_body,
                "url": PORTAL_URL,
            },
            "threads": {"text": threads_txt},
            "x": {"text": x_txt},
        },
        "meta_ads": meta_ads,
        "google_ads": google_ads,
    }


def generate_with_ollama(
    track: Dict[str, Any],
    date_str: str,
    model: str = "qwen3-vl:2b-instruct",
    ollama_url: str = "http://127.0.0.1:11434",
    timeout: int = 45,
) -> Optional[Dict[str, Any]]:
    prompt = (
        f"You are writing factual B2B social & ad copy for ONSFC Agri Solutions (India) on {date_str}.\n"
        f"Division: {track['division']}\n"
        f"Headline: {track['headline']}\n"
        f"Verified Facts: {track['proof_points']}\n"
        f"CTA: WhatsApp {WHATSAPP_NUM} or portal {PORTAL_URL}\n"
        f"Do NOT invent prices, fake testimonials, or unverified certifications.\n"
        f"Return STRICT JSON with keys:\n"
        f"- linkedin_text (120-200 words)\n"
        f"- instagram_caption (concise hook + bullets + hashtags)\n"
        f"- youtube_title (under 95 chars)\n"
        f"- youtube_script (45-second spoken Shorts script)\n"
        f"- threads_text (under 460 chars)\n"
        f"- x_text (under 260 chars, plain text without http URL)\n"
        f"- reddit_title (concise factual title)\n"
        f"- reddit_body (informative B2B post)"
    )
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0.35},
    }
    req = urllib.request.Request(
        f"{ollama_url.rstrip('/')}/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read().decode("utf-8", errors="replace"))
        parsed = json.loads(body.get("response", "{}"))
        if not isinstance(parsed, dict) or not parsed.get("linkedin_text"):
            return None
        base = build_fallback_pack(track, date_str)
        base["generated_by"] = f"ollama:{model}"
        pl = base["platforms"]
        pl["linkedin"]["text"] = str(parsed.get("linkedin_text") or pl["linkedin"]["text"]).strip()
        if WHATSAPP_NUM not in pl["linkedin"]["text"]:
            pl["linkedin"]["text"] += f"\n\nWhatsApp: {WHATSAPP_NUM} | {PORTAL_URL}"
        pl["instagram"]["caption"] = str(parsed.get("instagram_caption") or pl["instagram"]["caption"]).strip()
        pl["youtube_shorts"]["title"] = _clip_words(str(parsed.get("youtube_title") or pl["youtube_shorts"]["title"]), 95)
        pl["youtube_shorts"]["script"] = str(parsed.get("youtube_script") or pl["youtube_shorts"]["script"]).strip()
        pl["instagram"]["reel_script"] = pl["youtube_shorts"]["script"]
        th = _clip_words(str(parsed.get("threads_text") or pl["threads"]["text"]), 450)
        if WHATSAPP_NUM not in th:
            th = _clip_words(th, 490 - len(f" WhatsApp {WHATSAPP_NUM}")) + f" WhatsApp {WHATSAPP_NUM}"
        pl["threads"]["text"] = th
        xt = _clip_words(str(parsed.get("x_text") or pl["x"]["text"]), 240)
        if WHATSAPP_NUM not in xt:
            xt = _clip_words(xt, 275 - len(f" WhatsApp {WHATSAPP_NUM}")) + f" WhatsApp {WHATSAPP_NUM}"
        pl["x"]["text"] = xt
        pl["reddit"]["title"] = _clip_words(str(parsed.get("reddit_title") or pl["reddit"]["title"]), 220)
        pl["reddit"]["body"] = str(parsed.get("reddit_body") or pl["reddit"]["body"]).strip()
        if PORTAL_URL not in pl["reddit"]["body"]:
            pl["reddit"]["body"] += f"\n\nCatalog & Desk: {PORTAL_URL} | WhatsApp: {WHATSAPP_NUM}"
        return base
    except Exception:
        return None


def pick_track_for_date(date_obj: datetime.date, track_override: str = "") -> Dict[str, Any]:
    if track_override:
        for t in DIVISION_TRACKS:
            if t["track_id"] == track_override:
                return t
    return DIVISION_TRACKS[date_obj.toordinal() % len(DIVISION_TRACKS)]


def build_postiz_payload(
    pack: Dict[str, Any],
    integrations: List[Dict[str, Any]],
    mode: str = "draft",
    schedule_iso: Optional[str] = None,
    include_x: bool = True,
) -> Dict[str, Any]:
    """Build schema-verified Postiz `/public/v1/posts` payload matching CreatePostDto."""
    if not schedule_iso:
        tomorrow = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=12)
        schedule_iso = tomorrow.strftime("%Y-%m-%dT%H:%M:%SZ")

    pl = pack["platforms"]
    post_items: List[Dict[str, Any]] = []

    for ch in integrations:
        if ch.get("disabled"):
            continue
        ident = str(ch.get("identifier") or "").strip().lower()
        cid = str(ch.get("id") or "").strip()
        if not cid or not ident:
            continue

        if ident in ("linkedin", "linkedin-page"):
            post_items.append({
                "integration": {"id": cid},
                "value": [{"content": pl["linkedin"]["text"], "image": []}],
                "settings": {"__type": ident, "post_as_images_carousel": False, "url": PORTAL_URL},
            })
        elif ident in ("instagram", "instagram-standalone"):
            post_items.append({
                "integration": {"id": cid},
                "value": [{"content": pl["instagram"]["caption"], "image": []}],
                "settings": {"__type": ident, "post_type": "post"},
            })
        elif ident == "threads":
            post_items.append({
                "integration": {"id": cid},
                "value": [{"content": pl["threads"]["text"], "image": []}],
                "settings": {"__type": "threads", "made_with_ai": False},
            })
        elif ident == "reddit":
            post_items.append({
                "integration": {"id": cid},
                "value": [{"content": pl["reddit"]["body"], "image": []}],
                "settings": {
                    "__type": "reddit",
                    "subreddit": [{
                        "value": {
                            "subreddit": pl["reddit"]["subreddit"],
                            "title": pl["reddit"]["title"],
                            "type": "self",
                            "url": "",
                            "is_flair_required": False,
                        }
                    }],
                },
            })
        elif ident == "x" and include_x:
            post_items.append({
                "integration": {"id": cid},
                "value": [{"content": pl["x"]["text"], "image": []}],
                "settings": {"__type": "x", "who_can_reply_post": "everyone", "post_type": "post"},
            })

    return {
        "type": mode,
        "shortLink": False,
        "date": schedule_iso,
        "tags": [],
        "posts": post_items,
    }


def postiz_request(base_url: str, api_key: str, method: str, path: str, payload: Optional[Dict[str, Any]] = None) -> Tuple[int, Any]:
    headers = {"Accept": "application/json", "Authorization": api_key}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(f"{base_url.rstrip('/')}{path}", data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode("utf-8", errors="replace")[:400]
    except Exception as exc:
        return 0, str(exc)


def save_social_kit(pack: Dict[str, Any], date_str: str, base_dir: Path = SOCIAL_DIR) -> Path:
    day_dir = base_dir / date_str
    day_dir.mkdir(parents=True, exist_ok=True)
    json_path = day_dir / f"{pack['track_id']}.json"
    json_path.write_text(json.dumps(pack, indent=2, ensure_ascii=False), encoding="utf-8")

    pl = pack["platforms"]
    ma = pack.get("meta_ads", {})
    ga = pack.get("google_ads", {})
    yl = pl.get("youtube_long", {})
    md = (
        f"# ONSFC 6-Platform + Meta/Google Ads Kit ({date_str})\n"
        f"- **Track:** {pack['division']}\n"
        f"- **Generator:** `{pack['generated_by']}`\n\n"
        f"## 1. LinkedIn\n{pl['linkedin']['text']}\n\n"
        f"## 2. Instagram (Caption + 45s Reels Hook)\n{pl['instagram']['caption']}\n\n"
        f"## 3. YouTube Shorts (<60s -> 45s Cut)\n**Title:** {pl['youtube_shorts']['title']}\n\n**Script:**\n{pl['youtube_shorts']['script']}\n\n"
        f"## 4. YouTube Standard / LinkedIn Deep Explainer (>60s -> 68s Cut)\n**Title:** {yl.get('title', '')}\n\n**Script:**\n{yl.get('script', '')}\n\n"
        f"## 5. Threads\n{pl['threads']['text']}\n\n"
        f"## 6. Reddit ({pl['reddit']['subreddit']})\n**Title:** {pl['reddit']['title']}\n\n{pl['reddit']['body']}\n\n"
        f"## 7. X / Twitter\n{pl['x']['text']}\n\n"
        f"## 8. Meta Ads Manager Creative Kit\n"
        f"- **Headline (<=40c):** {ma.get('headline', '')}\n"
        f"- **Description:** {ma.get('description', '')}\n"
        f"- **Target Audiences:** {ma.get('audiences', '')}\n"
        f"- **Primary Text:**\n{ma.get('primary_text', '')}\n\n"
        f"## 9. Google Ads (Search / Demand Gen / Video) Kit\n"
        f"- **Headlines (30c):** {' | '.join(ga.get('headlines_30c', []))}\n"
        f"- **Descriptions (90c):** {' | '.join(ga.get('descriptions_90c', []))}\n"
        f"- **Keywords:** {', '.join(ga.get('keywords', []))}\n"
    )
    md_path = day_dir / f"{pack['track_id']}.md"
    md_path.write_text(md, encoding="utf-8")
    return day_dir


def build_quick_post_board(
    packs: List[Dict[str, Any]],
    date_str: str,
    day_dir: Path,
    drive_manifest: Optional[Dict[str, Any]] = None,
) -> Path:
    """Alternative B: Generate 1-Click Copy & Post Launch Board for the user's logged-in Chrome."""
    vid_dir = day_dir / "videos"
    folder_url = (drive_manifest or {}).get("folder_url", "")
    files_map = (drive_manifest or {}).get("files", {})

    sections_html: List[str] = []
    for pack in packs:
        tid = pack["track_id"]
        pl = pack["platforms"]
        ma = pack.get("meta_ads", {})
        ga = pack.get("google_ads", {})
        short_mp4 = vid_dir / f"onsfc_{tid}_9x16_short_45s.mp4"
        long_mp4 = vid_dir / f"onsfc_{tid}_16x9_long_68s.mp4"
        poster_png = vid_dir / f"onsfc_{tid}_1080x1080_ad.png"

        short_src = f"videos/{short_mp4.name}" if short_mp4.exists() else ""
        long_src = f"videos/{long_mp4.name}" if long_mp4.exists() else ""
        poster_src = f"videos/{poster_png.name}" if poster_png.exists() else ""

        cards_data = [
            ("LinkedIn Post", "https://www.linkedin.com/feed/", pl["linkedin"]["text"], "Attach 68s 16:9 MP4 or 1080x1080 Ad Poster"),
            ("Instagram Reels (<60s)", "https://www.instagram.com/", pl["instagram"]["caption"], "Attach 45s 9:16 Reels MP4"),
            ("YouTube Shorts (<60s)", "https://studio.youtube.com/", f"{pl['youtube_shorts']['title']}\n\n{pl['youtube_shorts']['description']}", "Upload 45s 9:16 MP4"),
            ("YouTube Long (>60s)", "https://studio.youtube.com/", f"{pl['youtube_long']['title']}\n\n{pl['youtube_long']['description']}", "Upload 68s 16:9 MP4"),
            ("Threads", "https://www.threads.net/", pl["threads"]["text"], "Optionally attach 1080x1080 Ad Poster"),
            (f"Reddit ({pl['reddit']['subreddit']})", f"https://www.reddit.com/{pl['reddit']['subreddit']}/submit", f"{pl['reddit']['title']}\n\n{pl['reddit']['body']}", "Title + body text post"),
            ("X / Twitter", "https://x.com/compose/post", pl["x"]["text"], "Optionally attach 45s MP4 or Ad Poster"),
            ("Meta Ads Kit", "https://adsmanager.facebook.com/", f"Headline: {ma.get('headline','')}\nDescription: {ma.get('description','')}\nAudiences: {ma.get('audiences','')}\n\n{ma.get('primary_text','')}", ma.get("recommended_media", "")),
            ("Google Ads Kit", "https://ads.google.com/", f"Headlines:\n- " + "\n- ".join(ga.get("headlines_30c", [])) + "\n\nDescriptions:\n- " + "\n- ".join(ga.get("descriptions_90c", [])) + "\n\nKeywords: " + ", ".join(ga.get("keywords", [])), ga.get("recommended_videos", "")),
        ]

        cards_html = []
        for idx, (label, open_url, copy_txt, hint) in enumerate(cards_data):
            bid = f"{tid}_{idx}"
            cards_html.append(
                f"""
                <div class="card">
                  <div class="card-head">
                    <div>
                      <div class="card-title">{html.escape(label)}</div>
                      <div class="card-hint">{html.escape(hint)}</div>
                    </div>
                    <div class="card-actions">
                      <button class="btn-copy" onclick="copyField('{bid}', this)">Copy Text</button>
                      <a class="btn-open" href="{html.escape(open_url)}" target="_blank" rel="noopener">Open Site</a>
                    </div>
                  </div>
                  <textarea id="{bid}" readonly rows="5">{html.escape(copy_txt)}</textarea>
                </div>
                """
            )

        drive_pills = ""
        for fname in (short_mp4.name, long_mp4.name, poster_png.name):
            finfo = files_map.get(fname, {})
            if finfo.get("webViewLink"):
                drive_pills += f'<a class="pill" href="{html.escape(finfo["webViewLink"])}" target="_blank" rel="noopener">Drive: {html.escape(fname)}</a> '

        video_blocks = []
        if short_src:
            video_blocks.append(f'<div class="media-box"><div class="media-lbl">45s (&lt;60s) Reels / Shorts Cut (9:16)</div><video controls preload="metadata" src="{html.escape(short_src)}"></video></div>')
        if long_src:
            video_blocks.append(f'<div class="media-box"><div class="media-lbl">68s (&gt;60s) YouTube / LinkedIn Explainer (16:9)</div><video controls preload="metadata" src="{html.escape(long_src)}"></video></div>')
        if poster_src:
            video_blocks.append(f'<div class="media-box"><div class="media-lbl">1080x1080 Meta / LinkedIn Ad Card</div><img src="{html.escape(poster_src)}" alt="{html.escape(tid)} ad card" /></div>')

        sections_html.append(
            f"""
            <section class="track-section" id="sec-{html.escape(tid)}">
              <div class="track-head">
                <h2>{html.escape(pack['division'])}</h2>
                <div class="pills">{drive_pills}</div>
              </div>
              <div class="media-grid">{''.join(video_blocks)}</div>
              <div class="cards-grid">{''.join(cards_html)}</div>
            </section>
            """
        )

    drive_cta = (
        f'<a class="btn-drive" href="{html.escape(folder_url)}" target="_blank" rel="noopener">Open Shared Google Drive Folder</a>'
        if folder_url else ""
    )

    board_html = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>ONSFC 1-Click Copy &amp; Post Launch Board ({date_str})</title>
    <style>
      body {{ margin:0; font-family: "Segoe UI", system-ui, sans-serif; background:#070d17; color:#f1f5f9; padding:24px; }}
      .wrap {{ max-width: 1320px; margin: 0 auto; }}
      .top {{ display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:16px; border-bottom:1px solid #1e293b; padding-bottom:18px; margin-bottom:24px; }}
      h1 {{ margin:0; font-size:24px; color:#34d399; }}
      .sub {{ color:#94a3b8; font-size:13px; margin-top:4px; }}
      .btn-drive {{ background:#2563eb; color:#fff; text-decoration:none; padding:10px 16px; border-radius:8px; font-weight:700; font-size:13px; }}
      .track-section {{ background:#0f172a; border:1px solid #1e293b; border-radius:16px; padding:20px; margin-bottom:28px; }}
      .track-head h2 {{ margin:0 0 8px 0; font-size:18px; color:#f8fafc; }}
      .pills {{ display:flex; flex-wrap:wrap; gap:8px; margin-bottom:12px; }}
      .pill {{ background:#1e293b; color:#38bdf8; text-decoration:none; padding:5px 10px; border-radius:999px; font-size:12px; }}
      .media-grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(260px, 1fr)); gap:14px; margin-bottom:18px; }}
      .media-box {{ background:#09101d; border:1px solid #1e293b; border-radius:12px; padding:10px; }}
      .media-lbl {{ font-size:12px; font-weight:700; color:#fbbf24; margin-bottom:8px; }}
      video, img {{ width:100%; max-height:280px; border-radius:8px; object-fit:contain; background:#020617; }}
      .cards-grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(340px, 1fr)); gap:14px; }}
      .card {{ background:#111c31; border:1px solid #26354f; border-radius:12px; padding:14px; }}
      .card-head {{ display:flex; justify-content:space-between; align-items:flex-start; gap:8px; margin-bottom:10px; }}
      .card-title {{ font-weight:700; font-size:14px; color:#f8fafc; }}
      .card-hint {{ font-size:11px; color:#94a3b8; margin-top:2px; }}
      .card-actions {{ display:flex; gap:6px; shrink:0; }}
      .btn-copy {{ background:#10b981; color:#022c22; border:none; padding:6px 10px; border-radius:6px; font-weight:700; font-size:12px; cursor:pointer; }}
      .btn-open {{ background:#1e293b; color:#e2e8f0; text-decoration:none; padding:6px 10px; border-radius:6px; font-weight:600; font-size:12px; border:1px solid #334155; }}
      textarea {{ width:100%; box-sizing:border-box; background:#09101d; color:#e2e8f0; border:1px solid #1e293b; border-radius:8px; padding:8px; font-family:inherit; font-size:12px; resize:vertical; }}
    </style>
  </head>
  <body>
    <div class="wrap">
      <div class="top">
        <div>
          <h1>ONSFC 1-Click Copy &amp; Post Launch Board ({html.escape(date_str)})</h1>
          <div class="sub">Zero extra logins: click Copy Text, click Open Site in your already-signed-in Chrome tab, and attach the 45s (&lt;60s) or 68s (&gt;60s) MP4 from videos/.</div>
        </div>
        {drive_cta}
      </div>
      {''.join(sections_html)}
    </div>
    <script>
      async function copyField(id, btn) {{
        const el = document.getElementById(id);
        if (!el) return;
        try {{
          await navigator.clipboard.writeText(el.value);
        }} catch {{
          el.select();
          document.execCommand('copy');
        }}
        const old = btn.textContent;
        btn.textContent = 'Copied!';
        setTimeout(() => {{ btn.textContent = old; }}, 1400);
      }}
    </script>
  </body>
</html>
"""
    board_path = day_dir / "quick_post_board.html"
    board_path.write_text(board_html, encoding="utf-8")
    return board_path


def export_public_web_feed(
    packs: List[Dict[str, Any]],
    date_str: str,
    drive_manifest: Optional[Dict[str, Any]] = None,
    public_dir: Path = WEB_PUBLIC_DIR,
) -> Dict[str, str]:
    """Alternative A: Write public social-updates.json & rss.xml into web/public/ for the ONSFC website."""
    public_dir.mkdir(parents=True, exist_ok=True)
    dm = drive_manifest or {}
    files_map = dm.get("files", {})
    folder_url = dm.get("folder_url", "")

    items: List[Dict[str, Any]] = []
    for p in packs:
        tid = p["track_id"]
        short_name = f"onsfc_{tid}_9x16_short_45s.mp4"
        long_name = f"onsfc_{tid}_16x9_long_68s.mp4"
        poster_name = f"onsfc_{tid}_1080x1080_ad.png"
        items.append({
            "track_id": tid,
            "division": p["division"],
            "headline": p["platforms"]["youtube_shorts"]["title"],
            "summary": p["platforms"]["threads"]["text"],
            "meta_headline": p.get("meta_ads", {}).get("headline", ""),
            "google_headlines": p.get("google_ads", {}).get("headlines_30c", []),
            "drive_short_45s_url": files_map.get(short_name, {}).get("webViewLink", ""),
            "drive_long_68s_url": files_map.get(long_name, {}).get("webViewLink", ""),
            "drive_poster_url": files_map.get(poster_name, {}).get("webViewLink", ""),
        })

    json_file = public_dir / "social-updates.json"
    json_file.write_text(
        json.dumps({"date_ist": date_str, "drive_folder_url": folder_url, "portal_url": PORTAL_URL, "whatsapp": WHATSAPP_NUM, "updates": items}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = "ONSFC Agri Solutions - Daily Procurement & Trade Updates"
    ET.SubElement(channel, "link").text = PORTAL_URL
    ET.SubElement(channel, "description").text = "Direct 4-state farmer procurement, South India makers & industrial biomass updates."
    for it in items:
        entry = ET.SubElement(channel, "item")
        ET.SubElement(entry, "title").text = it["headline"]
        ET.SubElement(entry, "link").text = it["drive_long_68s_url"] or PORTAL_URL
        ET.SubElement(entry, "guid").text = f"onsfc-{date_str}-{it['track_id']}"
        ET.SubElement(entry, "description").text = it["summary"]

    rss_file = public_dir / "rss.xml"
    rss_file.write_text(ET.tostring(rss, encoding="unicode", xml_declaration=True), encoding="utf-8")
    return {"social_updates_json": str(json_file), "rss_xml": str(rss_file)}


def main() -> int:
    parser = argparse.ArgumentParser(description="ONSFC 6-Platform + Meta/Google Ads Content & Launch Board Generator")
    parser.add_argument("--track", choices=[t["track_id"] for t in DIVISION_TRACKS], default="")
    parser.add_argument("--all-tracks", action="store_true", help="Generate packs for all 3 divisions")
    parser.add_argument("--model", default="qwen3-vl:2b-instruct")
    parser.add_argument("--use-ollama", action="store_true", help="Draft variations via local Ollama (127.0.0.1:11434)")
    parser.add_argument("--postiz-url", default="http://127.0.0.1:4200/api")
    parser.add_argument("--publish-postiz", action="store_true", help="Push generated posts into Postiz public API")
    parser.add_argument("--mode", choices=["draft", "schedule", "now"], default="draft")
    parser.add_argument("--skip-x", action="store_true", help="Skip X/Twitter paid-credit channel")
    args = parser.parse_args()

    ist_tz = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    today = datetime.datetime.now(ist_tz).date()
    date_str = today.isoformat()
    tracks = DIVISION_TRACKS if args.all_tracks else [pick_track_for_date(today, args.track)]

    generated_packs: List[Dict[str, Any]] = []
    out_dir = SOCIAL_DIR / date_str
    for tr in tracks:
        pack = generate_with_ollama(tr, date_str, model=args.model) if args.use_ollama else None
        if pack is None:
            pack = build_fallback_pack(tr, date_str)
        out_dir = save_social_kit(pack, date_str)
        generated_packs.append(pack)

    drive_manifest = load_drive_links(date_str)
    board_path = build_quick_post_board(generated_packs, date_str, out_dir, drive_manifest=drive_manifest)
    web_exports = export_public_web_feed(generated_packs, date_str, drive_manifest=drive_manifest)

    postiz_result: Dict[str, Any] = {"pushed": False, "reason": "Local kit mode (--publish-postiz not requested)"}
    if args.publish_postiz:
        penv = load_postiz_env()
        api_key = os.environ.get("POSTIZ_API_KEY", "").strip() or penv.get("POSTIZ_API_KEY", "")
        if not api_key:
            postiz_result = {"pushed": False, "reason": "POSTIZ_API_KEY not set"}
        else:
            st, integrations = postiz_request(args.postiz_url, api_key, "GET", "/public/v1/integrations")
            if st != 200 or not isinstance(integrations, list) or not integrations:
                postiz_result = {"pushed": False, "http_status": st, "detail": integrations}
            else:
                payload = build_postiz_payload(generated_packs[0], integrations, mode=args.mode, include_x=not args.skip_x)
                pst, presp = postiz_request(args.postiz_url, api_key, "POST", "/public/v1/posts", payload)
                postiz_result = {"pushed": pst in (200, 201), "http_status": pst, "response": presp}

    print(json.dumps({
        "date_ist": date_str,
        "output_dir": str(out_dir),
        "quick_post_board": str(board_path),
        "web_exports": web_exports,
        "packs": [{"track_id": p["track_id"], "generated_by": p["generated_by"]} for p in generated_packs],
        "postiz": postiz_result,
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
