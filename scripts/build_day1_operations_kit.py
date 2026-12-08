#!/usr/bin/env python3
"""
ONSFC Agri Solutions - Option D: Week-1 Execution Command Book Generator
Builds an operational Excel workbook (`data/launch_packs/ONSFC_Week1_Execution_Command_Book.xlsx`)
with live formulas matching Day-1 Gooty & Bagepalli Origin Suppliers directly with closest Buyers:
  1. Sheet 1: Trade_Margin_Calculator (Editable price/cost inputs + live Excel Net Profit/MT & Margin%)
  2. Sheet 2: Procurement_Queue_200 (Top 200 FPOs, Farms, APMCs & Decorticators <=150km)
  3. Sheet 3: Buyer_Queue_300 (Top 300 nearest Wholesale, Hostel & Mill Buyers <=100km)
  4. Sheet 4: Trade_Compliance_Checklist (FSSAI, GST, Weighbridge, Moisture Meter & APMC License)
"""

import os
import urllib.parse
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
SUPPLY_HUB_CSV = os.path.join(ROOT, "data", "supply", "ONSFC_Supply_Pack_4_Gooty_Bagepalli_Origin_Supply_0_150km.csv")
GOOTY_BUYER_CSV = os.path.join(ROOT, "data", "launch_packs", "ONSFC_Launch_Pack_1_Gooty_0_150km.csv")
BAG_BUYER_CSV = os.path.join(ROOT, "data", "launch_packs", "ONSFC_Launch_Pack_2_Bagepalli_Bengaluru_0_150km.csv")
OUT_XLSX = os.path.join(ROOT, "data", "launch_packs", "ONSFC_Week1_Execution_Command_Book.xlsx")


HEADER_FILL = PatternFill(start_color="065F46", end_color="065F46", fill_type="solid")
SUBHEADER_FILL = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")
HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)
TITLE_FONT = Font(bold=True, color="064E3B", size=14)
BOLD_FONT = Font(bold=True, size=10)
THIN_BORDER = Border(
    left=Side(style="thin", color="CBD5E1"),
    right=Side(style="thin", color="CBD5E1"),
    top=Side(style="thin", color="CBD5E1"),
    bottom=Side(style="thin", color="CBD5E1"),
)


def style_table(ws, header_row: int, col_widths: dict[int, int]):
    for col_idx, w in col_widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = w
    for cell in ws[header_row]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = THIN_BORDER
    ws.freeze_panes = f"A{header_row + 1}"


