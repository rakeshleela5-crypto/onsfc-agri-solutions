#!/usr/bin/env python3
"""
ONSFC Agri Solutions - Enterprise REST API Server
Built with FastAPI & SQLite (PostgreSQL compatible)
Provides live endpoints for React Web Portal, Farmer Inward Slips & B2B Commercial RFQs.
"""

import os
import re
import sqlite3
import urllib.parse
import uuid
import datetime
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator

DATA_DIR = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions\data"
DB_PATH = os.path.join(DATA_DIR, "onsfc_database.db")

app = FastAPI(
    title="ONSFC Agri Solutions API",
    description="Live REST API for Rayalaseema Farmer First-Mile Aggregation, 1-Acre Gooty Processing Hub, 231,285+ Commercial Buyers, and Global US-India / India-Canada Multi-Sector EXIM Partners.",
    version="1.1.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _safe_count(cur: sqlite3.Cursor, table: str, default: int = 0) -> int:
    try:
        exists = cur.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
            (table,),
        ).fetchone()
        if not exists:
            return default
        return int(cur.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0] or 0)
    except Exception:
        return default

# -----------------------------------------------------------------------------
# PYDANTIC SCHEMAS
# -----------------------------------------------------------------------------
class RfqCreate(BaseModel):
    institution_name: str
    contact_person: str
    designation: Optional[str] = "Procurement / Catering Lead"
    corporate_email: str
    phone_number: str
    target_commodity: str
    sample_size_kg: Optional[int] = 50
    delivery_city: str
    monthly_tonnage_potential: Optional[str] = "10 to 25 MT"
    kitchen_notes: Optional[str] = ""


INDIAN_MOBILE_RE = re.compile(r"^(?:\+?91[\s-]*)?0?([6-9]\d{9})$")


