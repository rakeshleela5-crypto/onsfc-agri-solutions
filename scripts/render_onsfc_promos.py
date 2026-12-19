#!/usr/bin/env python3
"""
ONSFC Zero-Cost Multi-Scene Ad Video & Poster Renderer (HyperFrames + Playwright + FFmpeg).

Generates deterministic HyperFrames-spec HTML storyboards
(`data-composition-id="main"`, `window.__timelines["main"]`) for Divisions 1, 2 & 3
and renders broadcast-ready H.264 + AAC MP4 videos at Rs.0 cost:
  - short (45s, <60s): Meta Reels / Instagram Reels / YouTube Shorts / Google Demand Gen
  - long  (68s, >60s): LinkedIn Video / YouTube Standard / Google In-Stream / Drive Buyer Pitch
  - 1x1 ad poster PNG (1080x1080) for Meta & LinkedIn carousel/single-image ads
"""

from __future__ import annotations

import argparse
import datetime
import html
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
SOCIAL_DIR = ROOT / "data" / "social"
PORTAL_DISPLAY = "onsfc-agri-solutions.rakeshleela5.workers.dev"
WHATSAPP_DISPLAY = "+91 9390553301"

ASPECTS: Dict[str, Tuple[int, int]] = {
    "9x16": (1080, 1920),
    "16x9": (1920, 1080),
    "1x1": (1080, 1080),
}

CUT_PROFILES: Dict[str, Dict[str, float]] = {
    # 5 scenes * 9.6s - 4 * 0.75s = 45.0s exact (<60s Reels/Shorts/Meta Ad cap)
    "short": {"scene_dur": 9.6, "fade_dur": 0.75, "scenes": 5, "total_sec": 45.0},
    # 6 scenes * 12.0s - 5 * 0.8s = 68.0s exact (>60s YouTube/LinkedIn deep B2B explainer)
    "long": {"scene_dur": 12.0, "fade_dur": 0.8, "scenes": 6, "total_sec": 68.0},
}

