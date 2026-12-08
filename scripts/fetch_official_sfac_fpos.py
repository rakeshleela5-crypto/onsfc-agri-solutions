#!/usr/bin/env python3
"""
ONSFC Agri Solutions - Official Government SFAC & Central-Sector 10,000 FPO
Public Registry Extractor (Andhra Pradesh, Telangana, Karnataka, Tamil Nadu & Puducherry).

Downloads strictly public, non-gated SFAC PDF registries from https://sfacindia.com/,
parses tabular FPO records via pdfplumber, extracts contact persons, verified 10-digit
mobiles, emails, CINs, addresses, and primary origin crops, and writes:
  data/supply/ONSFC_Supply_Pack_1_SFAC_Official_FPOs_4State.csv
"""

import io
import os
import re
import ssl
import urllib.parse
import urllib.request

import pandas as pd
import pdfplumber

ROOT = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
SUPPLY_DIR = os.path.join(ROOT, "data", "supply")
RAW_PDF_DIR = os.path.join(ROOT, "data", "_sfac_pdfs")
os.makedirs(SUPPLY_DIR, exist_ok=True)
os.makedirs(RAW_PDF_DIR, exist_ok=True)

OUT_CSV = os.path.join(SUPPLY_DIR, "ONSFC_Supply_Pack_1_SFAC_Official_FPOs_4State.csv")

TARGET_STATES = {
    "andhra pradesh": ("Andhra Pradesh", "Telugu + English"),
    "telangana": ("Telangana", "Telugu + English"),
    "telanagana": ("Telangana", "Telugu + English"),
    "karnataka": ("Karnataka", "Kannada + English"),
    "tamil nadu": ("Tamil Nadu", "Tamil + English"),
    "tamilnadu": ("Tamil Nadu", "Tamil + English"),
    "puducherry": ("Puducherry", "Tamil + English"),
    "pondicherry": ("Puducherry", "Tamil + English"),
}

SFAC_STATE_PDFS = [
    ("Andhra Pradesh", "https://sfacindia.com/PDFs/List-of-FPO identified-by-SFAC/List of FPOs in the State of Andhra Pradesh.pdf"),
    ("Telangana", "https://sfacindia.com/PDFs/List-of-FPO identified-by-SFAC/List of FPOs in the State of Telangana.pdf"),
    ("Karnataka", "https://sfacindia.com/PDFs/List-of-FPO identified-by-SFAC/List-of-FPOs-in-the-State-of-Karnataka.pdf"),
    ("Tamil Nadu", "https://sfacindia.com/PDFs/List-of-FPO identified-by-SFAC/List of FPOs in the State of Tamil Nadu.pdf"),
]

SFAC_10K_PDFS = [
    ("SFAC_10K_Registered_2025", "https://sfacindia.com/PDFs/Tenders/State wise list of registered FPOs details under Central Sector Scheme for Formation and Promotion of 10,000 FPOs by SFAC as on 24-02-2025.pdf"),
    ("SFAC_10K_Details_2025", "https://sfacindia.com/PDFs/Tenders/State wise details of FPOs under Central Sector Scheme for Formation and Promotion of 10,000 FPOs by SFAC as on 24-02-2025.pdf"),
]

MOBILE_EXTRACT_RE = re.compile(r"(?:\+?91[\s-]*)?0?([6-9]\d{9})\b")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
CIN_RE = re.compile(r"\b[UL]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}\b")


