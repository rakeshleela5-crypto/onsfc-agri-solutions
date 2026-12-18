#!/usr/bin/env python3
"""
ONSFC Zero-Cost Video Promo Renderer (HyperFrames HTML Spec + Playwright + FFmpeg).

Generates deterministic seekable HyperFrames-compatible HTML compositions
(`data-composition-id="main"`, `window.__timelines["main"]`) for ONSFC Divisions
1, 2 & 3 in both vertical `9:16` (Instagram Reels / YouTube Shorts) and landscape
`16:9` (LinkedIn / Reddit / X / YouTube), and streams frames directly into local
`ffmpeg.exe` (`libx264`, `yuv420p`, `+faststart`) — Rs.0 cost, zero temporary
PNG disk bloat, and zero external paid video APIs.
"""

from __future__ import annotations

import argparse
import datetime
import html
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
SOCIAL_DIR = ROOT / "data" / "social"
PORTAL_DISPLAY = "onsfc-agri-solutions.rakeshleela5.workers.dev"
WHATSAPP_DISPLAY = "+91 9390553301"

VIDEO_SPECS: Dict[str, Dict[str, Any]] = {
    "div1_staples": {
        "badge": "DIVISION 1  |  4-STATE AGRI & FOOD HUB",
        "headline": "Farm-Direct Aged Sona Masoori, Toor Dal & Groundnuts",
        "subhead": "Procured directly from 5,000+ Gooty & Bagepalli dryland farmers — pneumatic Sortex cleaned (<8.5% moisture).",
        "stats": [
            ("231,285", "Domestic Buyers"),
            ("25 kg", "Hostel & Kirana Trial"),
            ("10-25 MT", "Lorry Dispatch + GST"),
        ],
        "accent": "#22c55e",
        "accent2": "#f59e0b",
    },
    "div2_exim": {
        "badge": "DIVISION 2  |  US, CANADA, EU & GCC TRADE DEALS",
        "headline": "Direct South India Factory & Agri-Spice Exports",
        "subhead": "Consolidated container lots across Apparel, Leather, Marine, Auto Parts, Granite, Curcumin & Rice via Chennai/Mangaluru.",
        "stats": [
            ("9,169", "Audited Makers"),
            ("10,365", "Global EXIM Buyers"),
            ("16", "Tariff-Advantaged Lanes"),
        ],
        "accent": "#38bdf8",
        "accent2": "#a78bfa",
    },
    "div3_byproducts": {
        "badge": "DIVISION 3  |  BIOMASS FUEL & MILL BYPRODUCTS",
        "headline": "Daily Dry Rice Husk, 90mm Briquettes & Haulms",
        "subhead": "Uninterrupted FOR lorry loads for brick kilns, AAC block plants, paper mills, cattle feed mills & dairy farms.",
        "stats": [
            ("9,187", "Industrial Buyers"),
            ("3,479", "Rice Husk Plants"),
            ("3,082", "Haulm & Feed Units"),
        ],
        "accent": "#fb923c",
        "accent2": "#34d399",
    },
}

ASPECTS: Dict[str, Tuple[int, int]] = {
    "9x16": (1080, 1920),
    "16x9": (1920, 1080),
}