VIDEO_SPECS: Dict[str, Dict[str, Any]] = {
    "div1_staples": {
        "badge": "DIVISION 1  |  4-STATE AGRI & INSTITUTIONAL HUB",
        "headline": "Farm-Direct Aged Sona Masoori, Toor Dal & Groundnuts",
        "subhead": "Contracted across 5,000+ Gooty & Bagepalli dryland farmers — pneumatic Sortex cleaned (<8.5% moisture).",
        "stats": [
            ("231,285", "Domestic Buyers"),
            ("25 kg", "Hostel & Kirana Trial"),
            ("10-25 MT", "Lorry Dispatch + GST"),
        ],
        "accent": "#22c55e",
        "accent2": "#f59e0b",
        "scenes": [
            {
                "kicker": "01 / STOP MANDI MARKUPS",
                "title": "Paying 12-18% Too Much to Mandi & Commission Middlemen?",
                "body": "Wholesale kiranas, college hostels, dal mills & hotels across AP, Karnataka, Telangana & Tamil Nadu lose margin to multi-layer brokerage and moisture shrinkage.",
                "cards": [("12-18%", "Hidden Broker Layers"), ("<8.5%", "Guaranteed Moisture"), ("0%", "Middleman Commission")],
                "voice_script": "Paying twelve to eighteen percent extra to mandi middlemen? Hostels and kiranas in four states switch to Gooty direct.",
            },
            {
                "kicker": "02 / ORIGIN FARM HUB",
                "title": "Procured Straight from 5,000+ Gooty & Bagepalli Dryland Farmers",
                "body": "Our NH-44 Gooty Corridor first-mile hub aggregates graded harvests directly from contracted village clusters with digital calibration.",
                "cards": [("24", "Gooty Villages"), ("NH-44", "First-Mile Hub"), ("5,000+", "Contract Farmers")],
                "voice_script": "Our Gooty NH-44 hub aggregates Sortex-cleaned dry harvests straight from five thousand contracted dryland farmers.",
            },
            {
                "kicker": "03 / CORE DRY STAPLES",
                "title": "Aged Sona Masoori Rice, Unpolished Toor Dal & Bold Groundnuts",
                "body": "100% non-perishable dry commodities — pneumatic de-stoned, Sortex cleaned, and packed in uniform 25kg & 50kg machine-stitched bags.",
                "cards": [("12-Mo Aged", "Sona Masoori"), ("Sortex Clean", "Toor & Chana Dal"), ("Bold Kernels", "Groundnut & Maize")],
                "voice_script": "Get twelve-month aged Sona Masoori rice, unpolished Toor Dal, and bold groundnuts under eight point five percent moisture.",
            },
            {
                "kicker": "04 / TRIAL TO FULL LORRY",
                "title": "Start With a 25kg Kitchen Trial Bag Before Booking 10-25 MT Loads",
                "body": "Zero-risk quality check for hostels, caterers, supermarkets & oil/dal processors. Full GST invoicing and transparent EXW / delivered billing.",
                "cards": [("25 kg", "Trial Sample Bag"), ("10-25 MT", "Bulk Lorry Loads"), ("100% GST", "Compliant Billing")],
                "voice_script": "Start zero-risk with one twenty-five kilo trial bag before booking ten to twenty-five metric ton lorry loads.",
            },
            {
                "kicker": "05 / FOUR-STATE REACH",
                "title": "Trusted Supply Architecture Across 231,285 Verified Domestic Buyers",
                "body": "Dedicated overnight dispatch covering Anantapur, Kurnool, Bengaluru, Hyderabad & Chennai institutional and wholesale belts.",
                "cards": [("134,812", "Kirana & Wholesalers"), ("43,756", "Hostels & Hotels"), ("40,662", "Mills & Food Units")],
                "voice_script": "Over two point three lakh verified buyers trust our overnight GST-billed dispatch across Andhra, Karnataka, Telangana, and Tamil Nadu.",
            },
            {
                "kicker": "06 / BOOK TODAY'S RATE CARD",
                "title": "Lock Your 25kg Trial or Spot EXW Gooty Lorry Quote Now",
                "body": "Message your required tonnage and delivery pincode on WhatsApp or our live portal for same-day mill & dispatch confirmation.",
                "cards": ["+91 9390553301", "WhatsApp Direct", "25kg Trial", "Same-Day Quote", "Zero Brokers", "NH-44 Dispatch"],
                "voice_script": "WhatsApp your pincode and tonnage to 9390553301, or visit onsfc-agri-solutions dot workers dot dev now.",
            },
        ],
    },
    "div2_exim": {
        "badge": "DIVISION 2  |  US, CANADA, EU & GCC TRADE DEALS",
        "headline": "Direct South India Factory & Agri-Spice Exports",
        "subhead": "Consolidated container lots across Apparel, Leather, Marine, Auto Parts, Granite & Curcumin via Chennai & Mangaluru ports.",
        "stats": [
            ("9,169", "Audited Makers"),
            ("10,365", "Global EXIM Buyers"),
            ("16", "Tariff-Advantaged Lanes"),
        ],
        "accent": "#38bdf8",
        "accent2": "#a78bfa",
        "scenes": [
            {
                "kicker": "01 / TRADE-DEAL ADVANTAGE",
                "title": "Capture 0% Duty Lanes Across USA, Canada CEPA, EU FTA & GCC",
                "body": "Global importers & Indian merchant exporters are shifting orders to verified South India makers across tariff-cut export corridors.",
                "cards": [("CA 18%->0%", "Apparel & Textiles"), ("CA 20%->0%", "Leather & Footwear"), ("US & EU", "Tariff-Free Lanes")],
                "voice_script": "US, Canada, and EU buyers just cut import tariffs on South India goods. Are your export lots ready?",
            },
            {
                "kicker": "02 / 9,169 AUDITED MAKERS",
                "title": "Direct Factory Capacity Across Tamil Nadu, Karnataka, AP & Telangana",
                "body": "ONSFC bridges audited Tirupur/Bengaluru/Ambur/Guntur manufacturers straight to merchant exporters and overseas buying desks.",
                "cards": [("9,169", "Verified Makers"), ("16", "EXIM Trade Tracks"), ("10,365", "Tracked Importers")],
                "voice_script": "ONSFC connects merchant exporters straight to over nine thousand audited factories across Tamil Nadu, Karnataka, Andhra, and Telangana.",
            },
            {
                "kicker": "03 / 9 CORE EXPORT BASKETS",
                "title": "Apparel, Leather, Seafood, Auto Parts, Pharma, Granite & Spices",
                "body": "Export-grade consolidation across Garments, Tanneries, Frozen Marine, Precision Components, Wooden Decor, Curcumin, Rice & Pulses.",
                "cards": [("Textiles & Leather", "Tirupur · Ambur"), ("Auto & Aerospace", "BLR · Chennai"), ("Spices & Rice", "Guntur · Gooty")],
                "voice_script": "Source garments, leather footwear, frozen seafood, auto components, granite, spices, and rice from verified origin manufacturers.",
            },
            {
                "kicker": "04 / PORT & CONTAINER DESK",
                "title": "FOB / CIF Consolidation via Chennai, Krishnapatnam & Mangaluru",
                "body": "Export packaging, CFS container stuffing, phytosanitary checks, and factory verification handled cleanly from origin plant to vessel.",
                "cards": [("Chennai", "SEZ & Container"), ("Krishnapatnam", "AP Bulk Gate"), ("Mangaluru", "Marine & Cargo")],
                "voice_script": "We coordinate port packaging, container stuffing, and factory checks cleanly through Chennai, Krishnapatnam, and Mangaluru gates.",
            },
            {
                "kicker": "05 / SPEC-TO-QUOTE IN 24 HRS",
                "title": "Share Your Buyer Target Price, HS Code & Container Volume",
                "body": "We match audited South India factory slots within 24 hours with sample dispatch and transparent factory-gate costing.",
                "cards": [("LCL / FCL", "Container Flexible"), ("Factory Direct", "Sample Approval"), ("100% Tracked", "Export Docs")],
                "voice_script": "Share your buyer target price, HS code, and container volume to receive direct factory quotes within twenty-four hours.",
            },
            {
                "kicker": "06 / SUBMIT EXPORT RFQ NOW",
                "title": "Send Your Active Export Specs to ONSFC Trade Desk Today",
                "body": "Message on WhatsApp +91 9390553301 or upload requirements on our live EXIM RFQ portal for factory quotations.",
                "cards": ["+91 9390553301", "EXIM Trade Desk", "FOB / CIF", "9,169 Makers", "Zero Friction", "Fast Sample"],
                "voice_script": "Submit your active export spec on onsfc-agri-solutions dot workers dot dev or WhatsApp 9390553301 today.",
            },
        ],
    },
    "div3_byproducts": {
        "badge": "DIVISION 3  |  BIOMASS FUEL & MILL BYPRODUCTS",
        "headline": "Daily Dry Rice Husk, 90mm Briquettes & Haulms",
        "subhead": "Uninterrupted FOR lorry loads serving brick kilns, AAC block plants, paper mills, cattle feed mills & dairy farms.",
        "stats": [
            ("9,187", "Industrial Buyers"),
            ("3,479", "Rice Husk Plants"),
            ("3,082", "Haulm & Feed Units"),
        ],
        "accent": "#fb923c",
        "accent2": "#34d399",
        "scenes": [
            {
                "kicker": "01 / END BOILER FUEL SHORTAGES",
                "title": "Running Short on Low-Moisture Steam Fuel or Dairy Fodder?",
                "body": "Brick kilns, AAC autoclaves, solvent plants & feed mills cannot afford wet fuel shutdowns or sudden seasonal price spikes.",
                "cards": [("Dry Fuel", "Consistent GCV"), ("Year-Round", "Mill Aggregation"), ("On-Time", "FOR Factory Gate")],
                "voice_script": "Wet rice husk or sudden boiler shutdowns cost lakhs daily. Lock dry, consistent factory-gate supply all year round.",
            },
            {
                "kicker": "02 / RICE HUSK & BRIQUETTES",
                "title": "Daily Bulk Dry Rice Husk, 90mm White Coal & RHA Silica",
                "body": "Contracted directly at high-capacity AP, Telangana & Karnataka rice mills with steady daily tipper and container-body lorry flow.",
                "cards": [("3,479", "Husk Buyers"), ("90mm", "Biomass Briquettes"), ("RHA Silica", "Industrial Ash")],
                "voice_script": "We supply bulk dry rice husk, ninety millimeter briquettes, and RHA silica direct from high-capacity Andhra and Karnataka mills.",
            },
            {
                "kicker": "03 / HAULMS & OILSEED DOC",
                "title": "Sun-Dried Baled Groundnut Haulms, Cottonseed & Groundnut DOC",
                "body": "High-protein dry fodder bales and solvent DOC sourced across Rayalaseema & Chitradurga belts for dairies & feed plants.",
                "cards": [("3,082", "Feed & Dairy Units"), ("Sun-Dried", "Baled Haulms"), ("DOC & Cake", "Feed Mills")],
                "voice_script": "Commercial dairies and cattle feed units also get sun-dried baled groundnut haulms and pure oilseed DOC daily.",
            },
            {
                "kicker": "04 / MILL GATE TO PLANT GATE",
                "title": "Hydraulic-Baled Fodder & Tarpaulin-Protected Lorry Dispatches",
                "body": "Compact baled loading maximizes payload tonnage per trip and protects moisture integrity straight to your boiler yard.",
                "cards": [("10-25 MT", "Flexible Tippers"), ("Moisture Safe", "Tarpaulin Covered"), ("GST Ready", "Weighbridge Slip")],
                "voice_script": "Hydraulic baling and tarpaulin-covered tipper trucks protect moisture all the way to your boiler or dairy yard.",
            },
            {
                "kicker": "05 / COMPLETE B2B ECOSYSTEM",
                "title": "Serving 9,187 Verified Industrial & Agro-Processing Plants",
                "body": "Plus Coconut Shell Charcoal, Export Corrugated Cartons, and Wooden Pallets aggregated cleanly across South India hubs.",
                "cards": [("Brick & AAC", "Kiln Boilers"), ("Paper & Mills", "Steam Generation"), ("Dairy & Feed", "Compounded Units")],
                "voice_script": "Over nine thousand brick kilns, AAC plants, paper mills, and feed factories rely on our weighbridge-verified supply.",
            },
            {
                "kicker": "06 / BOOK WEEKLY TONNAGE NOW",
                "title": "Lock Your Monthly Rice Husk, Briquette or Haulms Supply",
                "body": "WhatsApp your unloading location and daily MT requirement to +91 9390553301 for today's delivered FOR plant quote.",
                "cards": ["+91 9390553301", "FOR Plant Quote", "Daily Dispatches", "Weighbridge Proof", "Zero Delays", "Annual Supply"],
                "voice_script": "WhatsApp your plant location and weekly tonnage to 9390553301 or request quotes at onsfc-agri-solutions dot workers dot dev.",
            },
        ],
    },
}


LANG_CONFIG: Dict[str, Dict[str, str]] = {
    "en": {
        "voice": "en-IN-PrabhatNeural",
        "rate": "+6%",
        "hub_label": "GOOTY HUB",
        "cta_title": "Direct Sample Bag, Lorry or Container Quote",
        "wa_prefix": "WhatsApp",
    },
    "te": {
        "voice": "te-IN-MohanNeural",
        "rate": "+8%",
        "hub_label": "గుత్తి హబ్",
        "cta_title": "25kg ట్రయల్ బ్యాగ్ / నేటి హోల్‌సేల్ రేటు కోసం",
        "wa_prefix": "వాట్సాప్",
    },
}

