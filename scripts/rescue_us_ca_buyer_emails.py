#!/usr/bin/env python3
"""Deep-scan cached-empty USA & Canada buyer websites for corporate importer emails."""

from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List

import pandas as pd

ROOT = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import extract_emails_from_websites as eew  # noqa: E402

PURE_BUYERS_CSV = ROOT / "data" / "launch_packs" / "ONSFC_MultiSector_Pure_Buyers_India_US_Canada.csv"
CACHE_PATH = Path(eew.SCANNED_CACHE)


def main() -> None:
    df = pd.read_csv(PURE_BUYERS_CSV, dtype=str).fillna("")
    us_ca = df[df["buyer_market"].str.contains("USA|Canada", regex=True) & df["website"].str.startswith("http")]
    targets: List[str] = [
        w for w in dict.fromkeys(us_ca["website"].tolist())
        if not any(h in w.lower() for h in eew.SKIP_HOSTS)
    ]

    cache: Dict[str, str] = {}
    if CACHE_PATH.exists():
        cache = json.loads(CACHE_PATH.read_text(encoding="utf-8"))

    rescan = [w for w in targets if not cache.get(w, "").strip()]
    print(f"Rescanning {len(rescan)} USA/Canada buyer websites across 32 threads...", flush=True)

    hits_added = 0
    if rescan:
        with ThreadPoolExecutor(max_workers=32) as pool:
            futs = {pool.submit(eew.fetch_emails, u): u for u in rescan}
            done = 0
            for fut in as_completed(futs):
                u = futs[fut]
                em = fut.result()
                if em:
                    cache[u] = em
                    hits_added += 1
                else:
                    cache.setdefault(u, "")
                done += 1
                if done % 200 == 0 or done == len(rescan):
                    print(f"  USA/CA email deep-scan {done}/{len(rescan)} -> newly extracted sites: {hits_added}", flush=True)
        CACHE_PATH.write_text(json.dumps(cache), encoding="utf-8")

    print(f"✓ USA/Canada deep scan done: +{hits_added} new website emails cached.", flush=True)


if __name__ == "__main__":
    main()