def build_hyperframes_html(track_id: str, aspect: str, duration_sec: float = 8.0) -> str:
    """Build a self-contained deterministic HyperFrames-spec HTML composition."""
    spec = VIDEO_SPECS[track_id]
    w, h = ASPECTS[aspect]
    vertical = aspect == "9x16"

    badge = html.escape(spec["badge"])
    headline = html.escape(spec["headline"])
    subhead = html.escape(spec["subhead"])
    accent = spec["accent"]
    accent2 = spec["accent2"]

    stat_cards_html = "\n".join(
        f"""
        <div class="stat-card" data-stat-idx="{idx}">
          <div class="stat-val">{html.escape(val)}</div>
          <div class="stat-lbl">{html.escape(lbl)}</div>
        </div>
        """
        for idx, (val, lbl) in enumerate(spec["stats"])
    )

    h1_size = "74px" if vertical else "68px"
    sub_size = "34px" if vertical else "30px"
    pad_x = "72px" if vertical else "104px"
    stat_cols = "1fr" if vertical else "repeat(3, 1fr)"

    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={w}, height={h}" />
    <title>ONSFC {html.escape(track_id)} ({aspect})</title>
    <style>
      * {{ box-sizing: border-box; }}
      html, body {{
        margin: 0;
        padding: 0;
        width: {w}px;
        height: {h}px;
        overflow: hidden;
        background: #070d17;
        color: #f8fafc;
        font-family: "Segoe UI", "Inter", system-ui, -apple-system, sans-serif;
      }}
      #root {{
        position: relative;
        width: {w}px;
        height: {h}px;
        overflow: hidden;
      }}
      .bg-layer {{
        position: absolute;
        inset: 0;
        background:
          radial-gradient(circle at 80% 18%, {accent}2e 0%, transparent 45%),
          radial-gradient(circle at 18% 85%, {accent2}26 0%, transparent 50%),
          linear-gradient(155deg, #060b14 0%, #0d1829 55%, #07111e 100%);
      }}
      .grid-overlay {{
        position: absolute;
        inset: 0;
        background-image:
          linear-gradient(rgba(255,255,255,0.035) 1px, transparent 1px),
          linear-gradient(90deg, rgba(255,255,255,0.035) 1px, transparent 1px);
        background-size: 64px 64px;
      }}
      .clip {{
        position: absolute;
        inset: 0;
        padding: {"96px" if vertical else "64px"} {pad_x};
        display: flex;
        flex-direction: column;
        justify-content: space-between;
      }}
      .top-bar {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
      }}
      .brand {{
        display: inline-flex;
        align-items: center;
        gap: 14px;
        font-size: 28px;
        font-weight: 800;
        letter-spacing: 0.06em;
        color: #ffffff;
      }}
      .brand-dot {{
        width: 18px;
        height: 18px;
        border-radius: 50%;
        background: {accent};
        box-shadow: 0 0 24px {accent};
      }}
      .badge {{
        display: inline-block;
        padding: 12px 24px;
        border-radius: 999px;
        background: {accent}22;
        border: 2px solid {accent}88;
        color: {accent};
        font-size: {"24px" if vertical else "22px"};
        font-weight: 700;
        letter-spacing: 0.06em;
        margin-bottom: 26px;
      }}
      h1 {{
        margin: 0 0 24px 0;
        font-size: {h1_size};
        line-height: 1.08;
        font-weight: 800;
        color: #ffffff;
        letter-spacing: -0.02em;
      }}
      .subhead {{
        margin: 0;
        font-size: {sub_size};
        line-height: 1.38;
        color: #cbd5e1;
        max-width: {"100%" if vertical else "82%"};
      }}
      .stats-grid {{
        display: grid;
        grid-template-columns: {stat_cols};
        gap: {"24px" if vertical else "28px"};
        margin: {"32px 0" if vertical else "24px 0"};
      }}
      .stat-card {{
        background: rgba(15, 23, 42, 0.78);
        border: 1.5px solid rgba(255, 255, 255, 0.14);
        border-left: 6px solid {accent};
        border-radius: 20px;
        padding: {"26px 30px" if vertical else "22px 28px"};
      }}
      .stat-val {{
        font-size: {"54px" if vertical else "48px"};
        font-weight: 800;
        color: #ffffff;
        line-height: 1.05;
      }}
      .stat-lbl {{
        margin-top: 8px;
        font-size: {"26px" if vertical else "22px"};
        font-weight: 600;
        color: {accent};
      }}
      .cta-box {{
        background: linear-gradient(90deg, {accent}26 0%, rgba(15,23,42,0.92) 100%);
        border: 2px solid {accent};
        border-radius: 22px;
        padding: {"30px 32px" if vertical else "22px 32px"};
        display: flex;
        flex-direction: {"column" if vertical else "row"};
        justify-content: space-between;
        align-items: {"flex-start" if vertical else "center"};
        gap: 14px;
      }}
      .cta-title {{
        font-size: {"28px" if vertical else "24px"};
        font-weight: 700;
        color: #f8fafc;
      }}
      .cta-phone {{
        font-size: {"40px" if vertical else "34px"};
        font-weight: 800;
        color: {accent};
      }}
      .cta-url {{
        font-size: {"22px" if vertical else "20px"};
        color: #94a3b8;
        margin-top: 4px;
      }}
      .progress-wrap {{
        position: absolute;
        left: 0;
        right: 0;
        bottom: 0;
        height: 10px;
        background: rgba(255,255,255,0.08);
      }}
      .progress-fill {{
        height: 100%;
        width: 0%;
        background: linear-gradient(90deg, {accent}, {accent2});
      }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="main"
      data-width="{w}"
      data-height="{h}"
      data-duration="{duration_sec}"
    >
      <div class="bg-layer"></div>
      <div class="grid-overlay"></div>
      <section id="main-scene" class="clip" data-start="0" data-duration="{duration_sec}" data-track-index="1">
        <div class="top-bar" id="el-top">
          <div class="brand"><span class="brand-dot"></span>ONSFC AGRI SOLUTIONS</div>
          <div style="font-size:22px;color:#94a3b8;font-weight:600;">GOOTY HUB  |  INDIA</div>
        </div>

        <div id="el-hero">
          <div class="badge">{badge}</div>
          <h1>{headline}</h1>
          <p class="subhead">{subhead}</p>
        </div>

        <div class="stats-grid" id="el-stats">
          {stat_cards_html}
        </div>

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
        setAnim(document.getElementById("el-top"), sec / 0.5, -24);
        setAnim(document.getElementById("el-hero"), (sec - 0.15) / 0.7, 42);
        document.querySelectorAll(".stat-card").forEach((card, idx) => {{
          setAnim(card, (sec - (0.9 + idx * 0.35)) / 0.65, 36);
        }});
        setAnim(document.getElementById("el-cta"), (sec - 2.2) / 0.65, 32);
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
      applyTime(DURATION); // Default static view shows full frame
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


def render_composition_to_mp4(html_path: Path, out_mp4: Path, width: int, height: int, duration_sec: float = 8.0, fps: int = 24) -> Dict[str, Any]:
    """Stream deterministic seeked frames from headless Chromium directly into FFmpeg."""
    from playwright.sync_api import sync_playwright

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    total_frames = max(1, int(round(duration_sec * fps)))
    cmd = build_ffmpeg_command(out_mp4, fps=fps)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
            page.goto(html_path.resolve().as_uri(), wait_until="load")
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            assert proc.stdin is not None
            try:
                for frame_idx in range(total_frames):
                    t = min(duration_sec, frame_idx / float(fps))
                    page.evaluate("(sec) => window.__timelines['main'].seek(sec)", t)
                    png_bytes = page.screenshot(type="png")
                    proc.stdin.write(png_bytes)
                proc.stdin.close()
                proc.stdin = None
                _, err_bytes = proc.communicate(timeout=60)
                if proc.returncode != 0:
                    raise RuntimeError(f"FFmpeg failed ({proc.returncode}): {err_bytes.decode('utf-8', errors='replace')[-400:]}")
            finally:
                if proc.stdin is not None:
                    proc.stdin.close()
        finally:
            browser.close()

    return {
        "mp4_path": str(out_mp4),
        "size_bytes": out_mp4.stat().st_size,
        "frames": total_frames,
        "resolution": f"{width}x{height}",
        "fps": fps,
        "duration_sec": duration_sec,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="ONSFC HyperFrames + FFmpeg Zero-Cost Video Renderer")
    parser.add_argument("--track", choices=sorted(VIDEO_SPECS.keys()), default="")
    parser.add_argument("--all-tracks", action="store_true", help="Build all 3 division videos")
    parser.add_argument("--aspect", choices=list(ASPECTS.keys()) + ["both"], default="9x16")
    parser.add_argument("--duration", type=float, default=6.0)
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--html-only", action="store_true", help="Only generate HyperFrames-spec HTML files without rendering MP4")
    args = parser.parse_args()

    ist_tz = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    today_str = datetime.datetime.now(ist_tz).date().isoformat()
    tracks = list(VIDEO_SPECS.keys()) if args.all_tracks else ([args.track] if args.track else ["div1_staples"])
    aspects = list(ASPECTS.keys()) if args.aspect == "both" else [args.aspect]

    day_dir = SOCIAL_DIR / today_str
    src_dir = day_dir / "video_src"
    vid_dir = day_dir / "videos"
    results: List[Dict[str, Any]] = []

    for tid in tracks:
        for asp in aspects:
            w, h = ASPECTS[asp]
            comp_dir = src_dir / f"{tid}_{asp}"
            comp_dir.mkdir(parents=True, exist_ok=True)
            html_file = comp_dir / "index.html"
            html_file.write_text(build_hyperframes_html(tid, asp, duration_sec=args.duration), encoding="utf-8")
            entry: Dict[str, Any] = {"track_id": tid, "aspect": asp, "html": str(html_file)}
            if not args.html_only:
                mp4_file = vid_dir / f"onsfc_{tid}_{asp}.mp4"
                entry["render"] = render_composition_to_mp4(
                    html_file, mp4_file, width=w, height=h, duration_sec=args.duration, fps=args.fps
                )
            results.append(entry)

    print(json.dumps({"date_ist": today_str, "videos": results}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