TELUGU_VIDEO_SPECS: Dict[str, Dict[str, Any]] = {
    "div1_staples": {
        "badge": "డివిజన్ 1  |  ఆంధ్రప్రదేశ్ · తెలంగాణ · కర్ణాటక · తమిళనాడు",
        "headline": "గుత్తి రైతుల నుండి నేరుగా సోనా మసూరి, కందిపప్పు & వేరుశనగ",
        "subhead": "5,000+ కాంట్రాక్ట్ రైతుల నుండి <8.5% తేమతో సోర్టెక్స్ క్లీన్ చేసి 25kg బ్యాగ్‌ల నుండి 25 MT లారీల వరకు సప్లై.",
        "stats": [
            ("2,31,285", "డొమెస్టిక్ బయ్యర్లు"),
            ("25 kg", "హాస్టల్ ట్రయల్ బ్యాగ్"),
            ("10-25 MT", "డైరెక్ట్ లారీ + GST"),
        ],
        "scenes": [
            {
                "kicker": "01 / మండి కమీషన్ ఆపండి",
                "title": "హాస్టల్స్ & కిరాణాల్లో బియ్యం, పప్పుపై దళారీల భారం ఎక్కువైందా?",
                "body": "ఆంధ్రప్రదేశ్, తెలంగాణ హాస్టళ్లు, హోటళ్లు, కిరాణా దుకాణాలు మధ్యవర్తుల వల్ల తేమ తేడాలు, అధిక రేట్లు భరిస్తున్నాయి.",
                "cards": [("12-18%", "మండి బ్రోకర్ పొరలు"), ("<8.5%", "సోర్టెక్స్ క్లీన్ తేమ"), ("0%", "మధ్యవర్తి కమీషన్")],
                "voice_script": "మీరు హాస్టల్ లేదా కిరాణా నడుపుతున్నారా? మండి దళారులకు ఎక్కువ డబ్బు కట్టి నష్టపోతున్నారా?",
            },
            {
                "kicker": "02 / గుత్తి NH-44 ఫస్ట్-మైల్ హబ్",
                "title": "5,000+ గుత్తి & బాగేపల్లి రైతుల నుండి నేరుగా సేకరణ",
                "body": "మా గుత్తి NH-44 హబ్ ద్వారా పంట కోత తర్వాత నేరుగా గ్రేడింగ్ మరియు డిజిటల్ తేమ పరీక్షతో సప్లై చేస్తాము.",
                "cards": [("24", "గుత్తి గ్రామాలు"), ("NH-44", "ఫస్ట్-మైల్ హబ్"), ("5,000+", "కాంట్రాక్ట్ రైతులు")],
                "voice_script": "గుత్తి ఎన్ హెచ్ నలభై నాలుగు హబ్ నుండి ఐదు వేల మంది రైతుల పంట నేరుగా వస్తుంది.",
            },
            {
                "kicker": "03 / కోర్ డ్రై కమోడిటీస్",
                "title": "పాత సోనా మసూరి, పాలిష్ లేని కందిపప్పు & బోల్డ్ వేరుశనగ",
                "body": "12 నెలల పాత సోనా మసూరి, కందిపప్పు, శనగలు మరియు వేరుశనగ గుళ్ళు 25kg & 50kg మిషన్ స్టిచ్ బ్యాగ్‌లలో సిద్ధం.",
                "cards": [("12-నెలల పాతది", "సోనా మసూరి బియ్యం"), ("సోర్టెక్స్ క్లీన్", "కంది & శనగ పప్పు"), ("బోల్డ్ గుళ్ళు", "వేరుశనగ & మొక్కజొన్న")],
                "voice_script": "పన్నెండు నెలల పాత సోనా మసూరి, కందిపప్పు, వేరుశనగలు ఎనిమిదిన్నర శాతం లోపు తేమతో లభిస్తాయి.",
            },
            {
                "kicker": "04 / ట్రయల్ నుండి ఫుల్ లారీ",
                "title": "ముందు 25kg ట్రయల్ బ్యాగ్ చూశాకే 10-25 MT లారీ బుక్ చేయండి",
                "body": "హాస్టల్స్, క్యాటరర్లు, ఆయిల్ & దాల్ మిల్లులకు 100% GST బిల్లు మరియు పారదర్శక EXW / డెలివరీ రేట్లు.",
                "cards": [("25 kg", "శాంపిల్ ట్రయల్"), ("10-25 MT", "బల్క్ లారీ లోడ్లు"), ("100% GST", "పక్కా బిల్లింగ్")],
                "voice_script": "ముందు ఇరవై ఐదు కేజీల ట్రయల్ బ్యాగ్ పరీక్షించి, ఆ తర్వాతే పెద్ద లారీలు బుక్ చేసుకోండి.",
            },
            {
                "kicker": "05 / నాలుగు రాష్ట్రాల నమ్మకం",
                "title": "2,31,285 వెరిఫైడ్ బయ్యర్లకు రాత్రికి రాత్రే డిస్పాచ్",
                "body": "అనంతపురం, కర్నూలు, హైదరాబాద్, విజయవాడ, బెంగళూరు & చెన్నై రూట్లలో నిరంతర హోల్‌సేల్ సప్లై.",
                "cards": [("1,34,812", "కిరాణా & హోల్‌సేల్"), ("43,756", "హాస్టల్స్ & హోటల్స్"), ("40,662", "మిల్లులు & ఫుడ్ యూనిట్లు")],
                "voice_script": "నాలుగు రాష్ట్రాల్లో రెండు లక్షల ముప్పై వేల మందికి పైగా బయ్యర్లకు మా సప్లై నెట్‌వర్క్ ఉంది.",
            },
            {
                "kicker": "06 / నేటి రేట్ కార్డ్ పొందండి",
                "title": "మీ 25kg ట్రయల్ లేదా గుత్తి లారీ రేటు ఇప్పుడే బుక్ చేయండి",
                "body": "మీ టన్నులు మరియు పిన్‌కోడ్‌ను వాట్సాప్ +91 9390553301 కు పంపండి లేదా మా పోర్టల్‌లో కోట్ అడగండి.",
                "cards": ["+91 9390553301", "డైరెక్ట్ వాట్సాప్", "25kg ట్రయల్", "నేటి రేట్లు", "జీరో బ్రోకర్లు", "NH-44 డిస్పాచ్"],
                "voice_script": "మీ పిన్‌కోడ్ మరియు టన్నులను తొమ్మిది మూడు తొమ్మిది సున్నా ఐదు ఐదు మూడు మూడు సున్నా ఒకటి కి వాట్సాప్ చేయండి.",
            },
        ],
    },
    "div2_exim": {
        "badge": "డివిజన్ 2  |  US, కెనడా CEPA, EU & GCC ఎగుమతులు",
        "headline": "దక్షిణ భారత ఫ్యాక్టరీలు & అగ్రి-సుగంధ ద్రవ్యాల డైరెక్ట్ ఎగుమతులు",
        "subhead": "చెన్నై, కృష్ణపట్నం & మంగళూరు పోర్టుల ద్వారా 9,169 ఆడిటెడ్ ఫ్యాక్టరీల నుండి నేరుగా కంటైనర్ లోడ్లు.",
        "stats": [
            ("9,169", "వెరిఫైడ్ మేకర్స్"),
            ("10,365", "గ్లోబల్ ఎగ్జిమ్ బయ్యర్లు"),
            ("0% టారిఫ్", "US · కెనడా · EU"),
        ],
        "scenes": [
            {
                "kicker": "01 / జీరో టారిఫ్ ఎగుమతి అవకాశం",
                "title": "US, కెనడా CEPA & EU ఒప్పందాలతో భారీ ఎక్స్‌పోర్ట్ ఆర్డర్లు పట్టండి",
                "body": "టారిఫ్‌లు తగ్గిన 16 ఎగుమతి రంగాల్లో గ్లోబల్ బయ్యర్లు దక్షిణ భారత తయారీదారుల వైపు చూస్తున్నారు.",
                "cards": [("CA 18%->0%", "వస్త్రాలు & అపారెల్"), ("CA 20%->0%", "లెదర్ & ఫుట్‌వేర్"), ("US & EU", "జీరో-డ్యూటీ లేన్లు")],
                "voice_script": "యూఎస్, కెనడా ట్రేడ్ డీల్స్ వల్ల జీరో టారిఫ్ ఎగుమతులు పెరిగాయి. మీ ఫ్యాక్టరీ లోడ్లు సిద్ధంగా ఉన్నాయా?",
            },
            {
                "kicker": "02 / 9,169 ఆడిటెడ్ మేకర్స్",
                "title": "ఆంధ్ర, తెలంగాణ, తమిళనాడు & కర్ణాటక డైరెక్ట్ ఫ్యాక్టరీ కెపాసిటీ",
                "body": "తిరుపూర్, ఆంబూరు, గుంటూరు, బెంగళూరు మేకర్లను నేరుగా మర్చంట్ ఎక్స్‌పోర్టర్లతో కలుపుతాము.",
                "cards": [("9,169", "ఆడిటెడ్ మేకర్స్"), ("16", "ఎగ్జిమ్ ట్రాక్స్"), ("10,365", "వెరిఫైడ్ ఇంపోర్టర్లు")],
                "voice_script": "తెలుగు రాష్ట్రాలు మరియు దక్షిణ భారతదేశంలోని తొమ్మిది వేల వందకు పైగా ఫ్యాక్టరీలను ఎగుమతిదారులతో కలుపుతాము.",
            },
            {
                "kicker": "03 / 9 ప్రధాన ఎక్స్‌పోర్ట్ రంగాలు",
                "title": "వస్త్రాలు, లెదర్, సీఫుడ్, ఆటో పార్ట్స్, గ్రానైట్ & మసాలా దినుసులు",
                "body": "గార్మెంట్స్, ఫ్రోజెన్ మెరైన్, ప్రిసిషన్ ఇంజనీరింగ్, వుడెన్ డెకర్, పసుపు & సోనా మసూరి కన్సాలిడేషన్.",
                "cards": [("వస్త్రాలు & లెదర్", "తిరుపూర్ · ఆంబూరు"), ("ఆటో & గ్రానైట్", "చెన్నై · కరీంనగర్"), ("పసుపు & బియ్యం", "గుంటూరు · గుత్తి")],
                "voice_script": "గార్మెంట్స్, లెదర్, సీఫుడ్, గ్రానైట్, పసుపు మరియు బియ్యం డైరెక్ట్ ఫ్యాక్టరీల నుండి కన్సాలిడేట్ చేస్తాము.",
            },
            {
                "kicker": "04 / పోర్ట్ & CFS డెస్క్",
                "title": "చెన్నై, కృష్ణపట్నం & మంగళూరు ద్వారా FOB / CIF కంటైనర్ సప్లై",
                "body": "ఎక్స్‌పోర్ట్ ప్యాకేజింగ్, కంటైనర్ స్టఫింగ్, ఫైటోసానిటరీ & ఫ్యాక్టరీ తనిఖీలు ఫ్యాక్టరీ గేట్ నుండి పోర్ట్ వరకు.",
                "cards": [("చెన్నై", "SEZ & కంటైనర్"), ("కృష్ణపట్నం", "AP బల్క్ పోర్ట్"), ("మంగళూరు", "మెరైన్ & కార్గో")],
                "voice_script": "చెన్నై, కృష్ణపట్నం, మంగళూరు పోర్టుల ద్వారా ఫ్యాక్టరీ నుండి షిప్ వరకు పూర్తి ఎక్స్‌పోర్ట్ ప్యాకేజింగ్ అందిస్తాము.",
            },
            {
                "kicker": "05 / 24 గంటల్లో ఫ్యాక్టరీ కోట్",
                "title": "మీ బయ్యర్ టార్గెట్ రేటు, HS కోడ్ & కంటైనర్ సైజు షేర్ చేయండి",
                "body": "24 గంటల్లోగా ఆడిటెడ్ ఫ్యాక్టరీ స్లాట్లు, శాంపిల్ డిస్పాచ్ మరియు పారదర్శక ఎక్స్-ఫ్యాక్టరీ ధర అందిస్తాము.",
                "cards": [("LCL / FCL", "కంటైనర్ సౌకర్యం"), ("డైరెక్ట్ శాంపిల్", "ఫ్యాక్టరీ అప్రూవల్"), ("100% ట్రాక్డ్", "ఎక్స్‌పోర్ట్ డాక్స్")],
                "voice_script": "మీ హెచ్ ఎస్ కోడ్ మరియు కంటైనర్ పరిమాణం షేర్ చేస్తే ఇరవై నాలుగు గంటల్లో కోట్ ఇస్తాము.",
            },
            {
                "kicker": "06 / ఎక్స్‌పోర్ట్ RFQ పంపండి",
                "title": "ఈ రోజే మీ ఎక్స్‌పోర్ట్ ఆర్డర్ వివరాలను ONSFC కు పంపండి",
                "body": "వాట్సాప్ +91 9390553301 లేదా మా పోర్టల్‌లో మీ ఎక్స్‌పోర్ట్ రిక్వైర్మెంట్ నమోదు చేయండి.",
                "cards": ["+91 9390553301", "ఎగ్జిమ్ డెస్క్", "FOB / CIF", "9,169 మేకర్స్", "వేగంగా శాంపిల్", "జీరో రిస్క్"],
                "voice_script": "మీ ఎగుమతి ఆర్డర్ వివరాలను 9390553301 కి వాట్సాప్ చేయండి లేదా వెబ్ పోర్టల్ చూడండి.",
            },
        ],
    },
    "div3_byproducts": {
        "badge": "డివిజన్ 3  |  బయోమాస్ ఫ్యూయల్ & మిల్ బైప్రొడక్ట్స్",
        "headline": "డైలీ డ్రై వరి ఊక, 90mm బ్రికెట్స్ & వేరుశనగ కట్టె",
        "subhead": "ఇటుక బట్టీలు, AAC బ్లాక్స్, పేపర్ మిల్లులు & డైరీ ఫార్మ్‌లకు నిరంతర లారీ సప్లై.",
        "stats": [
            ("9,187", "ఇండస్ట్రియల్ బయ్యర్లు"),
            ("3,479", "వరి ఊక ప్లాంట్లు"),
            ("3,082", "డైరీ & ఫీడ్ యూనిట్లు"),
        ],
        "scenes": [
            {
                "kicker": "01 / బాయిలర్ ఆగిపోకూడదంటే",
                "title": "తడి వరి ఊక లేదా పశుగ్రాసం కొరతతో ప్లాంట్ ఆగిపోతోందా?",
                "body": "బ్రిక్ కిల్న్స్, AAC ప్లాంట్లు, పేపర్ మిల్లులకు తక్కువ తేమతో నిరంతర బాయిలర్ ఫ్యూయల్ అత్యవసరం.",
                "cards": [("తక్కువ తేమ", "స్థిరమైన హీట్"), ("సంవత్సరం పొడవునా", "మిల్ అగ్రిగేషన్"), ("సకాలంలో", "FOR ఫ్యాక్టరీ గేట్")],
                "voice_script": "మీ బ్రిక్ కిల్న్ లేదా బాయిలర్ ప్లాంట్‌లో తడి ఊక వల్ల నష్టం వస్తోందా? నాణ్యమైన డ్రై ఊక పొందండి.",
            },
            {
                "kicker": "02 / డ్రై వరి ఊక & వైట్ కోల్",
                "title": "రోజువారీ డ్రై వరి ఊక, 90mm బ్రికెట్స్ & RHA సిలికా",
                "body": "ఆంధ్రప్రదేశ్, తెలంగాణ & కర్ణాటక పెద్ద రైస్ మిల్లుల నుండి ప్రతిరోజూ టిప్పర్ & లారీ లోడ్ల సప్లై.",
                "cards": [("3,479", "ఊక బయ్యర్లు"), ("90mm", "బయోమాస్ బ్రికెట్స్"), ("RHA సిలికా", "ఇండస్ట్రియల్ యాష్")],
                "voice_script": "ఆంధ్ర, తెలంగాణ రైస్ మిల్లుల నుండి ప్రతిరోజూ పొడి వరి ఊక మరియు తొంభై ఎంఎం బ్రికెట్స్ సప్లై చేస్తాము.",
            },
            {
                "kicker": "03 / వేరుశనగ కట్టె & DOC",
                "title": "ఎండబెట్టిన వేరుశనగ కట్టె బేల్స్ & కాటన్/గ్రౌండ్‌నట్ DOC",
                "body": "రాయలసీమ & చిత్రదుర్గ బెల్ట్ నుండి కమర్షియల్ డైరీ ఫార్మ్‌లకు, ఫీడ్ మిల్లులకు ప్రోటీన్ ఫాడర్ బేల్స్.",
                "cards": [("3,082", "ఫీడ్ & డైరీ ఫార్మ్స్"), ("ఎండబెట్టిన బేల్స్", "గ్రౌండ్‌నట్ హామ్స్"), ("DOC & కేక్", "ఫీడ్ ఫ్యాక్టరీలు")],
                "voice_script": "డైరీ ఫార్మ్‌లు మరియు పశువుల దాణా మిల్లులకు ఎండబెట్టిన వేరుశనగ కట్టె బేల్స్ మరియు ఆయిల్ కేక్ అందిస్తాము.",
            },
            {
                "kicker": "04 / మిల్ గేట్ నుండి మీ ఫ్యాక్టరీకి",
                "title": "హైడ్రాలిక్ బేలింగ్ & టార్పాలిన్ కవర్ లారీ డెలివరీ",
                "body": "తక్కువ రవాణా ఖర్చుతో ఎక్కువ టన్నులు లోడ్ అయ్యేలా ప్యాకింగ్, వేబ్రిడ్జ్ స్లిప్ మరియు పక్కా GST బిల్లు.",
                "cards": [("10-25 MT", "టిప్పర్ & లారీలు"), ("టార్పాలిన్ సేఫ్", "తేమ రక్షణ"), ("GST రెడీ", "వేబ్రిడ్జ్ స్లిప్")],
                "voice_script": "హైడ్రాలిక్ బేలింగ్, టార్పాలిన్ కవర్ లారీలతో వేబ్రిడ్జ్ స్లిప్ మరియు జీఎస్టీ బిల్లుతో చేరవేస్తాము.",
            },
            {
                "kicker": "05 / పూర్తి B2B ప్లాంట్ నెట్‌వర్క్",
                "title": "9,187 ఇండస్ట్రియల్ & అగ్రి ప్రాసెసింగ్ ప్లాంట్లకు సేవలు",
                "body": "వరి ఊకతో పాటు కొబ్బరి చిప్పల బొగ్గు, ఎక్స్‌పోర్ట్ కార్టన్ బాక్సులు & వుడెన్ ప్యాలెట్స్ కూడా లభ్యం.",
                "cards": [("బ్రిక్స్ & AAC", "కిల్న్ బాయిలర్స్"), ("పేపర్ & మిల్స్", "స్టీమ్ జనరేషన్"), ("డైరీ & ఫీడ్", "కంపౌండ్ యూనిట్స్")],
                "voice_script": "తొమ్మిది వేల నూట ఎనభై ఏడు ప్లాంట్లకు బొగ్గు, కార్టన్ బాక్సులు, ప్యాలెట్స్ కూడా సప్లై చేస్తున్నాము.",
            },
            {
                "kicker": "06 / వారపు టన్నులు బుక్ చేయండి",
                "title": "నెలవారీ వరి ఊక, బ్రికెట్స్ లేదా వేరుశనగ కట్టె లోడ్ ఫిక్స్ చేయండి",
                "body": "మీ ప్లాంట్ లొకేషన్ మరియు రోజువారీ టన్నులను వాట్సాప్ +91 9390553301 కు పంపి FOR కోట్ పొందండి.",
                "cards": ["+91 9390553301", "FOR ప్లాంట్ రేట్", "డైలీ డిస్పాచ్", "వేబ్రిడ్జ్ ప్రూఫ్", "ఆలస్యం ఉండదు", "వార్షిక సప్లై"],
                "voice_script": "మీ ప్లాంట్ ఊరు మరియు రోజువారీ టన్నులను 9390553301 కి వాట్సాప్ చేసి నేటి రేటు తెలుసుకోండి.",
            },
        ],
    },
}


