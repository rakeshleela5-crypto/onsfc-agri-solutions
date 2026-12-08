import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const ROOT = 'C:\\Users\\rakes\\.gemini\\antigravity\\scratch\\onsfc-agri-solutions';
const require = createRequire(path.join(ROOT, 'web', 'package.json'));
const React = require('react');
const { renderToStaticMarkup } = require('react-dom/server');
const { QRCodeSVG } = require('qrcode.react');

const OUT_HTML = path.join(ROOT, 'proposals', 'ONSFC_Printable_4State_QR_Flyers_Pack.html');

const POSTERS = [
  {
    lang: 'te',
    badge: 'ఆంధ్రప్రదేశ్ & తెలంగాణ రైతు కొనుగోలు కేంద్రం',
    title: 'రైతు సోదరులకు శుభవార్త — పంటకు మంచి ధర!',
    crops: 'వేరుశనగ • సోనా మసూరి వడ్లు • శనగలు • కందులు • మిర్చి • పసుపు • మొక్కజొన్న',
    scan: 'మీ ఫోన్ కెమెరాతో QR స్కాన్ చేసి 1 నిమిషంలో మీ పేరు & పంట నమోదు చేయండి:',
    bullets: [
      'పొలం లేదా మండి వద్దే డిజిటల్ ధర్మకాంటా పారదర్శక తూకం',
      'లోడ్ అయిన అదే రోజు మీ బ్యాంక్ ఖాతాకు Instant RTGS / UPI పేమెంట్',
      '5 నుండి 25 టన్నుల లోడ్లకు లారీ పికప్ & స్పష్టమైన FPO/బ్రోకర్ కమిషన్',
    ],
    ref: 'AP_TS_ORIGIN',
    footer: 'ONSFC Agri Solutions (గుత్తి NH-44 మదర్ హబ్) | WhatsApp & Call: +91 8558 277100',
  },
  {
    lang: 'kn',
    badge: 'ಕರ್ನಾಟಕ ರೈತರು & FPO ನೇರ ಖರೀದಿ ಕೇಂದ್ರ',
    title: 'ರೈತ ಬಾಂಧವರಿಗೆ ಶುಭ ಸುದ್ದಿ — ನೇರ ಬೆಳೆ ಖರೀದಿ!',
    crops: 'ಶೇಂಗಾ • ರಾಗಿ • ಸೋನಾ ಮಸೂರಿ • ತೊಗರಿ • ಕಡಲೆ • ಮೆಕ್ಕೆಜೋಳ • ಬ್ಯಾಡಗಿ ಮೆಣಸು',
    scan: 'ನಿಮ್ಮ ಮೊಬೈಲ್‌ನಿಂದ QR ಸ್ಕ್ಯಾನ್ ಮಾಡಿ 1 ನಿಮಿಷದಲ್ಲಿ ಬೆಳೆ ವಿವರ ದಾಖಲಿಸಿ:',
    bullets: [
      'ಜಮೀನು ಅಥವಾ APMC ಯಾರ್ಡ್‌ನಲ್ಲೇ ಡಿಜಿಟಲ್ ಧರ್ಮಕಾಂತ ತೂಕ',
      'ಅದೇ ದಿನ ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಖಾತೆಗೆ Instant RTGS / UPI ಹಣ ಸಂದಾಯ',
      '5 ರಿಂದ 25 ಟನ್ ಲೋಡ್‌ಗಳಿಗೆ ನೇರ ಲಾರಿ ಪಿಕಪ್ ಮತ್ತು FPO ಕಮಿಷನ್',
    ],
    ref: 'KA_BAGEPALLI_HUB',
    footer: 'ONSFC Agri Solutions (ಬಾಗೇಪಲ್ಲಿ - ಗುತ್ತಿ NH-44 ಹಬ್) | WhatsApp & Call: +91 8558 277100',
  },
  {
    lang: 'ta',
    badge: 'தமிழ்நாடு & புதுச்சேரி விவசாயிகள் நேரடி கொள்முதல்',
    title: 'விவசாயிகளுக்கு நற்செய்தி — நேரடி பண்ணை கொள்முதல்!',
    crops: 'மக்காச்சோளம் • நெல் • நிலக்கடலை • ஈரோடு மஞ்சள் • உளுந்து • பாசிப்பயறு • பருத்தி',
    scan: 'QR ஸ்கேன் செய்து 1 நிமிடத்தில் உங்கள் மொபைல் & பயிர் விவரத்தை பதிவு செய்யுங்கள்:',
    bullets: [
      'பண்ணை அல்லது மண்டியிலேயே டிஜிட்டல் தர்மகாண்டா எடை சீட்டு',
      'அதே நாளில் உங்கள் வங்கிக் கணக்கிற்கு Instant RTGS / UPI பணம்',
      '5 முதல் 25 டன் லோடுக்கு நேரடி லாரி பிக்கப் & FPO கமிஷன் வசதி',
    ],
    ref: 'TN_CROP_BELT',
    footer: 'ONSFC Agri Solutions (தென்னிந்திய அக்ரி ஹப்) | WhatsApp & Call: +91 8558 277100',
  },
  {
    lang: 'en',
    badge: 'AP • TELANGANA • KARNATAKA • TAMIL NADU — FPO & APMC DESK',
    title: 'Direct Farm-Gate & FPO Bulk Harvest Procurement',
    crops: 'Groundnut • Sona Masoori Paddy • Bengal Gram • Toor Dal • Maize • Chillies • Turmeric • Ragi',
    scan: 'Scan QR in 60 seconds to register harvest stock for direct pickup:',
    bullets: [
      'Certified digital weighbridge (Dharmakanta) — zero hidden karda or dhalta deductions',
      'Same-day RTGS / IMPS / UPI settlement directly to Farmer or FPO bank account',
      '5 MT to 25 MT direct loading across 151 major South India crop-origin belts',
    ],
    ref: 'APMC_FPO_DESK',
    footer: 'ONSFC Agri Solutions Private Limited • NH-44 Corridor, Gooty, AP 515401 | +91 8558 277100',
  },
];

