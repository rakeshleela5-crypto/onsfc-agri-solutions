#!/usr/bin/env python3
"""
ONSFC Separate Radius List Exporter (0-50 km 1-Hour Drive & 0-200 km Regional).

Exports two cleanly separated directory bundles under data/launch_packs/:
  1. data/launch_packs/gooty_0_50km/   (1-hour drive around Gooty NH-44 Hub)
  2. data/launch_packs/gooty_0_200km/  (Regional corridor around Gooty NH-44 Hub)

Each bundle contains:
  - 1 formatted Excel master workbook (.xlsx) with Summary + 3 clean sheets
  - 3 UTF-8-BOM CSVs (Core Mobile-Verified Buyers, Rice Husk Buyers, Groundnut Haulms Buyers)
"""

from __future__ import annotations

import csv
import json
import pathlib
import sqlite3
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = pathlib.Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build_gooty_200km_call_sheet as bgc  # noqa: E402

HEADER_FILL = PatternFill(start_color="1B4332", end_color="1B4332", fill_type="solid")
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")

CORE_HEADERS = [
    "Distance (km)",
    "ONSFC Buyer Group",
    "Company Name",
    "Category",
    "Mobile (WhatsApp/Call)",
    "Raw Phone",
    "Email",
    "Website",
    "Rating",
    "Reviews",
    "Address",
    "Google Maps Link",
]

BYPRODUCT_HEADERS = [
    "Distance (km)",
    "Geo Match",
    "Tier / Segment",
    "State / Region",
    "Preferred Language",
    "Company Name",
    "Category",
    "Mobile (WhatsApp/Call)",
    "Raw Phone",
    "Email",
    "Recommended SKU / Origin",
    "Website",
    "Reviews",
    "Address",
    "Google Maps Link",
]


def _safe_int(val: Any) -> int:
    try:
        return int(float(val or 0))
    except Exception:
        return 0


def _collect_all_buckets(
    onsfc_db: pathlib.Path = bgc.ONSFC_DB,
    max_radius_km: int = 200,
    dedup_core_mobiles: bool = True,
) -> Dict[str, Any]:
    """Read all Core, Rice Husk, and Groundnut Haulm buyers up to max_radius_km once."""
    conn = sqlite3.connect(str(onsfc_db))
    gps_lookup: Dict[str, float] = {}

    core_candidates: List[Tuple[float, int, str, List[Any]]] = []
    for grp, title, cat, m10, wa, phone, emails, web, rr, rc, addr, link, lat, lon in conn.execute(
        "SELECT onsfc_buyer_group, title, category, mobile_10_digit, whatsapp_e164, phone, "
        "emails, website, review_rating, review_count, address, link, latitude, longitude "
        "FROM live_verified_leads WHERE latitude IS NOT NULL AND longitude IS NOT NULL"
    ).fetchall():
        try:
            dist = bgc.haversine_km(bgc.GOOTY_LAT, bgc.GOOTY_LON, float(lat), float(lon))
        except Exception:
            continue
        p10 = bgc.norm10(m10 or wa)
        if p10:
            gps_lookup[p10] = dist
        if not p10 or dist > max_radius_km:
            continue
        rev = _safe_int(rc)
        core_candidates.append((
            dist,
            -rev,
            p10,
            [
                dist,
                grp or "",
                title or "",
                cat or "",
                f"+91{p10}",
                phone or "",
                (emails or "").split(",")[0].strip(),
                web or "",
                rr or "",
                rev,
                addr or "",
                link or "",
            ],
        ))

    core_candidates.sort(key=lambda x: (x[0], x[1], x[3][2]))
    core_rows: List[List[Any]] = []
    seen_p10 = set()
    for dist, _neg_rev, p10, row in core_candidates:
        if dedup_core_mobiles:
            if p10 in seen_p10:
                continue
            seen_p10.add(p10)
        core_rows.append(row)

    def load_byproduct_table(table: str, tier_col: str, extra_expr: str) -> List[List[Any]]:
        rows_sorted: List[Tuple[float, int, int, List[Any]]] = []
        seen_bp = set()
        query = (
            f"SELECT {tier_col}, state_region, preferred_language, title, category, "
            f"mobile_10_digit, whatsapp_e164, phone, email_clean, {extra_expr}, "
            f"website, review_count, address, link FROM {table}"
        )
        for tier, st, lang, title, cat, m10, wa, phone, em, sku_info, web, rc, addr, link in conn.execute(query).fetchall():
            p10 = bgc.norm10(m10 or wa or phone)
            dist, src = bgc.infer_distance_km(p10, addr or "", gps_lookup)
            if dist > max_radius_km:
                continue
            dedup_key = p10 or f"{(title or '').strip().lower()}|{(addr or '').strip().lower()[:40]}"
            if dedup_key in seen_bp:
                continue
            seen_bp.add(dedup_key)
            rev = _safe_int(rc)
            mob_fmt = f"+91{p10}" if p10 else ""
            has_mob_rank = 0 if p10 else 1
            rows_sorted.append((
                dist,
                has_mob_rank,
                -rev,
                [
                    dist,
                    src,
                    tier or "",
                    st or "",
                    lang or "",
                    title or "",
                    cat or "",
                    mob_fmt,
                    phone or "",
                    em or "",
                    sku_info or "",
                    web or "",
                    rev,
                    addr or "",
                    link or "",
                ],
            ))
        rows_sorted.sort(key=lambda x: (x[0], x[1], x[2], x[3][5]))
        return [r[3] for r in rows_sorted]

    husk_rows = load_byproduct_table(
        "rice_husk_destination_buyers",
        "husk_buyer_tier",
        "coalesce(suggested_sku_needed,'') || ' | Origin: ' || coalesce(matched_milling_origin,'')",
    )
    haulm_rows = load_byproduct_table(
        "groundnut_haulms_buyers",
        "groundnut_haulm_tier",
        "coalesce(recommended_haulm_sku,'')",
    )
    conn.close()
    return {
        "core": core_rows,
        "husk": husk_rows,
        "haulm": haulm_rows,
    }