def resolve_track_spec(track_id: str, lang: str = "en") -> Dict[str, Any]:
    """Return base track colors/metrics merged cleanly with localized titles, cards, and voice scripts."""
    base = VIDEO_SPECS[track_id]
    if lang == "en" or track_id not in TELUGU_VIDEO_SPECS:
        return base
    loc = TELUGU_VIDEO_SPECS[track_id]
    merged = dict(base)
    for k in ("badge", "headline", "subhead", "stats", "scenes"):
        if k in loc:
            merged[k] = loc[k]
    return merged


def build_hyperframes_html(
    track_id: str,
    aspect: str,
    duration_sec: float = 45.0,
    scene_index: Optional[int] = None,
    lang: str = "en",
) -> str:
    """Build deterministic HyperFrames-spec HTML for full video or a specific beat scene."""
    spec = resolve_track_spec(track_id, lang=lang)
    chrome = LANG_CONFIG.get(lang, LANG_CONFIG["en"])
    w, h = ASPECTS[aspect]
    vertical = aspect == "9x16"
    square = aspect == "1x1"

    scenes = spec["scenes"]
    idx = 0 if scene_index is None else max(0, min(len(scenes) - 1, scene_index))
    sc = scenes[idx]

    badge = html.escape(spec["badge"])
    kicker = html.escape(sc["kicker"]) if scene_index is not None else badge
    headline = html.escape(sc["title"]) if scene_index is not None else html.escape(spec["headline"])
    subhead = html.escape(sc["body"]) if scene_index is not None else html.escape(spec["subhead"])
    accent = spec["accent"]
    accent2 = spec["accent2"]
    cta_title = html.escape(chrome["cta_title"])
    hub_label = html.escape(chrome["hub_label"])
    wa_label = html.escape(f"{chrome['wa_prefix']} {WHATSAPP_DISPLAY}")

    raw_cards = sc["cards"] if scene_index is not None else spec["stats"]
    norm_cards: List[Tuple[str, str]] = []
    for item in raw_cards[:3]:
        if isinstance(item, tuple):
            norm_cards.append(item)
        else:
            norm_cards.append((str(item), "ONSFC Verified"))
    if isinstance(raw_cards[0], str) and len(raw_cards) >= 6:
        norm_cards = [(raw_cards[0], raw_cards[1]), (raw_cards[2], raw_cards[3]), (raw_cards[4], raw_cards[5])]

    stat_cards_html = "\n".join(
        f"""
        <div class="stat-card" data-stat-idx="{c_idx}">
          <div class="stat-val">{html.escape(val)}</div>
          <div class="stat-lbl">{html.escape(lbl)}</div>
        </div>
        """
        for c_idx, (val, lbl) in enumerate(norm_cards)
    )

    is_te = lang == "te"
    h1_size = ("56px" if is_te else "68px") if vertical else (("48px" if is_te else "58px") if square else ("52px" if is_te else "64px"))
    sub_size = ("28px" if is_te else "32px") if vertical else (("25px" if is_te else "28px") if square else ("26px" if is_te else "29px"))
    pad_y = "136px" if vertical else ("68px" if square else "62px")
    pad_x = "68px" if vertical else ("70px" if square else "96px")
    stat_cols = "1fr" if vertical else "repeat(3, 1fr)"
    step_label = f"BEAT {idx + 1} / {len(scenes)}"

    return f"""<!doctype html>
<html lang="{html.escape(lang)}">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={w}, height={h}" />
    <title>ONSFC {html.escape(track_id)} scene {idx + 1} ({aspect}, {html.escape(lang)})</title>
    <style>
      * {{ box-sizing: border-box; }}
      html, body {{
        margin: 0; padding: 0; width: {w}px; height: {h}px; overflow: hidden;
        background: #060b14; color: #f8fafc;
        font-family: "Nirmala UI", "Gautami", "Noto Sans Telugu", "Segoe UI", "Inter", system-ui, -apple-system, sans-serif;
      }}
      #root {{ position: relative; width: {w}px; height: {h}px; overflow: hidden; }}
      .bg-layer {{
        position: absolute; inset: 0;
        background:
          radial-gradient(circle at 82% 16%, {accent}33 0%, transparent 45%),
          radial-gradient(circle at 16% 84%, {accent2}29 0%, transparent 50%),
          linear-gradient(155deg, #050a12 0%, #0d182b 55%, #07111e 100%);
      }}
      .grid-overlay {{
        position: absolute; inset: 0;
        background-image:
          linear-gradient(rgba(255,255,255,0.035) 1px, transparent 1px),
          linear-gradient(90deg, rgba(255,255,255,0.035) 1px, transparent 1px);
        background-size: 64px 64px;
      }}
      .clip {{
        position: absolute; inset: 0;
        padding: {pad_y} {pad_x};
        display: flex; flex-direction: column; justify-content: space-between;
      }}
      .top-bar {{ display: flex; align-items: center; justify-content: space-between; gap: 16px; }}
      .brand {{ display: inline-flex; align-items: center; gap: 14px; font-size: {"26px" if square else "28px"}; font-weight: 800; letter-spacing: 0.06em; color: #fff; }}
      .brand-dot {{ width: 18px; height: 18px; border-radius: 50%; background: {accent}; box-shadow: 0 0 24px {accent}; }}
      .badge {{
        display: inline-block; padding: 12px 24px; border-radius: 999px;
        background: {accent}24; border: 2px solid {accent}99; color: {accent};
        font-size: {"24px" if vertical else "21px"}; font-weight: 800; letter-spacing: 0.06em; margin-bottom: 24px;
      }}
      h1 {{ margin: 0 0 22px 0; font-size: {h1_size}; line-height: 1.09; font-weight: 800; color: #fff; letter-spacing: -0.02em; }}
      .subhead {{ margin: 0; font-size: {sub_size}; line-height: 1.38; color: #cbd5e1; max-width: {"100%" if (vertical or square) else "86%"}; }}
      .stats-grid {{ display: grid; grid-template-columns: {stat_cols}; gap: {"20px" if vertical else "22px"}; margin: {"26px 0" if vertical else "18px 0"}; }}
      .stat-card {{
        background: rgba(15, 23, 42, 0.84); border: 1.5px solid rgba(255, 255, 255, 0.16);
        border-left: 6px solid {accent}; border-radius: 18px; padding: {"24px 28px" if vertical else "20px 24px"};
      }}
      .stat-val {{ font-size: {"46px" if vertical else ("38px" if square else "42px")}; font-weight: 800; color: #fff; line-height: 1.08; }}
      .stat-lbl {{ margin-top: 8px; font-size: {"24px" if vertical else "20px"}; font-weight: 600; color: {accent}; }}
      .cta-box {{
        background: linear-gradient(90deg, {accent}26 0%, rgba(15,23,42,0.94) 100%);
        border: 2px solid {accent}; border-radius: 20px; padding: {"26px 30px" if vertical else "20px 28px"};
        display: flex; flex-direction: {"column" if vertical else "row"};
        justify-content: space-between; align-items: {"flex-start" if vertical else "center"}; gap: 12px;
      }}
      .cta-title {{ font-size: {"26px" if vertical else "22px"}; font-weight: 700; color: #f8fafc; }}
      .cta-phone {{ font-size: {"38px" if vertical else "32px"}; font-weight: 800; color: {accent}; }}
      .cta-url {{ font-size: {"21px" if vertical else "19px"}; color: #94a3b8; margin-top: 4px; }}
      .progress-wrap {{ position: absolute; left: 0; right: 0; bottom: 0; height: 10px; background: rgba(255,255,255,0.08); }}
      .progress-fill {{ height: 100%; width: 0%; background: linear-gradient(90deg, {accent}, {accent2}); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-width="{w}" data-height="{h}" data-duration="{duration_sec}">
      <div class="bg-layer"></div>
      <div class="grid-overlay"></div>
      <section id="main-scene" class="clip" data-start="0" data-duration="{duration_sec}" data-track-index="1">
        <div class="top-bar" id="el-top">
          <div class="brand"><span class="brand-dot"></span>ONSFC AGRI SOLUTIONS</div>
          <div style="font-size:20px;color:#94a3b8;font-weight:700;">{hub_label}  |  {step_label}</div>
        </div>
        <div id="el-hero">
          <div class="badge">{kicker}</div>
          <h1>{headline}</h1>
          <p class="subhead">{subhead}</p>
        </div>
        <div class="stats-grid" id="el-stats">{stat_cards_html}</div>
        <div class="cta-box" id="el-cta">
          <div>
            <div class="cta-title">{cta_title}</div>
            <div class="cta-url">{PORTAL_DISPLAY}</div>
          </div>
          <div class="cta-phone">{wa_label}</div>
        </div>
      </section>
      <div class="progress-wrap"><div class="progress-fill" id="progress-fill"></div></div>
    </div>
    <script>
      const DURATION = {duration_sec};
      function clamp01(x) {{ return Math.max(0, Math.min(1, x)); }}
      function easeOut(x) {{ const c = clamp01(x); return 1 - Math.pow(1 - c, 3); }}
      function setAnim(el, prog, yOffset) {{
        if (!el) return;
        const e = easeOut(prog);
        el.style.opacity = String(e);
        el.style.transform = `translate3d(0, ${{(1 - e) * yOffset}}px, 0)`;
      }}
      function applyTime(t) {{
        const sec = Math.max(0, Math.min(DURATION, Number(t) || 0));
        setAnim(document.getElementById("el-top"), sec / 0.5, -20);
        setAnim(document.getElementById("el-hero"), (sec - 0.1) / 0.6, 36);
        document.querySelectorAll(".stat-card").forEach((card, idx) => {{
          setAnim(card, (sec - (0.6 + idx * 0.25)) / 0.55, 28);
        }});
        setAnim(document.getElementById("el-cta"), (sec - 1.4) / 0.55, 28);
        const pf = document.getElementById("progress-fill");
        if (pf) pf.style.width = `${{(sec / DURATION) * 100}}%`;
      }}
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = {{
        duration: () => DURATION,
        seek: (t) => applyTime(t),
        pause: () => {{}},
        progress: (p) => applyTime((Number(p) || 0) * DURATION),
      }};
      applyTime(DURATION);
    </script>
  </body>
</html>
"""


