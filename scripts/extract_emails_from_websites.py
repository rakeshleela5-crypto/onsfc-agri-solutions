#!/usr/bin/env python3
"""
Fast concurrent email extractor for verified B2B buyer websites collected from Google Maps.
Visits buyer homepages (and /contact or /contact-us if linked) with safe timeouts,
extracts valid business email addresses, updates `ONSFC_CallReady_Phone_Verified_Buyers.csv`,
`ONSFC_Email_Verified_Buyers.csv`, and SQLite table `live_verified_leads`.
"""

import json
import os
import re
import sqlite3
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd

DATA_DIR = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions\data"
CALL_CSV = os.path.join(DATA_DIR, "ONSFC_CallReady_Phone_Verified_Buyers.csv")
EMAIL_CSV = os.path.join(DATA_DIR, "ONSFC_Email_Verified_Buyers.csv")
SCANNED_CACHE = os.path.join(DATA_DIR, "_scanned_email_urls.json")
DB_PATH = os.path.join(DATA_DIR, "onsfc_database.db")

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
NOISE_DOMAINS = (
    "example.com", "mail.com", "sentry.io", "wixpress.com", "domain.com", "email.com",
    "yoursite.com", "yourcompany.com", "wordpress.org", "w3.org", "schema.org", "googleapis.com",
    "gstatic.com", "facebook.com", "instagram.com", "twitter.com", "youtube.com",
)
SKIP_HOSTS = (
    "facebook.com", "instagram.com", "youtube.com", "linkedin.com", "twitter.com",
    "x.com", "justdial.com", "indiamart.com", "wa.me", "whatsapp.com", "google.com",
    "swiggy.com", "zomato.com",
)


def sanitize_email_candidate(raw: str) -> str:
    s = urllib.parse.unquote(urllib.parse.unquote(str(raw or ""))).strip().lower()
    if not s or "@" not in s:
        return ""
    tokens = s.split()
    em = tokens[-1].strip("<>\"'.,;:()[]{}")
    if "%" in em or not re.match(r"^[a-z0-9][a-z0-9._+\-]*@[a-z0-9.\-]+\.[a-z]{2,}$", em):
        return ""
    return em


