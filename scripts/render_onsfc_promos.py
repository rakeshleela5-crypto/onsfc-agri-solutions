#!/usr/bin/env python3
"""
ONSFC Zero-Cost Multi-Scene Ad Video & Poster Renderer (HyperFrames + Playwright + FFmpeg).

Generates deterministic HyperFrames-spec HTML storyboards
(`data-composition-id="main"`, `window.__timelines["main"]`) for Divisions 1, 2 & 3
and renders broadcast-ready H.264 + AAC MP4 videos at Rs.0 cost:
  - short (45s, <60s): Meta Reels / Instagram Reels / YouTube Shorts / Google Demand Gen
  - long  (68s, >60s): LinkedIn Video / YouTube Standard / Google In-Stream / Drive Buyer Pitch
  - 1x1 ad poster PNG (1080x1080) for Meta & LinkedIn carousel/single-image ads
"""

from __future__ import annotations

import argparse
import datetime
import html
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
SOCIAL_DIR = ROOT / "data" / "social"
PORTAL_DISPLAY = "onsfc-agri-solutions.rakeshleela5.workers.dev"
WHATSAPP_DISPLAY = "+91 9390553301"

ASPECTS: Dict[str, Tuple[int, int]] = {
    "9x16": (1080, 1920),
    "16x9": (1920, 1080),
    "1x1": (1080, 1080),
}

CUT_PROFILES: Dict[str, Dict[str, float]] = {
    # 5 scenes * 9.6s - 4 * 0.75s = 45.0s exact (<60s Reels/Shorts/Meta Ad cap)
    "short": {"scene_dur": 9.6, "fade_dur": 0.75, "scenes": 5, "total_sec": 45.0},
    # 6 scenes * 12.0s - 5 * 0.8s = 68.0s exact (>60s YouTube/LinkedIn deep B2B explainer)
    "long": {"scene_dur": 12.0, "fade_dur": 0.8, "scenes": 6, "total_sec": 68.0},
}

