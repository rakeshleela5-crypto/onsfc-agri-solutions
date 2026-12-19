#!/usr/bin/env python3
"""
ONSFC Active Deal Pipeline Sync for Twenty CRM (http://localhost:3001).

Architect rule for 238,874+ buyer scale:
Never dump 238,874 uncontacted cold CSV leads into Twenty CRM. Keep the 2.38L
buyer lake inside indexed SQLite (`onsfc_database.db` + `sellbird.db`) and sync
ONLY active conversations, P0 callbacks, sample RFQs, and today's 52-lead
priority staff call sheet into Twenty CRM (`Companies`, `People`, `Opportunities`).
"""

from __future__ import annotations

import argparse
import csv
import datetime
import json
import os
import re
import sqlite3
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
CALL_SHEET_CSV = ROOT / "data" / "launch_packs" / "ONSFC_Day2_Staff_Priority_Call_Sheet.csv"
CALL_SHEET_200KM_CSV = ROOT / "data" / "launch_packs" / "ONSFC_Gooty_200km_Priority_Call_Sheet.csv"
ONSFC_DB = ROOT / "data" / "onsfc_database.db"
SELLBIRD_DB = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\sellbird\data\sellbird.db")
CRM_OUT_DIR = ROOT / "data" / "crm"
REPO_ENV_FILE = ROOT / ".env"
TWENTY_ENV_FILE = Path(r"C:\Users\rakes\antigravity-tools\agency-stack\twenty\packages\twenty-docker\.env")


def clean_phone_e164(raw: str) -> Tuple[str, str]:
    digits = re.sub(r"\D", "", str(raw or ""))
    if len(digits) == 12 and digits.startswith("91"):
        national = digits[2:]
        return "+91", national
    if len(digits) == 10 and digits[0] in "6789":
        return "+91", digits
    if digits:
        return "", digits
    return "", ""