def find_ffmpeg() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    candidate = Path(r"C:\ffmpeg\bin\ffmpeg.exe")
    if candidate.exists():
        return str(candidate)
    raise FileNotFoundError("ffmpeg executable not found on PATH or C:\\ffmpeg\\bin\\ffmpeg.exe")


def build_ffmpeg_command(out_mp4: Path, fps: int = 24) -> List[str]:
    """Single-pipe image2pipe command (kept compatible with unit tests & single-frame renders)."""
    return [
        find_ffmpeg(),
        "-y",
        "-f", "image2pipe",
        "-vcodec", "png",
        "-framerate", str(fps),
        "-i", "-",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(out_mp4),
    ]


def select_scene_indices(total_available: int, n_scenes: int) -> List[int]:
    """Always preserve Scene 0 (hook) and final scene (CTA), selecting n_scenes cleanly."""
    if n_scenes <= 0 or total_available <= 0:
        return []
    if n_scenes >= total_available:
        return list(range(total_available))
    if n_scenes == 1:
        return [0]
    return list(range(n_scenes - 1)) + [total_available - 1]


def find_edge_tts() -> Optional[str]:
    """Locate zero-cost edge-tts CLI on PATH or active Python Scripts directory."""
    found = shutil.which("edge-tts")
    if found:
        return found
    py_dir = Path(sys.executable).resolve().parent
    for cand in (py_dir / "Scripts" / "edge-tts.exe", py_dir / "edge-tts.exe", py_dir / "edge-tts"):
        if cand.exists():
            return str(cand)
    return None


