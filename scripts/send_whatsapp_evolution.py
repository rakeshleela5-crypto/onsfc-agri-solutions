#!/usr/bin/env python3
"""
ONSFC Agri Solutions - Safe Evolution API WhatsApp Dispatch & Pairing Utility.

Connects verified ONSFC buyer/supplier CSV launch packs (`data/launch_packs/` & `data/supply/`)
to the self-hosted Evolution API (`C:/Users/rakes/antigravity-tools/agency-stack/evolution-api`)
with strict DRY-RUN default, SQLite deduplication (`whatsapp_dispatch_log`), dry-crop mandate filtering,
and anti-ban humanized jitter delays.
"""

from __future__ import annotations

import argparse
import contextlib
import csv
import datetime
import json
import os
import random
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Set, Tuple

ROOT = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
DEFAULT_DB = ROOT / "data" / "onsfc_database.db"
EVOLUTION_ENV_FILE = Path(r"C:\Users\rakes\antigravity-tools\agency-stack\evolution-api\.env")

PACK_PATHS: Dict[str, Path] = {
    "buyers-gooty": ROOT / "data" / "launch_packs" / "ONSFC_Launch_Pack_1_Gooty_0_150km.csv",
    "buyers-bagepalli": ROOT / "data" / "launch_packs" / "ONSFC_Launch_Pack_2_Bagepalli_Bengaluru_0_150km.csv",
    "buyers-exim": ROOT / "data" / "launch_packs" / "ONSFC_Launch_Pack_3_4State_FoodProcessing_EXIM_Multilingual.csv",
    "supply-gooty": ROOT / "data" / "supply" / "ONSFC_Supply_Pack_4_Gooty_Bagepalli_Origin_Supply_0_150km.csv",
    "supply-all": ROOT / "data" / "supply" / "ONSFC_Supply_Pack_3_Mobile_Only_Supply_Aggregators.csv",
    "trade-buyers": ROOT / "data" / "launch_packs" / "ONSFC_US_India_TradeDeal_EXIM_Buyers.csv",
    "trade-supply": ROOT / "data" / "launch_packs" / "ONSFC_US_India_TradeDeal_Supply_Aggregators.csv",
    "canada-buyers": ROOT / "data" / "launch_packs" / "ONSFC_India_Canada_CEPA_EXIM_Buyers.csv",
    "canada-supply": ROOT / "data" / "launch_packs" / "ONSFC_India_Canada_CEPA_Supply_Aggregators.csv",
    "cepa-boom": ROOT / "data" / "launch_packs" / "ONSFC_CEPA_Industrial_Boom_Buyers.csv",
    "multisector-trade": ROOT / "data" / "launch_packs" / "ONSFC_MultiSector_TradeDeal_Partners.csv",
    "multisector-makers": ROOT / "data" / "launch_packs" / "ONSFC_MultiSector_Original_Manufacturers_Supply.csv",
    "makers-mobile": ROOT / "data" / "launch_packs" / "ONSFC_Original_Makers_Mobile_Only.csv",
    "pure-buyers": ROOT / "data" / "launch_packs" / "ONSFC_MultiSector_Pure_Buyers_India_US_Canada.csv",
    "rice-husk-mills": ROOT / "data" / "supply" / "ONSFC_Rice_Mills_Husk_Supply_Mobile_Only.csv",
    "rice-husk-buyers": ROOT / "data" / "launch_packs" / "ONSFC_Rice_Husk_Destination_Buyers_Mobile_Only.csv",
    "groundnut-haulms-buyers": ROOT / "data" / "launch_packs" / "ONSFC_Groundnut_Haulms_Buyers_Mobile_Only.csv",
    "groundnut-haulms-supply": ROOT / "data" / "supply" / "ONSFC_Groundnut_Haulms_Origin_Supply_Mobile_Only.csv",
    "tracks10-15-makers": ROOT / "data" / "launch_packs" / "ONSFC_Tracks10_15_Original_Makers_Mobile_Only.csv",
    "tracks10-15-buyers": ROOT / "data" / "launch_packs" / "ONSFC_Tracks10_15_Pure_Buyers_Mobile_Only.csv",
    "southindia-4core-makers": ROOT / "data" / "launch_packs" / "ONSFC_SouthIndia_4Core_TradeDeal_Makers_Mobile_Only.csv",
    "byproducts-rha-doc": ROOT / "data" / "launch_packs" / "ONSFC_Byproducts_RHA_DOC_Mobile_Only.csv",
    "factory-b2b-cfs-solar": ROOT / "data" / "launch_packs" / "ONSFC_B2B_FactoryConsumables_CFS_Solar_Mobile_Only.csv",
    "core-group-a-wholesalers": ROOT / "data" / "launch_packs" / "ONSFC_Div1_GroupA_Wholesalers_Kirana_Mobile_Only.csv",
    "core-group-b-hostels-hotels": ROOT / "data" / "launch_packs" / "ONSFC_Div1_GroupB_Hostels_Hotels_Caterers_Mobile_Only.csv",
    "core-group-c-mills-bakeries": ROOT / "data" / "launch_packs" / "ONSFC_Div1_GroupC_Mills_Snacks_Bakeries_Mobile_Only.csv",
    "core-group-d-feed-biomass": ROOT / "data" / "launch_packs" / "ONSFC_Div1_GroupD_Feed_Hatchery_Biomass_Mobile_Only.csv",
}