VIDEO_SPECS: Dict[str, Dict[str, Any]] = {
    "div1_staples": {
        "badge": "DIVISION 1  |  4-STATE AGRI & INSTITUTIONAL HUB",
        "headline": "Farm-Direct Aged Sona Masoori, Toor Dal & Groundnuts",
        "subhead": "Contracted across 5,000+ Gooty & Bagepalli dryland farmers — pneumatic Sortex cleaned (<8.5% moisture).",
        "stats": [
            ("231,285", "Domestic Buyers"),
            ("25 kg", "Hostel & Kirana Trial"),
            ("10-25 MT", "Lorry Dispatch + GST"),
        ],
        "accent": "#22c55e",
        "accent2": "#f59e0b",
        "scenes": [
            {
                "kicker": "01 / STOP MANDI MARKUPS",
                "title": "Paying 12-18% Too Much to Mandi & Commission Middlemen?",
                "body": "Wholesale kiranas, college hostels, dal mills & hotels across AP, Karnataka, Telangana & Tamil Nadu lose margin to multi-layer brokerage and moisture shrinkage.",
                "cards": [("12-18%", "Hidden Broker Layers"), ("<8.5%", "Guaranteed Moisture"), ("0%", "Middleman Commission")],
            },
            {
                "kicker": "02 / ORIGIN FARM HUB",
                "title": "Procured Straight from 5,000+ Gooty & Bagepalli Dryland Farmers",
                "body": "Our NH-44 Gooty Corridor first-mile hub aggregates graded harvests directly from contracted village clusters with digital calibration.",
                "cards": [("24", "Gooty Villages"), ("NH-44", "First-Mile Hub"), ("5,000+", "Contract Farmers")],
            },
            {
                "kicker": "03 / CORE DRY STAPLES",
                "title": "Aged Sona Masoori Rice, Unpolished Toor Dal & Bold Groundnuts",
                "body": "100% non-perishable dry commodities — pneumatic de-stoned, Sortex cleaned, and packed in uniform 25kg & 50kg machine-stitched bags.",
                "cards": [("12-Mo Aged", "Sona Masoori"), ("Sortex Clean", "Toor & Chana Dal"), ("Bold Kernels", "Groundnut & Maize")],
            },
            {
                "kicker": "04 / TRIAL TO FULL LORRY",
                "title": "Start With a 25kg Kitchen Trial Bag Before Booking 10-25 MT Loads",
                "body": "Zero-risk quality check for hostels, caterers, supermarkets & oil/dal processors. Full GST invoicing and transparent EXW / delivered billing.",
                "cards": [("25 kg", "Trial Sample Bag"), ("10-25 MT", "Bulk Lorry Loads"), ("100% GST", "Compliant Billing")],
            },
            {
                "kicker": "05 / FOUR-STATE REACH",
                "title": "Trusted Supply Architecture Across 231,285 Verified Domestic Buyers",
                "body": "Dedicated overnight dispatch covering Anantapur, Kurnool, Bengaluru, Hyderabad & Chennai institutional and wholesale belts.",
                "cards": [("134,812", "Kirana & Wholesalers"), ("43,756", "Hostels & Hotels"), ("40,662", "Mills & Food Units")],
            },
            {
                "kicker": "06 / BOOK TODAY'S RATE CARD",
                "title": "Lock Your 25kg Trial or Spot EXW Gooty Lorry Quote Now",
                "body": "Message your required tonnage and delivery pincode on WhatsApp or our live portal for same-day mill & dispatch confirmation.",
                "cards": ["+91 9390553301", "WhatsApp Direct", "25kg Trial", "Same-Day Quote", "Zero Brokers", "NH-44 Dispatch"],
            },
        ],
    },
    "div2_exim": {
        "badge": "DIVISION 2  |  US, CANADA, EU & GCC TRADE DEALS",
        "headline": "Direct South India Factory & Agri-Spice Exports",
        "subhead": "Consolidated container lots across Apparel, Leather, Marine, Auto Parts, Granite & Curcumin via Chennai & Mangaluru ports.",
        "stats": [
            ("9,169", "Audited Makers"),
            ("10,365", "Global EXIM Buyers"),
            ("16", "Tariff-Advantaged Lanes"),
        ],
        "accent": "#38bdf8",
        "accent2": "#a78bfa",
        "scenes": [
            {
                "kicker": "01 / TRADE-DEAL ADVANTAGE",
                "title": "Capture 0% Duty Lanes Across USA, Canada CEPA, EU FTA & GCC",
                "body": "Global importers & Indian merchant exporters are shifting orders to verified South India makers across tariff-cut export corridors.",
                "cards": [("CA 18%->0%", "Apparel & Textiles"), ("CA 20%->0%", "Leather & Footwear"), ("US & EU", "Tariff-Free Lanes")],
            },
            {
                "kicker": "02 / 9,169 AUDITED MAKERS",
                "title": "Direct Factory Capacity Across Tamil Nadu, Karnataka, AP & Telangana",
                "body": "ONSFC bridges audited Tirupur/Bengaluru/Ambur/Guntur manufacturers straight to merchant exporters and overseas buying desks.",
                "cards": [("9,169", "Verified Makers"), ("16", "EXIM Trade Tracks"), ("10,365", "Tracked Importers")],
            },
            {
                "kicker": "03 / 9 CORE EXPORT BASKETS",
                "title": "Apparel, Leather, Seafood, Auto Parts, Pharma, Granite & Spices",
                "body": "Export-grade consolidation across Garments, Tanneries, Frozen Marine, Precision Components, Wooden Decor, Curcumin, Rice & Pulses.",
                "cards": [("Textiles & Leather", "Tirupur · Ambur"), ("Auto & Aerospace", "BLR · Chennai"), ("Spices & Rice", "Guntur · Gooty")],
            },
            {
                "kicker": "04 / PORT & CONTAINER DESK",
                "title": "FOB / CIF Consolidation via Chennai, Krishnapatnam & Mangaluru",
                "body": "Export packaging, CFS container stuffing, phytosanitary checks, and factory verification handled cleanly from origin plant to vessel.",
                "cards": [("Chennai", "SEZ & Container"), ("Krishnapatnam", "AP Bulk Gate"), ("Mangaluru", "Marine & Cargo")],
            },
            {
                "kicker": "05 / SPEC-TO-QUOTE IN 24 HRS",
                "title": "Share Your Buyer Target Price, HS Code & Container Volume",
                "body": "We match audited South India factory slots within 24 hours with sample dispatch and transparent factory-gate costing.",
                "cards": [("LCL / FCL", "Container Flexible"), ("Factory Direct", "Sample Approval"), ("100% Tracked", "Export Docs")],
            },
            {
                "kicker": "06 / SUBMIT EXPORT RFQ NOW",
                "title": "Send Your Active Export Specs to ONSFC Trade Desk Today",
                "body": "Message on WhatsApp +91 9390553301 or upload requirements on our live EXIM RFQ portal for factory quotations.",
                "cards": ["+91 9390553301", "EXIM Trade Desk", "FOB / CIF", "9,169 Makers", "Zero Friction", "Fast Sample"],
            },
        ],
    },
    "div3_byproducts": {
        "badge": "DIVISION 3  |  BIOMASS FUEL & MILL BYPRODUCTS",
        "headline": "Daily Dry Rice Husk, 90mm Briquettes & Haulms",
        "subhead": "Uninterrupted FOR lorry loads serving brick kilns, AAC block plants, paper mills, cattle feed mills & dairy farms.",
        "stats": [
            ("9,187", "Industrial Buyers"),
            ("3,479", "Rice Husk Plants"),
            ("3,082", "Haulm & Feed Units"),
        ],
        "accent": "#fb923c",
        "accent2": "#34d399",
        "scenes": [
            {
                "kicker": "01 / END BOILER FUEL SHORTAGES",
                "title": "Running Short on Low-Moisture Steam Fuel or Dairy Fodder?",
                "body": "Brick kilns, AAC autoclaves, solvent plants & feed mills cannot afford wet fuel shutdowns or sudden seasonal price spikes.",
                "cards": [("Dry Fuel", "Consistent GCV"), ("Year-Round", "Mill Aggregation"), ("On-Time", "FOR Factory Gate")],
            },
            {
                "kicker": "02 / RICE HUSK & BRIQUETTES",
                "title": "Daily Bulk Dry Rice Husk, 90mm White Coal & RHA Silica",
                "body": "Contracted directly at high-capacity AP, Telangana & Karnataka rice mills with steady daily tipper and container-body lorry flow.",
                "cards": [("3,479", "Husk Buyers"), ("90mm", "Biomass Briquettes"), ("RHA Silica", "Industrial Ash")],
            },
            {
                "kicker": "03 / HAULMS & OILSEED DOC",
                "title": "Sun-Dried Baled Groundnut Haulms, Cottonseed & Groundnut DOC",
                "body": "High-protein dry fodder bales and solvent DOC sourced across Rayalaseema & Chitradurga belts for dairies & feed plants.",
                "cards": [("3,082", "Feed & Dairy Units"), ("Sun-Dried", "Baled Haulms"), ("DOC & Cake", "Feed Mills")],
            },
            {
                "kicker": "04 / MILL GATE TO PLANT GATE",
                "title": "Hydraulic-Baled Fodder & Tarpaulin-Protected Lorry Dispatches",
                "body": "Compact baled loading maximizes payload tonnage per trip and protects moisture integrity straight to your boiler yard.",
                "cards": [("10-25 MT", "Flexible Tippers"), ("Moisture Safe", "Tarpaulin Covered"), ("GST Ready", "Weighbridge Slip")],
            },
            {
                "kicker": "05 / COMPLETE B2B ECOSYSTEM",
                "title": "Serving 9,187 Verified Industrial & Agro-Processing Plants",
                "body": "Plus Coconut Shell Charcoal, Export Corrugated Cartons, and Wooden Pallets aggregated cleanly across South India hubs.",
                "cards": [("Brick & AAC", "Kiln Boilers"), ("Paper & Mills", "Steam Generation"), ("Dairy & Feed", "Compounded Units")],
            },
            {
                "kicker": "06 / BOOK WEEKLY TONNAGE NOW",
                "title": "Lock Your Monthly Rice Husk, Briquette or Haulms Supply",
                "body": "WhatsApp your unloading location and daily MT requirement to +91 9390553301 for today's delivered FOR plant quote.",
                "cards": ["+91 9390553301", "FOR Plant Quote", "Daily Dispatches", "Weighbridge Proof", "Zero Delays", "Annual Supply"],
            },
        ],
    },
}


