#!/usr/bin/env python3
"""
ONSFC Separate Division Exporter (Ranges: 0-50 km, 0-100 km, 0-300 km).

Builds 3 completely separate division folders under data/launch_packs/by_division/:
  1. division_1_core_domestic_agri/          (Core Dry Agri, Kirana, Hostels, Mills, Feed, B2B)
  2. division_2_bilateral_exim/              (Bilateral Trade Deal & EXIM Qualified Buyers)
  3. division_3_agro_byproducts_biomass_cfs/ (Rice Husk, Bricks, Boilers, Haulms, Dairy, Feed, DOC, RHA, Charcoal, Coir, Cartons, Pallets, CFS)

Inside EACH division folder, creates 3 separate radius sets (`0_50km`, `0_100km`, `0_300km`),
each with a multi-tab Master Excel Workbook (.xlsx) + separate sector CSV files.
"""

from __future__ import annotations

import json
import pathlib
import sys
from typing import Any, Callable, Dict, List, Sequence, Tuple

from openpyxl import Workbook

ROOT = pathlib.Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build_gooty_200km_call_sheet as bgc  # noqa: E402
import export_gooty_radius_lists as egr  # noqa: E402

RANGES: Sequence[Tuple[int, str, str]] = (
    (50, "0 to 50 km (1-Hour Gooty Belt)", "0_50km"),
    (100, "0 to 100 km (Rayalaseema + Ballari Core)", "0_100km"),
    (300, "0 to 300 km (+ Bengaluru, Hyderabad & Tirupati)", "0_300km"),
)

BY_DIV_ROOT = ROOT / "data" / "launch_packs" / "by_division"


def distance_band_label(dist_km: float) -> str:
    if dist_km <= 50.0:
        return "0-50 km"
    if dist_km <= 100.0:
        return "50-100 km"
    return "100-300 km"


def _with_band(rows: Sequence[Sequence[Any]], max_km: int) -> List[List[Any]]:
    out: List[List[Any]] = []
    for r in rows:
        d = float(r[0])
        if d <= max_km:
            out.append([d, distance_band_label(d), *r[1:]])
    return out


def _band_headers(base_headers: Sequence[str]) -> List[str]:
    return [base_headers[0], "Distance Band", *base_headers[1:]]


def _dedup_div3_combined(
    buckets: Dict[str, List[List[Any]]],
    max_km: int,
) -> List[List[Any]]:
    """Combine all 4 Div 3 pools for a range, keeping closest unique phone/business."""
    specs = (
        ("Rice Husk / Bricks / Boilers / Poultry", "husk"),
        ("Groundnut Haulms / Dairy / Feed", "haulm"),
        ("DOC / RHA Silica / Charcoal / Coir", "div3_rha_doc"),
        ("Cartons / Pallets / CFS / Solar", "div3_b2b_cfs"),
    )
    candidates: List[Tuple[float, int, str, List[Any]]] = []
    for sector_label, bkey in specs:
        for r in buckets[bkey]:
            d = float(r[0])
            if d > max_km:
                continue
            mob = str(r[7]).strip()
            p10 = bgc.norm10(mob or r[8])
            title_k = egr._clean_name_key(str(r[5]))
            dkey = p10 or f"{title_k}|{str(r[13]).lower()[:35]}"
            has_mob = 0 if p10 else 1
            candidates.append((d, has_mob, dkey, [d, distance_band_label(d), sector_label, *r[1:]]))

    candidates.sort(key=lambda x: (x[0], x[1], str(x[3][6])))
    out: List[List[Any]] = []
    seen = set()
    for _d, _hm, k, row in candidates:
        if not k or k in seen:
            continue
        seen.add(k)
        out.append(row)
    return out


