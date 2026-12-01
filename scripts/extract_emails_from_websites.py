#!/usr/bin/env python3
"""
Fast concurrent email extractor for verified B2B buyer websites collected from Google Maps.
Visits buyer homepages (and /contact or /contact-us if linked) with safe timeouts,
extracts valid business email addresses, updates `ONSFC_CallReady_Phone_Verified_Buyers.csv`,
`ONSFC_Email_Verified_Buyers.csv`, and SQLite table `live_verified_leads`.
"""

import os
import re
import sqlite3
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd

DATA_DIR = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions\data"
CALL_CSV = os.path.join(DATA_DIR, "ONSFC_CallReady_Phone_Verified_Buyers.csv")
EMAIL_CSV = os.path.join(DATA_DIR, "ONSFC_Email_Verified_Buyers.csv")
DB_PATH = os.path.join(DATA_DIR, "onsfc_database.db")

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
NOISE_DOMAINS = (
    "example.com", "sentry.io", "wixpress.com", "domain.com", "email.com",
    "yoursite.com", "wordpress.org", "w3.org", "schema.org", "googleapis.com",
    "gstatic.com", "facebook.com", "instagram.com", "twitter.com", "youtube.com",
)
SKIP_HOSTS = (
    "facebook.com", "instagram.com", "youtube.com", "linkedin.com", "twitter.com",
    "x.com", "justdial.com", "indiamart.com", "wa.me", "whatsapp.com", "google.com",
    "swiggy.com", "zomato.com",
)


def fetch_emails(url):
    u = str(url or "").strip()
    if not u or not u.startswith("http"):
        return ""
    low = u.lower()
    if any(h in low for h in SKIP_HOSTS):
        return ""
    found = set()
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    for candidate in (u, u.rstrip("/") + "/contact", u.rstrip("/") + "/contact-us"):
        try:
            req = urllib.request.Request(candidate, headers=headers)
            with urllib.request.urlopen(req, timeout=5) as resp:
                ctype = resp.headers.get("Content-Type", "")
                if "text" not in ctype and "html" not in ctype and ctype:
                    continue
                body = resp.read(250000).decode("utf-8", errors="ignore")
                for m in EMAIL_RE.findall(body):
                    ml = m.lower()
                    if any(nd in ml for nd in NOISE_DOMAINS):
                        continue
                    if ml.endswith((".png", ".jpg", ".jpeg", ".svg", ".webp", ".gif", ".css", ".js")):
                        continue
                    found.add(ml)
            if found:
                break
        except Exception:
            continue
    return "; ".join(sorted(found)[:3])


def main():
    df = pd.read_csv(CALL_CSV, dtype=str).fillna("")
    if "website" not in df.columns:
        print("No website column found.")
        return

    candidates = []
    for idx, row in df.iterrows():
        w = row.get("website", "").strip()
        existing = row.get("emails", "").strip()
        if w.startswith("http") and not existing and not any(h in w.lower() for h in SKIP_HOSTS):
            candidates.append((idx, w))

    print(f"Scanning {len(candidates)} unique buyer websites for business emails (24 threads)...")
    url_cache = {}
    unique_urls = list({w for _, w in candidates})

    with ThreadPoolExecutor(max_workers=24) as pool:
        futs = {pool.submit(fetch_emails, u): u for u in unique_urls}
        done = 0
        for fut in as_completed(futs):
            u = futs[fut]
            url_cache[u] = fut.result()
            done += 1
            if done % 100 == 0 or done == len(unique_urls):
                hits = sum(1 for v in url_cache.values() if v)
                print(f"  Scanned {done}/{len(unique_urls)} sites -> emails found on {hits} sites")

    for idx, w in candidates:
        em = url_cache.get(w, "")
        if em:
            df.at[idx, "emails"] = em

    df.to_csv(CALL_CSV, index=False, encoding="utf-8-sig")
    email_df = df[df["emails"].str.strip().ne("")].copy()
    email_df.to_csv(EMAIL_CSV, index=False, encoding="utf-8-sig")
    print(f"✓ Saved {len(email_df)} email-enriched buyer records -> {EMAIL_CSV}")

    conn = sqlite3.connect(DB_PATH)
    df.to_sql("live_verified_leads", conn, if_exists="replace", index=False)
    conn.close()
    print(f"✓ Updated SQLite table `live_verified_leads` with emails.")


if __name__ == "__main__":
    main()
