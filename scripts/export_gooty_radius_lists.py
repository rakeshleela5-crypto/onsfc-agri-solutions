#!/usr/bin/env python3
"""
ONSFC Complete 3-Division Radius List Exporter (0-50 km, 0-200 km, & 0-300 km).

Exports cleanly separated directory bundles under data/launch_packs/:
  1. data/launch_packs/gooty_0_50km/   (1-hour drive around Gooty NH-44 Hub)
  2. data/launch_packs/gooty_0_200km/  (Regional corridor around Gooty NH-44 Hub)
  3. data/launch_packs/gooty_0_300km/  (Overnight highway corridor: +Bengaluru, Hyderabad, Tirupati)

Each bundle covers ALL 3 Divisions in full:
  - Division 1: Mobile-Verified Core Buyers + Landline/Email-Only Buyers + Named Strategic B2B Anchors
  - Division 2: Nearby Bilateral EXIM / Trade Deal Qualified Buyers
  - Division 3: Rice Husk/Biomass + Groundnut Haulms/Dairy + DOC/RHA/Coir/Charcoal + B2B Cartons/Pallets/Freight
"""

from __future__ import annotations

import csv
import json
import pathlib
import re
import sqlite3
import sys
from typing import Any, Dict, List, Sequence, Tuple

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

STRATEGIC_B2B_HEADERS = [
    "Distance (km)",
    "Geo Match",
    "Buyer Code",
    "Tier",
    "Business Name",
    "Category",
    "Town",
    "Region",
    "Key Crops Demanded",
    "Procurement Profile",
    "Address Landmark",
    "Buyer Contact Role",
    "Credit Days",
]

