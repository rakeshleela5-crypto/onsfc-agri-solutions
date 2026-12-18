#!/usr/bin/env python3
"""Unit and mock-HTTP integration tests for `send_whatsapp_evolution.py`."""

import csv
import json
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import send_whatsapp_evolution as swe


class MockEvolutionState:
    def __init__(self) -> None:
        self.created = []
        self.sent = []
        self.state = "open"
        self.expected_key = "TEST_EVO_KEY_123"
        self.fail_connection_closed = False


def make_handler(state_obj: MockEvolutionState):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return

        def _write_json(self, code: int, payload) -> None:
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _authorized(self) -> bool:
            return self.headers.get("apikey") == state_obj.expected_key

        def do_GET(self):
            if not self._authorized():
                return self._write_json(401, {"error": "Unauthorized"})
            if self.path == "/instance/connectionState/onsfc-gooty":
                return self._write_json(200, {"instance": {"instanceName": "onsfc-gooty", "state": state_obj.state}})
            if self.path == "/instance/connect/onsfc-gooty":
                return self._write_json(200, {"code": "2@mock-qr", "count": 1})
            return self._write_json(404, {"error": "Not found"})

        def do_POST(self):
            if not self._authorized():
                return self._write_json(401, {"error": "Unauthorized"})
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
            if self.path == "/instance/create":
                state_obj.created.append(body)
                return self._write_json(201, {"instance": {"instanceName": body["instanceName"], "status": "created"}})
            if self.path == "/chat/whatsappNumbers/onsfc-gooty":
                resp = [
                    {"number": n, "exists": n.endswith("1111"), "jid": f"{n}@s.whatsapp.net"}
                    for n in body.get("numbers", [])
                ]
                return self._write_json(200, resp)
            if self.path == "/message/sendText/onsfc-gooty":
                if state_obj.fail_connection_closed:
                    return self._write_json(500, {"status": 500, "error": "Internal Server Error", "response": {"message": "Connection Closed"}})
                state_obj.sent.append(body)
                return self._write_json(201, {"key": {"id": f"msg_{len(state_obj.sent)}"}})
            return self._write_json(404, {"error": "Not found"})

    return Handler


class SendWhatsappEvolutionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self.tmpdir.name)
        self.csv_path = self.tmp / "sample_supply.csv"
        with self.csv_path.open("w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(
                fh,
                fieldnames=[
                    "title",
                    "whatsapp_e164",
                    "state_region",
                    "primary_origin_crops",
                    "procurement_whatsapp_bilingual",
                ],
            )
            w.writeheader()
            w.writerow({
                "title": "Sreshta FPO",
                "whatsapp_e164": "+919876541111",
                "state_region": "Andhra Pradesh",
                "primary_origin_crops": "Bengal Gram, Groundnut",
                "procurement_whatsapp_bilingual": "Namaskaram Sreshta FPO!",
            })
            w.writerow({
                "title": "Perishable Orchard Co",
                "whatsapp_e164": "+919876542222",
                "state_region": "Andhra Pradesh",
                "primary_origin_crops": "Fruits and Vegetables",
                "procurement_whatsapp_bilingual": "Should be skipped by strict dry mandate",
            })
            w.writerow({
                "title": "Unregistered Phone Mill",
                "whatsapp_e164": "9876543333",
                "state_region": "Karnataka",
                "primary_origin_crops": "Ragi, Toor Dal",
                "procurement_whatsapp_bilingual": "Namaskara Mill!",
            })
            w.writerow({
                "title": "Landline Only",
                "whatsapp_e164": "04023456789",
                "state_region": "Telangana",
                "primary_origin_crops": "Sona Masoori Paddy",
                "procurement_whatsapp_bilingual": "Invalid landline",
            })

        self.mock_state = MockEvolutionState()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.mock_state))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base_url = f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.tmpdir.cleanup()

    def test_phone_normalization_and_env_loading(self) -> None:
        self.assertEqual(swe.normalize_indian_e164_digits("+919876541111"), "919876541111")
        self.assertEqual(swe.normalize_indian_e164_digits("09876541111"), "919876541111")
        self.assertEqual(swe.normalize_indian_e164_digits("04023456789"), "")
        env_p = self.tmp / ".env"
        env_p.write_text("AUTHENTICATION_API_KEY=MYKEY999\n", encoding="utf-8")
        self.assertEqual(swe.load_evolution_api_key(env_p), "MYKEY999")

    def test_dry_run_and_live_dedup_with_check_whatsapp(self) -> None:
        db_path = self.tmp / "ledger.db"
        client = swe.EvolutionClient(self.base_url, self.mock_state.expected_key)
        ledger = swe.DispatchLedger(db_path)

        # Init instance works
        code, _ = client.create_instance("onsfc-gooty")
        self.assertEqual(code, 201)
        self.assertEqual(self.mock_state.created[0]["integration"], "WHATSAPP-BAILEYS")

        # Safe dry-run skips sending over HTTP
        dry = swe.dispatch_campaign(
            self.csv_path, "test-pack", client, ledger, "onsfc-gooty",
            limit=10, live=False, strict_dry=True, min_delay=0.0, max_delay=0.0,
        )
        self.assertEqual(dry["total_clean_targets"], 2)
        self.assertEqual(dry["dry_run"], 2)
        self.assertEqual(len(self.mock_state.sent), 0)

        # Live send checks registration, skips non-WhatsApp & perishables, sends once
        live1 = swe.dispatch_campaign(
            self.csv_path, "test-pack", client, ledger, "onsfc-gooty",
            limit=10, live=True, check_whatsapp=True, strict_dry=True,
            min_delay=0.0, max_delay=0.0, sleep_fn=lambda _: None,
        )
        self.assertEqual(live1["sent"], 1)
        self.assertEqual(live1["skipped_no_whatsapp"], 1)
        self.assertEqual(self.mock_state.sent[0]["number"], "919876541111")

        # Second run deduplicates Sreshta FPO cleanly
        live2 = swe.dispatch_campaign(
            self.csv_path, "test-pack", client, ledger, "onsfc-gooty",
            limit=10, live=True, check_whatsapp=True, strict_dry=True,
            min_delay=0.0, max_delay=0.0, sleep_fn=lambda _: None,
        )
        self.assertEqual(live2["already_sent_skipped"], 1)
        self.assertEqual(live2["sent"], 0)
        self.assertEqual(len(self.mock_state.sent), 1)

        # Closed instance blocks live send safely
        self.mock_state.state = "close"
        with self.assertRaises(RuntimeError):
            swe.dispatch_campaign(
                self.csv_path, "test-pack", client, ledger, "onsfc-gooty",
                limit=10, live=True, strict_dry=True, min_delay=0.0, max_delay=0.0,
            )

    def test_aborts_immediately_on_connection_closed(self) -> None:
        csv_two = self.tmp / "two_targets.csv"
        with csv_two.open("w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["title", "whatsapp_e164", "whatsapp_message_bilingual"])
            w.writeheader()
            w.writerow({"title": "Buyer A", "whatsapp_e164": "+919876541111", "whatsapp_message_bilingual": "Hi A"})
            w.writerow({"title": "Buyer B", "whatsapp_e164": "+919876542222", "whatsapp_message_bilingual": "Hi B"})
            w.writerow({"title": "Buyer C", "whatsapp_e164": "+919876543333", "whatsapp_message_bilingual": "Hi C"})
        ledger = swe.DispatchLedger(self.tmp / "abort.db")
        client = swe.EvolutionClient(self.base_url, self.mock_state.expected_key)
        self.mock_state.fail_connection_closed = True
        res = swe.dispatch_campaign(
            csv_two, "test-abort", client, ledger, "onsfc-gooty",
            limit=10, live=True, check_whatsapp=False, strict_dry=False,
            min_delay=0.0, max_delay=0.0, sleep_fn=lambda _: None,
        )
        self.assertEqual(res["queued"], 3)
        self.assertEqual(res["failed"], 1)
        self.assertEqual(res["aborted_connection_closed"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