def build_hyperframes_html(
    track_id: str,
    aspect: str,
    duration_sec: float = 45.0,
    scene_index: Optional[int] = None,
) -> str:
    """Build deterministic HyperFrames-spec HTML for full video or a specific beat scene."""
    spec = VIDEO_SPECS[track_id]
    w, h = ASPECTS[aspect]
    vertical = aspect == "9x16"
    square = aspect == "1x1"

    scenes = spec["scenes"]
    idx = 0 if scene_index is None else max(0, min(len(scenes) - 1, scene_index))
    sc = scenes[idx]

    badge = html.escape(spec["badge"])
    kicker = html.escape(sc["kicker"]) if scene_index is not None else badge
    headline = html.escape(sc["title"]) if scene_index is not None else html.escape(spec["headline"])
    subhead = html.escape(sc["body"]) if scene_index is not None else html.escape(spec["subhead"])
    accent = spec["accent"]
    accent2 = spec["accent2"]

    raw_cards = sc["cards"] if scene_index is not None else spec["stats"]
    norm_cards: List[Tuple[str, str]] = []
    for item in raw_cards[:3]:
        if isinstance(item, tuple):
            norm_cards.append(item)
        else:
            norm_cards.append((str(item), "ONSFC Verified"))
    if isinstance(raw_cards[0], str) and len(raw_cards) >= 6:
        norm_cards = [(raw_cards[0], raw_cards[1]), (raw_cards[2], raw_cards[3]), (raw_cards[4], raw_cards[5])]

    stat_cards_html = "\n".join(
        f"""
        <div class="stat-card" data-stat-idx="{c_idx}">
          <div class="stat-val">{html.escape(val)}</div>
          <div class="stat-lbl">{html.escape(lbl)}</div>
        </div>
        """
        for c_idx, (val, lbl) in enumerate(norm_cards)
    )

    h1_size = "68px" if vertical else ("58px" if square else "64px")
    sub_size = "32px" if vertical else ("28px" if square else "29px")
    pad_y = "136px" if vertical else ("68px" if square else "62px")
    pad_x = "68px" if vertical else ("70px" if square else "96px")
    stat_cols = "1fr" if vertical else "repeat(3, 1fr)"
    step_label = f"BEAT {idx + 1} / {len(scenes)}"

    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={w}, height={h}" />
    <title>ONSFC {html.escape(track_id)} scene {idx + 1} ({aspect})</title>
    <style>
      * {{ box-sizing: border-box; }}
      html, body {{
        margin: 0; padding: 0; width: {w}px; height: {h}px; overflow: hidden;
        background: #060b14; color: #f8fafc;
        font-family: "Segoe UI", "Inter", system-ui, -apple-system, sans-serif;
      }}
      #root {{ position: relative; width: {w}px; height: {h}px; overflow: hidden; }}
      .bg-layer {{
        position: absolute; inset: 0;
        background:
          radial-gradient(circle at 82% 16%, {accent}33 0%, transparent 45%),
          radial-gradient(circle at 16% 84%, {accent2}29 0%, transparent 50%),
          linear-gradient(155deg, #050a12 0%, #0d182b 55%, #07111e 100%);
      }}
      .grid-overlay {{
        position: absolute; inset: 0;
        background-image:
          linear-gradient(rgba(255,255,255,0.035) 1px, transparent 1px),
          linear-gradient(90deg, rgba(255,255,255,0.035) 1px, transparent 1px);
        background-size: 64px 64px;
      }}
      .clip {{
        position: absolute; inset: 0;
        padding: {pad_y} {pad_x};
        display: flex; flex-direction: column; justify-content: space-between;
      }}
      .top-bar {{ display: flex; align-items: center; justify-content: space-between; gap: 16px; }}
      .brand {{ display: inline-flex; align-items: center; gap: 14px; font-size: {"26px" if square else "28px"}; font-weight: 800; letter-spacing: 0.06em; color: #fff; }}
      .brand-dot {{ width: 18px; height: 18px; border-radius: 50%; background: {accent}; box-shadow: 0 0 24px {accent}; }}
      .badge {{
        display: inline-block; padding: 12px 24px; border-radius: 999px;
        background: {accent}24; border: 2px solid {accent}99; color: {accent};
        font-size: {"24px" if vertical else "21px"}; font-weight: 800; letter-spacing: 0.06em; margin-bottom: 24px;
      }}
      h1 {{ margin: 0 0 22px 0; font-size: {h1_size}; line-height: 1.09; font-weight: 800; color: #fff; letter-spacing: -0.02em; }}
      .subhead {{ margin: 0; font-size: {sub_size}; line-height: 1.38; color: #cbd5e1; max-width: {"100%" if (vertical or square) else "86%"}; }}
      .stats-grid {{ display: grid; grid-template-columns: {stat_cols}; gap: {"20px" if vertical else "22px"}; margin: {"26px 0" if vertical else "18px 0"}; }}
      .stat-card {{
        background: rgba(15, 23, 42, 0.84); border: 1.5px solid rgba(255, 255, 255, 0.16);
        border-left: 6px solid {accent}; border-radius: 18px; padding: {"24px 28px" if vertical else "20px 24px"};
      }}
      .stat-val {{ font-size: {"46px" if vertical else ("38px" if square else "42px")}; font-weight: 800; color: #fff; line-height: 1.08; }}
      .stat-lbl {{ margin-top: 8px; font-size: {"24px" if vertical else "20px"}; font-weight: 600; color: {accent}; }}
      .cta-box {{
        background: linear-gradient(90deg, {accent}26 0%, rgba(15,23,42,0.94) 100%);
        border: 2px solid {accent}; border-radius: 20px; padding: {"26px 30px" if vertical else "20px 28px"};
        display: flex; flex-direction: {"column" if vertical else "row"};
        justify-content: space-between; align-items: {"flex-start" if vertical else "center"}; gap: 12px;
      }}
      .cta-title {{ font-size: {"26px" if vertical else "22px"}; font-weight: 700; color: #f8fafc; }}
      .cta-phone {{ font-size: {"38px" if vertical else "32px"}; font-weight: 800; color: {accent}; }}
      .cta-url {{ font-size: {"21px" if vertical else "19px"}; color: #94a3b8; margin-top: 4px; }}
      .progress-wrap {{ position: absolute; left: 0; right: 0; bottom: 0; height: 10px; background: rgba(255,255,255,0.08); }}
      .progress-fill {{ height: 100%; width: 0%; background: linear-gradient(90deg, {accent}, {accent2}); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-width="{w}" data-height="{h}" data-duration="{duration_sec}">
      <div class="bg-layer"></div>
      <div class="grid-overlay"></div>
      <section id="main-scene" class="clip" data-start="0" data-duration="{duration_sec}" data-track-index="1">
        <div class="top-bar" id="el-top">
          <div class="brand"><span class="brand-dot"></span>ONSFC AGRI SOLUTIONS</div>
          <div style="font-size:20px;color:#94a3b8;font-weight:700;">GOOTY HUB  |  {step_label}</div>
        </div>
        <div id="el-hero">
          <div class="badge">{kicker}</div>
          <h1>{headline}</h1>
          <p class="subhead">{subhead}</p>
        </div>
        <div class="stats-grid" id="el-stats">{stat_cards_html}</div>
        <div class="cta-box" id="el-cta">
          <div>
            <div class="cta-title">Direct Sample Bag, Lorry or Container Quote</div>
            <div class="cta-url">{PORTAL_DISPLAY}</div>
          </div>
          <div class="cta-phone">WhatsApp {WHATSAPP_DISPLAY}</div>
        </div>
      </section>
      <div class="progress-wrap"><div class="progress-fill" id="progress-fill"></div></div>
    </div>
    <script>
      const DURATION = {duration_sec};
      function clamp01(x) {{ return Math.max(0, Math.min(1, x)); }}
      function easeOut(x) {{ const c = clamp01(x); return 1 - Math.pow(1 - c, 3); }}
      function setAnim(el, prog, yOffset) {{
        if (!el) return;
        const e = easeOut(prog);
        el.style.opacity = String(e);
        el.style.transform = `translate3d(0, ${{(1 - e) * yOffset}}px, 0)`;
      }}
      function applyTime(t) {{
        const sec = Math.max(0, Math.min(DURATION, Number(t) || 0));
        setAnim(document.getElementById("el-top"), sec / 0.5, -20);
        setAnim(document.getElementById("el-hero"), (sec - 0.1) / 0.6, 36);
        document.querySelectorAll(".stat-card").forEach((card, idx) => {{
          setAnim(card, (sec - (0.6 + idx * 0.25)) / 0.55, 28);
        }});
        setAnim(document.getElementById("el-cta"), (sec - 1.4) / 0.55, 28);
        const pf = document.getElementById("progress-fill");
        if (pf) pf.style.width = `${{(sec / DURATION) * 100}}%`;
      }}
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = {{
        duration: () => DURATION,
        seek: (t) => applyTime(t),
        pause: () => {{}},
        progress: (p) => applyTime((Number(p) || 0) * DURATION),
      }};
      applyTime(DURATION);
    </script>
  </body>
</html>
"""


def find_ffmpeg() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    candidate = Path(r"C:\ffmpeg\bin\ffmpeg.exe")
    if candidate.exists():
        return str(candidate)
    raise FileNotFoundError("ffmpeg executable not found on PATH or C:\\ffmpeg\\bin\\ffmpeg.exe")


def build_ffmpeg_command(out_mp4: Path, fps: int = 24) -> List[str]:
    """Single-pipe image2pipe command (kept compatible with unit tests & single-frame renders)."""
    return [
        find_ffmpeg(),
        "-y",
        "-f", "image2pipe",
        "-vcodec", "png",
        "-framerate", str(fps),
        "-i", "-",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(out_mp4),
    ]


def build_multiscene_ffmpeg_command(
    scene_pngs: List[Path],
    out_mp4: Path,
    width: int,
    height: int,
    scene_dur: float,
    fade_dur: float,
    fps: int = 24,
) -> List[str]:
    """Stitch N scene PNGs with smooth xfade transitions, moving progress bar, and stereo AAC audio."""
    ffmpeg_bin = find_ffmpeg()
    n = len(scene_pngs)
    total_sec = round(n * scene_dur - (n - 1) * fade_dur, 3)

    cmd: List[str] = [ffmpeg_bin, "-y"]
    for png in scene_pngs:
        cmd.extend(["-loop", "1", "-t", f"{scene_dur:.3f}", "-i", str(png)])
    # Silent stereo audio stream so Meta Ads / Reels / YouTube never reject audio-less MP4
    cmd.extend(["-f", "lavfi", "-t", f"{total_sec:.3f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100"])

    transitions = ["smoothleft", "wipeup", "slideleft", "fadeblack", "smoothright"]
    filters: List[str] = [f"[{i}:v]fps={fps},format=yuv420p[v{i}]" for i in range(n)]

    prev = "v0"
    for idx in range(1, n):
        offset = round(idx * (scene_dur - fade_dur), 3)
        trans = transitions[(idx - 1) % len(transitions)]
        nxt = f"xf{idx}"
        filters.append(f"[{prev}][v{idx}]xfade=transition={trans}:duration={fade_dur:.3f}:offset={offset:.3f}[{nxt}]")
        prev = nxt

    # Continuous bottom emerald/amber progress bar advancing linearly over full video duration
    bar_h = 10
    bar_y = max(0, height - bar_h)
    filters.append(
        f"[{prev}]drawbox=x=0:y={bar_y}:w='max(1,iw*t/{total_sec:.3f})':h={bar_h}:color=0x22c55e@0.95:t=fill[vout]"
    )

    cmd.extend([
        "-filter_complex", ";".join(filters),
        "-map", "[vout]",
        "-map", f"{n}:a",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        "-movflags", "+faststart",
        str(out_mp4),
    ])
    return cmd


def render_multiscene_cut(
    track_id: str,
    aspect: str,
    cut: str,
    vid_dir: Path,
    src_dir: Path,
    fps: int = 24,
) -> Dict[str, Any]:
    """Snapshot HyperFrames scenes in Chromium and assemble fast multi-scene MP4 via FFmpeg."""
    from playwright.sync_api import sync_playwright

    prof = CUT_PROFILES[cut]
    n_scenes = int(prof["scenes"])
    scene_dur = prof["scene_dur"]
    fade_dur = prof["fade_dur"]
    total_sec = prof["total_sec"]
    w, h = ASPECTS[aspect]

    vid_dir.mkdir(parents=True, exist_ok=True)
    comp_dir = src_dir / f"{track_id}_{aspect}_{cut}"
    comp_dir.mkdir(parents=True, exist_ok=True)
    out_mp4 = vid_dir / f"onsfc_{track_id}_{aspect}_{cut}_{int(total_sec)}s.mp4"

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        scene_pngs: List[Path] = []
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
                for s_idx in range(n_scenes):
                    html_file = comp_dir / f"scene_{s_idx + 1}.html"
                    html_file.write_text(
                        build_hyperframes_html(track_id, aspect, duration_sec=total_sec, scene_index=s_idx),
                        encoding="utf-8",
                    )
                    page.goto(html_file.resolve().as_uri(), wait_until="load")
                    page.evaluate("(sec) => window.__timelines['main'].seek(sec)", total_sec)
                    png_path = tmp_dir / f"scene_{s_idx + 1}.png"
                    page.screenshot(path=str(png_path), type="png")
                    scene_pngs.append(png_path)
            finally:
                browser.close()

        cmd = build_multiscene_ffmpeg_command(scene_pngs, out_mp4, w, h, scene_dur, fade_dur, fps=fps)
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if proc.returncode != 0:
            raise RuntimeError(f"FFmpeg failed ({proc.returncode}): {proc.stderr[-500:]}")

    return {
        "track_id": track_id,
        "aspect": aspect,
        "cut": cut,
        "duration_sec": total_sec,
        "resolution": f"{w}x{h}",
        "scenes": n_scenes,
        "mp4_path": str(out_mp4),
        "size_bytes": out_mp4.stat().st_size,
    }


def render_ad_poster(track_id: str, vid_dir: Path, src_dir: Path) -> Dict[str, Any]:
    """Render 1080x1080 Meta & LinkedIn ad card PNG cleanly from HyperFrames scene 1."""
    from playwright.sync_api import sync_playwright

    vid_dir.mkdir(parents=True, exist_ok=True)
    comp_dir = src_dir / f"{track_id}_1x1_poster"
    comp_dir.mkdir(parents=True, exist_ok=True)
    html_file = comp_dir / "index.html"
    html_file.write_text(build_hyperframes_html(track_id, "1x1", duration_sec=1.0, scene_index=2), encoding="utf-8")
    out_png = vid_dir / f"onsfc_{track_id}_1080x1080_ad.png"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 1080, "height": 1080}, device_scale_factor=1)
            page.goto(html_file.resolve().as_uri(), wait_until="load")
            page.evaluate("() => window.__timelines['main'].seek(1.0)")
            page.screenshot(path=str(out_png), type="png")
        finally:
            browser.close()

    return {"track_id": track_id, "png_path": str(out_png), "size_bytes": out_png.stat().st_size}


def main() -> int:
    parser = argparse.ArgumentParser(description="ONSFC HyperFrames + FFmpeg Zero-Cost Multi-Scene Video Renderer")
    parser.add_argument("--track", choices=sorted(VIDEO_SPECS.keys()), default="")
    parser.add_argument("--all-tracks", action="store_true", help="Build all 3 division videos")
    parser.add_argument("--aspect", choices=["9x16", "16x9", "both"], default="9x16")
    parser.add_argument("--cut", choices=["short", "long", "both"], default="both", help="short=45s (<60s), long=68s (>60s)")
    parser.add_argument("--with-posters", action="store_true", help="Also render 1080x1080 Meta/LinkedIn ad PNG cards")
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--html-only", action="store_true", help="Only generate HyperFrames HTML compositions")
    args = parser.parse_args()

    ist_tz = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    today_str = datetime.datetime.now(ist_tz).date().isoformat()
    tracks = list(VIDEO_SPECS.keys()) if args.all_tracks else ([args.track] if args.track else ["div1_staples"])
    aspects = ["9x16", "16x9"] if args.aspect == "both" else [args.aspect]
    cuts = ["short", "long"] if args.cut == "both" else [args.cut]

    day_dir = SOCIAL_DIR / today_str
    src_dir = day_dir / "video_src"
    vid_dir = day_dir / "videos"

    rendered_videos: List[Dict[str, Any]] = []
    rendered_posters: List[Dict[str, Any]] = []

    for tid in tracks:
        if args.with_posters and not args.html_only:
            rendered_posters.append(render_ad_poster(tid, vid_dir, src_dir))
        for cut in cuts:
            prof = CUT_PROFILES[cut]
            for asp in aspects:
                if args.html_only:
                    comp_dir = src_dir / f"{tid}_{asp}_{cut}"
                    comp_dir.mkdir(parents=True, exist_ok=True)
                    h_path = comp_dir / "scene_1.html"
                    h_path.write_text(
                        build_hyperframes_html(tid, asp, duration_sec=prof["total_sec"], scene_index=0),
                        encoding="utf-8",
                    )
                    rendered_videos.append({"track_id": tid, "aspect": asp, "cut": cut, "html": str(h_path)})
                else:
                    rendered_videos.append(render_multiscene_cut(tid, asp, cut, vid_dir, src_dir, fps=args.fps))

    print(json.dumps({"date_ist": today_str, "videos": rendered_videos, "posters": rendered_posters}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