def _write_csv(path: pathlib.Path, headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(headers)
        writer.writerows(rows)


def _populate_sheet(ws: Any, headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> None:
    ws.append(list(headers))
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="left", vertical="center")
    for row in rows:
        ws.append(list(row))
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{max(1, len(rows) + 1)}"
    for col_idx, header in enumerate(headers, start=1):
        sample_lens = [len(str(header))]
        for r in rows[:80]:
            if col_idx - 1 < len(r):
                sample_lens.append(len(str(r[col_idx - 1])))
        ws.column_dimensions[get_column_letter(col_idx)].width = min(44, max(12, max(sample_lens) + 3))


def export_radius_bundle(
    radius_km: int,
    label: str,
    buckets: Dict[str, List[List[Any]]],
    out_dir: pathlib.Path,
) -> Dict[str, Any]:
    """Write separate CSVs + single formatted .xlsx workbook for one radius threshold."""
    out_dir.mkdir(parents=True, exist_ok=True)
    core_sub = [r for r in buckets["core"] if float(r[0]) <= radius_km]
    husk_sub = [r for r in buckets["husk"] if float(r[0]) <= radius_km]
    haulm_sub = [r for r in buckets["haulm"] if float(r[0]) <= radius_km]

    prefix = f"ONSFC_0_{radius_km}km"
    core_csv = out_dir / f"{prefix}_Core_Buyers_Mobile_Verified.csv"
    husk_csv = out_dir / f"{prefix}_Rice_Husk_Buyers.csv"
    haulm_csv = out_dir / f"{prefix}_Groundnut_Haulms_Buyers.csv"
    xlsx_path = out_dir / f"ONSFC_Gooty_0_{radius_km}km_Master_List.xlsx"

    _write_csv(core_csv, CORE_HEADERS, core_sub)
    _write_csv(husk_csv, BYPRODUCT_HEADERS, husk_sub)
    _write_csv(haulm_csv, BYPRODUCT_HEADERS, haulm_sub)

    wb = Workbook()
    ws_sum = wb.active
    ws_sum.title = "0_Summary"
    group_counts: Dict[str, int] = {}
    for r in core_sub:
        grp = str(r[1])
        group_counts[grp] = group_counts.get(grp, 0) + 1

    summary_rows: List[List[Any]] = [
        [f"ONSFC Gooty NH-44 Hub — {label} (0 to {radius_km} km)", len(core_sub) + len(husk_sub) + len(haulm_sub), "Unique sorted closest-first"],
        ["1. Core Domestic Buyers (Unique Verified Mobiles)", len(core_sub), core_csv.name],
        ["2. Rice Husk / Brick / Boiler / Poultry Buyers", len(husk_sub), husk_csv.name],
        ["3. Groundnut Haulms / Dairy / Cattle Feed Buyers", len(haulm_sub), haulm_csv.name],
        ["", "", ""],
        ["Core Buyer Group Breakdown", "Unique Mobile Count", "Sheet Tab"],
    ]
    for grp_name, cnt in sorted(group_counts.items()):
        summary_rows.append([grp_name, cnt, "1_Core_Buyers"])
    _populate_sheet(ws_sum, ["Pool / Segment", "Verified Buyers", "Source File"], summary_rows)

    _populate_sheet(wb.create_sheet("1_Core_Buyers"), CORE_HEADERS, core_sub)
    _populate_sheet(wb.create_sheet("2_Rice_Husk"), BYPRODUCT_HEADERS, husk_sub)
    _populate_sheet(wb.create_sheet("3_Groundnut_Haulms"), BYPRODUCT_HEADERS, haulm_sub)
    wb.save(str(xlsx_path))

    return {
        "radius_km": radius_km,
        "core_mobile_unique": len(core_sub),
        "rice_husk_buyers": len(husk_sub),
        "groundnut_haulm_buyers": len(haulm_sub),
        "xlsx": str(xlsx_path),
        "core_csv": str(core_csv),
        "husk_csv": str(husk_csv),
        "haulm_csv": str(haulm_csv),
    }


def export_both_lists(
    onsfc_db: pathlib.Path = bgc.ONSFC_DB,
    launch_root: pathlib.Path = ROOT / "data" / "launch_packs",
) -> Dict[str, Any]:
    buckets = _collect_all_buckets(onsfc_db=onsfc_db, max_radius_km=200, dedup_core_mobiles=True)
    res_50 = export_radius_bundle(
        50,
        "1-Hour Drive List",
        buckets,
        launch_root / "gooty_0_50km",
    )
    res_200 = export_radius_bundle(
        200,
        "Regional Corridor List",
        buckets,
        launch_root / "gooty_0_200km",
    )
    return {"list_0_50km": res_50, "list_0_200km": res_200}


if __name__ == "__main__":
    print(json.dumps(export_both_lists(), indent=2, ensure_ascii=False))
