interface D1PreparedStatement {
  bind(...values: unknown[]): D1PreparedStatement;
  run(): Promise<unknown>;
  all<T = Record<string, unknown>>(): Promise<{ results: T[] }>;
}

interface D1Database {
  prepare(query: string): D1PreparedStatement;
}

interface AssetsFetcher {
  fetch(request: Request): Promise<Response>;
}

export interface Env {
  DB: D1Database;
  ASSETS: AssetsFetcher;
  ADMIN_TOKEN?: string;
}

const INDIAN_MOBILE_RE = /^(?:\+?91[\s-]*)?0?([6-9]\d{9})$/;

function jsonResponse(data: unknown, status = 200): Response {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
    },
  });
}

function makeId(prefix: string): string {
  const bytes = new Uint8Array(6);
  crypto.getRandomValues(bytes);
  const hex = Array.from(bytes, (b) => b.toString(16).padStart(2, '0')).join('');
  return `${prefix}_${hex}`;
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);

    if (url.pathname === '/api/health' && request.method === 'GET') {
      return jsonResponse({ status: 'ok', service: 'onsfc-agri-solutions-worker-d1' });
    }

    if (url.pathname === '/api/farmers/register' && request.method === 'POST') {
      let body: Record<string, unknown>;
      try {
        body = (await request.json()) as Record<string, unknown>;
      } catch {
        return jsonResponse({ error: 'Invalid JSON request body.' }, 400);
      }

      const fullName = String(body.full_name || '').trim();
      const rawPhone = String(body.phone_number || '').replace(/[\s\-()]+/g, '').trim();
      const m = rawPhone.match(INDIAN_MOBILE_RE);
      const stateName = String(body.state_name || '').trim();
      const districtMandal = String(body.district_mandal || '').trim();
      const primaryCrops = String(body.primary_crops || '').trim();
      const estimatedQuantity = String(body.estimated_quantity || '').trim();
      const consent = Boolean(body.consent_agreed);

      if (fullName.length < 2 || fullName.length > 120) {
        return jsonResponse({ error: 'Valid full name (2-120 characters) is required.' }, 422);
      }
      if (!m) {
        return jsonResponse({ error: 'Valid 10-digit Indian mobile number starting with 6-9 is required.' }, 422);
      }
      if (stateName.length < 2 || districtMandal.length < 2 || primaryCrops.length < 2 || !estimatedQuantity) {
        return jsonResponse({ error: 'State, district/mandal, crops, and estimated quantity are required.' }, 422);
      }
      if (!consent) {
        return jsonResponse({ error: 'Explicit outreach consent is required.' }, 422);
      }

      const cleanPhone = m[1];
      const leadId = makeId('farm');
      const now = new Date().toISOString();

      await env.DB.prepare(
        `INSERT INTO farmer_optin_leads (
          id, full_name, phone_number, preferred_language, state_name, district_mandal,
          village_name, primary_crops, estimated_quantity, ready_timeframe,
          referral_source, consent_agreed, lead_status, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 'new', ?)`
      )
        .bind(
          leadId,
          fullName,
          cleanPhone,
          String(body.preferred_language || 'Telugu').slice(0, 30),
          stateName.slice(0, 60),
          districtMandal.slice(0, 120),
          String(body.village_name || '').trim().slice(0, 120),
          primaryCrops.slice(0, 200),
          estimatedQuantity.slice(0, 60),
          String(body.ready_timeframe || 'Immediate Lot Ready').slice(0, 60),
          String(body.referral_source || 'Direct Web / QR Flyer').slice(0, 120),
          now
        )
        .run();

      return jsonResponse({
        status: 'success',
        lead_id: leadId,
        phone_number: cleanPhone,
        message: 'Saved directly to ONSFC Cloudflare D1 Cloud Database.',
      });
    }

    if (url.pathname === '/api/farmers/leads' && request.method === 'GET') {
      const authToken = request.headers.get('x-admin-token') || '';
      if (!env.ADMIN_TOKEN || authToken !== env.ADMIN_TOKEN) {
        return jsonResponse({ error: 'Unauthorized: admin token required.' }, 401);
      }
      const stateFilter = (url.searchParams.get('state') || '').trim();
      const limit = Math.min(Math.max(Number(url.searchParams.get('limit') || 50), 1), 200);
      const stmt = stateFilter
        ? env.DB.prepare('SELECT * FROM farmer_optin_leads WHERE state_name LIKE ? ORDER BY created_at DESC LIMIT ?').bind(`%${stateFilter}%`, limit)
        : env.DB.prepare('SELECT * FROM farmer_optin_leads ORDER BY created_at DESC LIMIT ?').bind(limit);
      const res = await stmt.all();
      return jsonResponse({ count: res.results.length, leads: res.results });
    }

    if (url.pathname === '/api/rfq' && request.method === 'POST') {
      let body: Record<string, unknown>;
      try {
        body = (await request.json()) as Record<string, unknown>;
      } catch {
        return jsonResponse({ error: 'Invalid JSON request body.' }, 400);
      }

      const institution = String(body.institution_name || '').trim();
      const contactPerson = String(body.contact_person || '').trim();
      const email = String(body.corporate_email || '').trim();
      const phone = String(body.phone_number || '').trim();
      const commodity = String(body.target_commodity || '').trim();
      const city = String(body.delivery_city || '').trim();
      if (!institution || !contactPerson || !email || !phone || !commodity || !city) {
        return jsonResponse({ error: 'Required RFQ fields missing.' }, 422);
      }

      const inquiryId = makeId('rfq');
      const now = new Date().toISOString();
      await env.DB.prepare(
        `INSERT INTO sample_inquiries (
          id, institution_name, contact_person, designation, corporate_email,
          phone_number, target_commodity, sample_size_kg, delivery_city,
          monthly_tonnage_potential, kitchen_notes, inquiry_status, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'new', ?)`
      )
        .bind(
          inquiryId,
          institution.slice(0, 160),
          contactPerson.slice(0, 120),
          String(body.designation || 'Procurement Lead').slice(0, 100),
          email.slice(0, 120),
          phone.slice(0, 25),
          commodity.slice(0, 120),
          Number(body.sample_size_kg || 50),
          city.slice(0, 80),
          String(body.monthly_tonnage_potential || '10 to 25 MT').slice(0, 50),
          String(body.kitchen_notes || '').slice(0, 1000),
          now
        )
        .run();

      const waText = [
        `*ONSFC B2B Institutional Sample / Bulk RFQ (${inquiryId})*`,
        `Institution: ${institution}`,
        `Contact: ${contactPerson}`,
        `Email: ${email}`,
        `Phone: ${phone}`,
        `Commodity: ${commodity} (${Number(body.sample_size_kg || 50)} kg sample)`,
        `Delivery: ${city}`,
      ].join('\n');
      const whatsappUrl = `https://wa.me/918558277100?text=${encodeURIComponent(waText)}`;

      return jsonResponse({
        status: 'success',
        inquiry_id: inquiryId,
        message: 'Saved directly to ONSFC Cloudflare D1 Cloud Database.',
        whatsapp_url: whatsappUrl,
      });
    }

    return env.ASSETS.fetch(request);
  },
};