def build_margin_sheet(wb: Workbook):
    ws = wb.active
    ws.title = "Trade_Margin_Calculator"

    ws["A1"] = "ONSFC Agri Solutions — Live Crop Trade Margin & Freight Calculator (Editable Blue Inputs -> Live Formulas)"
    ws["A1"].font = TITLE_FONT
    ws.merge_cells("A1:L1")

    ws["A2"] = "Edit columns D–I with today's live Gooty/Bagepalli farmer procurement quotes & buyer offers; columns J–L auto-calculate profit per kg, per ton (INR/MT), and Gross Margin %."
    ws["A2"].font = Font(italic=True, color="475569", size=10)
    ws.merge_cells("A2:L2")

    headers = [
        "Commodity",
        "Origin Belt",
        "Target Buyer Corridor",
        "Farm-Gate Price (Rs/kg)",
        "Cleaning & Loss %",
        "Sortex + Bagging (Rs/kg)",
        "Weighbridge & Broker (Rs/kg)",
        "Truck Freight (Rs/kg)",
        "Buyer Sell Rate (Rs/kg)",
        "Landed Cost (Rs/kg)",
        "Net Profit (Rs/MT)",
        "Gross Margin %",
    ]
    ws.append([])
    ws.append(headers)  # Row 4

    sample_scenarios = [
        ("Sona Masoori BPT 5204 (Aged Sortex)", "Kurnool / Nandyal / Gangavathi", "Gooty & North Bengaluru Hostels", 44.0, 0.02, 1.80, 0.60, 1.50, 54.0),
        ("Idli Broken Rice (Nookalu)", "Kurnool / Miryalaguda Rice Mills", "Bengaluru & Gooty Catering", 27.0, 0.01, 1.00, 0.40, 1.40, 34.5),
        ("Unpolished Toor Dal (Sortex)", "Tandur / Kalaburagi / Dhone", "Anantapur & Bengaluru Kirana", 104.0, 0.02, 2.20, 0.80, 1.80, 118.0),
        ("Groundnut Kernels (Bold 50/60)", "Anantapur / Kadiri / Challakere", "Oil Mills & EXIM / Chikki", 94.0, 0.03, 2.50, 0.80, 1.60, 109.0),
        ("Desi Bengal Gram (Chana Dal)", "Tadipatri / Prakasam / Gadag", "AP/KA Sweet & Snacks Mfrs", 62.0, 0.02, 1.80, 0.70, 1.50, 73.0),
        ("Yellow Feed Maize (<12% Moist)", "Bagepalli / Hindupur / Nizamabad", "Namakkal & Bengaluru Feed", 21.5, 0.01, 0.60, 0.40, 1.40, 26.5),
        ("Ragi Grain (Clean Dry)", "Bagepalli / Tumakuru / Kolar", "Bengaluru Hostels & Flour Mills", 34.0, 0.02, 1.20, 0.50, 1.00, 41.0),
    ]

    for idx, sc in enumerate(sample_scenarios, start=5):
        ws.append([
            sc[0], sc[1], sc[2], sc[3], sc[4], sc[5], sc[6], sc[7], sc[8],
            f"=ROUND(D{idx}*(1+E{idx})+F{idx}+G{idx}+H{idx}, 2)",
            f"=ROUND((I{idx}-J{idx})*1000, 0)",
            f"=IF(I{idx}>0, (I{idx}-J{idx})/I{idx}, 0)",
        ])
        ws.cell(idx, 5).number_format = "0.0%"
        for c in (4, 6, 7, 8, 9, 10):
            ws.cell(idx, c).number_format = "#,##0.00"
        ws.cell(idx, 11).number_format = "#,##0"
        ws.cell(idx, 12).number_format = "0.0%"
        for c in range(1, 13):
            ws.cell(idx, c).border = THIN_BORDER
            if 4 <= c <= 9:
                ws.cell(idx, c).fill = PatternFill(start_color="EFF6FF", end_color="EFF6FF", fill_type="solid")

    style_table(ws, 4, {
        1: 34, 2: 26, 3: 28, 4: 18, 5: 15, 6: 18, 7: 18, 8: 16, 9: 18, 10: 18, 11: 18, 12: 15
    })


def append_dataframe_sheet(wb: Workbook, title: str, df: pd.DataFrame, widths: dict[int, int]):
    ws = wb.create_sheet(title=title)
    ws.append(list(df.columns))
    for _, row in df.iterrows():
        vals = [row[c] for c in df.columns]
        ws.append(vals)
    style_table(ws, 1, widths)
    # Enforce Microsoft Excel's <=255 char safe hyperlink limit on WhatsApp links while keeping full bilingual text in adjacent column
    if "click_to_whatsapp_url" in df.columns:
        wa_col = list(df.columns).index("click_to_whatsapp_url") + 1
        mob_col = list(df.columns).index("whatsapp_e164") + 1 if "whatsapp_e164" in df.columns else 0
        for r_idx in range(2, len(df) + 2):
            c = ws.cell(r_idx, wa_col)
            raw_mob = str(ws.cell(r_idx, mob_col).value or "").strip().lstrip("+") if mob_col else ""
            if raw_mob:
                short_text = "Namaste from ONSFC Agri Hub - direct farm-gate grain/oilseed enquiry."
                safe_url = f"https://wa.me/{raw_mob}?text={urllib.parse.quote(short_text)}"
                c.hyperlink = safe_url[:245]
                c.value = "Open WhatsApp Chat"
                c.font = Font(color="0563C1", underline="single", bold=True)