def _format_srt_ts(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000)))
    hrs, rem = divmod(ms_total, 3600000)
    mins, rem = divmod(rem, 60000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def build_srt_from_scenes(
    scenes: List[Dict[str, Any]],
    scene_indices: List[int],
    scene_dur: float,
    fade_dur: float,
) -> str:
    """Build synchronized .srt captions aligned to each visual scene beat."""
    blocks: List[str] = []
    step = max(1.0, scene_dur - fade_dur)
    total_dur = max(step, len(scene_indices) * scene_dur - max(0, len(scene_indices) - 1) * fade_dur)
    for pos, s_idx in enumerate(scene_indices):
        sc = scenes[s_idx]
        line = (sc.get("voice_script") or sc.get("title") or "").strip()
        start = pos * step
        end = min(total_dur, (pos + 1) * step if pos < len(scene_indices) - 1 else total_dur)
        blocks.append(f"{pos + 1}\n{_format_srt_ts(start)} --> {_format_srt_ts(end)}\n{line}\n")
    return "\n".join(blocks)


def synthesize_scene_voices(
    scenes: List[Dict[str, Any]],
    scene_indices: List[int],
    tmp_dir: Path,
    scene_dur: float,
    fade_dur: float,
    voice: str = "en-IN-PrabhatNeural",
    rate: str = "+6%",
) -> List[Tuple[Path, float]]:
    """Synthesize per-scene zero-cost Edge-TTS MP3s synced to visual beat start times."""
    tts_bin = find_edge_tts()
    if not tts_bin:
        return []
    step = scene_dur - fade_dur
    tracks: List[Tuple[Path, float]] = []
    for pos, s_idx in enumerate(scene_indices):
        sc = scenes[s_idx]
        spoken = (sc.get("voice_script") or sc.get("title") or "").strip()
        if not spoken:
            continue
        out_mp3 = tmp_dir / f"voice_{pos + 1}.mp3"
        try:
            proc = subprocess.run(
                [tts_bin, "--voice", voice, "--rate", rate, "--text", spoken, "--write-media", str(out_mp3)],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if proc.returncode == 0 and out_mp3.exists() and out_mp3.stat().st_size > 0:
                tracks.append((out_mp3, round(pos * step, 3)))
        except Exception:
            continue
    return tracks


def build_multiscene_ffmpeg_command(
    scene_pngs: List[Path],
    out_mp4: Path,
    width: int,
    height: int,
    scene_dur: float,
    fade_dur: float,
    fps: int = 24,
    voice_tracks: Optional[List[Tuple[Path, float]]] = None,
) -> List[str]:
    """Stitch N scene PNGs with smooth xfade transitions, moving progress bar, and optional Edge-TTS narration (-14 LUFS AAC)."""
    ffmpeg_bin = find_ffmpeg()
    n = len(scene_pngs)
    total_sec = round(n * scene_dur - (n - 1) * fade_dur, 3)

    cmd: List[str] = [ffmpeg_bin, "-y"]
    for png in scene_pngs:
        cmd.extend(["-loop", "1", "-t", f"{scene_dur:.3f}", "-i", str(png)])
    # Stereo base track guarantees exact length and valid AAC stream even during gaps/silence
    cmd.extend(["-f", "lavfi", "-t", f"{total_sec:.3f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100"])

    active_voices = [(Path(p), float(ts)) for p, ts in (voice_tracks or []) if Path(p).exists()]
    for mp3_path, _ in active_voices:
        cmd.extend(["-i", str(mp3_path)])

    transitions = ["smoothleft", "wipeup", "slideleft", "fadeblack", "smoothright"]
    filters: List[str] = [f"[{i}:v]fps={fps},format=yuv420p[v{i}]" for i in range(n)]

    prev = "v0"
    for idx in range(1, n):
        offset = round(idx * (scene_dur - fade_dur), 3)
        trans = transitions[(idx - 1) % len(transitions)]
        nxt = f"xf{idx}"
        filters.append(f"[{prev}][v{idx}]xfade=transition={trans}:duration={fade_dur:.3f}:offset={offset:.3f}[{nxt}]")
        prev = nxt

    # Continuous bottom emerald/amber progress bar advancing linearly over full video duration
    bar_h = 10
    bar_y = max(0, height - bar_h)
    filters.append(
        f"[{prev}]drawbox=x=0:y={bar_y}:w='max(1,iw*t/{total_sec:.3f})':h={bar_h}:color=0x22c55e@0.95:t=fill[vout]"
    )

    audio_map = f"{n}:a"
    if active_voices:
        filters.append(f"[{n}:a]aformat=sample_fmts=fltp:channel_layouts=stereo[vabase]")
        mix_labels = ["[vabase]"]
        step = max(1.0, scene_dur - fade_dur)
        for j, (_, start_sec) in enumerate(active_voices):
            in_idx = n + 1 + j
            beat_cap = round((step - 0.15) if j < len(active_voices) - 1 else max(3.0, total_sec - start_sec - 0.1), 3)
            delay_ms = max(0, int(round(start_sec * 1000)))
            filters.append(
                f"[{in_idx}:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,"
                f"atrim=0:{beat_cap:.3f},asetpts=PTS-STARTPTS,adelay={delay_ms}|{delay_ms}[va{j}]"
            )
            mix_labels.append(f"[va{j}]")
        filters.append(
            f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0,"
            f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[aout]"
        )
        audio_map = "[aout]"

    cmd.extend([
        "-filter_complex", ";".join(filters),
        "-map", "[vout]",
        "-map", audio_map,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        "-movflags", "+faststart",
        str(out_mp4),
    ])
    return cmd


def render_multiscene_cut(
    track_id: str,
    aspect: str,
    cut: str,
    vid_dir: Path,
    src_dir: Path,
    fps: int = 24,
    voice: Optional[str] = None,
    rate: Optional[str] = None,
    use_voice: bool = True,
    lang: str = "en",
) -> Dict[str, Any]:
    """Snapshot HyperFrames scenes in Chromium and assemble fast voiced multi-scene MP4 + SRT via FFmpeg."""
    from playwright.sync_api import sync_playwright

    prof = CUT_PROFILES[cut]
    n_scenes = int(prof["scenes"])
    scene_dur = prof["scene_dur"]
    fade_dur = prof["fade_dur"]
    total_sec = prof["total_sec"]
    w, h = ASPECTS[aspect]

    lcfg = LANG_CONFIG.get(lang, LANG_CONFIG["en"])
    use_tts_voice = voice or lcfg["voice"]
    use_tts_rate = rate or lcfg["rate"]
    lang_suffix = "" if lang == "en" else f"_{lang}"

    scenes = resolve_track_spec(track_id, lang=lang)["scenes"]
    scene_indices = select_scene_indices(len(scenes), n_scenes)

    vid_dir.mkdir(parents=True, exist_ok=True)
    comp_dir = src_dir / f"{track_id}{lang_suffix}_{aspect}_{cut}"
    comp_dir.mkdir(parents=True, exist_ok=True)
    stem = f"onsfc_{track_id}{lang_suffix}_{aspect}_{cut}_{int(total_sec)}s"
    out_mp4 = vid_dir / f"{stem}.mp4"
    out_srt = vid_dir / f"{stem}.srt"
    out_srt.write_text(build_srt_from_scenes(scenes, scene_indices, scene_dur, fade_dur), encoding="utf-8")

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        scene_pngs: List[Path] = []
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
                for pos, s_idx in enumerate(scene_indices):
                    html_file = comp_dir / f"scene_{pos + 1}.html"
                    html_file.write_text(
                        build_hyperframes_html(track_id, aspect, duration_sec=total_sec, scene_index=s_idx, lang=lang),
                        encoding="utf-8",
                    )
                    page.goto(html_file.resolve().as_uri(), wait_until="load")
                    page.evaluate("(sec) => window.__timelines['main'].seek(sec)", total_sec)
                    png_path = tmp_dir / f"scene_{pos + 1}.png"
                    page.screenshot(path=str(png_path), type="png")
                    scene_pngs.append(png_path)
            finally:
                browser.close()

        voice_tracks: List[Tuple[Path, float]] = []
        if use_voice:
            voice_tracks = synthesize_scene_voices(
                scenes, scene_indices, tmp_dir, scene_dur, fade_dur, voice=use_tts_voice, rate=use_tts_rate
            )

        cmd = build_multiscene_ffmpeg_command(
            scene_pngs, out_mp4, w, h, scene_dur, fade_dur, fps=fps, voice_tracks=voice_tracks
        )
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
        if proc.returncode != 0:
            raise RuntimeError(f"FFmpeg failed ({proc.returncode}): {proc.stderr[-500:]}")

    return {
        "track_id": track_id,
        "lang": lang,
        "aspect": aspect,
        "cut": cut,
        "duration_sec": total_sec,
        "resolution": f"{w}x{h}",
        "scenes": len(scene_indices),
        "voiced_beats": len(voice_tracks),
        "voice": use_tts_voice if voice_tracks else "silent",
        "mp4_path": str(out_mp4),
        "srt_path": str(out_srt),
        "size_bytes": out_mp4.stat().st_size,
    }


def render_ad_poster(track_id: str, vid_dir: Path, src_dir: Path, lang: str = "en") -> Dict[str, Any]:
    """Render 1080x1080 Meta & LinkedIn ad card PNG cleanly from HyperFrames scene."""
    from playwright.sync_api import sync_playwright

    lang_suffix = "" if lang == "en" else f"_{lang}"
    vid_dir.mkdir(parents=True, exist_ok=True)
    comp_dir = src_dir / f"{track_id}{lang_suffix}_1x1_poster"
    comp_dir.mkdir(parents=True, exist_ok=True)
    html_file = comp_dir / "index.html"
    # duration_sec=5.0 ensures all 3 stat cards and bottom CTA (threshold >= 1.95s) render at full opacity
    html_file.write_text(build_hyperframes_html(track_id, "1x1", duration_sec=5.0, scene_index=2, lang=lang), encoding="utf-8")
    out_png = vid_dir / f"onsfc_{track_id}{lang_suffix}_1080x1080_ad.png"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 1080, "height": 1080}, device_scale_factor=1)
            page.goto(html_file.resolve().as_uri(), wait_until="load")
            page.evaluate("() => window.__timelines['main'].seek(5.0)")
            page.screenshot(path=str(out_png), type="png")
        finally:
            browser.close()

    return {"track_id": track_id, "lang": lang, "png_path": str(out_png), "size_bytes": out_png.stat().st_size}