MOBILE_10_RE = re.compile(r"^[6-9]\d{9}$")
PERISHABLE_EXCLUDE_TOKENS = (
    "fruits and vegetables",
    "fishries",
    "fisheries",
    "poultry",
    "meat",
    "dairy",
)


def load_evolution_api_key(env_file: Path = EVOLUTION_ENV_FILE) -> str:
    """Resolve Evolution API key from environment or local Evolution API .env."""
    env_key = os.environ.get("EVOLUTION_API_KEY", "").strip()
    if env_key:
        return env_key
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if line.startswith("AUTHENTICATION_API_KEY="):
                return line.split("=", 1)[1].strip().strip("'\"")
    return ""


def normalize_indian_e164_digits(raw_phone: str) -> str:
    """Normalize valid 10-digit Indian mobile number into '91XXXXXXXXXX' digits."""
    digits = re.sub(r"\D", "", str(raw_phone or ""))
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if len(digits) > 10 and digits.startswith("91"):
        candidate = digits[-10:]
        if MOBILE_10_RE.match(candidate):
            digits = candidate
    return f"91{digits}" if MOBILE_10_RE.match(digits) else ""


def is_perishable_row(row: Dict[str, str]) -> bool:
    """Return True if a row lists perishable produce excluded by ONSFC mandate."""
    if (
        row.get("husk_buyer_tier")
        or row.get("milling_belt")
        or row.get("groundnut_haulm_tier")
        or row.get("haulm_origin_belt")
        or row.get("byproduct_track")
        or row.get("b2b_cfs_solar_segment")
        or row.get("core_maker_vertical")
        or str(row.get("onsfc_buyer_group", "")).startswith("Group D:")
        or str(row.get("day2_segment", "")).startswith(("Div2_", "Div3_"))
    ):
        return False
    crops = " ".join([
        row.get("primary_origin_crops", ""),
        row.get("suggested_hero_commodities", ""),
        row.get("category", ""),
    ]).lower()
    return any(tok in crops for tok in PERISHABLE_EXCLUDE_TOKENS)


def extract_recipient_message(row: Dict[str, str]) -> str:
    """Pick the prebuilt localized WhatsApp outreach message from buyer, supply, or trade-deal packs."""
    return (
        row.get("whatsapp_message_bilingual")
        or row.get("whatsapp_pitch_bilingual")
        or row.get("procurement_whatsapp_bilingual")
        or row.get("whatsapp_pitch")
        or row.get("trade_procurement_pitch")
        or row.get("cepa_procurement_pitch")
        or ""
    ).strip()