def build_checklist_sheet(wb: Workbook):
    ws = wb.create_sheet(title="Trade_Compliance_Checklist")
    ws.append(["Category", "Mandatory Operational Item", "Why It Matters on Day 1", "Status (Update)"])
    items = [
        ("Legal & Tax", "GST Registration + E-Way Bill Portal", "Required for >Rs 50,000 agri/processed truck dispatches across AP/KA/TS/TN", "Verify Before Load 1"),
        ("Food Safety", "FSSAI State Registration / License", "Required by institutional kitchens, hostels, supermarkets & food factories", "Verify Before Load 1"),
        ("Mandi License", "State APMC / e-NAM Trader Registration", "Allows buying directly inside Anantapur, Kurnool, Bagepalli & Kalaburagi APMC yards", "Register in Target Yards"),
        ("Quality Hardware", "Digital Grain Moisture Meter + 5kg Brass/Steel Sample Probes", "Verify <8.5% to <12% moisture BEFORE weighing so weight shrinkage never wipes margin", "Keep 2 Units Ready"),
        ("Processing Tie-Up", "Partner Sortex / Pneumatic De-stoner Mill + Weighbridge Slips", "Zero own capex needed Day 1: pay per-quintal cleaning charge in Gooty / Kurnool / Bagepalli", "Sign Job-Work Rate"),
        ("Cash Protection", "Orders 1-3 Strictly 100% Advance RTGS or Spot UPI on Weighbridge Slip", "Never extend 15-30 day credit to new unverified buyers on initial 25kg/1MT orders", "Enforce Strictly"),
        ("Transport Backhaul", "Local Eicher / Bolero / 10-Tyre Truckers on Per-Km Fixed Rate", "Move full 10-25 MT loads from harvest spoke -> Bagepalli/Hyderabad/Bengaluru cross-dock", "Lock 3 Regular Fleets"),
    ]
    for it in items:
        ws.append(list(it))
    style_table(ws, 1, {1: 20, 2: 44, 3: 62, 4: 22})


def main():
    sup = pd.read_csv(SUPPLY_HUB_CSV, dtype=str).fillna("")
    sup["km_num"] = pd.to_numeric(sup["nearest_hub_km"], errors="coerce").fillna(999)
    # Prioritize Tier 1A (FPO), Tier 1B (Farms), Tier 2 (APMC/Brokers), Tier 3 (Decorticators) then Tier 4/5 nearest
    sup["tier_prio"] = sup["supply_tier"].str.extract(r"Tier\s+(\d+)([AB]?)").apply(
        lambda r: (int(r[0]) * 10 + (0 if r[1] == "A" else (1 if r[1] == "B" else 2))) if pd.notna(r[0]) else 99,
        axis=1,
    )
    top_sup = sup.sort_values(by=["tier_prio", "km_num"]).head(200).copy()
    sup_cols = [
        "nearest_hub", "nearest_hub_km", "supply_tier", "preferred_language",
        "primary_origin_crops", "title", "whatsapp_e164", "click_to_whatsapp_url",
        "procurement_whatsapp_bilingual", "procurement_call_opener_local", "address",
    ]
    top_sup = top_sup[sup_cols]

    gb = pd.read_csv(GOOTY_BUYER_CSV, dtype=str).fillna("")
    bb = pd.read_csv(BAG_BUYER_CSV, dtype=str).fillna("")
    gb["hub_dispatch"] = "Gooty Mother Hub"
    bb["hub_dispatch"] = "Bagepalli Gateway Hub"
    buyers = pd.concat([gb.head(150), bb.head(150)], ignore_index=True)
    buy_cols = [
        "hub_dispatch", "route_zone", "distance_km", "preferred_language",
        "onsfc_buyer_group", "suggested_hero_commodities", "title",
        "whatsapp_e164", "click_to_whatsapp_url", "whatsapp_message_bilingual",
        "cold_call_opener_local", "address",
    ]
    buyers = buyers[buy_cols]

    wb = Workbook()
    build_margin_sheet(wb)
    append_dataframe_sheet(wb, "Procurement_Queue_200", top_sup, {
        1: 22, 2: 14, 3: 36, 4: 18, 5: 30, 6: 34, 7: 16, 8: 22, 9: 48, 10: 46, 11: 42
    })
    append_dataframe_sheet(wb, "Buyer_Queue_300", buyers, {
        1: 22, 2: 22, 3: 12, 4: 18, 5: 30, 6: 32, 7: 34, 8: 16, 9: 22, 10: 48, 11: 46, 12: 42
    })
    build_checklist_sheet(wb)

    wb.save(OUT_XLSX)
    sz = os.path.getsize(OUT_XLSX) / 1024
    print(f"✓ Built Week-1 Operations Command Workbook -> {OUT_XLSX} ({sz:.1f} KB | {len(top_sup)} top suppliers + {len(buyers)} closest buyers)")


if __name__ == "__main__":
    main()