def _write_division_range_bundle(
    div_dir: pathlib.Path,
    xlsx_prefix: str,
    range_km: int,
    range_label: str,
    range_slug: str,
    sheet_specs: Sequence[Tuple[str, str, str, Sequence[str], List[List[Any]]]],
) -> Dict[str, Any]:
    """Write one range subfolder's CSVs + formatted multi-tab Excel workbook."""
    sub_dir = div_dir / range_slug
    sub_dir.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws_sum = wb.active
    ws_sum.title = "0_Summary"

    summary_rows: List[List[Any]] = []
    counts: Dict[str, int] = {}
    csv_files: Dict[str, str] = {}

    for tab_name, csv_name, desc, headers, rows in sheet_specs:
        csv_path = sub_dir / csv_name
        egr._write_csv(csv_path, headers, rows)
        csv_files[tab_name] = str(csv_path)
        counts[tab_name] = len(rows)
        b_0_50 = sum(1 for r in rows if float(r[0]) <= 50.0)
        b_50_100 = sum(1 for r in rows if 50.0 < float(r[0]) <= 100.0)
        b_100_300 = sum(1 for r in rows if float(r[0]) > 100.0)
        summary_rows.append([desc, len(rows), b_0_50, b_50_100, b_100_300, csv_name, tab_name])

    egr._populate_sheet(
        ws_sum,
        [f"{xlsx_prefix} — {range_label}", "Total Rows", "0-50 km", "50-100 km", "100-300 km", "CSV File", "Excel Tab"],
        summary_rows,
    )
    for tab_name, _csv_name, _desc, headers, rows in sheet_specs:
        egr._populate_sheet(wb.create_sheet(tab_name), headers, rows)

    xlsx_path = div_dir / f"{xlsx_prefix}_{range_slug}.xlsx"
    wb.save(str(xlsx_path))
    return {
        "range_km": range_km,
        "xlsx": str(xlsx_path),
        "counts": counts,
        "csv_files": csv_files,
    }