def main() -> int:
    parser = argparse.ArgumentParser(description="ONSFC HyperFrames + FFmpeg Zero-Cost Multi-Scene Video Renderer")
    parser.add_argument("--track", choices=sorted(VIDEO_SPECS.keys()), default="")
    parser.add_argument("--all-tracks", action="store_true", help="Build all 3 division videos")
    parser.add_argument("--lang", choices=sorted(LANG_CONFIG.keys()), default="en", help="Language profile (en=English, te=Telugu)")
    parser.add_argument("--aspect", choices=["9x16", "16x9", "both"], default="9x16")
    parser.add_argument("--cut", choices=["short", "long", "both"], default="both", help="short=45s (<60s), long=68s (>60s)")
    parser.add_argument("--with-posters", action="store_true", help="Also render 1080x1080 Meta/LinkedIn ad PNG cards")
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--voice", default="", help="Override Edge-TTS voice (defaults per --lang: en-IN-PrabhatNeural / te-IN-MohanNeural)")
    parser.add_argument("--rate", default="", help="Override Edge-TTS speech rate adjustment")
    parser.add_argument("--no-voice", action="store_true", help="Render silent stereo AAC instead of Edge-TTS narration")
    parser.add_argument("--html-only", action="store_true", help="Only generate HyperFrames HTML compositions")
    args = parser.parse_args()

    ist_tz = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    today_str = datetime.datetime.now(ist_tz).date().isoformat()
    tracks = list(VIDEO_SPECS.keys()) if args.all_tracks else ([args.track] if args.track else ["div1_staples"])
    aspects = ["9x16", "16x9"] if args.aspect == "both" else [args.aspect]
    cuts = ["short", "long"] if args.cut == "both" else [args.cut]

    day_dir = SOCIAL_DIR / today_str
    src_dir = day_dir / "video_src"
    vid_dir = day_dir / "videos"
    lang_suffix = "" if args.lang == "en" else f"_{args.lang}"

    rendered_videos: List[Dict[str, Any]] = []
    rendered_posters: List[Dict[str, Any]] = []

    for tid in tracks:
        if args.with_posters and not args.html_only:
            rendered_posters.append(render_ad_poster(tid, vid_dir, src_dir, lang=args.lang))
        for cut in cuts:
            prof = CUT_PROFILES[cut]
            for asp in aspects:
                if args.html_only:
                    comp_dir = src_dir / f"{tid}{lang_suffix}_{asp}_{cut}"
                    comp_dir.mkdir(parents=True, exist_ok=True)
                    h_path = comp_dir / "scene_1.html"
                    h_path.write_text(
                        build_hyperframes_html(tid, asp, duration_sec=prof["total_sec"], scene_index=0, lang=args.lang),
                        encoding="utf-8",
                    )
                    rendered_videos.append({"track_id": tid, "lang": args.lang, "aspect": asp, "cut": cut, "html": str(h_path)})
                else:
                    rendered_videos.append(
                        render_multiscene_cut(
                            tid,
                            asp,
                            cut,
                            vid_dir,
                            src_dir,
                            fps=args.fps,
                            voice=args.voice or None,
                            rate=args.rate or None,
                            use_voice=not args.no_voice,
                            lang=args.lang,
                        )
                    )

    print(json.dumps({"date_ist": today_str, "videos": rendered_videos, "posters": rendered_posters}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