EXIM_HEADERS = [
    "Distance (km)",
    "Geo Match",
    "Source Pool",
    "Trade Deal Track",
    "State / Region",
    "Preferred Language",
    "Company Name",
    "Category",
    "Mobile (WhatsApp/Call)",
    "Raw Phone",
    "Email",
    "Website",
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

DIV2_SPECS: Sequence[Tuple[str, str, str, Tuple[str, ...]]] = (
    ("US/India EXIM", "trade_deal_exim_buyers", "trade_deal_track", ("mobile_10_digit", "whatsapp_e164")),
    ("CEPA Boom", "cepa_industrial_boom_buyers", "cepa_boom_track", ("mobile_10_digit", "whatsapp_e164")),
    ("India-Canada CEPA", "india_canada_cepa_buyers", "canada_cepa_track", ("mobile_10_digit", "whatsapp_e164")),
    ("MultiSector EXIM", "multisector_pure_buyers_all", "buyer_track", ("mobile_10_digit", "whatsapp_e164", "phone")),
    ("Tracks 10-15 EXIM", "tracks10_15_pure_buyers", "trade_track", ("mobile_10_digit", "whatsapp_e164", "phone")),
)


def _safe_int(val: Any) -> int:
    try:
        return int(float(val or 0))
    except Exception:
        return 0


def _clean_name_key(title: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (title or "").lower())[:28]


def _collect_all_buckets(
    onsfc_db: pathlib.Path = bgc.ONSFC_DB,
    max_radius_km: int = 300,
    dedup_core_mobiles: bool = True,
) -> Dict[str, List[List[Any]]]:
    """Read all Division 1, Division 2, and Division 3 buyer pools up to max_radius_km once."""
    conn = sqlite3.connect(str(onsfc_db))
    gps_lookup: Dict[str, float] = {}

    core_candidates: List[Tuple[float, int, str, List[Any]]] = []
    landline_candidates: List[Tuple[float, int, str, List[Any]]] = []

    for grp, title, cat, m10, wa, phone, emails, web, rr, rc, addr, link, lat, lon in conn.execute(
        "SELECT onsfc_buyer_group, title, category, mobile_10_digit, whatsapp_e164, phone, "
        "emails, website, review_rating, review_count, address, link, latitude, longitude "
        "FROM live_verified_leads"
    ).fetchall():
        p10 = bgc.norm10(m10 or wa)
        try:
            dist = bgc.haversine_km(bgc.GOOTY_LAT, bgc.GOOTY_LON, float(lat), float(lon))
        except Exception:
            dist, _ = bgc.infer_distance_km("", f"{title or ''} {addr or ''}", {})
        p_any = p10 or bgc.norm10(phone)
        if p_any:
            gps_lookup[p_any] = dist
        if dist > max_radius_km:
            continue

        rev = _safe_int(rc)
        clean_email = (emails or "").split(",")[0].strip()
        row = [
            dist,
            grp or "",
            title or "",
            cat or "",
            f"+91{p10}" if p10 else "",
            phone or "",
            clean_email,
            web or "",
            rr or "",
            rev,
            addr or "",
            link or "",
        ]
        if p10:
            core_candidates.append((dist, -rev, p10, row))
        elif (phone or "").strip() or clean_email:
            ll_key = re.sub(r"\D", "", phone or "") or clean_email.lower() or f"{_clean_name_key(title or '')}|{dist}"
            landline_candidates.append((dist, -rev, ll_key, row))

    def _dedup_sorted(cands: List[Tuple[float, int, str, List[Any]]], dedup: bool) -> List[List[Any]]:
        cands.sort(key=lambda x: (x[0], x[1], x[3][2]))
        out: List[List[Any]] = []
        seen = set()
        for _d, _r, k, row in cands:
            if dedup and k in seen:
                continue
            seen.add(k)
            out.append(row)
        return out

    core_rows = _dedup_sorted(core_candidates, dedup_core_mobiles)
    landline_rows = _dedup_sorted(landline_candidates, True)

    # Division 1 Strategic Anchors (b2b_buyers)
    b2b_cands: List[Tuple[float, str, List[Any]]] = []
    seen_b2b = set()
    for bcode, bname, tier_no, cat, town, reg, crops, prof, landmark, ch, cred in conn.execute(
        "SELECT buyer_code, business_name, tier_number, category, town, region, "
        "key_crops_demanded, procurement_profile, address_landmark, contact_channel, credit_days "
        "FROM b2b_buyers"
    ).fetchall():
        dist, src = bgc.infer_distance_km("", town or "", gps_lookup)
        if src == "unknown":
            clean_reg = re.sub(r"\([^)]*from\s+gooty[^)]*\)", "", reg or "", flags=re.I)
            dist, src = bgc.infer_distance_km("", clean_reg, gps_lookup)
        if dist > max_radius_km:
            continue
        k = _clean_name_key(bname or "") or str(bcode or "")
        if k in seen_b2b:
            continue
        seen_b2b.add(k)
        b2b_cands.append((
            dist,
            bname or "",
            [dist, src, bcode or "", f"Tier {tier_no}", bname or "", cat or "", town or "", reg or "", crops or "", prof or "", landmark or "", ch or "", cred or 0],
        ))
    b2b_cands.sort(key=lambda x: (x[0], x[1]))
    b2b_rows = [x[2] for x in b2b_cands]

    # Division 2 Nearby Bilateral EXIM / Trade Deal Buyers
    exim_cands: List[Tuple[float, int, int, List[Any]]] = []
    seen_exim = set()
    for label, tbl, track_col, ph_cols in DIV2_SPECS:
        table_cols = {r[1] for r in conn.execute(f"PRAGMA table_info({tbl})").fetchall()}
        lang_expr = "preferred_language" if "preferred_language" in table_cols else "'English'"
        ph_select = ", ".join(ph_cols)
        q = (
            f"SELECT {track_col}, state_region, {lang_expr}, title, category, {ph_select}, "
            f"email_clean, website, review_count, address, link FROM {tbl}"
        )
        for row in conn.execute(q).fetchall():
            track, st, lang, title, cat = row[0], row[1], row[2], row[3], row[4]
            ph_vals = row[5 : 5 + len(ph_cols)]
            em, web, rc, addr, link = row[5 + len(ph_cols) :]
            p10 = ""
            raw_ph = ""
            for pv in ph_vals:
                if pv and not raw_ph:
                    raw_ph = str(pv)
                if not p10:
                    p10 = bgc.norm10(pv)
            dist, src = bgc.infer_distance_km(p10, addr or "", gps_lookup)
            if dist > max_radius_km:
                continue
            dkey = p10 or f"{_clean_name_key(title or '')}|{(addr or '').lower()[:35]}"
            if not dkey or dkey in seen_exim:
                continue
            seen_exim.add(dkey)
            rev = _safe_int(rc)
            exim_cands.append((
                dist,
                0 if p10 else 1,
                -rev,
                [
                    dist,
                    src,
                    label,
                    track or "",
                    st or "",
                    lang or "",
                    title or "",
                    cat or "",
                    f"+91{p10}" if p10 else "",
                    raw_ph,
                    em or "",
                    web or "",
                    rev,
                    addr or "",
                    link or "",
                ],
            ))
    exim_cands.sort(key=lambda x: (x[0], x[1], x[2], x[3][6]))
    exim_rows = [x[3] for x in exim_cands]

    # Shared loader for Division 3 tables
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
            dedup_key = p10 or f"{_clean_name_key(title or '')}|{(addr or '').strip().lower()[:40]}"
            if dedup_key in seen_bp:
                continue
            seen_bp.add(dedup_key)
            rev = _safe_int(rc)
            rows_sorted.append((
                dist,
                0 if p10 else 1,
                -rev,
                [
                    dist,
                    src,
                    tier or "",
                    st or "",
                    lang or "",
                    title or "",
                    cat or "",
                    f"+91{p10}" if p10 else "",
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
    rha_doc_rows = load_byproduct_table(
        "agro_byproducts_rha_doc_coir",
        "byproduct_track",
        "coalesce(byproduct_role,'')",
    )
    b2b_cfs_rows = load_byproduct_table(
        "factory_consumables_cfs_solar",
        "b2b_cfs_solar_segment",
        "'B2B Packaging, Pallets, CFS & Solar'",
    )

    conn.close()
    return {
        "core": core_rows,
        "div1_landline": landline_rows,
        "div1_b2b": b2b_rows,
        "div2_exim": exim_rows,
        "husk": husk_rows,
        "haulm": haulm_rows,
        "div3_rha_doc": rha_doc_rows,
        "div3_b2b_cfs": b2b_cfs_rows,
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
    """Write all 3-Division CSVs + single formatted .xlsx workbook for one radius."""
    out_dir.mkdir(parents=True, exist_ok=True)
    prefix = f"ONSFC_0_{radius_km}km"

    bundle_specs: Sequence[Tuple[str, str, str, str, Sequence[str]]] = (
        ("core", "1_Div1_Core_Mobile", f"{prefix}_Core_Buyers_Mobile_Verified.csv", "Div 1 — Core Mobile-Verified Buyers (+91)", CORE_HEADERS),
        ("div1_landline", "2_Div1_Landline_Email", f"{prefix}_Div1_Landline_Email_Buyers.csv", "Div 1 — Landline / Email-Only Buyers", CORE_HEADERS),
        ("div1_b2b", "3_Div1_Strategic_B2B", f"{prefix}_Div1_Strategic_Institutional.csv", "Div 1 — Strategic Institutional Anchors (b2b_buyers)", STRATEGIC_B2B_HEADERS),
        ("div2_exim", "4_Div2_EXIM_TradeDeal", f"{prefix}_Div2_EXIM_TradeDeal_Buyers.csv", "Div 2 — Bilateral Trade Deal / EXIM Qualified Buyers", EXIM_HEADERS),
        ("husk", "5_Div3_Rice_Husk", f"{prefix}_Rice_Husk_Buyers.csv", "Div 3 — Rice Husk / Brick / Poultry / Boiler Buyers", BYPRODUCT_HEADERS),
        ("haulm", "6_Div3_Haulms_Dairy", f"{prefix}_Groundnut_Haulms_Buyers.csv", "Div 3 — Groundnut Haulms / Dairy / Feed Buyers", BYPRODUCT_HEADERS),
        ("div3_rha_doc", "7_Div3_DOC_RHA_Coir", f"{prefix}_Div3_DOC_RHA_Coir_Charcoal.csv", "Div 3 — DOC, RHA Silica, Charcoal & Coir Buyers", BYPRODUCT_HEADERS),
        ("div3_b2b_cfs", "8_Div3_B2B_CFS_Pkg", f"{prefix}_Div3_B2B_Cartons_Pallets_CFS.csv", "Div 3 — Cartons, Pallets, CFS & Solar Buyers", BYPRODUCT_HEADERS),
    )

    wb = Workbook()
    ws_sum = wb.active
    ws_sum.title = "0_Summary"

    filtered: Dict[str, List[List[Any]]] = {}
    summary_rows: List[List[Any]] = []
    counts: Dict[str, int] = {}
    csv_paths: Dict[str, str] = {}

    for key, sheet_name, fname, desc, headers in bundle_specs:
        sub = [r for r in buckets.get(key, []) if float(r[0]) <= radius_km]
        filtered[key] = sub
        counts[key] = len(sub)
        csv_p = out_dir / fname
        _write_csv(csv_p, headers, sub)
        csv_paths[key] = str(csv_p)
        summary_rows.append([desc, len(sub), fname, sheet_name])

    group_counts: Dict[str, int] = {}
    for r in filtered["core"]:
        grp = str(r[1])
        group_counts[grp] = group_counts.get(grp, 0) + 1
    summary_rows.extend([
        ["", "", "", ""],
        ["Div 1 Core Mobile Group Breakdown", "Unique Mobile Count", "Sheet Tab", "Notes"],
    ])
    for grp_name, cnt in sorted(group_counts.items()):
        summary_rows.append([grp_name, cnt, "1_Div1_Core_Mobile", "Deduped +91 mobile"])

    _populate_sheet(ws_sum, [f"ONSFC {label} (0–{radius_km} km)", "Verified Rows", "CSV Filename", "Excel Tab"], summary_rows)

    for key, sheet_name, _fname, _desc, headers in bundle_specs:
        _populate_sheet(wb.create_sheet(sheet_name), headers, filtered[key])

    xlsx_path = out_dir / f"ONSFC_Gooty_0_{radius_km}km_Master_List.xlsx"
    wb.save(str(xlsx_path))

    return {
        "radius_km": radius_km,
        "core_mobile_unique": counts["core"],
        "div1_landline_email": counts["div1_landline"],
        "div1_strategic_b2b": counts["div1_b2b"],
        "div2_exim_nearby": counts["div2_exim"],
        "rice_husk_buyers": counts["husk"],
        "groundnut_haulm_buyers": counts["haulm"],
        "div3_rha_doc_coir": counts["div3_rha_doc"],
        "div3_b2b_cfs_solar": counts["div3_b2b_cfs"],
        "xlsx": str(xlsx_path),
        "csv_files": csv_paths,
    }


def export_both_lists(
    onsfc_db: pathlib.Path = bgc.ONSFC_DB,
    launch_root: pathlib.Path = ROOT / "data" / "launch_packs",
    radii: Sequence[Tuple[int, str, str]] = (
        (50, "1-Hour Drive List", "gooty_0_50km"),
        (200, "Regional Corridor List", "gooty_0_200km"),
        (300, "Overnight Highway Corridor List", "gooty_0_300km"),
    ),
) -> Dict[str, Any]:
    max_r = max(r[0] for r in radii)
    buckets = _collect_all_buckets(onsfc_db=onsfc_db, max_radius_km=max_r, dedup_core_mobiles=True)
    results: Dict[str, Any] = {}
    for radius_km, label, folder in radii:
        results[f"list_0_{radius_km}km"] = export_radius_bundle(
            radius_km,
            label,
            buckets,
            launch_root / folder,
        )
    return results


if __name__ == "__main__":
    print(json.dumps(export_both_lists(), indent=2, ensure_ascii=False))
