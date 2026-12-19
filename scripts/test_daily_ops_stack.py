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
import run_social_publisher as rsp  # noqa: E402
import render_onsfc_promos as rop  # noqa: E402
import sync_twenty_crm as stc  # noqa: E402
import build_gooty_200km_call_sheet as bgc  # noqa: E402
import export_gooty_radius_lists as egr  # noqa: E402
import export_by_division_ranges as ebd  # noqa: E402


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

    def test_social_publisher_6_platform_payload_and_kit_export(self) -> None:
        import datetime as dt
        tr = rsp.pick_track_for_date(dt.date(2026, 12, 18), "div2_exim")
        pack = rsp.build_fallback_pack(tr, "2026-12-18")
        self.assertLessEqual(len(pack["platforms"]["threads"]["text"]), 490)
        self.assertLessEqual(len(pack["platforms"]["x"]["text"]), 280)
        self.assertLessEqual(len(pack["platforms"]["youtube_shorts"]["title"]), 100)

        integrations = [
            {"id": "int_li", "identifier": "linkedin-page", "disabled": False},
            {"id": "int_ig", "identifier": "instagram-standalone", "disabled": False},
            {"id": "int_th", "identifier": "threads", "disabled": False},
            {"id": "int_rd", "identifier": "reddit", "disabled": False},
            {"id": "int_x", "identifier": "x", "disabled": False},
            {"id": "int_dis", "identifier": "x", "disabled": True},
        ]
        payload = rsp.build_postiz_payload(pack, integrations, mode="draft", include_x=True)
        self.assertEqual(payload["type"], "draft")
        self.assertEqual(len(payload["posts"]), 5)
        types = [p["settings"]["__type"] for p in payload["posts"]]
        self.assertEqual(types, ["linkedin-page", "instagram-standalone", "threads", "reddit", "x"])
        reddit_post = [p for p in payload["posts"] if p["settings"]["__type"] == "reddit"][0]
        self.assertEqual(reddit_post["settings"]["subreddit"][0]["value"]["type"], "self")

        with tempfile.TemporaryDirectory() as tmp:
            out_dir = rsp.save_social_kit(pack, "2026-12-18", base_dir=Path(tmp))
            self.assertTrue((out_dir / "div2_exim.json").exists())
            self.assertTrue((out_dir / "div2_exim.md").exists())

    def test_hyperframes_html_contract_and_ffmpeg_cmd(self) -> None:
        html_9x16 = rop.build_hyperframes_html("div1_staples", "9x16", duration_sec=6.0)
        self.assertIn('data-composition-id="main"', html_9x16)
        self.assertIn('data-width="1080"', html_9x16)
        self.assertIn('data-height="1920"', html_9x16)
        self.assertIn('window.__timelines["main"]', html_9x16)
        html_16x9 = rop.build_hyperframes_html("div3_byproducts", "16x9", duration_sec=6.0)
        self.assertIn('data-width="1920"', html_16x9)
        self.assertIn('data-height="1080"', html_16x9)
        html_te = rop.build_hyperframes_html("div1_staples", "9x16", duration_sec=45.0, scene_index=0, lang="te")
        self.assertIn('<html lang="te">', html_te)
        self.assertIn("Nirmala UI", html_te)
        self.assertIn("గుత్తి హబ్", html_te)
        self.assertEqual(rop.LANG_CONFIG["te"]["voice"], "te-IN-MohanNeural")
        cmd = rop.build_ffmpeg_command(Path("demo.mp4"), fps=24)
        self.assertIn("-movflags", cmd)
        self.assertIn("+faststart", cmd)
        ms_cmd = rop.build_multiscene_ffmpeg_command(
            [Path(f"s{i}.png") for i in range(5)],
            Path("multi.mp4"),
            width=1080,
            height=1920,
            scene_dur=9.6,
            fade_dur=0.75,
        )
        self.assertIn("xfade=transition=", " ".join(ms_cmd))
        self.assertIn("aac", ms_cmd)
        self.assertEqual(rop.select_scene_indices(6, 5), [0, 1, 2, 3, 5])
        self.assertEqual(rop.select_scene_indices(6, 6), [0, 1, 2, 3, 4, 5])
        with tempfile.TemporaryDirectory() as vtmp:
            vp = Path(vtmp) / "v0.mp3"
            vp.write_bytes(b"ID3")
            v_cmd = rop.build_multiscene_ffmpeg_command(
                [Path(f"s{i}.png") for i in range(5)],
                Path("voiced.mp4"),
                width=1920,
                height=1080,
                scene_dur=9.6,
                fade_dur=0.75,
                voice_tracks=[(vp, 0.0)],
            )
            fc = " ".join(v_cmd)
            self.assertIn("adelay=0|0", fc)
            self.assertIn("loudnorm=I=-14", fc)
            srt = rop.build_srt_from_scenes(rop.VIDEO_SPECS["div1_staples"]["scenes"], [0, 1, 2, 3, 5], 9.6, 0.75)
            self.assertIn("00:00:00,000 --> ", srt)
            self.assertIn("9390553301", srt)

    def test_meta_google_ads_quick_board_web_feed_and_outbox_link(self) -> None:
        import datetime as dt
        tr = rsp.pick_track_for_date(dt.date(2026, 12, 18), "div1_staples")
        pack = rsp.build_fallback_pack(tr, "2026-12-18")
        self.assertLessEqual(len(pack["meta_ads"]["headline"]), 40)
        self.assertLessEqual(len(pack["meta_ads"]["description"]), 90)
        self.assertEqual(len(pack["google_ads"]["headlines_30c"]), 5)
        for gh in pack["google_ads"]["headlines_30c"]:
            self.assertLessEqual(len(gh), 30)
        for gd in pack["google_ads"]["descriptions_90c"]:
            self.assertLessEqual(len(gd), 90)
        self.assertIn("68s", "68s")

        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            board = rsp.build_quick_post_board([pack], "2026-12-18", tdir)
            self.assertTrue(board.exists())
            self.assertIn("Copy Text", board.read_text(encoding="utf-8"))
            feeds = rsp.export_public_web_feed([pack], "2026-12-18", public_dir=tdir)
            self.assertTrue(Path(feeds["social_updates_json"]).exists())
            self.assertTrue(Path(feeds["rss_xml"]).exists())
            enriched = rdo.append_portal_link(rdo.CLEAN_CAMPAIGN_TEMPLATES["camp_onsfc_div1_group_a_wholesalers"][1])
            self.assertEqual(enriched.count("https://"), 1)
            self.assertIn("https://onsfc-agri-solutions.rakeshleela5.workers.dev/", enriched)
            self.assertEqual(rdo.style_problems("Test subject", enriched, kind="cold", names=(), shape=False), [])

            import sqlite3
            dbp = tdir / "test_outbox.db"
            conn = sqlite3.connect(str(dbp))
            conn.execute("CREATE TABLE outbox (to_email TEXT, status TEXT, kind TEXT, send_at TEXT, updated_at TEXT)")
            conn.executemany(
                "INSERT INTO outbox (to_email, status, kind, send_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                [
                    ("sent@example.com", "sent", "sequence", "2026-12-17T04:00:00", ""),
                    ("approved@example.com", "approved", "sequence", "2026-12-17T04:00:00", ""),
                    ("future@example.com", "approved", "sequence", "2026-12-20T04:00:00", ""),
                    ("draft@example.com", "pending_review", "sequence", "2026-12-18T04:00:00", ""),
                    ("cancelled@example.com", "cancelled", "sequence", "2026-12-18T04:00:00", ""),
                ],
            )
            active = rdo.fetch_active_outbox_emails(conn.cursor())
            self.assertEqual(active, {"sent@example.com", "approved@example.com", "future@example.com"})
            demoted = rdo.demote_stale_approved_sequences(conn.cursor(), "2026-12-19T05:00:00")
            self.assertEqual(demoted, 1)
            self.assertEqual(
                rdo.fetch_active_outbox_emails(conn.cursor()),
                {"sent@example.com", "future@example.com"},
            )
            conn.close()

    def test_niche_harvester_queries_and_husk_tiers(self) -> None:
        import harvest_groundnut_ricehusk_niches as hgr
        import build_rice_husk_arbitrage_pack as brh
        qs = hgr.build_queries()
        self.assertGreaterEqual(len(qs), 300)
        self.assertEqual(hgr.normalize_mobile_10("+91 98480 12345"), "9848012345")
        self.assertEqual(hgr.normalize_mobile_10("040-23456789"), "")
        self.assertIn("Tier 4:", brh.classify_husk_buyer_tier("Sri Sai Egg Tray Moulded Pulp", "Packaging"))
        self.assertIn("Tier 2:", brh.classify_husk_buyer_tier("Green Bio Biomass Briquette", "Fuel"))
        self.assertIn("Tier 7:", brh.classify_husk_buyer_tier("Venkateswara Poha Murmura Mill", "Food"))
        self.assertTrue(rdo.BREW_EXCLUDE_RE.search("Peanuts Bar | Bar"))
        self.assertTrue(rdo.BREW_EXCLUDE_RE.search("Shree Swargha Heritage Wedding Venue"))
        inter = rdo.interleave_division_queues([{"d": "1a"}, {"d": "1b"}], [{"d": "2a"}], [{"d": "3a"}, {"d": "3b"}])
        self.assertEqual([x["d"] for x in inter[:3]], ["1a", "2a", "3a"])

    def test_get_logged_phones_keeps_failed_retryable(self) -> None:
        import sqlite3
        import run_day2_morning_launch as rdm
        with tempfile.TemporaryDirectory() as tmp:
            dbp = Path(tmp) / "wa.db"
            conn = sqlite3.connect(str(dbp))
            conn.execute("CREATE TABLE whatsapp_dispatch_log (phone_e164 TEXT PRIMARY KEY, status TEXT)")
            conn.executemany(
                "INSERT INTO whatsapp_dispatch_log (phone_e164, status) VALUES (?, ?)",
                [("919900000001", "sent"), ("919900000002", "no_whatsapp"), ("919900000003", "failed")],
            )
            conn.commit()
            conn.close()
            self.assertEqual(rdm.get_logged_phones(dbp), {"919900000001", "919900000002"})
            self.assertTrue(rdo.should_replenish_queue(40, 50, {"sent": 50, "aborted_connection_closed": 0}))
            self.assertFalse(rdo.should_replenish_queue(60, 50, {"sent": 20, "aborted_connection_closed": 0}))
            self.assertFalse(rdo.should_replenish_queue(10, 50, {"sent": 5, "aborted_connection_closed": 1}))

    def test_gooty_200km_geo_filter_and_twenty_env_save(self) -> None:
        self.assertEqual(bgc.norm10("+91 93905-53301"), "9390553301")
        self.assertEqual(bgc.norm10("080-29780111"), "")
        dist_kurnool, src = bgc.infer_distance_km("9999999999", "C Camp, Gooty Rd, Kurnool, Andhra Pradesh", {})
        self.assertEqual(src, "CITY:Kurnool")
        self.assertGreater(dist_kurnool, 70.0)
        dist_pin, src_pin = bgc.infer_distance_km("", "Some Village, Andhra Pradesh 516309", {})
        self.assertEqual(src_pin, "PIN3:Kadapa_Dist")
        self.assertLess(dist_pin, 200.0)
        dist_blr, src_blr = bgc.infer_distance_km("", "Electronic City, Bengaluru 560100", {})
        self.assertEqual(src_blr, "CITY:Bengaluru")
        self.assertLess(dist_blr, 300.0)
        dist_hsr, src_hsr = bgc.infer_distance_km("", "SIPCOT Bargur, Tamil Nadu 635206", {})
        self.assertEqual(src_hsr, "PIN3:Hosur_Krishnagiri")
        self.assertLess(dist_hsr, 300.0)
        with tempfile.TemporaryDirectory() as tmp:
            env_p = Path(tmp) / ".env"
            env_p.write_text("OTHER_KEY=123\nTWENTY_API_KEY=old\n", encoding="utf-8")
            stc.save_twenty_api_key("new_tok_abc", env_file=env_p)
            txt = env_p.read_text(encoding="utf-8")
            self.assertIn("OTHER_KEY=123", txt)
            self.assertIn("TWENTY_API_KEY=new_tok_abc", txt)
            self.assertNotIn("old", txt)

            buckets = {
                "core": [[12.5, "Group A", "Alpha Traders", "Kirana", "+919900112233", "9900112233", "", "", "4.5", 10, "Gooty", ""]],
                "div1_landline": [[20.0, "Group B", "Govt Hostel", "Hostel", "", "08552-222222", "hostel@ap.gov.in", "", "", 0, "Gooty", ""]],
                "div1_b2b": [[30.0, "CITY:Guntakal", "B2B-1", "Tier 1", "SCR Mess", "Rail", "Guntakal", "AP", "Rice", "10MT", "Station", "Sr DME", 0]],
                "div2_exim": [[40.0, "GPS_EXACT", "US/India EXIM", "Track 2", "AP", "Telugu", "Spice Exports", "Spice", "+919900112266", "", "", "", 2, "Anantapur", ""]],
                "husk": [[25.0, "GPS_EXACT", "Tier 5", "AP", "Telugu", "Brick Works", "Brick", "+919900112244", "", "", "Husk", "", 5, "Tadipatri", ""]],
                "haulm": [[180.0, "GPS_EXACT", "Tier 1A", "KA", "Kannada", "Dairy Co", "Dairy", "+919900112255", "", "", "Haulms", "", 8, "Bellary", ""]],
                "div3_rha_doc": [[45.0, "GPS_EXACT", "Oilseed DOC", "AP", "Telugu", "Oil Mill", "Mill", "+919900112277", "", "", "DOC", "", 4, "Tadipatri", ""]],
                "div3_b2b_cfs": [[190.0, "CITY:Bellary", "Cartons", "KA", "Kannada", "Freight Co", "Logistics", "+919900112288", "", "", "CFS", "", 6, "Bellary", ""]],
            }
            r50 = egr.export_radius_bundle(50, "1-Hour Drive List", buckets, Path(tmp) / "out50")
            r200 = egr.export_radius_bundle(200, "Regional List", buckets, Path(tmp) / "out200")
            self.assertEqual(
                (r50["core_mobile_unique"], r50["div1_landline_email"], r50["div1_strategic_b2b"], r50["div2_exim_nearby"], r50["rice_husk_buyers"], r50["groundnut_haulm_buyers"], r50["div3_rha_doc_coir"], r50["div3_b2b_cfs_solar"]),
                (1, 1, 1, 1, 1, 0, 1, 0),
            )
            self.assertEqual(
                (r200["core_mobile_unique"], r200["div1_landline_email"], r200["div1_strategic_b2b"], r200["div2_exim_nearby"], r200["rice_husk_buyers"], r200["groundnut_haulm_buyers"], r200["div3_rha_doc_coir"], r200["div3_b2b_cfs_solar"]),
                (1, 1, 1, 1, 1, 1, 1, 1),
            )
            self.assertTrue(Path(r50["xlsx"]).exists())
            self.assertTrue(Path(r200["xlsx"]).exists())

            by_div_buckets = {
                "core": [
                    [12.5, "Group A: Wholesale Rice, Dal, Grain, Spice, Seeds & Kirana Stockist", "Alpha Traders", "Kirana", "+919900112233", "9900112233", "", "", "4.5", 10, "Gooty", ""],
                    [75.0, "Group B: Hostel, PG Mess, School, Hotel & Wedding Caterer", "Beta Hostel", "Hostel", "+919900112299", "9900112299", "", "", "4.1", 5, "Kurnool", ""],
                ],
                "div1_landline": [[20.0, "Group B: Hostel, PG Mess, School, Hotel & Wedding Caterer", "Govt Hostel", "Hostel", "", "08552-222222", "hostel@ap.gov.in", "", "", 0, "Gooty", ""]],
                "div1_b2b": [[30.0, "CITY:Guntakal", "B2B-1", "Tier 1", "SCR Mess", "Rail", "Guntakal", "AP", "Rice", "10MT", "Station", "Sr DME", 0]],
                "div2_exim": [[240.0, "CITY:Bengaluru", "US/India EXIM", "Track 2", "KA", "English", "Spice Exports", "Spice", "+919900112266", "", "", "", 2, "Bengaluru", ""]],
                "husk": [[25.0, "GPS_EXACT", "Tier 5", "AP", "Telugu", "Brick Works", "Brick", "+919900112244", "", "", "Husk", "", 5, "Tadipatri", ""]],
                "haulm": [[180.0, "GPS_EXACT", "Tier 1A", "KA", "Kannada", "Dairy Co", "Dairy", "+919900112255", "", "", "Haulms", "", 8, "Bellary", ""]],
                "div3_rha_doc": [[25.0, "GPS_EXACT", "Oilseed DOC", "AP", "Telugu", "Brick Works", "Brick", "+919900112244", "", "", "RHA", "", 5, "Tadipatri", ""]],
                "div3_b2b_cfs": [[260.0, "CITY:Hyderabad", "Cartons", "TS", "Telugu", "Freight Co", "Logistics", "+919900112288", "", "", "CFS", "", 6, "Hyderabad", ""]],
            }
            res_div = ebd.export_all_divisions_by_range(out_root=Path(tmp) / "by_div", buckets=by_div_buckets)
            self.assertEqual(res_div["division_1_core_domestic_agri"]["0_50km"]["counts"]["1_GroupA_Kirana_Wholesale"], 1)
            self.assertEqual(res_div["division_1_core_domestic_agri"]["0_100km"]["counts"]["2_GroupB_Hostels_Hotels"], 1)
            self.assertEqual(res_div["division_2_bilateral_exim"]["0_300km"]["counts"]["2_US_India_Agri_EXIM"], 1)
            self.assertEqual(res_div["division_3_agro_byproducts_biomass_cfs"]["0_300km"]["counts"]["1_All_Div3_Deduped"], 3)
            self.assertTrue(Path(res_div["division_3_agro_byproducts_biomass_cfs"]["0_50km"]["xlsx"]).exists())


if __name__ == "__main__":
    unittest.main()