class FarmerLeadCreate(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    phone_number: str = Field(..., min_length=10, max_length=20)
    preferred_language: str = "Telugu"
    state_name: str = Field(..., min_length=2, max_length=60)
    district_mandal: str = Field(..., min_length=2, max_length=120)
    village_name: Optional[str] = ""
    primary_crops: str = Field(..., min_length=2, max_length=200)
    estimated_quantity: str = Field(..., min_length=1, max_length=60)
    ready_timeframe: Optional[str] = "Immediate / Harvest Ready"
    referral_source: Optional[str] = "Direct Web / QR Flyer"
    consent_agreed: bool = True

    @validator("phone_number")
    def validate_indian_mobile(cls, v: str) -> str:
        cleaned = re.sub(r"[\s\-()]+", "", v.strip())
        m = INDIAN_MOBILE_RE.match(cleaned)
        if not m:
            raise ValueError("Please provide a valid 10-digit Indian mobile number starting with 6-9.")
        return m.group(1)

    @validator("consent_agreed")
    def require_consent(cls, v: bool) -> bool:
        if not v:
            raise ValueError("Explicit farmer outreach consent is required.")
        return v


def ensure_farmer_optin_table(conn: sqlite3.Connection) -> None:
    conn.execute("""
    CREATE TABLE IF NOT EXISTS farmer_optin_leads (
        id TEXT PRIMARY KEY,
        full_name TEXT NOT NULL,
        phone_number TEXT NOT NULL,
        preferred_language TEXT NOT NULL,
        state_name TEXT NOT NULL,
        district_mandal TEXT NOT NULL,
        village_name TEXT DEFAULT '',
        primary_crops TEXT NOT NULL,
        estimated_quantity TEXT NOT NULL,
        ready_timeframe TEXT DEFAULT 'Immediate / Harvest Ready',
        referral_source TEXT DEFAULT 'Direct Web / QR Flyer',
        consent_agreed INTEGER NOT NULL DEFAULT 1,
        lead_status TEXT DEFAULT 'new',
        created_at TEXT NOT NULL
    )
    """)
    conn.commit()

# -----------------------------------------------------------------------------
# API ENDPOINTS
# -----------------------------------------------------------------------------
@app.get("/")
def root():
    conn = get_db()
    try:
        cur = conn.cursor()
        live_buyers = _safe_count(cur, "live_verified_leads")
        anchor_buyers = _safe_count(cur, "b2b_buyers")
        supply_partners = _safe_count(cur, "supply_verified_leads")
        tiers = _safe_count(cur, "b2b_market_tiers")
        farmer_optins = _safe_count(cur, "farmer_optin_leads")
    finally:
        conn.close()

    return {
        "enterprise": "ONSFC Agri Solutions Private Limited",
        "consecration": "हर हर महादेव, शंभो शंकर! With the Divine Blessings of Lord Shiva, Lord Venkateswara Swamy, Lord Murugan, and Lord Nandiswara.",
        "hub": "1-Acre First-Mile Mechanical Hub, NH-44 Corridor, Gooty Mandal (24 Villages)",
        "mandate": "100% Dry Agricultural Produce & Cash Crops (Zero Perishables)",
        "verified_buyers": live_buyers or anchor_buyers,
        "anchor_tier_buyers": anchor_buyers,
        "supply_partners": supply_partners,
        "farmer_optin_leads": farmer_optins,
        "market_tiers": tiers,
        "docs_url": "/docs"
    }

@app.get("/api/stats")
def get_stats():
    conn = get_db()
    try:
        cur = conn.cursor()
        total_buyers = _safe_count(cur, "b2b_buyers")
        total_live_buyers = _safe_count(cur, "live_verified_leads")
        total_supply_partners = _safe_count(cur, "supply_verified_leads")
        total_farmer_optins = _safe_count(cur, "farmer_optin_leads")
        total_villages = _safe_count(cur, "gooty_villages")
        cur.execute("SELECT SUM(active_farming_families) FROM gooty_villages")
        total_farmers = cur.fetchone()[0] or 0
        total_commodities = _safe_count(cur, "commodities")
        total_tiers = _safe_count(cur, "b2b_market_tiers")
        total_inquiries = _safe_count(cur, "sample_inquiries")
    finally:
        conn.close()

    return {
        "total_verified_buyers": total_live_buyers or total_buyers,
        "total_anchor_buyers": total_buyers,
        "total_live_verified_buyers": total_live_buyers,
        "total_supply_partners": total_supply_partners,
        "total_farmer_optin_leads": total_farmer_optins,
        "total_market_tiers": total_tiers,
        "total_gooty_villages": total_villages,
        "active_dryland_farmers": total_farmers,
        "dry_commodities_count": total_commodities,
        "total_sample_inquiries": total_inquiries,
        "hub_capacity": "1 Acre on NH-44 Expressway",
        "destoned_guarantee": "0.00% Stones & Silica",
        "cooked_expansion_yield": "1:2.8 Volumetric Ratio (BPT 5204 Aged Sona Masoori)"
    }

@app.get("/api/commodities")
def get_commodities():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM commodities ORDER BY aging_months DESC, name ASC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return {"count": len(rows), "commodities": rows}

@app.get("/api/tiers")
def get_tiers():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM b2b_market_tiers ORDER BY tier_number ASC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return {"count": len(rows), "tiers": rows}

@app.get("/api/villages")
def get_villages():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM gooty_villages ORDER BY distance_from_hub_km ASC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return {"count": len(rows), "villages": rows}

@app.get("/api/buyers")
def get_buyers(
    q: Optional[str] = Query(None, description="Search query across name, town, crops, or profile"),
    tier: Optional[int] = Query(None, description="Filter by tier number 1-24"),
    category: Optional[str] = Query(None, description="Filter by category"),
    town: Optional[str] = Query(None, description="Filter by city/town"),
    limit: int = Query(50, ge=1, le=5000),
    offset: int = Query(0, ge=0)
):
    conn = get_db()
    cur = conn.cursor()

    query = "SELECT * FROM b2b_buyers WHERE 1=1"
    params = []

    if tier is not None:
        query += " AND tier_number = ?"
        params.append(tier)
    if category:
        query += " AND category LIKE ?"
        params.append(f"%{category}%")
    if town:
        query += " AND town LIKE ?"
        params.append(f"%{town}%")
    if q:
        query += " AND (business_name LIKE ? OR town LIKE ? OR key_crops_demanded LIKE ? OR procurement_profile LIKE ?)"
        term = f"%{q}%"
        params.extend([term, term, term, term])

    # Count total matching
    count_query = query.replace("SELECT *", "SELECT COUNT(*)")
    cur.execute(count_query, params)
    total_matching = cur.fetchone()[0]

    # Fetch page
    query += " ORDER BY tier_number ASC, business_name ASC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    cur.execute(query, params)
    buyers = [dict(r) for r in cur.fetchall()]
    conn.close()

    return {
        "total_matching": total_matching,
        "limit": limit,
        "offset": offset,
        "buyers": buyers
    }

@app.post("/api/rfq")
def create_rfq(rfq: RfqCreate):
    conn = get_db()
    cur = conn.cursor()

    inquiry_id = f"rfq_{uuid.uuid4().hex[:12]}"
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cur.execute("""
    INSERT INTO sample_inquiries (
        id, institution_name, contact_person, designation, corporate_email,
        phone_number, target_commodity, sample_size_kg, delivery_city,
        monthly_tonnage_potential, kitchen_notes, inquiry_status, created_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'new', ?)
    """, (
        inquiry_id, rfq.institution_name, rfq.contact_person, rfq.designation,
        rfq.corporate_email, rfq.phone_number, rfq.target_commodity,
        rfq.sample_size_kg, rfq.delivery_city, rfq.monthly_tonnage_potential,
        rfq.kitchen_notes, now
    ))

    conn.commit()
    conn.close()

    wa_text = (
        f"*ONSFC B2B Institutional Sample / Bulk RFQ ({inquiry_id})*\n"
        f"Institution: {rfq.institution_name}\n"
        f"Contact: {rfq.contact_person} ({rfq.designation})\n"
        f"Email: {rfq.corporate_email}\n"
        f"Phone: {rfq.phone_number}\n"
        f"Commodity: {rfq.target_commodity} ({rfq.sample_size_kg} kg sample)\n"
        f"Delivery: {rfq.delivery_city} | Volume: {rfq.monthly_tonnage_potential}"
    )
    whatsapp_url = f"https://wa.me/918558277100?text={urllib.parse.quote(wa_text)}"

    return {
        "status": "success",
        "inquiry_id": inquiry_id,
        "message": f"Sample inquiry for {rfq.sample_size_kg} kg test lot of '{rfq.target_commodity}' registered successfully for {rfq.institution_name}!",
        "dispatch_hub": "ONSFC Central Hub, NH-44 Expressway, Gooty Mandal, AP",
        "contact_phone": "+91 8558 277100",
        "whatsapp_url": whatsapp_url
    }

@app.get("/api/rfq")
def list_rfqs(limit: int = 20):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM sample_inquiries ORDER BY created_at DESC LIMIT ?", (limit,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return {"count": len(rows), "inquiries": rows}


@app.post("/api/farmers/register")
def register_farmer_lead(lead: FarmerLeadCreate):
    """Capture consent-based farmer / FPO harvest supply registration across 4 states."""
    conn = get_db()
    ensure_farmer_optin_table(conn)
    cur = conn.cursor()

    lead_id = f"farm_{uuid.uuid4().hex[:12]}"
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cur.execute("""
    INSERT INTO farmer_optin_leads (
        id, full_name, phone_number, preferred_language, state_name, district_mandal,
        village_name, primary_crops, estimated_quantity, ready_timeframe,
        referral_source, consent_agreed, lead_status, created_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 'new', ?)
    """, (
        lead_id, lead.full_name.strip(), lead.phone_number, lead.preferred_language,
        lead.state_name.strip(), lead.district_mandal.strip(), (lead.village_name or "").strip(),
        lead.primary_crops.strip(), lead.estimated_quantity.strip(),
        (lead.ready_timeframe or "Immediate / Harvest Ready").strip(),
        (lead.referral_source or "Direct Web / QR Flyer").strip(), now,
    ))
    conn.commit()
    conn.close()

    return {
        "status": "success",
        "lead_id": lead_id,
        "phone_number": lead.phone_number,
        "message": f"Registered {lead.full_name} ({lead.primary_crops}) in {lead.state_name} for direct ONSFC procurement callback.",
        "settlement_terms": "Digital Weighbridge Slip + Same-Day RTGS / IMPS / UPI",
    }


@app.get("/api/farmers/leads")
def list_farmer_leads(
    state: Optional[str] = Query(None, description="Filter by state"),
    crop: Optional[str] = Query(None, description="Filter by crop"),
    limit: int = Query(50, ge=1, le=500),
):
    conn = get_db()
    ensure_farmer_optin_table(conn)
    cur = conn.cursor()
    q = "SELECT * FROM farmer_optin_leads WHERE 1=1"
    params = []
    if state:
        q += " AND state_name LIKE ?"
        params.append(f"%{state}%")
    if crop:
        q += " AND primary_crops LIKE ?"
        params.append(f"%{crop}%")
    q += " ORDER BY created_at DESC LIMIT ?"
    params.append(limit)
    rows = [dict(r) for r in cur.execute(q, params).fetchall()]
    conn.close()
    return {"count": len(rows), "leads": rows}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