def export_all_divisions_by_range(
    onsfc_db: pathlib.Path = bgc.ONSFC_DB,
    out_root: pathlib.Path = BY_DIV_ROOT,
    buckets: Dict[str, List[List[Any]]] | None = None,
) -> Dict[str, Any]:
    """Export Division 1, Division 2, and Division 3 separately across 0-50, 0-100, and 0-300 km."""
    if buckets is None:
        buckets = egr._collect_all_buckets(onsfc_db=onsfc_db, max_radius_km=300, dedup_core_mobiles=True)

    core_hdrs = _band_headers(egr.CORE_HEADERS)
    b2b_hdrs = _band_headers(egr.STRATEGIC_B2B_HEADERS)
    exim_hdrs = _band_headers(egr.EXIM_HEADERS)
    bp_hdrs = _band_headers(egr.BYPRODUCT_HEADERS)
    div3_all_hdrs = [egr.BYPRODUCT_HEADERS[0], "Distance Band", "Div 3 Sector Pool", *egr.BYPRODUCT_HEADERS[1:]]

    div_configs: Sequence[Tuple[str, str, Callable[[int, str], Sequence[Tuple[str, str, str, Sequence[str], List[List[Any]]]]]]] = (
        (
            "division_1_core_domestic_agri",
            "ONSFC_Div1_Core_Agri",
            lambda rkm, slug: [
                (
                    "1_GroupA_Kirana_Wholesale",
                    f"ONSFC_Div1_GroupA_Kirana_Wholesale_{slug}.csv",
                    "Group A: Wholesale Rice, Dal, Grain, Spice & Kirana (+91)",
                    core_hdrs,
                    _with_band([r for r in buckets["core"] if str(r[1]).startswith("Group A:")], rkm),
                ),
                (
                    "2_GroupB_Hostels_Hotels",
                    f"ONSFC_Div1_GroupB_Hostels_Hotels_{slug}.csv",
                    "Group B: Hostels, PG Mess, Schools, Hotels & Caterers (+91)",
                    core_hdrs,
                    _with_band([r for r in buckets["core"] if str(r[1]).startswith("Group B:")], rkm),
                ),
                (
                    "3_GroupC_Mills_Bakeries",
                    f"ONSFC_Div1_GroupC_Mills_Bakeries_{slug}.csv",
                    "Group C: Rice/Dal/Oil/Spice Mills, Snacks & Bakeries (+91)",
                    core_hdrs,
                    _with_band([r for r in buckets["core"] if str(r[1]).startswith("Group C:")], rkm),
                ),
                (
                    "4_GroupD_Feed_Biomass",
                    f"ONSFC_Div1_GroupD_Feed_Biomass_{slug}.csv",
                    "Group D: Poultry/Cattle/Dairy Feed, Hatchery & Biomass (+91)",
                    core_hdrs,
                    _with_band([r for r in buckets["core"] if str(r[1]).startswith("Group D:")], rkm),
                ),
                (
                    "5_Landline_Email_Only",
                    f"ONSFC_Div1_Landline_Email_Only_{slug}.csv",
                    "Div 1 Verified Landline / Email-Only Buyers (No +91 Mobile)",
                    core_hdrs,
                    _with_band(buckets["div1_landline"], rkm),
                ),
                (
                    "6_Strategic_Institutional",
                    f"ONSFC_Div1_Strategic_Institutional_{slug}.csv",
                    "Div 1 Strategic Institutional Anchors (Rail/Prisons/Hostels)",
                    b2b_hdrs,
                    _with_band(buckets["div1_b2b"], rkm),
                ),
            ],
        ),
        (
            "division_2_bilateral_exim",
            "ONSFC_Div2_Bilateral_EXIM",
            lambda rkm, slug: [
                (
                    "1_All_EXIM_Combined",
                    f"ONSFC_Div2_All_EXIM_Buyers_{slug}.csv",
                    "All Bilateral Trade Deal & EXIM Buyers (Deduped)",
                    exim_hdrs,
                    _with_band(buckets["div2_exim"], rkm),
                ),
                (
                    "2_US_India_Agri_EXIM",
                    f"ONSFC_Div2_US_India_EXIM_{slug}.csv",
                    "US-India Bilateral Trade Deal EXIM Buyers",
                    exim_hdrs,
                    _with_band([r for r in buckets["div2_exim"] if r[2] == "US/India EXIM"], rkm),
                ),
                (
                    "3_CEPA_Industrial_Boom",
                    f"ONSFC_Div2_CEPA_Industrial_Boom_{slug}.csv",
                    "CEPA Industrial Boom & Agro-Processing Buyers",
                    exim_hdrs,
                    _with_band([r for r in buckets["div2_exim"] if r[2] == "CEPA Boom"], rkm),
                ),
                (
                    "4_India_Canada_CEPA",
                    f"ONSFC_Div2_India_Canada_CEPA_{slug}.csv",
                    "India-Canada CEPA EXIM Buyers",
                    exim_hdrs,
                    _with_band([r for r in buckets["div2_exim"] if r[2] == "India-Canada CEPA"], rkm),
                ),
                (
                    "5_MultiSector_Tracks10_15",
                    f"ONSFC_Div2_MultiSector_Tracks10_15_{slug}.csv",
                    "Multi-Sector & Tracks 10-15 Export Buyers",
                    exim_hdrs,
                    _with_band([r for r in buckets["div2_exim"] if r[2] in ("MultiSector EXIM", "Tracks 10-15 EXIM")], rkm),
                ),
            ],
        ),
        (
            "division_3_agro_byproducts_biomass_cfs",
            "ONSFC_Div3_Byproducts_CFS",
            lambda rkm, slug: [
                (
                    "1_All_Div3_Deduped",
                    f"ONSFC_Div3_All_Sectors_Deduped_{slug}.csv",
                    "All Division 3 Sectors Combined (Unique Deduped Buyers)",
                    div3_all_hdrs,
                    _dedup_div3_combined(buckets, rkm),
                ),
                (
                    "2_RiceHusk_Bricks_Boiler",
                    f"ONSFC_Div3_RiceHusk_Bricks_Boilers_Pellets_{slug}.csv",
                    "Rice Husk, Bricks, AAC Blocks, Boilers, Pellets & Poultry",
                    bp_hdrs,
                    _with_band(buckets["husk"], rkm),
                ),
                (
                    "3_Haulms_Dairy_Feed",
                    f"ONSFC_Div3_GroundnutHaulms_Dairy_Feed_{slug}.csv",
                    "Groundnut Haulms, Dairy Farms, Cattle Feed & Mushrooms",
                    bp_hdrs,
                    _with_band(buckets["haulm"], rkm),
                ),
                (
                    "4_DOC_RHA_Charcoal_Coir",
                    f"ONSFC_Div3_DOC_RHA_Charcoal_Coir_{slug}.csv",
                    "Oilseed DOC, RHA Silica, Coconut Charcoal, Coir & TKP",
                    bp_hdrs,
                    _with_band(buckets["div3_rha_doc"], rkm),
                ),
                (
                    "5_B2B_Cartons_Pallets_CFS",
                    f"ONSFC_Div3_Cartons_Pallets_CFS_Solar_{slug}.csv",
                    "Corrugated Cartons, Pallets, Port CFS, Freight & Solar",
                    bp_hdrs,
                    _with_band(buckets["div3_b2b_cfs"], rkm),
                ),
            ],
        ),
    )

    summary: Dict[str, Any] = {}
    for folder_name, xlsx_prefix, spec_fn in div_configs:
        div_dir = out_root / folder_name
        div_summary: Dict[str, Any] = {}
        for rkm, rlabel, slug in RANGES:
            div_summary[slug] = _write_division_range_bundle(
                div_dir=div_dir,
                xlsx_prefix=xlsx_prefix,
                range_km=rkm,
                range_label=rlabel,
                range_slug=slug,
                sheet_specs=spec_fn(rkm, slug),
            )
        summary[folder_name] = div_summary
    return summary


if __name__ == "__main__":
    print(json.dumps(export_all_divisions_by_range(), indent=2, ensure_ascii=False))