def load_unique_targets(
    csv_path: Path,
    strict_dry: bool = True,
    state_filter: str = "",
) -> List[Dict[str, str]]:
    """Load deduplicated target records with valid Indian E.164 mobile digits & message text."""
    seen_phones: Set[str] = set()
    targets: List[Dict[str, str]] = []
    state_needle = state_filter.strip().lower()

    with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            if strict_dry and is_perishable_row(row):
                continue
            if state_needle and state_needle not in (row.get("state_region", "") or "").lower():
                continue
            raw_mob = (row.get("whatsapp_e164") or row.get("mobile_10_digit") or "").strip()
            if not raw_mob and row.get("phone"):
                raw_mob = row["phone"].strip()
            phone_digits = normalize_indian_e164_digits(raw_mob)
            message = extract_recipient_message(row)
            if not phone_digits or not message or phone_digits in seen_phones:
                continue
            seen_phones.add(phone_digits)
            targets.append({
                "phone_e164": phone_digits,
                "title": (row.get("title") or "Partner").strip(),
                "state_region": (row.get("state_region") or "").strip(),
                "message": message,
            })
    return targets


class DispatchLedger:
    """SQLite deduplication & audit ledger stored inside `onsfc_database.db`."""

    def __init__(self, db_path: Path = DEFAULT_DB) -> None:
        self.db_path = db_path
        db_path.parent.mkdir(parents=True, exist_ok=True)
        with contextlib.closing(self._connect()) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS whatsapp_dispatch_log (
                    phone_e164 TEXT PRIMARY KEY,
                    pack_name TEXT NOT NULL,
                    recipient_name TEXT NOT NULL,
                    message_preview TEXT NOT NULL,
                    instance_name TEXT NOT NULL,
                    status TEXT NOT NULL,
                    response_id TEXT DEFAULT '',
                    error_text TEXT DEFAULT '',
                    dispatched_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(str(self.db_path))

    def sent_phones(self) -> Set[str]:
        with contextlib.closing(self._connect()) as conn:
            rows = conn.execute(
                "SELECT phone_e164 FROM whatsapp_dispatch_log WHERE status = 'sent'"
            ).fetchall()
        return {r[0] for r in rows}

    def record(
        self,
        phone_e164: str,
        pack_name: str,
        recipient_name: str,
        message: str,
        instance_name: str,
        status: str,
        response_id: str = "",
        error_text: str = "",
    ) -> None:
        now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        with contextlib.closing(self._connect()) as conn:
            conn.execute(
                """
                INSERT INTO whatsapp_dispatch_log (
                    phone_e164, pack_name, recipient_name, message_preview,
                    instance_name, status, response_id, error_text, dispatched_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(phone_e164) DO UPDATE SET
                    pack_name = excluded.pack_name,
                    recipient_name = excluded.recipient_name,
                    message_preview = excluded.message_preview,
                    instance_name = excluded.instance_name,
                    status = excluded.status,
                    response_id = excluded.response_id,
                    error_text = excluded.error_text,
                    dispatched_at = excluded.dispatched_at
                """,
                (
                    phone_e164,
                    pack_name,
                    recipient_name[:160],
                    message[:200],
                    instance_name,
                    status,
                    response_id[:120],
                    error_text[:300],
                    now,
                ),
            )
            conn.commit()


class EvolutionClient:
    """Thin HTTP client for Evolution API v2.3.x endpoints."""

    def __init__(self, base_url: str, api_key: str, timeout: int = 45) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout

    def _request(
        self,
        method: str,
        path: str,
        payload: Optional[Dict[str, Any]] = None,
    ) -> Tuple[int, Any]:
        url = f"{self.base_url}{path}"
        headers = {"Accept": "application/json"}
        if self.api_key:
            headers["apikey"] = self.api_key
        data = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                return resp.status, json.loads(raw) if raw else {}
        except urllib.error.HTTPError as err:
            raw = err.read().decode("utf-8", errors="replace")
            try:
                body = json.loads(raw) if raw else {"error": str(err)}
            except Exception:
                body = {"error": raw or str(err)}
            return err.code, body
        except Exception as err:
            return 0, {"error": str(err)}

    def create_instance(self, instance_name: str, qrcode: bool = True) -> Tuple[int, Any]:
        return self._request(
            "POST",
            "/instance/create",
            {
                "instanceName": instance_name,
                "integration": "WHATSAPP-BAILEYS",
                "qrcode": qrcode,
            },
        )

    def connect_instance(self, instance_name: str) -> Tuple[int, Any]:
        encoded = urllib.parse.quote(instance_name, safe="")
        return self._request("GET", f"/instance/connect/{encoded}")

    def connection_state(self, instance_name: str) -> Tuple[int, Optional[str], Any]:
        encoded = urllib.parse.quote(instance_name, safe="")
        status, body = self._request("GET", f"/instance/connectionState/{encoded}")
        state = None
        if isinstance(body, dict):
            inst = body.get("instance")
            if isinstance(inst, dict):
                state = inst.get("state")
            elif isinstance(body.get("state"), str):
                state = body.get("state")
        return status, state, body

    def check_whatsapp_numbers(
        self,
        instance_name: str,
        numbers: Iterable[str],
    ) -> Dict[str, bool]:
        encoded = urllib.parse.quote(instance_name, safe="")
        nums = list(numbers)
        if not nums:
            return {}
        status, body = self._request(
            "POST",
            f"/chat/whatsappNumbers/{encoded}",
            {"numbers": nums},
        )
        result: Dict[str, bool] = {}
        if status in (200, 201) and isinstance(body, list):
            for entry in body:
                if not isinstance(entry, dict):
                    continue
                num = re.sub(r"\D", "", str(entry.get("number") or entry.get("jid") or "").split("@")[0])
                if num:
                    result[num] = bool(entry.get("exists", False))
        return result

    def send_text(
        self,
        instance_name: str,
        number_digits: str,
        text: str,
        delay_ms: int = 1200,
    ) -> Tuple[int, Any]:
        encoded = urllib.parse.quote(instance_name, safe="")
        return self._request(
            "POST",
            f"/message/sendText/{encoded}",
            {
                "number": number_digits,
                "text": text,
                "delay": delay_ms,
            },
        )


def _is_connection_closed(code: int, resp: Any) -> bool:
    """Return True when Evolution indicates the WhatsApp session logged out or dropped."""
    if code == 200 or code == 201:
        return False
    blob = json.dumps(resp, ensure_ascii=False).lower() if not isinstance(resp, str) else resp.lower()
    return any(
        needle in blob
        for needle in ("connection closed", "device_removed", "logout", "not open", "not connected")
    )


def dispatch_campaign(
    csv_path: Path,
    pack_label: str,
    client: EvolutionClient,
    ledger: DispatchLedger,
    instance_name: str,
    limit: int = 50,
    live: bool = False,
    check_whatsapp: bool = False,
    strict_dry: bool = True,
    state_filter: str = "",
    min_delay: float = 8.0,
    max_delay: float = 15.0,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> Dict[str, int]:
    """Execute dry-run or live WhatsApp dispatch with dedup & connection verification."""
    all_targets = load_unique_targets(csv_path, strict_dry=strict_dry, state_filter=state_filter)
    already_sent = ledger.sent_phones()
    pending = [t for t in all_targets if t["phone_e164"] not in already_sent][: max(0, limit)]

    summary = {
        "total_clean_targets": len(all_targets),
        "already_sent_skipped": len(all_targets) - len([t for t in all_targets if t["phone_e164"] not in already_sent]),
        "queued": len(pending),
        "sent": 0,
        "skipped_no_whatsapp": 0,
        "failed": 0,
        "dry_run": 0 if live else len(pending),
        "aborted_connection_closed": 0,
    }

    if not live:
        return summary

    if not client.api_key:
        raise RuntimeError("Missing EVOLUTION_API_KEY / AUTHENTICATION_API_KEY.")

    http_code, state, body = client.connection_state(instance_name)
    if http_code != 200 or state != "open":
        raise RuntimeError(
            f"Evolution instance '{instance_name}' is not connected (http={http_code}, state={state}, body={body})."
        )

    wa_exists: Dict[str, bool] = {}
    if check_whatsapp and pending:
        wa_exists = client.check_whatsapp_numbers(
            instance_name, [t["phone_e164"] for t in pending]
        )

    for idx, target in enumerate(pending):
        phone = target["phone_e164"]
        if check_whatsapp and wa_exists and not wa_exists.get(phone, False):
            summary["skipped_no_whatsapp"] += 1
            ledger.record(
                phone, pack_label, target["title"], target["message"],
                instance_name, "no_whatsapp", error_text="Not registered on WhatsApp",
            )
            continue

        code, resp = client.send_text(instance_name, phone, target["message"])
        if code in (200, 201):
            msg_id = ""
            if isinstance(resp, dict):
                key = resp.get("key")
                if isinstance(key, dict):
                    msg_id = str(key.get("id") or "")
            summary["sent"] += 1
            ledger.record(
                phone, pack_label, target["title"], target["message"],
                instance_name, "sent", response_id=msg_id,
            )
        else:
            summary["failed"] += 1
            ledger.record(
                phone, pack_label, target["title"], target["message"],
                instance_name, "failed", error_text=json.dumps(resp, ensure_ascii=False),
            )
            if _is_connection_closed(code, resp):
                summary["aborted_connection_closed"] = 1
                break

        if idx < len(pending) - 1 and max_delay > 0:
            sleep_fn(random.uniform(min_delay, max_delay))

    return summary


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="ONSFC Evolution API WhatsApp Dispatch & Setup Tool")
    p.add_argument("--pack", choices=sorted(PACK_PATHS.keys()), default="supply-gooty")
    p.add_argument("--csv", type=Path, help="Optional custom CSV path overriding --pack")
    p.add_argument("--instance", default="onsfc-gooty")
    p.add_argument("--api-url", default=os.environ.get("EVOLUTION_API_URL", "http://127.0.0.1:8080"))
    p.add_argument("--db", type=Path, default=DEFAULT_DB)
    p.add_argument("--state", default="", help="Optional substring filter on state_region")
    p.add_argument("--limit", type=int, default=50)
    p.add_argument("--min-delay", type=float, default=8.0)
    p.add_argument("--max-delay", type=float, default=15.0)
    p.add_argument("--live", action="store_true", help="Actually send messages (default is safe dry-run)")
    p.add_argument("--check-whatsapp", action="store_true", help="Verify active WhatsApp numbers before sending")
    p.add_argument("--allow-perishables", action="store_true", help="Disable strict dry-crop filter")
    p.add_argument("--init-instance", action="store_true", help="Create Baileys instance and fetch QR pairing info")
    p.add_argument("--status", action="store_true", help="Check Evolution API instance connectionState")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    api_key = load_evolution_api_key()
    client = EvolutionClient(args.api_url, api_key)

    if args.init_instance:
        code, created = client.create_instance(args.instance, qrcode=True)
        print("CREATE_INSTANCE:", code, json.dumps(created, ensure_ascii=False)[:400])
        c_code, conn_info = client.connect_instance(args.instance)
        print("CONNECT_QR:", c_code, json.dumps(conn_info, ensure_ascii=False)[:400])
        return 0 if code in (200, 201, 403) else 1

    if args.status:
        code, state, body = client.connection_state(args.instance)
        print("CONNECTION_STATE:", code, state, json.dumps(body, ensure_ascii=False))
        return 0 if code == 200 else 1

    csv_path = args.csv if args.csv else PACK_PATHS[args.pack]
    pack_label = args.csv.name if args.csv else args.pack
    ledger = DispatchLedger(args.db)
    summary = dispatch_campaign(
        csv_path=csv_path,
        pack_label=pack_label,
        client=client,
        ledger=ledger,
        instance_name=args.instance,
        limit=args.limit,
        live=args.live,
        check_whatsapp=args.check_whatsapp,
        strict_dry=not args.allow_perishables,
        state_filter=args.state,
        min_delay=args.min_delay,
        max_delay=args.max_delay,
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