def download_pdf(label: str, url: str, timeout: int = 90) -> bytes | None:
    cache_path = os.path.join(RAW_PDF_DIR, re.sub(r"[^A-Za-z0-9_]+", "_", label) + ".pdf")
    if os.path.exists(cache_path) and os.path.getsize(cache_path) > 1024:
        print(f"  Using cached PDF [{label}]: {os.path.getsize(cache_path)//1024} KB", flush=True)
        with open(cache_path, "rb") as f:
            return f.read()

    safe_url = urllib.parse.quote(url, safe=":/?=&")
    ctx = ssl._create_unverified_context()
    for attempt in range(2):
        try:
            req = urllib.request.Request(safe_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                data = resp.read()
            if data and len(data) > 1024 and data[:4] == b"%PDF":
                with open(cache_path, "wb") as f:
                    f.write(data)
                print(f"  Downloaded PDF [{label}]: {len(data)//1024} KB", flush=True)
                return data
        except Exception as e:
            print(f"  Attempt {attempt+1} failed [{label}]: {e}", flush=True)
    return None


def norm_cell(val) -> str:
    return re.sub(r"\s+", " ", str(val or "")).strip()


def extract_mobiles(text: str) -> str:
    seen = []
    compact = re.sub(r"(?<=\d)\s+(?=\d)", "", text)
    for m in MOBILE_EXTRACT_RE.findall(compact):
        if m not in seen:
            seen.append(m)
    return "; ".join(seen)


def extract_emails(text: str) -> str:
    seen = []
    for em in EMAIL_RE.findall(text.lower()):
        if em not in seen:
            seen.append(em)
    return "; ".join(seen)


def match_target_state(val: str) -> tuple[str, str] | None:
    v = norm_cell(val).lower()
    for k, out in TARGET_STATES.items():
        if k in v:
            return out
    return None


def parse_sfac_pdf(label: str, data: bytes, forced_state: str = "") -> list[dict]:
    records = []
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        print(f"  Parsing [{label}]: {len(pdf.pages)} pages...", flush=True)
        headers = None
        for page in pdf.pages:
            tables = page.extract_tables() or []
            for tbl in tables:
                for row in tbl:
                    cells = [norm_cell(c) for c in row]
                    if not any(cells):
                        continue
                    joined_l = " ".join(cells).lower()
                    if (
                        ("state" in joined_l and ("fpo" in joined_l or "district" in joined_l or "name" in joined_l))
                        or (cells[0].lower() in ("s.no", "s. no", "s.no.", "sr. no.", "sl no", "sl. no.", "sr no"))
                    ):
                        headers = cells
                        continue

                    # Identify target state
                    st_info = None
                    if forced_state:
                        st_info = match_target_state(forced_state)
                    else:
                        for c in cells[:5]:
                            st_info = match_target_state(c)
                            if st_info:
                                break
                    if not st_info:
                        continue

                    state_clean, lang = st_info
                    row_blob = " | ".join(cells)
                    mobiles = extract_mobiles(row_blob)
                    emails = extract_emails(row_blob)
                    cins = CIN_RE.findall(re.sub(r"\s+", "", row_blob))

                    # Heuristic field extraction matching SFAC State PDFs & 10k FPO CSS PDFs
                    fpo_name = ""
                    district = ""
                    block_taluk = ""
                    address = ""
                    contact_person = ""
                    crops = ""
                    cbbo_ri = ""
                    reg_date = ""

                    if headers and len(headers) == len(cells):
                        col_map = dict(zip([h.lower() for h in headers], cells))
                        for k, v in col_map.items():
                            if not v:
                                continue
                            if any(x in k for x in ("fpo name", "name of fpo", "name of the fpo")):
                                fpo_name = v
                            elif "district" in k:
                                district = v
                            elif any(x in k for x in ("block", "taluk", "mandal")):
                                block_taluk = v
                            elif "address" in k:
                                address = v
                            elif any(x in k for x in ("contact", "representative", "ceo", "director")):
                                contact_person = v
                            elif any(x in k for x in ("crop", "produce", "commodity", "product")):
                                crops = v
                            elif any(x in k for x in ("resource", "ri", "cbbo", "implementing")):
                                cbbo_ri = v
                            elif "date" in k:
                                reg_date = v

                    if not fpo_name:
                        for c in cells:
                            if any(k in c.lower() for k in ("producer company", "fpo", "fpc", "producers", "mutually aided", "cooperative", "sahakara")):
                                fpo_name = c
                                break
                    if not fpo_name and len(cells) > 5:
                        fpo_name = max(cells[2:7], key=len)

                    if not district and len(cells) >= 3:
                        district = cells[2] if forced_state or match_target_state(cells[1]) else cells[1]
                    if not crops and len(cells) >= 8:
                        last_c = cells[-1]
                        if last_c and not EMAIL_RE.search(last_c) and len(last_c) > 2:
                            crops = last_c

                    if not fpo_name or len(fpo_name) < 4:
                        continue

                    m10 = mobiles.split(";")[0].strip() if mobiles else ""
                    records.append({
                        "source_registry": label,
                        "state_region": state_clean,
                        "preferred_language": lang,
                        "district": district.rstrip(","),
                        "block_or_mandal": block_taluk,
                        "fpo_name": fpo_name,
                        "cin_or_reg_no": cins[0] if cins else "",
                        "reg_date": reg_date,
                        "cbbo_or_resource_institution": cbbo_ri,
                        "contact_person": contact_person,
                        "mobile_10_digit": m10,
                        "whatsapp_e164": f"+91{m10}" if m10 else "",
                        "all_phones": mobiles,
                        "email": emails,
                        "primary_crops": crops,
                        "address": address,
                        "raw_summary": row_blob[:500],
                    })
    return records


def main():
    all_rows = []
    for st, url in SFAC_STATE_PDFS:
        data = download_pdf(f"SFAC_{st}", url, timeout=60)
        if data:
            rows = parse_sfac_pdf(f"SFAC_State_{st}", data, forced_state=st)
            print(f"  ✓ Extracted {len(rows)} FPOs for {st}", flush=True)
            all_rows.extend(rows)

    for lbl, url in SFAC_10K_PDFS:
        data = download_pdf(lbl, url, timeout=120)
        if data:
            rows = parse_sfac_pdf(lbl, data, forced_state="")
            print(f"  ✓ Extracted {len(rows)} 4-State FPOs from {lbl}", flush=True)
            all_rows.extend(rows)

    if not all_rows:
        print("No SFAC rows extracted.")
        return

    df = pd.DataFrame(all_rows)
    df["_key"] = df["fpo_name"].str.lower().str.replace(r"[^a-z0-9]", "", regex=True) + "_" + df["state_region"].str.lower()
    # Keep richest record when duplicate (prefer one with mobile/crops)
    df["_score"] = df["mobile_10_digit"].ne("").astype(int) * 4 + df["primary_crops"].ne("").astype(int) * 2 + df["email"].ne("").astype(int)
    df = df.sort_values(by=["_score", "state_region", "district", "fpo_name"], ascending=[False, True, True, True])
    df = df.drop_duplicates(subset=["_key"]).drop(columns=["_key", "_score"])

    df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    print(f"\n✓ Saved {len(df)} unique Official 4-State SFAC FPOs ({df['mobile_10_digit'].ne('').sum()} with direct 10-digit mobile) -> {OUT_CSV}", flush=True)
    print("State breakdown:", df["state_region"].value_counts().to_dict(), flush=True)


if __name__ == "__main__":
    main()