def collect_active_deals(
    call_sheet_path: Path = CALL_SHEET_CSV,
    onsfc_db_path: Path = ONSFC_DB,
    sellbird_db_path: Path = SELLBIRD_DB,
    max_items: int = 150,
    extra_call_sheets: Optional[List[Path]] = None,
) -> List[Dict[str, str]]:
    """Gather deduplicated active deals (P0 callbacks, 200km sheet, sample RFQs, & qualified)."""
    seen_keys = set()
    deals: List[Dict[str, str]] = []

    def add_deal(
        name: str,
        stage: str,
        priority: str,
        division: str,
        phone: str,
        email: str,
        offer: str,
        state_region: str,
        notes: str,
        source: str,
    ) -> None:
        key = re.sub(r"[^a-z0-9]", "", name.lower())[:24] or phone or email.lower()
        if not name or not key or key in seen_keys or len(deals) >= max_items:
            return
        seen_keys.add(key)
        cc, nat_phone = clean_phone_e164(phone)
        deals.append({
            "company_name": name.strip(),
            "deal_title": f"{name.strip()} - {offer[:65].strip()}",
            "crm_stage": stage,
            "priority": priority,
            "division": division.strip(),
            "country_code": cc,
            "phone_number": nat_phone,
            "phone_full": f"{cc}{nat_phone}" if cc and nat_phone else phone.strip(),
            "email": email.strip(),
            "product_offer": offer.strip(),
            "state_region": state_region.strip(),
            "notes": notes.strip(),
            "source": source,
        })

    # 1. Verified P0/P1/P2 daily priority staff call sheets (including P0 replies & 0-200 km sheet)
    sheet_paths: List[Path] = []
    if extra_call_sheets is not None:
        sheet_paths.extend(extra_call_sheets)
    elif call_sheet_path == CALL_SHEET_CSV and CALL_SHEET_200KM_CSV.exists():
        sheet_paths.append(CALL_SHEET_200KM_CSV)
    sheet_paths.append(call_sheet_path)

    for sheet_p in sheet_paths:
        if not sheet_p.exists():
            continue
        with sheet_p.open("r", encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                prio = (row.get("priority") or "P2").strip()
                stage = "PROPOSAL" if prio.startswith("P0_") else "NEW"
                add_deal(
                    name=row.get("company_name") or "",
                    stage=stage,
                    priority=prio,
                    division=row.get("division") or "",
                    phone=row.get("call_number") or "",
                    email=row.get("email") or "",
                    offer=row.get("suggested_offer") or "ONSFC Wholesale Commodity Supply",
                    state_region=row.get("state_region") or "",
                    notes=f"[{row.get('segment', '')}] {row.get('local_call_script', '')}",
                    source=sheet_p.stem,
                )

    # 2. Sample RFQs from onsfc_database.db
    if onsfc_db_path.exists():
        conn = sqlite3.connect(str(onsfc_db_path))
        try:
            rows = conn.execute(
                "SELECT institution_name, contact_person, corporate_email, phone_number, "
                "target_commodity, monthly_tonnage_potential, delivery_city, kitchen_notes "
                "FROM sample_inquiries ORDER BY created_at DESC LIMIT 30"
            ).fetchall()
            for r in rows:
                add_deal(
                    name=r[0] or "",
                    stage="MEETING",
                    priority="P0_RFQ",
                    division="Sample RFQ",
                    phone=r[3] or "",
                    email=r[2] or "",
                    offer=f"{r[4]} ({r[5]})",
                    state_region=r[6] or "",
                    notes=f"Contact: {r[1]}. {r[7]}",
                    source="sample_inquiries",
                )
        except sqlite3.Error:
            pass
        finally:
            conn.close()

    # 3. Qualified / Replied Sellbird prospects
    if sellbird_db_path.exists():
        conn = sqlite3.connect(str(sellbird_db_path))
        try:
            rows = conn.execute(
                "SELECT company, email, phone, title, industry, personalization_notes, status "
                "FROM prospects WHERE status IN ('replied', 'qualified', 'won') LIMIT 40"
            ).fetchall()
            for r in rows:
                add_deal(
                    name=r[0] or r[1],
                    stage="PROPOSAL" if r[6] in ("replied", "qualified") else "CUSTOMER",
                    priority="P0_EMAIL_REPLY",
                    division="Sellbird Qualified",
                    phone=r[2] or "",
                    email=r[1] or "",
                    offer=r[3] or r[4] or "ONSFC Institutional Supply",
                    state_region="South India",
                    notes=r[5] or "",
                    source="sellbird_qualified",
                )
        except sqlite3.Error:
            pass
        finally:
            conn.close()

    return deals


def export_twenty_csvs(deals: List[Dict[str, str]], out_dir: Path = CRM_OUT_DIR) -> Dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    comp_csv = out_dir / "twenty_active_companies.csv"
    opp_csv = out_dir / "twenty_active_opportunities.csv"

    with comp_csv.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["Name", "Domain", "City/State", "Industry", "Phone", "Email", "Notes", "Source"])
        for d in deals:
            dom = d["email"].split("@", 1)[1] if "@" in d["email"] else ""
            w.writerow([
                d["company_name"], dom, d["state_region"], d["division"],
                d["phone_full"], d["email"], d["notes"], d["source"],
            ])

    with opp_csv.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["Opportunity Name", "Company", "Stage", "Priority", "Offer", "Phone", "Email", "Synced At"])
        now_iso = datetime.date.today().isoformat()
        for d in deals:
            w.writerow([
                d["deal_title"], d["company_name"], d["crm_stage"], d["priority"],
                d["product_offer"], d["phone_full"], d["email"], now_iso,
            ])

    return {
        "exported_deals": len(deals),
        "companies_csv": str(comp_csv),
        "opportunities_csv": str(opp_csv),
    }


def load_twenty_api_key() -> str:
    env_k = os.environ.get("TWENTY_API_KEY", "").strip()
    if env_k:
        return env_k
    for env_file in (REPO_ENV_FILE, TWENTY_ENV_FILE):
        if env_file.exists():
            for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.strip().startswith("TWENTY_API_KEY="):
                    val = line.split("=", 1)[1].strip().strip("'\"")
                    if val:
                        return val
    return ""