const cards = POSTERS.map((p) => {
  const url = `https://onsfc-agri-solutions.rakeshleela5.workers.dev/?lang=${p.lang}&ref=${p.ref}#farmer-sell`;
  const svg = renderToStaticMarkup(
    React.createElement(QRCodeSVG, { value: url, size: 220, level: 'M', includeMargin: true })
  );
  return `
  <section class="poster-page">
    <div class="poster-card">
      <div class="poster-header">
        <div class="badge">${p.badge}</div>
        <h1>${p.title}</h1>
        <p class="crops">${p.crops}</p>
      </div>
      <div class="poster-body">
        <p class="scan-prompt">${p.scan}</p>
        <div class="qr-box">${svg}</div>
        <div class="url-pill">${url}</div>
        <ul class="benefits">
          ${p.bullets.map((b) => `<li>&#10004; ${b}</li>`).join('\n          ')}
        </ul>
      </div>
      <div class="poster-footer">${p.footer}</div>
    </div>
  </section>`;
}).join('\n');

const html = `<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>ONSFC 4-State Printable Shop &amp; APMC Mandi QR Flyers</title>
  <style>
    * { box-sizing: border-box; font-family: "Segoe UI", system-ui, -apple-system, sans-serif; }
    body { margin: 0; background: #f1f5f9; color: #0f172a; }
    .toolbar { background: #064e3b; color: #fff; padding: 14px 24px; display: flex; justify-content: space-between; align-items: center; }
    .toolbar button { background: #f59e0b; color: #0f172a; font-weight: 800; border: 0; padding: 10px 20px; border-radius: 8px; cursor: pointer; font-size: 14px; }
    .poster-page { padding: 24px; display: flex; justify-content: center; page-break-after: always; }
    .poster-card { width: 760px; background: #fff; border: 4px solid #065f46; border-radius: 20px; overflow: hidden; box-shadow: 0 10px 25px rgba(0,0,0,0.08); }
    .poster-header { background: #064e3b; color: #fff; padding: 28px 32px; text-align: center; }
    .badge { display: inline-block; background: #f59e0b; color: #0f172a; font-weight: 800; font-size: 13px; padding: 6px 14px; border-radius: 999px; margin-bottom: 12px; }
    h1 { margin: 0; font-size: 28px; line-height: 1.3; }
    .crops { margin: 12px 0 0; font-size: 16px; font-weight: 700; color: #fde68a; }
    .poster-body { padding: 28px 36px; text-align: center; }
    .scan-prompt { font-size: 17px; font-weight: 700; margin: 0 0 18px; color: #1e293b; }
    .qr-box { display: inline-block; padding: 12px; border: 3px solid #10b981; border-radius: 16px; background: #fff; }
    .url-pill { margin: 12px auto 20px; font-family: monospace; font-size: 12px; color: #065f46; background: #ecfdf5; border: 1px solid #a7f3d0; padding: 6px 12px; border-radius: 8px; display: inline-block; }
    .benefits { text-align: left; list-style: none; padding: 18px 0 0; margin: 0; border-top: 2px solid #e2e8f0; font-size: 16px; line-height: 1.7; font-weight: 600; color: #0f172a; }
    .poster-footer { background: #f8fafc; border-top: 2px solid #cbd5e1; padding: 16px 24px; text-align: center; font-weight: 700; font-size: 14px; color: #064e3b; }
    @media print {
      body { background: #fff; }
      .toolbar { display: none; }
      .poster-page { padding: 0; margin: 0; }
      .poster-card { width: 100%; box-shadow: none; }
    }
  </style>
</head>
<body>
  <div class="toolbar">
    <div><strong>ONSFC Agri Solutions</strong> — 4-Language Seed Shop / APMC Mandi Counter QR Flyers (4 A4 Pages)</div>
    <button onclick="window.print()">Print All 4 State Posters (A4)</button>
  </div>
  ${cards}
</body>
</html>`;

fs.writeFileSync(OUT_HTML, html, 'utf-8');
console.log(`✓ Generated 4-State Printable QR Flyers Pack -> ${OUT_HTML} (${(fs.statSync(OUT_HTML).size / 1024).toFixed(1)} KB)`);
