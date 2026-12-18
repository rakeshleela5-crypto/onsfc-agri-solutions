#!/usr/bin/env python3
"""
ONSFC Automated 6-Platform Social Content Engine & Postiz Publisher
(Instagram, LinkedIn, YouTube Shorts Scripts, Reddit, Threads & X/Twitter).

Zero-cost AI drafting via local Ollama (http://127.0.0.1:11434) with verified
ONSFC multi-division deterministic fallbacks, saving ready-to-use daily kits to
`data/social/YYYY-MM-DD/` and scheduling/drafting to self-hosted Postiz
(`http://127.0.0.1:4200/api/public/v1/posts`) once connected.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
SOCIAL_DIR = ROOT / "data" / "social"
POSTIZ_ENV = Path(r"C:\Users\rakes\antigravity-tools\agency-stack\postiz\.env")
PORTAL_URL = "https://onsfc-agri-solutions.rakeshleela5.workers.dev"
WHATSAPP_NUM = "+91 9390553301"

DIVISION_TRACKS: List[Dict[str, str]] = [
    {
        "track_id": "div1_staples",
        "division": "Division 1 - Core 4-State Agri & Institutional Food (231,285 buyers)",
        "headline": "Farm-Direct 12-Month Aged Sona Masoori Rice, Unpolished Toor Dal & Bold Groundnut Kernels from Gooty",
        "proof_points": "Contracted across 5,000 Gooty & Bagepalli dryland farmers; <8.5% moisture pneumatic Sortex grading; 25kg hostel/kirana trial bags and 10-25 MT wholesale lorry dispatches with GST invoice.",
        "cta": f"Request today EXW Gooty rate card or 25kg trial bag on WhatsApp {WHATSAPP_NUM} or {PORTAL_URL}",
        "subreddit": "r/india",
    },
    {
        "track_id": "div2_exim",
        "division": "Division 2 - US, Canada, EU & GCC Bilateral Trade Deals (10,365 buyers | 9,169 makers)",
        "headline": "Direct South India Factory & Agri-Spice Exports Under India-US, Canada CEPA & EU/GCC Trade Access",
        "proof_points": "Consolidating Apparel & Textiles (CA 18%->0%), Leather Footwear, Coastal Seafood, Precision Auto Components, Granite, and Curcumin/Rice/Pulses directly from 9,169 audited South India makers to Chennai, Krishnapatnam & Mangaluru ports.",
        "cta": f"Share active FOB/CIF specs or RFQ on {PORTAL_URL} or WhatsApp {WHATSAPP_NUM}",
        "subreddit": "r/IndiaBusiness",
    },
    {
        "track_id": "div3_byproducts",
        "division": "Division 3 - Industrial Biomass & Mill Byproducts (9,187 industrial buyers)",
        "headline": "Daily Bulk Dry Rice Husk, 90mm Briquettes, Baled Groundnut Haulms, RHA Silica & Oilseed DOC",
        "proof_points": "Steady factory-gate FOR lorry loads from contracted AP, Karnataka & Telangana rice and groundnut mills serving brick kilns, AAC block plants, paper mills, cattle feed mills, and dairy farms.",
        "cta": f"Book daily FOR tonnage loads via WhatsApp {WHATSAPP_NUM} or {PORTAL_URL}",
        "subreddit": "r/AgriBusinessIndia",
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


def _clip_words(text: str, limit: int) -> str:
    s = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(s) <= limit:
        return s
    cut = s[: max(1, limit - 1)].rsplit(" ", 1)[0].rstrip(",;:-")
    return cut if len(cut) >= limit // 2 else s[:limit].strip()


def build_fallback_pack(track: Dict[str, str], date_str: str) -> Dict[str, Any]:
    """Deterministic verified 6-platform copy using exact ONSFC facts."""
    h = track["headline"]
    p = track["proof_points"]
    cta = track["cta"]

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
    yt_script = (
        f"[0:00-0:05 Hook] Buying bulk commodities or factory exports in South India? Look at today's ONSFC dispatch.\n"
        f"[0:05-0:25 Value] {h}. {p}\n"
        f"[0:25-0:40 CTA] {cta}."
    )
    threads_cta = f"\n\nWhatsApp {WHATSAPP_NUM} | {PORTAL_URL}"
    threads_budget = 490 - len(threads_cta)
    threads_body = _clip_words(f"{_clip_words(h, 175)}. {p}", threads_budget)
    threads_txt = f"{threads_body}{threads_cta}"
    # Keep X plain by default (no URL link surcharge unless desired)
    x_suffix = f" Dispatch info: WhatsApp {WHATSAPP_NUM}"
    x_txt = f"{_clip_words(h, 275 - len(x_suffix))}{x_suffix}"
    reddit_title = _clip_words(f"[Trade Supply Update] {h}", 190)
    reddit_body = f"{p}\n\nDirect hub details & verified product catalog: {PORTAL_URL} | WhatsApp: {WHATSAPP_NUM}"

    return {
        "track_id": track["track_id"],
        "division": track["division"],
        "generated_by": "deterministic_verified_template",
        "platforms": {
            "linkedin": {"text": li, "url": PORTAL_URL},
            "instagram": {"caption": ig, "reel_script": yt_script},
            "youtube_shorts": {
                "title": yt_title,
                "script": yt_script,
                "description": f"{h}\n\n{p}\n\n{cta}",
                "tags": ["ONSFC", "AgriBusinessIndia", "IndiaExports", "WholesaleAgri"],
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
    }


def generate_with_ollama(
    track: Dict[str, str],
    date_str: str,
    model: str = "qwen3-vl:2b-instruct",
    ollama_url: str = "http://127.0.0.1:11434",
    timeout: int = 45,
) -> Optional[Dict[str, Any]]:
    prompt = (
        f"You are writing factual B2B social media posts for ONSFC Agri Solutions (India) on {date_str}.\n"
        f"Division: {track['division']}\n"
        f"Headline: {track['headline']}\n"
        f"Verified Facts: {track['proof_points']}\n"
        f"CTA: WhatsApp {WHATSAPP_NUM} or portal {PORTAL_URL}\n"
        f"Do NOT invent prices, fake testimonials, or unverified certifications.\n"
        f"Return STRICT JSON with keys:\n"
        f"- linkedin_text (120-200 words)\n"
        f"- instagram_caption (concise hook + bullets + hashtags)\n"
        f"- youtube_title (under 95 chars)\n"
        f"- youtube_script (35-second spoken Shorts script)\n"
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


def pick_track_for_date(date_obj: datetime.date, track_override: str = "") -> Dict[str, str]:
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
            # Text draft ready in Postiz dashboard (user/media script attaches Reel/Image before schedule)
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
        # YouTube requires an MP4 upload; kept in local script kit unless media uploaded explicitly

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
    md = (
        f"# ONSFC 6-Platform Marketing Kit ({date_str})\n"
        f"- **Track:** {pack['division']}\n"
        f"- **Generator:** `{pack['generated_by']}`\n\n"
        f"## 1. LinkedIn\n{pl['linkedin']['text']}\n\n"
        f"## 2. Instagram (Caption + Reels Hook)\n{pl['instagram']['caption']}\n\n"
        f"## 3. YouTube Shorts\n**Title:** {pl['youtube_shorts']['title']}\n\n**Script:**\n{pl['youtube_shorts']['script']}\n\n"
        f"## 4. Threads\n{pl['threads']['text']}\n\n"
        f"## 5. Reddit ({pl['reddit']['subreddit']})\n**Title:** {pl['reddit']['title']}\n\n{pl['reddit']['body']}\n\n"
        f"## 6. X / Twitter\n{pl['x']['text']}\n"
    )
    md_path = day_dir / f"{pack['track_id']}.md"
    md_path.write_text(md, encoding="utf-8")
    return day_dir


def main() -> int:
    parser = argparse.ArgumentParser(description="ONSFC 6-Platform Content Generator & Postiz Publisher")
    parser.add_argument("--track", choices=[t["track_id"] for t in DIVISION_TRACKS], default="")
    parser.add_argument("--all-tracks", action="store_true", help="Generate packs for all 3 divisions")
    parser.add_argument("--model", default="qwen3-vl:2b-instruct")
    parser.add_argument("--use-ollama", action="store_true", help="Draft fresh variations via local Ollama (127.0.0.1:11434); default uses instant zero-RAM verified templates")
    parser.add_argument("--postiz-url", default="http://127.0.0.1:4200/api")
    parser.add_argument("--publish-postiz", action="store_true", help="Push generated posts into Postiz public API")
    parser.add_argument("--mode", choices=["draft", "schedule", "now"], default="draft")
    parser.add_argument("--skip-x", action="store_true", help="Skip X/Twitter paid-credit channel")
    args = parser.parse_args()

    ist_tz = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    today = datetime.datetime.now(ist_tz).date()
    date_str = today.isoformat()
    tracks = DIVISION_TRACKS if args.all_tracks else [pick_track_for_date(today, args.track)]

    generated: List[Dict[str, Any]] = []
    out_dir = SOCIAL_DIR / date_str
    for tr in tracks:
        pack = generate_with_ollama(tr, date_str, model=args.model) if args.use_ollama else None
        if pack is None:
            pack = build_fallback_pack(tr, date_str)
        out_dir = save_social_kit(pack, date_str)
        generated.append({"track_id": pack["track_id"], "generated_by": pack["generated_by"]})

    postiz_result: Dict[str, Any] = {"pushed": False, "reason": "Local kit mode (--publish-postiz not requested)"}
    if args.publish_postiz:
        penv = load_postiz_env()
        api_key = os.environ.get("POSTIZ_API_KEY", "").strip() or penv.get("POSTIZ_API_KEY", "")
        if not api_key:
            postiz_result = {"pushed": False, "reason": "POSTIZ_API_KEY not set yet (create workspace at http://localhost:4200 -> Settings -> Public API Key)"}
        else:
            st, integrations = postiz_request(args.postiz_url, api_key, "GET", "/public/v1/integrations")
            if st != 200 or not isinstance(integrations, list):
                postiz_result = {"pushed": False, "http_status": st, "detail": integrations}
            elif not integrations:
                postiz_result = {"pushed": False, "reason": "No social channels connected yet in Postiz dashboard"}
            else:
                # Publish primary track pack
                primary_pack_file = out_dir / f"{tracks[0]['track_id']}.json"
                primary_pack = json.loads(primary_pack_file.read_text(encoding="utf-8"))
                payload = build_postiz_payload(primary_pack, integrations, mode=args.mode, include_x=not args.skip_x)
                if not payload["posts"]:
                    postiz_result = {"pushed": False, "reason": "No matching text-capable connected channels (or media required for YouTube)"}
                else:
                    pst, presp = postiz_request(args.postiz_url, api_key, "POST", "/public/v1/posts", payload)
                    postiz_result = {"pushed": pst in (200, 201), "http_status": pst, "response": presp}

    print(json.dumps({
        "date_ist": date_str,
        "output_dir": str(out_dir),
        "packs": generated,
        "postiz": postiz_result,
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
