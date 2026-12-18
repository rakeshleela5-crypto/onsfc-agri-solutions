#!/usr/bin/env python3
"""
ONSFC Daily 8:30 AM IST Market, Tender & Stack Health Watch (0 MB Idle RAM).

Runs via Windows Task Scheduler (`ONSFC_Daily_830AM_Watch`) one hour before the
9:30 AM IST outreach run. Collects:
1. Live service readiness across Evolution API (:8080), Paperclip (:3100),
   Twenty CRM (:3001), Huginn (:3005), and Sellbird Dashboard (:5555).
2. Uncontacted inventory & hot lead queue counts across Sellbird (`sellbird.db`)
   and Evolution API (`onsfc_database.db`).
3. Live public RSS / agricultural market & trade headlines (non-blocking).
4. Optional JSON event forward to a configured Huginn Webhook URL (`HUGINN_WEBHOOK_URL`).
"""

from __future__ import annotations

import datetime
import json
import os
import sqlite3
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
SCRIPTS_DIR = ROOT / "scripts"
LOGS_DIR = ROOT / "data" / "logs"
ONSFC_DB = ROOT / "data" / "onsfc_database.db"
SELLBIRD_DB = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\sellbird\data" / Path("sellbird.db"))
CALL_SHEET_CSV = ROOT / "data" / "launch_packs" / "ONSFC_Day2_Staff_Priority_Call_Sheet.csv"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import send_whatsapp_evolution as swe  # noqa: E402

PUBLIC_MARKET_FEEDS = [
    ("India Agri & Mandi Market Watch", "https://news.google.com/rss/search?q=India+mandi+rice+pulses+groundnut+procurement&hl=en-IN&gl=IN&ceid=IN:en"),
    ("India Bilateral EXIM & Trade Watch", "https://news.google.com/rss/search?q=India+US+Canada+EU+trade+deal+agricultural+exports&hl=en-IN&gl=IN&ceid=IN:en"),
]


def probe_http(name: str, url: str, timeout: int = 4) -> Dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "ONSFC-Watch/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return {"service": name, "url": url, "ok": True, "status": resp.status}
    except urllib.error.HTTPError as err:
        return {"service": name, "url": url, "ok": err.code < 500, "status": err.code}
    except Exception as exc:
        return {"service": name, "url": url, "ok": False, "error": str(exc)[:140]}


def fetch_rss_headlines(label: str, url: str, limit: int = 5) -> Dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "ONSFC-Watch/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=6) as resp:
            raw = resp.read()
        root = ET.fromstring(raw)
        items: List[Dict[str, str]] = []
        for item in root.findall(".//item")[:limit]:
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            pub = (item.findtext("pubDate") or "").strip()
            if title:
                items.append({"title": title, "link": link, "published": pub})
        return {"feed": label, "ok": True, "count": len(items), "items": items}
    except Exception as exc:
        return {"feed": label, "ok": False, "count": 0, "error": str(exc)[:140], "items": []}


def read_pipeline_metrics() -> Dict[str, Any]:
    metrics: Dict[str, Any] = {}
    if SELLBIRD_DB.exists():
        conn = sqlite3.connect(str(SELLBIRD_DB))
        try:
            metrics["sellbird"] = {
                "prospects_total": conn.execute("SELECT COUNT(*) FROM prospects").fetchone()[0],
                "prospects_verified": conn.execute(
                    "SELECT COUNT(*) FROM prospects WHERE email_status = 'verified'"
                ).fetchone()[0],
                "approved_outbox_due": conn.execute(
                    "SELECT COUNT(*) FROM outbox WHERE status = 'approved'"
                ).fetchone()[0],
                "sent_total": conn.execute(
                    "SELECT COUNT(*) FROM outbox WHERE status = 'sent'"
                ).fetchone()[0],
                "conversations_total": conn.execute(
                    "SELECT COUNT(*) FROM conversations"
                ).fetchone()[0],
            }
        finally:
            conn.close()

    if ONSFC_DB.exists():
        conn = sqlite3.connect(str(ONSFC_DB))
        try:
            rows = conn.execute(
                "SELECT status, COUNT(*) FROM whatsapp_dispatch_log GROUP BY status"
            ).fetchall()
            metrics["whatsapp_ledger"] = {str(r[0]): int(r[1]) for r in rows}
        finally:
            conn.close()

    if CALL_SHEET_CSV.exists():
        lines = sum(1 for _ in CALL_SHEET_CSV.open("r", encoding="utf-8-sig"))
        metrics["priority_call_sheet_rows"] = max(0, lines - 1)
    return metrics


def check_whatsapp_state() -> str:
    try:
        key = swe.load_evolution_api_key()
        client = swe.EvolutionClient("http://127.0.0.1:8080", key, timeout=5)
        code, state, _ = client.connection_state("onsfc-gooty")
        return str(state) if code == 200 and state else f"http_{code}"
    except Exception:
        return "offline"


def post_to_huginn_webhook(payload: Dict[str, Any]) -> Dict[str, Any]:
    hook = os.environ.get("HUGINN_WEBHOOK_URL", "").strip()
    if not hook:
        return {"posted": False, "reason": "HUGINN_WEBHOOK_URL not set"}
    req = urllib.request.Request(
        hook,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=6) as resp:
            return {"posted": True, "status": resp.status}
    except Exception as exc:
        return {"posted": False, "reason": str(exc)[:140]}


def main() -> int:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    ist_tz = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    now_ist = datetime.datetime.now(ist_tz)

    services = [
        probe_http("Paperclip", "http://127.0.0.1:3100/api/health"),
        probe_http("TwentyCRM", "http://127.0.0.1:3001/healthz"),
        probe_http("Huginn", "http://127.0.0.1:3005/users/sign_in"),
        probe_http("EvolutionAPI", "http://127.0.0.1:8080/"),
        probe_http("SellbirdDashboard", "http://127.0.0.1:5555/"),
    ]
    wa_state = check_whatsapp_state()
    alerts: List[str] = []
    if wa_state != "open":
        alerts.append(f"WhatsApp onsfc-gooty state is '{wa_state}' - re-scan QR before 9:30 AM IST dispatch")
    for svc in services:
        if not svc.get("ok"):
            alerts.append(f"{svc['service']} unreachable at {svc['url']}")

    briefing = {
        "generated_at_ist": now_ist.isoformat(timespec="seconds"),
        "whatsapp_instance_state": wa_state,
        "services": services,
        "pipeline_metrics": read_pipeline_metrics(),
        "alerts": alerts,
        "market_feeds": [fetch_rss_headlines(name, url) for name, url in PUBLIC_MARKET_FEEDS],
    }
    briefing["huginn_webhook"] = post_to_huginn_webhook(briefing)

    out_path = LOGS_DIR / f"market_watch_{now_ist.date().isoformat()}.json"
    out_path.write_text(json.dumps(briefing, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(briefing, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