def save_twenty_api_key(token: str, env_file: Path = REPO_ENV_FILE) -> Path:
    """Persist TWENTY_API_KEY into the gitignored repo .env file cleanly."""
    clean = token.strip()
    if not clean:
        raise ValueError("Empty TWENTY_API_KEY cannot be saved.")
    lines: List[str] = []
    if env_file.exists():
        lines = [
            ln for ln in env_file.read_text(encoding="utf-8", errors="ignore").splitlines()
            if not ln.strip().startswith("TWENTY_API_KEY=")
        ]
    lines.append(f"TWENTY_API_KEY={clean}")
    env_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return env_file


def api_request(base_url: str, token: str, method: str, path: str, payload: Optional[Dict[str, Any]] = None) -> Tuple[int, Any]:
    headers = {"Accept": "application/json", "Authorization": f"Bearer {token}"}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(f"{base_url.rstrip('/')}{path}", data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as err:
        raw = err.read().decode("utf-8", errors="replace")
        return err.code, raw[:300]
    except Exception as exc:
        return 0, str(exc)


def sync_to_twenty_api(deals: List[Dict[str, str]], base_url: str, token: str) -> Dict[str, Any]:
    if not token:
        return {"synced": False, "reason": "TWENTY_API_KEY not configured yet in Twenty UI Settings -> Developers -> API Keys"}

    code, existing = api_request(base_url, token, "GET", "/rest/companies?limit=200")
    if code not in (200, 201):
        return {"synced": False, "http_status": code, "error": existing}

    known_names = set()
    rows = existing.get("data", {}).get("companies", []) if isinstance(existing, dict) else []
    for c in rows:
        nm = str(c.get("name") or "").strip().lower()
        if nm:
            known_names.add(nm)

    created_companies = 0
    created_opps = 0
    for d in deals:
        if d["company_name"].lower() in known_names:
            continue
        comp_payload: Dict[str, Any] = {"name": d["company_name"]}
        if d["state_region"]:
            comp_payload["address"] = {"addressCity": d["state_region"], "addressCountry": "India"}
        c_code, c_resp = api_request(base_url, token, "POST", "/rest/companies", comp_payload)
        if c_code in (200, 201) and isinstance(c_resp, dict):
            created_companies += 1
            comp_id = (c_resp.get("data", {}).get("createCompany", {}) or {}).get("id")
            if comp_id:
                opp_payload = {
                    "name": d["deal_title"],
                    "stage": d["crm_stage"],
                    "companyId": comp_id,
                }
                o_code, _ = api_request(base_url, token, "POST", "/rest/opportunities", opp_payload)
                if o_code in (200, 201):
                    created_opps += 1
            known_names.add(d["company_name"].lower())

    return {
        "synced": True,
        "created_companies": created_companies,
        "created_opportunities": created_opps,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="ONSFC Active Deal Pipeline Sync for Twenty CRM")
    parser.add_argument("--api-url", default="http://127.0.0.1:3001")
    parser.add_argument("--export-csv", action="store_true", help="Export active companies & deals CSVs")
    parser.add_argument("--sync-api", action="store_true", help="Push new active companies & opportunities to Twenty REST API")
    parser.add_argument("--save-key", default="", help="Save Twenty API Bearer token to gitignored .env before syncing")
    args = parser.parse_args()

    saved_to: Optional[str] = None
    if args.save_key.strip():
        saved_to = str(save_twenty_api_key(args.save_key))

    deals = collect_active_deals()
    result: Dict[str, Any] = {"active_deals_collected": len(deals)}
    if saved_to:
        result["saved_key_env"] = saved_to
    if args.export_csv or not args.sync_api:
        result["csv_export"] = export_twenty_csvs(deals)
    if args.sync_api:
        result["api_sync"] = sync_to_twenty_api(deals, args.api_url, load_twenty_api_key())
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
