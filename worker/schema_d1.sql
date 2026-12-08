-- ONSFC Agri Solutions - Cloudflare D1 Serverless SQLite Production Schema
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
    ready_timeframe TEXT DEFAULT 'Immediate Lot Ready',
    referral_source TEXT DEFAULT 'Direct Web / QR Flyer',
    consent_agreed INTEGER NOT NULL DEFAULT 1,
    lead_status TEXT DEFAULT 'new',
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_d1_farmer_phone ON farmer_optin_leads(phone_number);
CREATE INDEX IF NOT EXISTS idx_d1_farmer_state ON farmer_optin_leads(state_name);

CREATE TABLE IF NOT EXISTS sample_inquiries (
    id TEXT PRIMARY KEY,
    institution_name TEXT NOT NULL,
    contact_person TEXT NOT NULL,
    designation TEXT DEFAULT 'Procurement Lead',
    corporate_email TEXT NOT NULL,
    phone_number TEXT NOT NULL,
    target_commodity TEXT NOT NULL,
    sample_size_kg INTEGER DEFAULT 50,
    delivery_city TEXT NOT NULL,
    monthly_tonnage_potential TEXT DEFAULT '10 to 25 MT',
    kitchen_notes TEXT DEFAULT '',
    inquiry_status TEXT DEFAULT 'new',
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_d1_rfq_email ON sample_inquiries(corporate_email);
