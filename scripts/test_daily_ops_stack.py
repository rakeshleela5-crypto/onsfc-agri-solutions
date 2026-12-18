#!/usr/bin/env python3
"""Unit tests for ONSFC daily scheduler helpers, market watch, and Twenty CRM sync."""

from __future__ import annotations

import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import run_daily_outreach as rdo  # noqa: E402
import run_morning_market_watch as rmw  # noqa: E402
import sync_twenty_crm as stc  # noqa: E402


class DailyOpsStackTests(unittest.TestCase):
    def test_all_sellbird_templates_pass_style_check(self) -> None:
        self.assertGreaterEqual(len(rdo.CLEAN_CAMPAIGN_TEMPLATES), 10)
        for cid, (subj, body) in rdo.CLEAN_CAMPAIGN_TEMPLATES.items():
            probs = rdo.style_problems(subj, body, kind="cold", names=(), shape=False)
            self.assertEqual(probs, [], f"Style violation in {cid}: {probs}")

    def test_next_930am_ist_utc_is_0400_utc(self) -> None:
        val = rdo.compute_next_930am_ist_utc()
        self.assertTrue(val.endswith("T04:00:00"), f"Unexpected IST->UTC time: {val}")

    def test_twenty_crm_collect_and_export_dedup_and_caps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            cs = tdir / "call_sheet.csv"
            with cs.open("w", encoding="utf-8", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["priority", "division", "segment", "state_region", "company_name", "call_number", "suggested_offer", "local_call_script"])
                w.writerow(["P0_HOT_CALLBACK", "Div3", "Paper", "Karnataka", "Bluecat Paper", "+91 9742583228", "Rice Husk", "Hello"])
                w.writerow(["P1", "Div3", "Paper", "Karnataka", "Bluecat Paper", "+91 9742583228", "Rice Husk", "Dup"])
                w.writerow(["P1", "Div1", "Hotel", "Andhra Pradesh", "Hotel Kamat", "9988646999", "Sona Masoori", "Hi"])

            deals = stc.collect_active_deals(
                call_sheet_path=cs,
                onsfc_db_path=tdir / "missing1.db",
                sellbird_db_path=tdir / "missing2.db",
                max_items=10,
            )
            self.assertEqual(len(deals), 2)
            self.assertEqual(deals[0]["crm_stage"], "PROPOSAL")
            self.assertEqual(deals[1]["phone_full"], "+919988646999")

            exp = stc.export_twenty_csvs(deals, out_dir=tdir / "crm_out")
            self.assertEqual(exp["exported_deals"], 2)
            self.assertTrue(Path(exp["companies_csv"]).exists())
            self.assertTrue(Path(exp["opportunities_csv"]).exists())

    def test_probe_http_handles_unreachable_port_gracefully(self) -> None:
        res = rmw.probe_http("UnusedPort", "http://127.0.0.1:59999/healthz", timeout=1)
        self.assertFalse(res["ok"])
        self.assertIn("error", res)


if __name__ == "__main__":
    unittest.main()