def fetch_emails(url):
    u = str(url or "").strip()
    if not u or not u.startswith("http"):
        return ""
    low = u.lower()
    if any(h in low for h in SKIP_HOSTS):
        return ""
    parsed = urllib.parse.urlparse(u)
    root = f"{parsed.scheme}://{parsed.netloc}"
    candidates = list(
        dict.fromkeys(
            [
                u,
                f"{root}/",
                f"{root}/contact",
                f"{root}/contact-us",
                f"{root}/pages/contact",
                f"{root}/pages/contact-us",
                f"{root}/about",
                f"{root}/about-us",
            ]
        )
    )
    found = set()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }
    for candidate in candidates:
        try:
            req = urllib.request.Request(candidate, headers=headers)
            with urllib.request.urlopen(req, timeout=5) as resp:
                ctype = resp.headers.get("Content-Type", "")
                if "text" not in ctype and "html" not in ctype and ctype:
                    continue
                body = urllib.parse.unquote(resp.read(300000).decode("utf-8", errors="ignore"))
                for m in EMAIL_RE.findall(body):
                    ml = sanitize_email_candidate(m)
                    if not ml:
                        continue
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

    url_cache = {}
    if os.path.exists(SCANNED_CACHE):
        try:
            with open(SCANNED_CACHE, encoding="utf-8") as cf:
                url_cache = json.load(cf)
        except Exception:
            url_cache = {}

    candidates = []
    to_scan = set()
    for idx, row in df.iterrows():
        w = row.get("website", "").strip()
        existing = row.get("emails", "").strip()
        if w.startswith("http") and existing:
            url_cache.setdefault(w, existing)
        elif w.startswith("http") and not existing and not any(h in w.lower() for h in SKIP_HOSTS):
            if w in url_cache:
                if url_cache[w]:
                    candidates.append((idx, w))
            else:
                candidates.append((idx, w))
                to_scan.add(w)

    unique_urls = list(to_scan)
    print(f"Scanning {len(unique_urls)} NEW buyer websites (cached {len(url_cache)} URLs, 32 threads)...")

    if unique_urls:
        with ThreadPoolExecutor(max_workers=32) as pool:
            futs = {pool.submit(fetch_emails, u): u for u in unique_urls}
            done = 0
            for fut in as_completed(futs):
                u = futs[fut]
                url_cache[u] = fut.result()
                done += 1
                if done % 200 == 0 or done == len(unique_urls):
                    hits = sum(1 for v in url_cache.values() if v)
                    print(f"  Scanned {done}/{len(unique_urls)} new sites -> total cached sites with emails: {hits}")
                    with open(SCANNED_CACHE, "w", encoding="utf-8") as cf:
                        json.dump(url_cache, cf)
    else:
        with open(SCANNED_CACHE, "w", encoding="utf-8") as cf:
            json.dump(url_cache, cf)

    for idx, w in candidates:
        em = url_cache.get(w, "")
        if em:
            df.at[idx, "emails"] = em

    df.to_csv(CALL_CSV, index=False, encoding="utf-8-sig")

    # Keep Mobile-Only WhatsApp/Calling CSV synced with newly extracted emails
    mobile_only_csv = os.path.join(DATA_DIR, "ONSFC_Mobile_Only_Buyers.csv")
    mob_re = re.compile(r"^(?:\+91[\s-]*)?(?:0)?([6-9]\d{4})\s(\d{5})$|^(?:\+91[\s-]*)?([6-9]\d{9})$")
    df["mobile_10_digit"] = df["phone"].apply(lambda s: re.sub(r"\D", "", str(s).strip())[-10:] if mob_re.match(str(s).strip()) else "")
    df["whatsapp_e164"] = df["mobile_10_digit"].apply(lambda m: "+91" + m if m else "")
    mob_df = df[df["mobile_10_digit"].ne("")].copy()
    mob_cols = [c for c in ["whatsapp_e164", "mobile_10_digit", "phone", "onsfc_buyer_group", "title", "category", "address", "website", "emails", "review_rating", "review_count", "link"] if c in mob_df.columns]
    mob_df[mob_cols].to_csv(mobile_only_csv, index=False, encoding="utf-8-sig")
    print(f"✓ Synced {len(mob_df)} mobile rows ({mob_df['mobile_10_digit'].nunique()} unique 10-digit mobiles) with emails -> {mobile_only_csv}")

    # Export slim GitHub-friendly CSVs (drops bulky review/image JSON blobs to stay well under 100MB limit)
    slim_csv = os.path.join(DATA_DIR, "ONSFC_CallReady_Slim_Verified.csv")
    slim_cols = [c for c in ["whatsapp_e164", "mobile_10_digit", "phone", "emails", "onsfc_buyer_group", "title", "category", "address", "website", "review_rating", "review_count", "latitude", "longitude", "link"] if c in df.columns]
    df[slim_cols].to_csv(slim_csv, index=False, encoding="utf-8-sig")
    print(f"✓ Exported {len(df)} slim full-network records -> {slim_csv}")

    email_df = df[df["emails"].str.strip().ne("")].copy()
    email_df[slim_cols].to_csv(EMAIL_CSV, index=False, encoding="utf-8-sig")
    print(f"✓ Saved {len(email_df)} slim email-enriched buyer records -> {EMAIL_CSV}")

    conn = sqlite3.connect(DB_PATH)
    df.to_sql("live_verified_leads", conn, if_exists="replace", index=False)
    conn.close()
    print(f"✓ Updated SQLite table `live_verified_leads` with emails.")


if __name__ == "__main__":
    main()
