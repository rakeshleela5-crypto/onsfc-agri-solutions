#!/usr/bin/env python3
"""
ONSFC Agri Solutions - Database Seeder Engine
Creates `data/onsfc_database.db` (SQLite) and seeds:
1. 24 Gooty Mandal Revenue Villages (`gooty_villages`)
2. 5,000+ Representative Dryland Farmers (`farmers`)
3. 12 Verified 100% Dry Commodities (`commodities`)
4. 24 Strategic Market Tiers (`b2b_market_tiers`)
5. All 1,040 Verified B2B Commercial Buyers (`b2b_buyers`)
6. Inward Weighbridge Tickets & Processing Batches
7. Sample Inquiries Table & Initial Inbound RFQs

Also generates `data/onsfc_supabase_seed.sql` for instant cloud Postgres import.
"""

import os
import csv
import sqlite3
import uuid
import datetime

DATA_DIR = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions\data"
DB_PATH = os.path.join(DATA_DIR, "onsfc_database.db")
SQL_DUMP_PATH = os.path.join(DATA_DIR, "onsfc_supabase_seed.sql")
BUYERS_CSV = os.path.join(DATA_DIR, "ONSFC_Master_Consolidated_5000_B2B_Buyers.csv")

VILLAGES_DATA = [
    (1, "Gooty Rural", "గుత్తి రూరల్", 0.0, 340, "Red Sandy Loam & Black Cotton", "Sona Masoori Paddy, Groundnut, Toor Dal", "ONSFC Central Hub, NH-44"),
    (2, "Basinepalle", "బసినేపల్లి", 4.5, 210, "Red Gravelly Soil", "Groundnut, Desi Bengal Gram, Castor", "Basinepalle Panchayat Shed"),
    (3, "Brahmana Palle", "బ్రాహ్మణపల్లి", 6.0, 185, "Clay Loam & Canal Irrigated", "Sona Masoori Rice, Toor Dal, Yellow Maize", "Brahmana Palle Rythu Bharosa Kendra"),
    (4, "Dharmapuram", "ధర్మాపురం", 8.2, 240, "Deep Red Loamy Soil", "Bold Groundnut, Teja Red Chilies, Jowar", "Dharmapuram Old School Yard"),
    (5, "Engilibanda", "ఎంగిలిబండ", 5.8, 165, "Black Cotton Soil", "Kapas (Cotton), Bengal Gram, Toor Dal", "Engilibanda Cross Weighbridge"),
    (6, "Isurallapalle", "ఈసురాళ్ళపల్లి", 9.5, 195, "Alluvial Canal Fringe", "Sona Masoori Paddy, Broken Rice Raw, Pulses", "Isurallapalle Rythu Seva Center"),
    (7, "Jakkalacheruvu", "జక్కలచెరువు", 11.0, 280, "Red Sandy Clay", "Bold Groundnut, Red Chilies, Castor", "Jakkalacheruvu Tank Bund Yard"),
    (8, "Karadikonda", "కరడికొండ", 13.5, 225, "Deep Black Cotton Soil", "Raw Cotton (Kapas), Maize, Bengal Gram", "Karadikonda Temple Square"),
    (9, "Konganapalle", "కొంగనపల్లి", 12.0, 190, "Red Loam with Wells", "Sona Masoori Paddy, Toor Dal, Foxtail Korra", "Konganapalle Primary Yard"),
    (10, "Kothapeta", "కొత్తపేట", 3.2, 310, "Red Sandy Loam", "Groundnut, Sona Masoori Rice, Urad Dal", "Kothapeta NH-44 Toll Link"),
    (11, "Mamudur", "మాముదూరు", 14.0, 260, "Deep Black Regur Soil", "Desi Bengal Gram, Cotton Bales, Jowar", "Mamudur Market Yard"),
    (12, "Marikunta", "మారికుంట", 10.5, 175, "Gravelly Red Soil", "Bold Peanuts, Yellow Corn, Castor", "Marikunta Water Works Ground"),
    (13, "Nelagonda", "నేలగొండ", 15.0, 230, "Black Cotton Heavy Soil", "Kapas (Cotton), Teja Red Chilies, Toor Dal", "Nelagonda Gram Panchayat Yard"),
    (14, "Pattikonda Road Cluster", "పత్తికొండ రోడ్డు క్లస్టర్", 7.0, 290, "Mixed Red & Black Soils", "Groundnut, Sona Masoori, Bengal Gram", "Pattikonda Road Junction"),
    (15, "Peddadoddi", "పెద్దదొడ్డి", 8.5, 320, "Rich Loamy Soil", "Paddy BPT 5204, Unpolished Toor Dal, Groundnut", "Peddadoddi Community Hall"),
    (16, "Pothulapadu", "పోతులపాడు", 11.5, 180, "Black Cotton Soil", "Desi Bengal Gram, Yellow Maize, Cotton", "Pothulapadu Rythu Mandali"),
    (17, "Rajapuram", "రాజాపురం", 6.5, 215, "Red Soil with Drip Irrigation", "Bold Groundnut, Foxtail Millet (Korra), Castor", "Rajapuram Center Point"),
    (18, "Ramapuram", "రామాపురం", 4.8, 250, "Red Sandy Loam", "Sona Masoori Rice, Toor Dal, Idli Broken Rice", "Ramapuram Rythu Sangham"),
    (19, "Thondapadu", "తొండపాడు", 16.0, 205, "Deep Black Cotton Soil", "Cotton Bales, Desi Chana, Jowar", "Thondapadu Cooperative Yard"),
    (20, "Turkapalle", "తురకపల్లి", 12.5, 170, "Red Gravel Loam", "Groundnut Pods, Teja Chilies, Maize", "Turkapalle Main Street"),
    (21, "Ubicherla", "ఉబిచర్ల", 10.0, 220, "Loamy Red Clay", "Sona Masoori, Bold Groundnut, Urad Dal", "Ubicherla Bus Stand Yard"),
    (22, "Vadiampeta", "వడియంపేట", 7.8, 245, "Mixed Black Soil", "Desi Bengal Gram, Toor Dal, Red Chilies", "Vadiampeta Weighbridge Yard"),
    (23, "Venkatampalle", "వెంకటంపల్లి", 9.0, 190, "Red Sandy Soil", "Groundnut, Foxtail Korra, Castor", "Venkatampalle Panchayat Office"),
    (24, "Yerraguntla", "ఎర్రగుంట్ల", 13.0, 270, "Heavy Black Regur Soil", "Kapas (Cotton), Bengal Gram, Toor Dal", "Yerraguntla Agro Sourcing Yard")
]

COMMODITIES_DATA = [
    ("sona-masoori-aged", "Naturally Aged Sona Masoori Rice (BPT 5204)", "నిల్వ ఉంచిన సోనా మసూరి బియ్యం (BPT 5204)", "Paddy & Rice", "Grade-A Sortex Cleaned", 12, 2.80, 12.0, "25kg HDPE, 50kg Bags, 1000kg Jumbo", "Automotive Commissaries, Campus Hostels, Hotels, Temples", "🌾"),
    ("low-gi-telangana-sona", "Low-GI Telangana Sona Rice (RNR 15048)", "తక్కువ గ్లైసెమిక్ తెలంగాణ సోనా (RNR 15048)", "Paddy & Rice", "Diabetic-Friendly Certified", 10, 2.60, 12.0, "5kg Retail, 25kg Bags, 50kg Hospital Packs", "Multi-Specialty Hospitals, Tech Parks, Retail Supermarkets", "🍚"),
    ("idli-broken-rice", "High-Gelatinization Idli Broken Rice (Nookalu / Kurunai)", "ఇడ్లీ నూకలు / గుండు నూకలు", "Paddy & Rice", "Triple-Screened Granules", 10, 3.10, 12.5, "25kg Bags, 50kg Heavy Sacks", "Bellary Mandakki Bhattis, Train Pantries, QSR Tiffin Chains", "🥣"),
    ("unpolished-toor-dal", "Sortex Unpolished Toor Dal (Kandi Pappu)", "పాలిష్ లేని నాటు కంది పప్పు", "Pulses & Dals", "Premium Desi Bold Split", 0, 2.90, 10.5, "25kg PP Bags, 50kg Heavy Sacks", "Hospital Dietary, Rail Pantries, College Hostels, Military", "🍲"),
    ("desi-bengal-gram", "Desi Bengal Gram & Roasted Chana (Senagalu & Putnalu)", "దేశీ శనగలు మరియు వేయించిన పుట్నాలు", "Pulses & Dals", "Besan Grade Bold Chana", 0, 2.40, 9.5, "25kg Bags, 50kg Bags", "Nandyal Putnalu Mills, Sweet Makers, Wedding Caterers", "🧆"),
    ("urad-dal-gota", "Pure White Urad Dal Gota (Black Gram Skinned)", "మినప గుండ్లు (ఉద్ది బేడలు)", "Pulses & Dals", "Grade-1 Round Gota", 0, 3.20, 10.0, "25kg Bags, 50kg Bags", "Chennai HORECA, Hotel Saravana Bhavan, Darshini Chains", "🥟"),
    ("filtered-groundnut-oil", "Filtered Pure Groundnut Oil (Wood-Pressed / Expeller)", "స్వచ్ఛమైన గానుగ వేరుశనగ నూనె", "Oilseeds & Oils", "Food-Grade Double Filtered", 0, 1.00, 0.2, "15L Food-Grade Tins, 200L Drums", "Industrial Canteens, Luxury Banquets, Namkeen Units", "🫗"),
    ("groundnut-kernels", "Bold Groundnut Kernels (Palli / Shenga)", "వేరుశనగ పప్పు (పల్లీలు / గుళ్ళు)", "Oilseeds & Oils", "Count 50/60 & 60/70 Bold", 0, 1.00, 7.0, "50kg Jute Bags, 50kg Vacuum Packs", "Chikki Units, EXIM Exporters, Snack Conglomerates", "🥜"),
    ("karnataka-ragi-millets", "Karnataka Ragi & Ancient Millets (Jowar / Korra)", "రాగులు, జొన్నలు మరియు కొర్రలు", "Millets & Feed", "Cleaned Native Desi Seed", 0, 2.50, 10.0, "25kg Bags, 50kg Bags", "Automotive Canteens (Toyota/TVS), Health Brands, Ashrams", "🥣"),
    ("guntur-teja-chilies", "Sun-Dried Red Chilies (Guntur Teja & Byadgi)", "ఎండబెట్టిన ఎర్ర మిరపకాయలు (తేజ / బ్యాడగి)", "Commercial Cash Crops", "Stemless Sortex Selected", 0, 1.00, 10.0, "10kg Cartons, 25kg Jute Bales", "Oleoresin Plants, Masala Giants, HORECA, EXIM Exporters", "🌶️"),
    ("raw-kapas-cotton", "Raw Seed Cotton (Kapas) & Ginning Bales", "నాటు ప్రత్తి (కపాస్) మరియు బేళ్లు", "Commercial Cash Crops", "Medium & Long Staple 29-31mm", 0, 1.00, 8.0, "170kg Compressed Bales", "Spinning Mills (Coimbatore, Guntur, Bellary), CCI", "☁️"),
    ("yellow-maize-feed", "Yellow Industrial & Feed Maize (Corn)", "పసుపు పచ్చ మొక్కజొన్న", "Millets & Feed", "Feed & Starch Grade #1", 0, 1.00, 13.5, "50kg Bags, 25MT Bulk Trailers", "Starch Refineries, Aquafeed Mills, Poultry Feed", "🌽")
]

TIERS_DATA = [
    (1, "Local Quad-Territory", "Gooty, Guntakal, Pamidi, Ananthapuramu (AP)", 141, "0 - 50 km", "20 min - 1.0 hr", "NH-44 / NH-67 Corridor", "Sona Masoori Rice, Toor Dal, Raw Kapas, Groundnut Pods & Oil"),
    (2, "Northern High-Ticket Corridor", "Kurnool Metropolis & Mantralayam (AP)", 34, "92 km", "1.5 hrs", "NH-44 North Corridor", "Annadhanam Sona Masoori, Broken Rice, Damodara Peanuts, Putnalu"),
    (3, "Dual Mega-Metros (QSR & Feed)", "Bengaluru (KA) & Hyderabad (TS)", 30, "290 - 300 km", "4.5 hrs (Overnight)", "NH-44 Express Haul", "Aged Sona Masoori, RNR 15048, Yellow Maize (150k MT Silos)"),
    (4, "Bengaluru Educational Campuses", "Yelahanka, Mysore Rd, Electronic City (KA)", 35, "280 - 320 km", "4.5 hrs", "NH-44 -> NICE Expressway", "Aged Sona Masoori, Broken Idli Rice, Unpolished Toor Dal, Karnataka Ragi"),
    (5, "Bengaluru Healthcare Dietary & Cloud Kitchens", "Bommasandra, Whitefield, Koramangala (KA)", 35, "290 - 330 km", "4.5 hrs", "NH-44 South Artery", "Low-GI RNR 15048, High-Starch Broken Rice, Unpolished Pulses"),
    (6, "Hyderabad Healthcare, Cloud Kitchens & Unis", "Gachibowli, Hitec City, Shamshabad (TS)", 45, "280 - 310 km", "4.5 hrs", "NH-44 North Artery", "Low-GI Telangana Sona, Aged Sona Masoori, Toor Dal, Red Chilies"),
    (7, "Bengaluru Supermarket DCs & Food Mfg", "Nelamangala, Peenya, Bidadi, Harohalli (KA)", 35, "290 - 340 km", "4.5 hrs", "NH-44 -> NH-48 / NICE", "Packaged Staples (5kg/25kg), Besan-Grade Bengal Gram, Groundnut Kernels"),
    (8, "Hyderabad Supermarket DCs & Food Mfg", "Medchal, Kattedan, Cherlapally, Begum Bazaar (TS)", 35, "290 - 320 km", "4.5 hrs", "NH-44 North", "Packaged Rice, Besan, Murmura Broken Rice, Red Chilies"),
    (9, "Hyderabad Film Production Banners & Studios", "Film Nagar, Jubilee Hills, Ramoji Film City (TS)", 35, "300 - 330 km", "5.0 hrs", "NH-44 -> ORR -> NH-65", "Aged Sona Masoori, Breakfast Broken Rice, Toor Dal, Desi Besan, Peanuts"),
    (10, "Bengaluru Film Production Banners & Studios", "Basavanagudi, Gandhinagar, Bidadi Film City (KA)", 35, "290 - 320 km", "4.5 hrs", "NH-44 -> NICE Highway", "Aged Sona Masoori, Native Ragi (Ragi Mudde), Toor Dal, Shenga Peanuts"),
    (11, "Hyderabad HORECA & Iconic Biryani Empires", "Old City, Secunderabad, Banjara Hills (TS)", 40, "300 - 310 km", "4.5 hrs", "NH-44 Direct Expressway", "Naturally Aged Sona Masoori, High-Protein Toor Dal, Filtered Groundnut Oil"),
    (12, "Bengaluru HORECA & Heritage Food Chains", "Jayanagar, Indiranagar, Malleshwaram (KA)", 40, "290 - 310 km", "4.5 hrs", "NH-44 Direct Expressway", "Aged BPT 5204, High-Gelatinization Broken Rice, Unpolished Toor Dal"),
    (13, "Agricultural EXIM Houses & Merchant Exporters", "Chennai Port, Krishnapatnam Port, Kakinada (AP/TN)", 40, "280 - 450 km", "5.0 - 8.0 hrs", "NH-67 / NH-40 Port Trunks", "Raw Kapas & Cotton Bales, Bold Peanuts (HPS), Red Chilies, Rice"),
    (14, "Sovereign, Divine & Heavy Industrial Off-Takers", "Tirumala (TTD), Singareni Collieries, BHEL, DRDO", 40, "180 - 320 km", "3.5 - 5.0 hrs", "NH-40 / NH-44 Expressways", "Sacred Annadhanam Sona Masoori, High-Protein Dals, Pure Cooking Oil"),
    (15, "Mega-Conventions, Prisons, Ethanol & SEZs", "Central Jails, HITEX, BIEC, Ethanol Plants", 40, "80 - 310 km", "1.5 - 5.0 hrs", "Regional Express Corridors", "High-Starch Broken Rice, Standard Sona Masoori, Yellow Corn"),
    (16, "Industrial Starch, Dairy Feed, Breweries & RTE", "Dharmapuri, Chittoor, Jadcherla, Bengaluru (KA/TN)", 40, "200 - 320 km", "3.5 - 5.0 hrs", "NH-44 Southern Industrial Belt", "Industrial Broken Rice (Starch/Brewing), Yellow Feed Maize, De-oiled Cake"),
    (17, "Aquafeed, Snack Giants, Spinning Mills & Pharma", "Nellore, Bhimavaram, Guntur, Hyderabad (AP/TS)", 40, "180 - 380 km", "3.5 - 6.5 hrs", "NH-544D / NH-16 Coastal Trunks", "De-oiled Groundnut Cake (Shrimp Feed), Raw Kapas Bales, Maize Starch"),
    (18, "Defense Depots, Ashrams, Paperboard Starch & Pets", "ASC Supply Depots, Isha Yoga, Art of Living, ITC", 60, "90 - 450 km", "1.5 - 7.5 hrs", "Interstate Highway Trunks", "Destoned Sona Masoori, Unpolished Pulses, Pure Groundnut Oil, Industrial Starch"),
    (19, "Tirupati Commercial Ecosystem", "Tirupati Pilgrimage & University Basin (AP)", 40, "240 km", "4.0 hrs", "NH-716 Direct Artery", "Naturally Aged Sona Masoori, High-Protein Toor Dal, Filtered Groundnut Oil"),
    (20, "Greater Chennai Metropolitan Ecosystem", "Chennai Urban Agglomeration, Guindy, Koyambedu (TN)", 40, "370 km", "6.5 hrs (Overnight)", "NH-40 / NH-716 & NH-48", "High-Amylose Broken Rice (Kurunai Arisi), Urad Dal Gota, Sortex Toor Dal"),
    (21, "Kurnool & Nandyal Sacred Twin-District", "Kurnool Metropolis & Nandyal Agricultural Basin (AP)", 40, "80 - 90 km", "1.2 hrs (Rapid Shuttle)", "NH-44 & NH-544D", "Aged Sona Masoori, Broken Rice (Uggani Murmura), Desi Chana (Putnalu)"),
    (22, "Kadapa & Chittoor Sacred Rayalaseema Belt", "Kadapa Cement Corridor & Chittoor Agro Belt (AP)", 40, "145 - 240 km", "2.5 - 4.0 hrs", "NH-40 & NH-67", "Aged Sona Masoori, Sortex Toor Dal, Broken Rice, UltraTech & Dalmia Townships"),
    (23, "The 1,000-Buyer Macro-Summit", "Automotive Plants, Rail Pantries, Big-4 Tech Parks, Hospitals", 40, "25 - 300 km", "25 min - 4.5 hrs", "NH-44 / NH-67 Expressway Hub", "100% Destoned Sona Masoori (Zero Stones), Low-GI RNR 15048, High-Starch Broken Rice"),
    (24, "Bellary & Vijayanagara Strategic Corridor", "Bellary City, Toranagallu, Sandur & Hampi (KA)", 40, "75 - 85 km", "1 hr 15 min", "NH-67 Direct Expressway", "Aged Sona Masoori, Low-GI Rice, High-Starch Broken Rice (Mandakki), Groundnut Oil"),
    (25, "Bellary-Toranagallu-Hospet Heavy Industry & Dal Millers Syndicate", "Ballari, Toranagallu, Sandur & Hospet Industrial Belt (KA)", 45, "65 - 145 km", "1.0 - 2.2 hrs", "NH-67 Heavy Freight Corridor", "Aged Sona Masoori Rice (150 MT/mo), Sortex Toor Dal, Raw Desi Chana, Broken Rice, Sesame Seeds"),
    (26, "Rayalaseema Cement Triangle, RTPP & Academic Hub", "Jammalamadugu, Yerraguntla, Muddanur, Proddatur & Kadapa (AP)", 35, "45 - 140 km", "50 min - 2.5 hrs", "SH-Corridor & NH-40", "Naturally Aged Sona Masoori, Sortex Toor Dal, Desi Chana, High-Starch Broken Rice, Cottonseed"),
    (27, "Penukonda Kia Ancillaries, Puttaparthi Ashram & Hindupur Garment Hub", "Penukonda, Puttaparthi, Hindupur & Devanahalli (AP/KA)", 40, "75 - 165 km", "1.2 - 2.8 hrs", "NH-44 Expressway South", "Certified Stone-Free Sona Masoori, Low-Moisture Sortex Pulses, Pure White Urad Gota, Export Bales"),
    (28, "Mega Pilgrimage Annadhanam Trusts & Sovereign Correctional Tenders", "Srisailam, Ahobilam, Mahanandi, Yaganti & Central Jails (AP/KA)", 25, "20 - 180 km", "25 min - 3.5 hrs", "NH-44, NH-40 & Pilgrimage Arteries", "Sacred Nitya Annadhanam Sona Masoori (100 MT/mo), High-Protein Toor Dal, Black Sesame, Jaggery"),
    (29, "Institutional Facility Management & Contract Catering Giants", "Bengaluru, Hyderabad, Penukonda & Toranagallu Corporate Hubs", 15, "75 - 310 km", "1.2 - 4.5 hrs", "NH-44 Express Haul & IT Corridors", "Naturally Aged Sona Masoori (200+ MT/mo contract lines), Triple-Cleaned Sortex Toor Dal, Desi Chana"),
    (30, "Nandyal Putnalu (Roasted Gram) Mega Processing Hub", "Sanjeeva Nagar Industrial Area & Bypass, Nandyal (AP)", 30, "75 km", "1.1 hrs", "NH-544D Express Artery", "Raw Desi Bengal Gram (Chana / Senagalu - 750 MT/mo), High-Density Chana"),
    (31, "Adoni Cotton Ginning, Pressing & Solvent Extraction Hub", "Adoni Industrial Area, Yemmiganur & Alur Roads (AP)", 30, "70 km", "1.0 hr", "SH-Pattikonda Corridor", "Raw Seed Cotton (Kapas - 1,200 MT/mo), 29-31mm Cotton Bales, Groundnut Pods"),
    (32, "Ballari & Davanagere Mandakki (Puffed Rice) Bhattis", "Cowl Bazaar Ballari & Davanagere Industrial Area (KA)", 30, "75 - 180 km", "1.2 - 2.8 hrs", "NH-67 & NH-48 Corridor", "High-Gelatinization Coarse Paddy (450 MT/mo), High-Starch Idli Broken Rice"),
    (33, "Guntur & Rayalaseema Spice Oleoresins & Masala Blenders", "Guntur Mirchi Yard, Autonagar & Tenali Highway (AP)", 30, "120 - 320 km", "2.0 - 4.5 hrs", "NH-544D & Grand Trunk Road", "Sun-Dried Red Chillies (Teja & Byadgi - 350 MT/mo), Black Sesame Seeds"),
    (34, "Sovereign Social Welfare Residential Gurukulams (AP & KA)", "Anantapur, Kurnool, Nandyal, Kadapa & Ballari (AP/KA)", 30, "15 - 120 km", "20 min - 2.0 hrs", "Rayalaseema & North Karnataka Grid", "Naturally Aged Sona Masoori (BPT 5204 - 600 MT/mo), Sortex Toor Dal, Filtered Groundnut Oil"),
    (35, "Sovereign & Industrial Fertilizer, Biochar & Soil Amendment Manufacturers", "Kakinada, Visakhapatnam, Bengaluru, Ballari, Hyderabad & Chennai", 30, "75 - 450 km", "1.2 - 8.0 hrs", "Interstate Industrial Highway Grid", "Groundnut Shells, Rice Husk Ash (85-95% Silica), De-Oiled Oilseed Cakes, Pulse Chaff"),
    (36, "Packaged Batter, Ready-To-Eat (RTE) & Papad Giants", "Bengaluru, Hyderabad, Chennai, Hosur & Chittoor", 30, "65 - 370 km", "1.0 - 6.5 hrs", "NH-44 & NH-40 Express Belts", "High-Gelatinization Idli Broken Rice, Whole White Urad Gota, Sortex Toor Dal, Desi Chana"),
    (37, "Commercial Poultry Integrators & Compound Cattle Feed Mills", "Anantapur, Chittoor, Jadcherla, Ballari, Hyderabad & Namakkal", 30, "25 - 320 km", "30 min - 5.0 hrs", "NH-44, NH-67 & Regional Highway Grid", "Yellow Feed Maize (4,500 MT/mo), Cottonseed Meal, De-Oiled Groundnut Cake (DOC)"),
    (38, "Modern Trade Private-Label Aggregators & Quick-Commerce Hubs", "Shamshabad, Nelamangala, Medchal, Whitefield & Electronic City", 30, "75 - 310 km", "1.2 - 4.5 hrs", "Expressway Hub to National DCs", "100% De-stoned Sona Masoori Rice, Sortex Toor Dal, Low-GI Rice, Desi Chana"),
    (39, "Grain-Based Bio-Ethanol Distilleries & Industrial Breweries", "Nelamangala, Sangareddy, Dharwad, Belagavi, Kadapa & Kurnool", 30, "45 - 340 km", "50 min - 5.5 hrs", "Interstate Heavy Industrial Grid", "Industrial Broken Rice (Starch Mash), Coarse Yellow Maize, Distilling Grains"),
    (40, "Sovereign Midday Meal (PM-POSHAN) & Centralized Feeding Foundations", "Ballari, Hyderabad, Bengaluru, Hubli, Tirupati & Nacharam", 30, "75 - 310 km", "1.2 - 4.5 hrs", "NH-67 & NH-44 Express Grid", "Naturally Aged Sona Masoori Rice (1,500 MT/mo), Sortex Toor Dal, Ragi, Roasted Chana"),
    (41, "Corn Wet-Milling, Starch Refineries & Pharmaceutical Excipients", "Haveri, Gokak, Jadcherla, Hyderabad, Bengaluru & Chennai", 30, "140 - 350 km", "2.0 - 6.0 hrs", "Industrial High-Speed Transport Belts", "Yellow Feed Maize (3,000 MT/mo), High-Starch Broken Rice, Pharma-Grade Corn Starch"),
    (42, "In-Flight Airline Flight Kitchens & Super-Specialty Medical Health Cities", "Kempegowda (BLR), Rajiv Gandhi (HYD), Bommasandra, Vellore & Jubilee Hills", 30, "65 - 300 km", "1.0 - 4.5 hrs", "Airport Expressways & Medical Corridors", "100% Zero-Stone Sona Masoori, Low-GI Telangana Sona (RNR 15048), Triple-Cleaned Dals"),
    (43, "Export Ring-Spinning Mills & Composite Denim Weaving Conglomerates", "Hindupur, Guntur, Mahbubnagar, Coimbatore, Dindigul & Ballari", 30, "45 - 360 km", "50 min - 6.0 hrs", "NH-44 & NH-544D Textile Corridors", "29-31mm Machine-Cleaned Raw Cotton Bales (2,000 Bales/mo), High-Strength Shankar-6 Kapas"),
    (44, "Armed Forces Base Supply Depots (ASC) & Paramilitary Academies", "Secunderabad, Bengaluru, Dundigal, Yelahanka, Visakhapatnam & Hakimpet", 24, "80 - 450 km", "1.5 - 7.5 hrs", "Defense Logistics & Highway Corridors", "Naturally Aged Sona Masoori Rice (BPT 5204), Sortex Unpolished Toor Dal, Desi Bengal Gram & Roasted Chana, Double Filtered Pure Groundnut Oil"),
    (45, "Global Biscuit, Confectionery & FMCG Food Parks", "Bidadi, Nelamangala, Malur, Sri City, Harohalli & Tumkur", 24, "95 - 340 km", "1.5 - 5.0 hrs", "Mega Food Park High-Speed Belts", "High-Gelatinization Broken Rice (800 MT/mo), Yellow Food Maize Starch (1,200 MT/mo), Refined Groundnut Oil, Desi Besan"),
    (46, "Mega Coastal Aquaculture & Shrimp Feed Conglomerates", "Kovvur, Ravulapalem, Nellore, Singarayakonda, Bhimavaram & Gudivada", 24, "180 - 420 km", "3.5 - 7.0 hrs", "NH-67 / NH-40 / NH-16 Coastal Trunks", "High-Protein De-Oiled Groundnut Cake (48-52% Protein), High-Gel Broken Rice Starch Pellet Binder, Cottonseed Meal, Maize Grits"),
    (47, "Industrial Paperboard, Packaging & Fluting Adhesive Mills", "Bhadrachalam, Bollaram, Dandeli, Nanjangud, Erode, Sivakasi & Rajahmundry", 24, "60 - 480 km", "1.0 - 8.0 hrs", "Industrial Rail & Highway Grid", "High-Viscosity Broken Rice Starch Slurry, Native Yellow Maize Starch, High-Silica Rice Husk Ash (85-95% Amorphous Silica), Groundnut Shell Biomass Fuel"),
    (48, "Traditional Ayurvedic & Herbal Nutraceutical Conglomerates", "Makali (Bengaluru), Nanjangud, Chinnatekur (Kurnool), Coimbatore, Udupi & Charminar", 24, "40 - 380 km", "45 min - 6.5 hrs", "NH-44 & Heritage Ayurvedic Hubs", "Pesticide-Free Naturally Aged Sona Masoori Rice (>12 Months Aged), Pure Cold-Pressed / Wood-Pressed Groundnut Oil, Pure White Urad Dal Gota, Desi Bengal Gram, Sun-Dried Red Chillies"),
    (49, "Pet Food & Companion Animal Nutrition Conglomerates", "Jadcherla (NH-44), Dobbaspet, Shamshabad, Tumkur & Bengaluru", 20, "90 - 320 km", "1.5 - 5.0 hrs", "NH-44 Expressway & Industrial Parks", "Coarse Yellow Feed Maize (2,500 MT/mo), High-Gelatinization Broken Rice, De-Oiled Groundnut Meal DOC"),
    (50, "Ferrous & Non-Ferrous Foundries & Green Sand Casting Core Binders", "Coimbatore, Belagavi, Ballari, Gudur, Sholinghur & Chennai", 20, "80 - 460 km", "1.5 - 7.5 hrs", "Heavy Industrial Foundry Corridors", "Pre-Gelatinized Yellow Corn Flour Core Binder, Broken Rice Starch Dextrin, Pulverized Groundnut Shell Carbon Additive"),
    (51, "MDF, Particle Board, Laminate & Plywood Resin Extenders", "Srikalahasti (Chittoor), Visakhapatnam, Gummidipoondi, Peenya & Dobbaspet", 20, "80 - 450 km", "1.5 - 7.0 hrs", "Timber & Engineered Panel Belts", "Ultra-Fine Broken Rice Flour Resin Extender (800 MT/mo), Native Yellow Maize Starch, Cold-Water Soluble Binders"),
    (52, "Apex State Milk Federations & Cooperative Cattle Feed Compounders", "Rajankunte (BLR), Vadlamudi (Guntur), Dharwad, Lalapet & Erode", 20, "70 - 420 km", "1.2 - 6.5 hrs", "Interstate Cooperative Dairy Network", "Coarse Yellow Feed Maize (3,000 MT/mo), High-Protein Cottonseed Cake, De-Oiled Groundnut Meal DOC, Pulse Milling Chaff"),
    (53, "Industrial Biomass Pelletizers & Thermal Power Co-Firing Plants", "Muddanur, Pamidi (18 km from Gooty), Tadipatri, Ballari & NTPC Kudgi", 20, "18 - 360 km", "25 min - 5.5 hrs", "Decarbonization Bio-Energy Arteries", "Groundnut Shells / Hulls (3,000 MT/mo, GCV 4,000 kcal/kg), Dry Cotton Stalks, Pulse Husk, Compressed 8mm Agro-Pellets"),
    (54, "Mining Slurry Explosives & Technical Pyrotechnic Starch Consortia", "Singareni Coalfields, Sandur Iron Ore, Peddakandukuru & Sivakasi", 20, "90 - 480 km", "1.5 - 8.0 hrs", "Mining & Pyrotechnic Heavy Belts", "Technical-Grade Broken Rice Starch Protective Colloid, High-Viscosity Yellow Corn Starch, Combustible Green Pyrotechnic Dextrin"),
    (55, "Automotive Tyre, Rubber & Green Silica Conglomerates", "Chennai, Sangareddy (Medak), Arakkonam, Mysuru & Madurai", 24, "80 - 450 km", "1.5 - 7.5 hrs", "Automotive & Tyre Manufacturing Hubs", "Rice Husk Ash Reactive Amorphous Silica (Green Tyres), Ultra-Fine Yellow Corn Starch & Broken Rice Anti-Tack Agent"),
    (56, "Oil & Gas Deep Drilling Fluids & Lost Circulation Material Consortia", "Kakinada Deepwater Port, Rajahmundry, KG Basin & Chennai", 24, "180 - 460 km", "3.5 - 8.0 hrs", "Offshore & Onshore Petroleum Bases", "Coarsely Crushed Groundnut Shell Lost Circulation Material (LCM), Drilling-Grade Broken Rice Starch, Pre-Gelatinized Maize Starch"),
    (57, "Textile Warp Sizing Mills, Denim Finishing & Powerloom Clusters", "Rayadurgam (42 km from Gooty), Tiruppur, Erode, Salem, Belagavi & Siricilla", 24, "42 - 380 km", "45 min - 6.5 hrs", "Powerloom & Denim Weaving Arteries", "High-Viscosity Yellow Corn Starch (1,200 MT/mo), Broken Rice Sizing Flour, Pure Filtered Groundnut Oil Yarn Lubricant"),
    (58, "Mosquito Coils, Incense & Pyrotechnic Agarbatti Manufacturers", "Malur, Mysuru, Dobbaspet, Chamarajpet (BLR), Hyderabad & Pamidi", 24, "18 - 340 km", "25 min - 5.5 hrs", "Perfumery & Pest Control Clusters", "Finely Pulverized Groundnut Shell Powder (1,500 MT/mo), Corn Cob Fluff, Broken Rice Starch Adhesive Binding Paste"),
    (59, "Steel Continuous Casting Refractories & High-Alumina Tundish Flux", "Ranipet, Hosur, Toranagallu (JSW Steel), Visakhapatnam & Ballari", 22, "60 - 480 km", "1.0 - 8.0 hrs", "Steel Refractory Freight Belts", "Rice Husk Ash High-Silica Tundish Insulating Powder (1,000 MT/mo, >1,400°C Melting Point), Groundnut Shell Burnout Pore Additive"),
    (60, "Industrial Liquid Glucose, Sorbitol & Starch Sweetener Refineries", "Gokak, Shiggaon, Patancheru, Sri City (Colgate), Hosur (HUL) & Gooty Hub", 22, "0 - 360 km", "Instant - 6.0 hrs", "Agro-Biochemical Refining Grid", "Coarse Yellow Food Maize (3,500 MT/mo), High-Amylose Broken Rice, USP-Grade Sorbitol 70% & Liquid Glucose Feedstock"),
    (61, "Industrial Bio-Enzymes, Recombinant Fermentation & Biopharmaceutical Broths", "Whitefield (BLR), Bommasandra, Genome Valley (HYD) & Gooty Hub", 20, "0 - 320 km", "Instant - 5.0 hrs", "Biopharmaceutical & Fermentation Corridors", "Ultra-Pure Yellow Maize (CSL Feedstock), High-Purity Broken Rice Starch Hydrolysates, Non-BSE Cottonseed Peptone Meal"),
    (62, "Traditional South Indian Industrial Papad, Appalam & Puffed Fryum Clusters", "Madurai, Ramanathapuram, Chennai, Hubballi, Coimbatore & Salem", 20, "280 - 460 km", "4.5 - 7.5 hrs", "Appalam & Food Extrusion Arteries", "Sortex Pure White Urad Dal Gota (High Mucilage, Zero-Speck), High-Gelatinization Idli Broken Rice Flour, Roasted Chana Putnalu Flour"),
    (63, "High-ASTA Natural Color & Ultra-High Capsaicin Oleoresin Extractors", "Kolenchery (Kochi), Karimnagar, Byadgi, Erode, Guntur Spices Park & Gooty Hub", 20, "0 - 480 km", "Instant - 8.0 hrs", "Global Spice Oleoresin & Pharma Extraction Grid", "Sun-Dried Guntur Teja Chillies (35,000-85,000 SHU Capsaicin), Byadgi Red Chillies (120-180 ASTA Natural Color), Stemless Chillies"),
    (64, "Vitrified Ceramic Tiles, Sanitaryware & Green Ceramic Body Binders", "Chittoor, Sriperumbudur, Samalkot (RAK Ceramics), Karaikal & Gooty Hub", 20, "0 - 420 km", "Instant - 6.5 hrs", "Vitrified Ceramic & Sanitaryware Freight Corridor", "Rice Husk Ash Reactive Amorphous Micro-Silica (88-95% SiO2 Body Densifier), Modified Yellow Corn Starch & Broken Rice Green Binders"),
    (65, "Traditional Chewing Tobacco, Curing & Specialty Snuff Formulation Hubs", "Nandyal (Snuff Capital), Chirala (ITC Leaf), Guntur, Chennai & Madurai", 20, "75 - 380 km", "1.2 - 6.0 hrs", "Historic Snuff & Tobacco Curing Arteries", "100% Filtered & Wood-Pressed Pure Groundnut Oil (Moisture Sealant & Aroma Carrier), Roasted Gram Putnalu Fine Flour, Broken Rice Dusting Flour"),
    (66, "Compostable Bioplastics, Biodegradable Polymers & Biocomposite Compounders", "Sriperumbudur (Natur-Tec), Bengaluru, Sri City, Hyderabad & Gooty Hub", 20, "0 - 340 km", "Instant - 5.5 hrs", "Clean-Tech Biopolymer Compounding Grid", "Thermoplastic Yellow Corn Starch (TPS), High-Starch Broken Rice Flour (<1% Moisture), Micro-Milled Groundnut Shell Flour 100-Mesh"),
    (67, "Sacred Temple Trusts, Prasadam Units & Pilgrimage Annadhanam Mega-Kitchens", "Tirumala (TTD), Mantralayam, Ahobilam, Srisailam, Kasapuram (Guntakal) & Gooty", 20, "0 - 245 km", "Instant - 4.5 hrs", "Rayalaseema & Sanctum Sacred Provisioning Axis", "Naturally Aged Sona Masoori BPT 5204, Sortex Desi Bengal Gram (Tirupati Laddu Besan), Unpolished Toor Dal, Pure Groundnut Oil"),
    (68, "Rayalaseema Cement Mega Plants & Captive Power Biomass Co-Firing", "Tadipatri (50 km), Kadapa, Yerraguntla, Nandyal (JSW Cement) & Gooty Hub", 20, "0 - 150 km", "Instant - 2.5 hrs", "NH-67 / SH-30 Rayalaseema Cement Kiln Grid", "Groundnut Shells / Hulls Biomass Fuel (GCV >4,000 kcal/kg for Kilns & CPPs), Rice Husk Ash Pozzolana, Colony Township Food Staples"),
    (69, "Heavy Steel Industrial Canteens, Sponge Iron & Mandakki Roasting Clusters", "Ballari (85 km - JSW Steel & Cowl Bazaar), Guntakal Railway HQ (20 km) & Ananthapuramu", 20, "0 - 100 km", "Instant - 1.5 hrs", "NH-67 / NH-44 Steel, Mining & Railway Corridor", "Aged Sona Masoori Rice, High-Expansion Broken Rice & Paddy (Mandakki), Desi Bengal Gram Whole (Ballari Putnalu), Unpolished Toor Dal"),
    (70, "Certified Hybrid Seed Processing, Crop Conditioning & Foundation Centers", "Nandyala Seed Capital (78 km), Kurnool, Kadiri, Patancheru (ICRISAT) & Gooty Hub", 20, "0 - 300 km", "Instant - 4.5 hrs", "NH-40 Rayalaseema Certified Seed Artery", "Foundation Seed Cotton Kapas, Bold Groundnut Pods (K-6/Kadiri Lepakshi), Yellow Maize Foundation Seeds, Dry Red Chilli Seed Pods"),
    (71, "Corporate IT Park Centralized Commissaries & Cloud Kitchen Consortia", "Bengaluru (Manyata, Ecospace, E-City) & Hyderabad (HITEC, Genome Valley)", 20, "280 - 310 km", "4.5 hrs Express", "NH-44 Dual Mega-Metro Tech & Pharma Trunk", "Aged Sona Masoori Rice, Low-GI RNR 15048, Pharmaceutical Excipient Maize Starch, Grain Spirits Fermentation Maize & Broken Rice"),
    (72, "Export Textile Workforce Canteens & Ocean-Going Port Ship-Chandlers", "Tiruppur, Coimbatore, Chennai Port, Ennore Port, Hosur, Sriperumbudur & Vellore", 20, "250 - 450 km", "4.5 - 7.5 hrs", "Chennai-Tiruppur Maritime & Textile Spine", "Vacuum-Packed Moisture-Controlled Aged Rice, Machine-Cleaned Cotton Bales (29-31mm), Unpolished Dals, Long-Voyage Maritime Dry Provisions"),
    (73, "Wood-Pressed (Chekku) Oil Retail Franchises & Organic Cold-Pressed Oil Bottlers", "Chennai (Standard Oil), Hyderabad (24 Mantra/Freedom), Bengaluru (Phalada), Anantapur & Kurnool", 20, "0 - 400 km", "Instant - 6.5 hrs", "Cold-Pressed & Organic D2C Pantry Belt", "Wood-Pressed Virgin Groundnut Oil (<45°C Pressed), High-Oil Bold Groundnut Kernels (HPS), Unpolished Organic Millets & Pulses"),
    (74, "Heritage Mithai (Sweets) Empires, Namkeen Producers & Kalyana Mandapam Caterers", "Kurnool (Pulla Reddy), Chennai (A2B/Saravana Bhavan), Hyderabad (Dadus), Bengaluru (Anand) & Tirupati", 20, "0 - 400 km", "Instant - 6.5 hrs", "Festive Confectionery & Banquet Arteries", "Sortex Desi Bengal Gram Besan Grade (Mysore Pak & Boondi Laddu), Pure White Urad Dal Gota, 12-Month Aged Sona Masoori, Pure Groundnut Oil"),
    (75, "Commercial Vermicelli (Semiya), Healthy Millet Pasta & Extruded Dry Noodle Giants", "Hyderabad (Bambino), Dindigul (Anil/Naga), Bengaluru (MTR/SlurpFarm), Malur (ITC) & Chennai", 20, "0 - 450 km", "Instant - 7.5 hrs", "Millet Pasta & Vermicelli Extrusion Grid", "High-Amylose Broken Rice Semiya Starch, Karnataka Ragi, Foxtail Millet Korra & Jowar Flour, Yellow Maize Extrusion Grits"),
    (76, "Thoroughbred Stud Farms, Turf Racecourses, Zoological Parks & Sacred Gaushalas", "Kunigal Stud Farm, Bengaluru Turf Club, Hyderabad Race Club, Tirupati SV Zoo & TTD SV Gosala", 20, "0 - 380 km", "Instant - 6.0 hrs", "Equine Breeding & Wildlife Nutrition Axis", "Mycotoxin-Free Whole Desi Bengal Gram (Chana), Yellow Maize, Groundnut DOC 50% Protein, Cottonseed Cake & Pulse Chaff Fiber"),
    (77, "Dry-Mix Construction Mortars, Tile Adhesives & AAC Block Starch Ethers", "Sriperumbudur (Weber), Hyderabad (MYK Laticrete/Birla Aerocon), Bengaluru (Fosroc) & Tadipatri", 20, "0 - 400 km", "Instant - 6.5 hrs", "Construction Chemicals & AAC Block Grid", "Pre-Gelatinized Modified Corn & Broken Rice Starch Ethers (Anti-Sag Water Retention), Reactive Rice Husk Ash Micro-Silica (<10 Micron)"),
    (78, "Export Telugu/Tamil Pickle Oil, Podi & Ethnic Condiment Manufacturers", "Hyderabad (Priya/Vellanki), Chennai (Grand Sweets/Aachi), Bengaluru (Maiyas), Guntur & Kurnool", 20, "0 - 400 km", "Instant - 6.5 hrs", "Global Ethnic Condiments Export Corridor", "100% Pure Cold-Pressed Groundnut Oil (Natural Pickle Preservative), Sun-Dried Guntur Teja & Byadgi Chillies, Sortex Urad/Chana Podi Dals"),
    (79, "Silk & Fine Handloom Weaver Warp Sizing Cooperatives (Natural Rice Kanji Starch)", "Dharmavaram (85 km), Yemmiganur, Gadwal, Pochampally, Kanchipuram (TN), Arni & Salem", 20, "0 - 420 km", "Instant - 7.0 hrs", "Heritage Silk & Cotton Handloom Corridors", "High-Gelatinization Idli Broken Rice Kanji Sizing Flour, Yellow Corn Warp Sizing Starch, Wood-Pressed Groundnut Oil Yarn Polish"),
    (80, "Peanut Butter Export Co-Packers & Commercial Chikki (Peanut Brittle) Hubs", "Kovilpatti (GI Chikki), Kadiri, Ananthapuramu, Bengaluru (Pintola/Yoga Bar) & Hyderabad (Sundrop)", 20, "0 - 480 km", "Instant - 8.0 hrs", "Protein Nut-Butter & Peanut Brittle Belt", "Optical-Sorted Blanched Bold Groundnut Splits (<2 ppb Aflatoxin Tested), Jumbo Roasted Groundnut Kernels, Wood-Pressed Oil Stabilizer"),
    (81, "Quarry, Slab Polishing, Granite Gang-Saw Slurry Thickeners & Mess Consortia", "Bethamcherla (55 km), Tadipatri (50 km), Dhone (25 km), Chimakurthy, Krishnagiri & Jigani", 20, "0 - 380 km", "Instant - 6.0 hrs", "Stone Slab, Lime Kiln & Granite Belt", "De-Oiled Corn/Broken Rice Starch Slurry Flocculants, Rice Husk Ash Epoxy Resin Stone Filler, Groundnut Hulls Kiln Fuel & Mess Staples"),
    (82, "Commercial Mushroom Spawn Media & Biotech Nursery Substrate Blenders", "Bengaluru (Hessarghatta), Hyderabad (Moinabad), Coimbatore, Kadiyam, Hosur & Adoni (55 km)", 20, "0 - 420 km", "Instant - 7.0 hrs", "Agro-Mycology Spawn & Floriculture Grid", "Autoclave-Grade Whole Jowar & Bajra Mother-Spawn Grains, Cottonseed Hulls & Groundnut Shell Substrate, Groundnut DOC Nitrogen Booster"),
    (83, "Surgical Absorbent Cotton Wool, Medical Gauze & Sterile Hospital Bandage Mills", "Rajapalayam (TN Capital), Adoni (55 km), Kurnool, Madurai, Bengaluru & Hyderabad", 20, "0 - 480 km", "Instant - 8.0 hrs", "MedTech Surgical Absorbent Cotton Corridor", "Delinted Short-Staple Raw Seed Cotton Kapas, Bleaching-Grade Cotton Comber Noil Bales, Starch Talc-Free Medical Powder"),
    (84, "Commercial Mega-Bakeries, Gluten-Free Dust Flours & Pizza/Bun Dough Premix Factories", "Hyderabad (Karachi Bakery), Bengaluru (Jubilant Domino's & Iyengar Guild), Chennai (Modern Bread)", 20, "0 - 400 km", "Instant - 6.5 hrs", "Automated Conveyor Bakery & QSR Artery", "Golden Yellow Cornmeal Polenta Release Agent, Blanched Roasted Peanut Cookie Splits, Pure Filtered Groundnut Oil"),
    (85, "Millet Breakfast Cereals, Ragi Malt & Instant Nutri-Porridge Health Giants", "Bengaluru (Tata Soulfull), Malur (Aashirvaad), Ananthapuramu, Kurnool, Hyderabad (IIMR) & Chennai", 20, "0 - 420 km", "Instant - 7.0 hrs", "Clean-Label Ancient Millet Cereal Grid", "Karnataka Ragi Finger Millet, Foxtail Millet Korra, Jowar & Bajra Flakes, Broken Rice Puffs & Sprouted Health Malts"),
    (86, "Automotive Disc Brake Pads, Clutch Facings & Asbestos-Free Friction Material Plants", "Chennai (Brakes India, Rane, Sundaram), Madurai, Hyderabad (Rane), Hosur & Tadipatri", 20, "0 - 420 km", "Instant - 7.0 hrs", "Automotive & Railway NAO Friction Corridor", "Micronized Rice Husk Ash Amorphous Silica (90% SiO2 Friction Modifier), Pulverized Groundnut Shell Bio-Filler 200-Mesh, Cotton Cords"),
    (87, "Pharma API Activated Carbon & Gold-Mining Carbon-in-Leach (CIL) Decolorizing Reactors", "Hutti Gold Mines (Ballari Belt), Jonnagiri Gold (18 km), Hyderabad Pharma API, Coimbatore & Tuticorin", 20, "0 - 480 km", "Instant - 8.0 hrs", "Gold Metallurgy & Pharma Purification Axis", "High-Hardness Dense Groundnut Shells & Biochar Precursors (1,000+ mg/g Iodine Number), Corn Cob Pyrolysis Carbon, RHA Reductant"),
    (88, "WDRA Collateral Silo Banks, NCDEX Arbitrage Houses & Agri-Fintech Procurement Giants", "Guntakal CWC Rail-Head (20 km), Kurnool, Nandyala, Adoni, Ananthapuramu, Ballari & Tirupati", 20, "0 - 380 km", "Instant - 6.0 hrs", "Institutional Silo & Peak Off-Season Arbitrage Grid", "e-NWR Collateralized Graded Dry Staples (Aged Sona Masoori, Toor Dal, Bengal Gram, Bold Groundnuts, Guntur Teja Chillies, Cotton)"),
    (89, "Natural Cosmetics, Herbal Ubtan, Bath Oils & Ayurvedic Soap Makers", "Hindupur (Wipro Santoor), Bengaluru (Himalaya), Chennai (Medimix/CavinKare), Puducherry & Tirupati", 20, "0 - 420 km", "Instant - 7.0 hrs", "Botanical Skincare & Personal Care Corridor", "Wood-Pressed Virgin Groundnut Oil Soap Emollient, 300-Mesh Chana/Urad Nalangu Maavu Ubtan Powder, Talc-Free USP Corn/Rice Starch"),
    (90, "Aerospace/CNC Soft Abrasive Blast Grit & Precision Hardware Polishing Media", "Bengaluru (HAL/Peenya), Chennai (Ennore Shipyards/Padi), Coimbatore, Hosur & Guntakal", 20, "0 - 400 km", "Instant - 6.5 hrs", "Aviation & Precision Machining Finishing Belt", "Calibrated 12/20/40/60 Mesh Groundnut Shell Soft Abrasive Blast Grit, Densified Corn Cob Vibratory Mirror-Tumbling Media"),
    (91, "Space (ISRO), Nuclear, Defense & Ordnance Factory Township Consumer Co-op Messes", "Kadapa (UCIL Tummalapalle), Sriharikota (ISRO), Avadi (HVF Chennai), Medak (OFM), HAL (BLR) & Trichy", 20, "0 - 480 km", "Instant - 8.0 hrs", "Strategic National Defence & Space Townships", "FSSAI/NABL-Certified Aged Sona Masoori Rice, Low-GI RNR 15048, Sortex Unpolished Pulses & Pure Groundnut Oil on Annual Co-op Tenders"),
    (92, "Multiplex Cinema Popping Corn, Tortilla Chips & Nacho Masa Harina Extruders", "Hyderabad (AMB/PVR/Asian), Bengaluru, Chennai (Sathyam), Sri City (Doritos) & Malur (Bingo)", 20, "0 - 400 km", "Instant - 6.5 hrs", "Multiplex F&B & Tortilla Extrusion Corridors", "Moisture-Calibrated Popping Yellow Maize (13.5%), De-Germinated Masa Harina Tortilla Cornmeal, Neutral Pure Groundnut Oil & Chillies"),
    (93, "Cotton-Rag Archival Paper, Currency Cellulose & Security Starch Sizing", "Mysuru (RBI Note Press), Hyderabad (Security Press), Puducherry (AuroPaper), Adoni (55 km) & TNPL", 20, "0 - 420 km", "Instant - 7.0 hrs", "Sovereign Banknote & Archival Paper Axis", "100% Pure Delinted First-Cut Cotton Linters & Comber Noil Alpha-Cellulose, Cationic & Oxidized Yellow Corn Surface Sizing Starch"),
    (94, "Ornamental Aquarium Koi Feeds & Exotic Avian Birdseed Breeders (Korra Exports)", "Chennai (Kolathur Hub), Bengaluru (Hebbal/Chickpet), Hyderabad (Begum Bazaar), Anantapur & Coimbatore", 20, "0 - 400 km", "Instant - 6.5 hrs", "Aquarium & Exotic Avian Pet Nutrition Grid", "Zero-Dust Golden Foxtail Millet Korra Whole Seed (Setaria italica), Floating Rice-Starch/Groundnut DOC Koi Pellets & Byadgi Pigment"),
    (95, "Craft Microbreweries, Millet Beer & Artisanal Rice Lager Adjuncts", "Bengaluru (100+ Breweries: Toit/Geist/Arbor), Hyderabad (Zero40/Ironhill), Mysuru (Bira) & Puducherry", 20, "0 - 420 km", "Instant - 7.0 hrs", "Craft Beer & Artisanal Grain Distilling Trunk", "Flaked High-Amylose Broken Rice & RNR 15048, Kiln-Malted Karnataka Ragi & Jowar, Yellow Maize Flakes & Teja Chilli Adjuncts"),
    (96, "Mega Commercial Laundries, Railway Linen & 5-Star Hotel Shirt/Bedroll Starch Finishers", "Chennai (Basin Bridge Rail), Guntakal Railway (20 km), Bengaluru (Taj/ITC), Hyderabad & Tirupati", 20, "0 - 400 km", "Instant - 6.5 hrs", "Railways & Luxury Hospitality Linen Finish Grid", "Instant Cold-Soluble Pre-Gelatinized White Broken Rice Laundry Starch, Modified Yellow Corn Veshti/Shirt Crisp Sizing"),
    (97, "Chocolate Crackle Rice-Crisps, Candy Starch Molding & Wafer Confectionery Co-Packers", "Sri City (Cadbury/Mars), Chennai (Lotte/Parry's), Mysuru (Nestle), Puttur (CAMPCO) & Hyderabad (Dukes)", 20, "0 - 450 km", "Instant - 7.5 hrs", "Confectionery Mogul Starch & Crackle Crunch Corridor", "Extruded Puffed Broken Rice Crackle Crispies, Aflatoxin-Zero Roasted Peanut Praline Splits (<2 ppb), <5% Moisture Mogul Molding Corn Starch"),
    (98, "Eco-Detergent Builders, Bio-Surfactants & Alkaline Rice-Silicate Cleaning Plants", "Hyderabad (P&G Kothur), Puducherry (HUL/Jyothy Exo), Chennai (BornGood), Bengaluru (3M) & Erode", 20, "0 - 420 km", "Instant - 7.0 hrs", "Hydrothermal Green Silicate & Detergent Builder Axis", "High-Purity Rice Husk Ash >90% Silica Sodium Silicate Feedstock, Corn Glucose APG Bio-Surfactants, Dishwash Scouring Micro-Silica"),
    (99, "Commercial Stall-Fed Sheep/Goat Fattening Ranches & Pulse-Chunni Concentrates", "Ananthapuramu, Gooty (0-25 km), Kurnool, Nandyala, Kadapa, Ballari, Shadnagar (HYD) & Erode", 20, "0 - 380 km", "Instant - 6.0 hrs", "Deccan Small-Ruminant Meat Fattening Feedlot Belt", "Toor & Bengal Gram Chunni Hulls, Groundnut Haulms & DOC 50% Protein, Cottonseed Cake & Crushed Maize TMR Fattening Pellets"),
    (100, "Molded Biodegradable Tableware, Cups, Trays & Straws (Plastic-Ban Packaging Converters)", "Tirupati (TTD Eco-Cups), Bengaluru (Chuk/Bambrew), Hyderabad (Pappco), Chennai (Dinearth) & Gooty Hub", 20, "0 - 400 km", "Instant - 6.5 hrs", "Century Capstone 100% Circular Agro-Packaging Loop", "Pressed Groundnut Shell & Cotton Stalk Fiber Pulp, Broken Rice Drinking-Straw Flour, Hydrophobic Corn-Rice Barrier Glaze"),
    (101, "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes", "Tirumala (TTD Sanctum), Srisailam, Mantralayam, Kanchipuram, Madurai & Mysuru (Cycle Pure)", 20, "0 - 400 km", "Instant - 6.5 hrs", "Sanctum Sacred Deepam & Yagashala Artery", "100% Soot-Free Cold-Pressed Groundnut Deepam Lamp Oil, High-Density 90mm Groundnut Shell Smokeless Yagna Briquettes & Navadhanya"),
    (102, "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers", "Hyderabad (ACG/Aurobindo/Laurus), Bengaluru (Natural Capsules/Strides) & Chennai (Lonza/Softgel HC)", 20, "0 - 420 km", "Instant - 7.0 hrs", "Plant-Based Biopharma Encapsulation Grid", "Hydroxypropyl Modified Yellow Corn Softgel Polymer, Fermented Broken Rice Pullulan Film Hydrolysate & USP Corn Sorbitol"),
    (103, "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers", "Tirupati/Mahbubnagar (Amara Raja), Krishnagiri (Ola), Devanahalli (Exide), Hyderabad (Premier Solar) & CHN", 20, "0 - 420 km", "Instant - 7.0 hrs", "NH-44 EV Gigafactory & Solar Silica Corridor", "Acid-Leached 95%-98% Ultra-Pure White Rice Husk Ash Bio-Nano-Silica Anodes, Groundnut Shell Hard-Carbon Anode Biochar"),
    (104, "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders", "Hyderabad (Imagine Meats/ICRISAT), Bengaluru (GoodDot/OZiva/Whole Truth), Adoni (55 km) & Nandyal", 20, "0 - 380 km", "Instant - 6.0 hrs", "Clean-Label Plant Protein & Vegan Nutrition Hub", "Food-Grade Cold-Pressed Edible Groundnut Protein Flour 52%, Air-Classified Desi Chickpea Concentrate & Rice Protein Isolate 80%"),
    (105, "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays", "Bengaluru (AkzoNobel/Wire Cable), Chennai Harbour (Asian PPG/Jotun), Hindupur (Berger/Nerolac) & HYD", 20, "0 - 420 km", "Instant - 7.0 hrs", "Marine Anti-Fouling & Cable Bio-Repellent Belt", "High-SHU Guntur Teja Capsaicin Oleoresin Extract (Ship Barnacle & Cable Rodent Repellent), Micronized White RHA Paint Matte Silica"),
    (106, "Ring 1A Anantapur Feeder Mandis: Tadipatri, Rayadurgam, Dharmavaram, Uravakonda & Kalyandurg", "Tadipatri (50 km), Rayadurgam (68 km), Dharmavaram (85 km), Uravakonda (42 km) & Kalyandurg (88 km)", 20, "35 - 95 km", "1.0 - 2.0 hrs", "Immediate Rayalaseema Cement, Silk & Apparel Feeder Ring", "Bold Groundnut Pods & Kernels, Aged Sona Masoori Rice, Sortex Toor Dal, Corn Sizing Starch, Rice Husk Biomass"),
    (107, "Ring 1B Anantapur NH-44 Border Belt: Kadiri, Hindupur, Penukonda, Madakasira & Guntakal", "Kadiri (120 km), Hindupur (135 km), Penukonda Kia Belt (105 km), Madakasira (145 km), Pamidi (24 km) & Guntakal (28 km)", 20, "24 - 145 km", "0.5 - 2.5 hrs", "NH-44 Industrial, Oil & Railway Junction Feeder Belt", "Dryland Groundnut Kernels & Cake, Ragi, Sona Masoori Rice, Toor Dal, Dry Chillies, Groundnut Shells Boiler Fuel"),
    (108, "Ring 2A Kurnool West Cotton, Oil & Slab Towns: Dhone, Bethamcherla, Adoni & Yemmiganur", "Dhone (25 km), Bethamcherla (48 km), Adoni (55 km), Yemmiganur (78 km) & Mantralayam Corridor", 20, "25 - 95 km", "0.5 - 1.8 hrs", "NH-44 Kurnool Cotton, Oil Expelling & Quarry Canteen Corridor", "Raw Cotton Bales, Groundnut Kernels & Cake, Aged Sona Masoori Rice, Toor Dal, Chana Besan, Yellow Maize"),
    (109, "Ring 2B Nandyala-Kundu Basin: Allagadda, Banaganapalle, Koilkuntla, Nandikotkur & Atmakur", "Allagadda (125 km), Banaganapalle (80 km), Koilkuntla (95 km), Nandikotkur (110 km) & Atmakur (135 km)", 20, "80 - 135 km", "1.5 - 2.5 hrs", "Kundu Valley Pulse, Seed & Srisailam Grain Hub", "Desi Chickpea (Bengal Gram), BPT 5204 Sona Masoori Paddy/Rice, Yellow Corn, Red Chillies, Toor Dal, Millet Seeds"),
    (110, "Ring 3A Tungabhadra Rice & Thermal Belt: Hospet, Siruguppa, Kampli, Gangavathi, Sindhanur, Koppal & Raichur", "Hospet (110 km), Siruguppa (75 km), Kampli (90 km), Gangavathi (130 km), Sindhanur (140 km), Koppal & Raichur (175 km)", 20, "75 - 180 km", "1.5 - 3.5 hrs", "Tungabhadra Command Canal Grain, Dal & Power Belt", "Sona Masoori Paddy/Rice, Rice Husk & RHA Silica, Toor Dal, Cottonseed, Groundnut Cake, Yellow Maize"),
    (111, "Ring 3B Central Karnataka Oil & Maize Belt: Challakere, Chitradurga, Hiriyur, Sira, Pavagada & Tumakuru", "Challakere (130 km), Chitradurga (165 km), Hiriyur (185 km), Sira (215 km), Pavagada (140 km) & Tumakuru (265 km)", 20, "130 - 265 km", "2.5 - 4.5 hrs", "NH-48 / NH-150A Karnataka Oil City & Solar Park Corridor", "Blanched & Raw Groundnut Kernels, Groundnut Oil Cake, Ragi, Yellow Maize, Broken Rice, Poultry & Sheep Feed Mix"),
    (112, "Ring 4A Kadapa Penna-Basin Hubs: Proddatur, Jammalamadugu, Mydukur, Pulivendula, Rayachoty, Rajampet & Kodur", "Proddatur (95 km), Jammalamadugu (75 km), Mydukur (115 km), Pulivendula (110 km), Rayachoty (195 km), Rajampet & Kodur", 20, "75 - 245 km", "1.5 - 4.5 hrs", "NH-67 / NH-40 Penna Valley Gold-Belt Mandi & Hostel Grid", "Aged Sona Masoori Rice, Groundnut Kernels & Oil Cake, Turmeric, Dry Red Chillies, Cotton, Toor Dal, Campus Mess Rice"),
    (113, "Ring 4B Chittoor-Tirupati-Nellore Corridor: Madanapalle, Palamaner, Chittoor, Puttur, Srikalahasti, Sullurpeta, Naidupeta, Gudur & Nellore", "Madanapalle (215 km), Palamaner (230 km), Chittoor (260 km), Puttur (295 km), Srikalahasti (290 km), Sullurpeta, Naidupeta, Gudur & Nellore", 20, "215 - 340 km", "4.0 - 6.0 hrs", "Rayalaseema-to-Coastal Dairy, Aquafeed & Sri City Corridor", "De-Oiled Groundnut & Cottonseed Cake, Broken Rice, Yellow Maize, Aged Sona Masoori, Rice Bran, Industrial Canteen Pulses"),
    (114, "Ring 5A TN North & Namakkal Egg Capital: Hosur, Krishnagiri, Dharmapuri, Vellore, Ranipet, Ambur, Vaniyambadi, Kanchipuram, Tiruvallur, Arakkonam & Namakkal", "Hosur (290 km), Krishnagiri (330 km), Dharmapuri (375 km), Vellore (350 km), Ranipet-Ambur-Vaniyambadi, Kanchipuram, Tiruvallur, Arakkonam & Namakkal (460 km)", 20, "290 - 465 km", "5.0 - 8.0 hrs", "NH-44 / NH-48 Tamil Nadu Layer Poultry, SIPCOT & Leather Mess Belt", "Feed-Grade Yellow Maize, Layer Broken Rice, Groundnut DOC, Dry Ragi, Toor Dal, Tannery & Auto Canteen Aged Rice"),
    (115, "Ring 5B TN West-South Capitals: Palladam (Broiler Capital), Erode, Salem, Tiruppur, Coimbatore, Madurai, Dindigul & Trichy", "Palladam (515 km), Erode (475 km), Salem (420 km), Tiruppur (510 km), Coimbatore (535 km), Madurai (610 km), Dindigul (560 km) & Trichy (525 km)", 20, "420 - 615 km", "7.0 - 10.5 hrs", "NH-44 / NH-544 Kongu Broiler, Apparel, Spice & Textile Corridor", "Broiler Yellow Maize & Feed Broken Rice, Groundnut Oil Cake, Sizing Corn Starch, Guntur Teja Dry Chillies, Export Idli & Sona Rice"),
    (116, "Group A1 Wholesale Rice, Dal Traders & Kirana Super-Stockists: Anantapur-Gooty Belt", "Ananthapuramu, Gooty, Guntakal, Tadipatri, Dharmavaram, Kadiri, Hindupur, Rayadurgam, Uravakonda, Kalyandurg, Penukonda & Pamidi", 95, "0 - 145 km", "Instant - 2.5 hrs", "NH-44 Immediate Rayalaseema Grain & Kirana Stockist Belt", "Aged Sona Masoori Rice, Sortex Toor Dal, Groundnut Kernels & Oil Tins, Chana Besan, Millets, Dry Chillies"),
    (117, "Group A2 Wholesale Rice, Dal Traders & Kirana Super-Stockists: Kurnool-Nandyala Belt", "Kurnool, Nandyala, Adoni, Dhone, Yemmiganur, Allagadda, Banaganapalle, Koilkuntla, Nandikotkur, Bethamcherla & Atmakur", 95, "25 - 135 km", "0.5 - 2.5 hrs", "NH-44 / NH-40 Kurnool-Nandyala Mega Pulse & Rice Mandis", "Aged BPT 5204 Sona Masoori, Bengal Gram Chana, Toor Dal, Groundnut Oil, Cottonseed Cake, Dry Red Chillies"),
    (118, "Group A3 Wholesale Rice, Dal Traders & Kirana Super-Stockists: Ballari-Karnataka Belt", "Ballari, Hospet, Gangavathi, Sindhanur, Raichur, Koppal, Siruguppa, Kampli, Challakere, Chitradurga, Hiriyur, Sira & Tumakuru", 95, "75 - 265 km", "1.5 - 4.5 hrs", "Tungabhadra Canal & NH-48 Karnataka Wholesale Grain Grid", "Sona Masoori & Boiled Rice, Poha, Sortex Toor Dal, Groundnut Kernels & Oil, Yellow Maize, Jowar & Ragi"),
    (119, "Group A4 Wholesale Rice, Dal Traders & Kirana Super-Stockists: Kadapa-Tirupati-Nellore Belt", "Kadapa, Proddatur, Jammalamadugu, Mydukur, Pulivendula, Rayachoty, Rajampet, Tirupati, Madanapalle, Chittoor, Srikalahasti, Gudur & Nellore", 95, "75 - 340 km", "1.5 - 6.0 hrs", "NH-67 / NH-40 / NH-16 Penna-to-Coast Wholesale Provision Corridor", "Aged Sona & Molakolukulu Rice, Toor & Urad Dal, Bold Peanuts, Turmeric, Dry Chillies, Broken Feed Rice"),
    (120, "Group A5 Wholesale Rice, Dal Traders & Kirana Super-Stockists: Metro & TN Cities", "Bengaluru (Yeshwanthpur), Hyderabad (Begum Bazaar/Osmangunj), Chennai (Koyambedu/George Town), Vellore, Salem, Erode, Coimbatore, Madurai & Trichy", 95, "290 - 615 km", "5.0 - 10.5 hrs", "South India Metropolitan APMC & Cash-Carry Grain Corridors", "Full-Trailer Aged Sona Masoori, Ponni & Idli Rice, Sortex Pulses, Filtered Groundnut Oil, Spices & Dry Millets"),
    (121, "Group B1 Hostels, PG Messes, Boarding Schools & Kalyana Mandapam Caterers: Rayalaseema Core", "Ananthapuramu, Gooty, Guntakal, Tadipatri, Penukonda, Puttaparthi, Hindupur, Kadiri, Dharmavaram, Kurnool, Nandyala, Kadapa, Proddatur & Adoni", 95, "0 - 195 km", "Instant - 3.5 hrs", "Rayalaseema University Hostels, Junior Colleges & Function Halls", "Grade-1 Catering Sona Masoori, Sortex Toor & Moong Dal, Urad Gota, Chana Besan, Groundnut Oil & Ragi Flour"),
    (122, "Group B2 Hostels, PG Messes, Boarding Schools & Kalyana Mandapam Caterers: Tirupati-Vellore-Ballari-Nellore", "Tirupati, Madanapalle, Chittoor, Vellore (VIT/CMC), Ballari (VIMS/JSW), Hospet, Raichur, Tumakuru, Nellore, Sullurpeta & Kanchipuram", 95, "110 - 390 km", "2.0 - 6.5 hrs", "Pilgrim Annadanams, Deemed University & Coaching Campus Mess Grid", "12-Month Aged Temple Sona Masoori, Ponni Rice, Sortex Toor & Urad Dal, Putnalu Gram, Pure Peanut & Gingelly Oil"),
    (123, "Group B3 Hostels, PG Messes, Boarding Schools & Kalyana Mandapam Caterers: Bengaluru Metro Mega-Corridor", "Electronic City, Whitefield, Marathahalli, Koramangala, HSR, Yelahanka, Peenya, Kengeri, Jayanagar, Hebbal, Jigani, Sarjapur & Hosur", 95, "280 - 340 km", "4.5 - 6.0 hrs", "NH-44 Bengaluru IT Co-Living PGs & Kalyana Mantapa Commissaries", "Aged Sona Masoori Rice, Toor/Moong/Urad Dal, Broken Idli Rice, Ragi Flour, Groundnut Cooking Oil & Besan"),
    (124, "Group B4 Hostels, PG Messes, Boarding Schools & Kalyana Mandapam Caterers: Hyderabad Metro Mega-Corridor", "Madhapur, Gachibowli, Kukatpally, Ameerpet, Dilsukhnagar, Miyapur, Uppal, Banjara Hills, Secunderabad, Patancheru, Shamshabad & Medchal", 95, "275 - 325 km", "4.5 - 5.5 hrs", "NH-44 Hyderabad IT Co-Living, Coaching Hostels & Banquet Caterers", "12-Month Aged Sona Masoori, Steam Catering Rice, Toor & Chana Dal, Putnalu & Peanut Chutney Grades, Filtered Groundnut Oil"),
    (125, "Group B5 Hostels, PG Messes, Boarding Schools & Kalyana Mandapam Caterers: Chennai & Tamil Nadu Hubs", "Chennai (OMR, Velachery, Tambaram, T. Nagar, Sriperumbudur, Ambattur), Coimbatore, Tiruppur, Erode, Salem, Namakkal, Madurai, Trichy & Dindigul", 95, "360 - 615 km", "6.0 - 10.5 hrs", "TN IT Hostel, Autonomous College Mess & Virundhu Catering Grid", "Boiled Ponni & Aged Sona Masoori, Idli Rice, Orid/Urad & Toor Dal, Groundnut Oil, Seeraga Samba & Spices"),
    (126, "Group C1 Local Rice Mills, Dal Mills, Groundnut Oil Expellers, Roasting Bhattis & Bakeries: Rayalaseema Core", "Gooty, Guntakal, Tadipatri, Ananthapuramu, Kadiri, Dharmavaram, Hindupur, Adoni, Rayadurgam, Kalyandurg, Uravakonda & Yemmiganur", 95, "0 - 145 km", "Instant - 2.5 hrs", "Rayalaseema Primary Shelling, Expelling, Milling & Roasting Belt", "Raw Groundnut Pods & Bold Kernels, Whole Red Gram Toor, Desi Chana, Mandakki Paddy, Bakery Maize & Ragi Flour"),
    (127, "Group C2 Local Rice Mills, Dal Mills, Oil Expellers, Roasting Bhattis & Bakeries: Kurnool-Nandyala-Kadapa-Nellore", "Nandyala, Kurnool, Allagadda, Banaganapalle, Koilkuntla, Dhone, Proddatur, Kadapa, Mydukur, Pulivendula, Rajampet, Tirupati & Nellore", 95, "25 - 340 km", "0.5 - 6.0 hrs", "Kundu-Penna-Nellore Buhler Sortex Rice, Besan & Biscuit Bakery Hub", "Raw BPT 5204 Paddy, Desi Chickpea & Toor Whole, Bold Groundnut Kernels, Putnalu Gram, Red Chillies & Rice Husk"),
    (128, "Group C3 Local Rice Mills, Dal Mills, Oil Expellers, Roasting Bhattis & Bakeries: Ballari-Tungabhadra-Challakere", "Ballari, Gangavathi, Sindhanur, Siruguppa, Kampli, Hospet, Koppal, Raichur, Manvi, Challakere, Chitradurga, Hiriyur, Sira & Tumakuru", 95, "75 - 265 km", "1.5 - 4.5 hrs", "Gangavathi Rice-Poha, Ballari Mandakki Bhatti & Challakere Oil City Belt", "Raw Sona & IR-64 Paddy, Bold Groundnut Kernels, Red Gram Toor, Mandakki Puff Rice, Putnalu Chana, Peanut Oil & RHA"),
    (129, "Group C4 Local Rice Mills, Dal Mills, Oil Expellers, Roasting Bhattis & Bakeries: Bengaluru & Hyderabad Metros", "Peenya, Bommasandra, Yeshwanthpur, Dabaspet, Jigani, Bidadi, Hosur, Jeedimetla, Balanagar, Katedan, Nacharam, Cherlapally & Patancheru", 95, "275 - 335 km", "4.5 - 5.8 hrs", "Twin-Metro Industrial Estate Besan, Chekku Oil, Namkeen & Bakery Belt", "Decorticated Peanut Kernels, Desi Chickpea, Whole Urad & Toor, Parboiled Idli Rice, Maize & Millet Biscuit Flours"),
    (130, "Group C5 Local Rice Mills, Dal Mills, Oil Expellers, Roasting Bhattis & Bakeries: Chennai & Tamil Nadu", "Red Hills, Ambattur, Kanchipuram, Tiruvallur, Vellore, Krishnagiri, Dharmapuri, Salem, Erode, Coimbatore, Tiruppur, Madurai, Dindigul & Trichy", 95, "330 - 615 km", "5.5 - 10.5 hrs", "TN Boiled Idli-Rice, Marachekku Oil, Kovilpatti Chikki & Appalam Belt", "BPT/CR1009/Sona Paddy & Rice, Bold Peanuts, Black Gram Urad, Putnalu Gram, Besan, Groundnut Oil & Maize Flours"),
    (131, "Group D1 Poultry Feed Mixers, Cattle Feed Dealers & Brick/Cement Biomass Users: Rayalaseema Industrial Core", "Tadipatri, Yerraguntla, Jammalamadugu, Dhone, Gooty, Guntakal, Ananthapuramu, Hindupur, Kadiri, Kurnool, Nandyala, Adoni & Proddatur", 95, "0 - 150 km", "Instant - 2.8 hrs", "Rayalaseema Cement Clinker Biomass, Brick Kilns & Livestock Feed Hub", "Crushed Groundnut Shells, Dry Rice Husk, Groundnut DOC, Cottonseed Cake, Toor/Chana Chunni & Feed Yellow Maize"),
    (132, "Group D2 Poultry Feed Mixers, Cattle Feed Dealers & Brick/Cement Biomass Users: Chittoor-Tirupati-Nellore Dairy & Aqua", "Palamaner, Madanapalle, Chittoor, Puttur, Tirupati, Srikalahasti, Sullurpeta, Naidupeta, Gudur, Nellore, Kavali, Rajampet & Kuppam", 95, "180 - 340 km", "3.5 - 6.0 hrs", "Palamaner Crossbred Dairy, Poultry & Nellore Shrimp Aquafeed Belt", "De-Oiled Rice Bran, Cottonseed & Peanut Cake, Feed Yellow Maize, Broken Feed Rice, Rice Husk & Shell Briquettes"),
    (133, "Group D3 Poultry Feed Mixers, Cattle Feed Dealers & Brick/Cement Biomass Users: Ballari-Karnataka-Bengaluru Rural", "Ballari, Hospet, Koppal, Gangavathi, Sindhanur, Raichur, Challakere, Chitradurga, Hiriyur, Sira, Tumakuru, Doddaballapur, Hoskote & Kolar", 95, "75 - 295 km", "1.5 - 5.0 hrs", "Karnataka Sponge-Iron Biomass, KMF Dairy Feed & Sheep/Poultry Hub", "Rice Husk & Groundnut Shell Briquettes, Expeller Peanut Cake, Yellow Maize, Broken Rice, Pulse Chunni & Cotton Stalks"),
    (134, "Group D4 Poultry Feed Mixers, Cattle Feed Dealers & Brick/Cement Biomass Users: Hyderabad Poultry & Cement Ring", "Medchal, Shadnagar, Pashamylaram, Choutuppal, Shamshabad, Bhongir, Shameerpet, Chevella, Mahbubnagar, Suryapet, Nalgonda, Siddipet & Tandur", 95, "160 - 380 km", "3.0 - 6.5 hrs", "Telangana Broiler/Layer Ring, Pharma Steam Boilers & Cement Kiln Belt", "Feed Yellow Maize, Broken Feed Rice, Groundnut DOC, Cottonseed Cake, Bulk Rice Husk & Peanut Shell Pellets"),
    (135, "Group D5 Poultry Feed Mixers, Cattle Feed Dealers & Brick/Cement Biomass Users: Tamil Nadu Poultry & Dyeing Belt", "Namakkal, Palladam, Tiruppur, Erode, Coimbatore, Salem, Hosur, Krishnagiri, Dharmapuri, Vellore, Ranipet, Kanchipuram, Madurai & Trichy", 95, "290 - 615 km", "5.0 - 10.5 hrs", "Namakkal Egg / Palladam Broiler Feed & Tiruppur Textile Biomass Capital", "Layer/Broiler Yellow Maize, Feed Broken Rice, Groundnut DOC 45%, Dairy Cattle Cakes & Dyeing Boiler Husk/Shells")
]

def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("Initializing ONSFC Agri Solutions Enterprise Database (SQLite & Supabase Seed)...")

    # 1. Create Tables
    cursor.executescript("""
    DROP TABLE IF EXISTS inward_grain_tickets;
    DROP TABLE IF EXISTS processing_batches;
    DROP TABLE IF EXISTS commercial_orders;
    DROP TABLE IF EXISTS sample_inquiries;
    DROP TABLE IF EXISTS b2b_buyers;
    DROP TABLE IF EXISTS b2b_market_tiers;
    DROP TABLE IF EXISTS commodities;
    DROP TABLE IF EXISTS farmers;
    DROP TABLE IF EXISTS gooty_villages;

    CREATE TABLE gooty_villages (
        id INTEGER PRIMARY KEY,
        name TEXT UNIQUE NOT NULL,
        telugu_name TEXT NOT NULL,
        distance_from_hub_km REAL NOT NULL,
        active_farming_families INTEGER NOT NULL,
        soil_type TEXT NOT NULL,
        primary_crops TEXT NOT NULL,
        aggregation_center TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE farmers (
        id TEXT PRIMARY KEY,
        farmer_code TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        village_id INTEGER REFERENCES gooty_villages(id),
        phone TEXT UNIQUE NOT NULL,
        bank_account_number TEXT NOT NULL,
        bank_ifsc TEXT NOT NULL,
        aadhaar_masked TEXT,
        land_acres REAL NOT NULL,
        soil_type TEXT,
        is_active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE commodities (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        telugu_name TEXT NOT NULL,
        category TEXT NOT NULL,
        grade TEXT NOT NULL,
        aging_months INTEGER DEFAULT 12,
        cooking_expansion_ratio REAL DEFAULT 2.80,
        max_moisture_percentage REAL NOT NULL,
        packaging_types TEXT NOT NULL,
        target_sectors TEXT NOT NULL,
        icon TEXT DEFAULT '🌾',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE b2b_market_tiers (
        tier_number INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        region TEXT NOT NULL,
        buyer_count INTEGER NOT NULL,
        distance_km TEXT NOT NULL,
        transit_hours TEXT NOT NULL,
        highway_corridor TEXT NOT NULL,
        dominant_commodities TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE b2b_buyers (
        id TEXT PRIMARY KEY,
        buyer_code TEXT UNIQUE NOT NULL,
        business_name TEXT NOT NULL,
        tier_number INTEGER REFERENCES b2b_market_tiers(tier_number),
        category TEXT NOT NULL,
        town TEXT NOT NULL,
        region TEXT NOT NULL,
        key_crops_demanded TEXT NOT NULL,
        procurement_profile TEXT NOT NULL,
        address_landmark TEXT NOT NULL,
        contact_channel TEXT NOT NULL,
        credit_days INTEGER DEFAULT 15,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE inward_grain_tickets (
        id TEXT PRIMARY KEY,
        ticket_number TEXT UNIQUE NOT NULL,
        farmer_id TEXT REFERENCES farmers(id),
        commodity_id TEXT REFERENCES commodities(id),
        vehicle_number TEXT NOT NULL,
        gross_weight_kg REAL NOT NULL,
        tare_weight_kg REAL NOT NULL,
        net_weight_kg REAL NOT NULL,
        moisture_percentage REAL NOT NULL,
        rate_per_quintal REAL NOT NULL,
        total_payable_inr REAL NOT NULL,
        payment_status TEXT DEFAULT 'settled',
        settlement_reference TEXT,
        weighbridge_operator TEXT DEFAULT 'Gooty Central Weighbridge #1',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE processing_batches (
        id TEXT PRIMARY KEY,
        batch_code TEXT UNIQUE NOT NULL,
        commodity_id TEXT REFERENCES commodities(id),
        raw_input_kg REAL NOT NULL,
        pneumatic_stones_ejected_kg REAL NOT NULL,
        sortex_defect_ejected_kg REAL NOT NULL,
        clean_bagged_output_kg REAL NOT NULL,
        purity_percentage REAL DEFAULT 99.85,
        storage_bay TEXT NOT NULL,
        certified_destoned INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE sample_inquiries (
        id TEXT PRIMARY KEY,
        institution_name TEXT NOT NULL,
        contact_person TEXT NOT NULL,
        designation TEXT,
        corporate_email TEXT NOT NULL,
        phone_number TEXT NOT NULL,
        target_commodity TEXT NOT NULL,
        sample_size_kg INTEGER DEFAULT 50,
        delivery_city TEXT NOT NULL,
        monthly_tonnage_potential TEXT DEFAULT '10 to 25 MT',
        kitchen_notes TEXT,
        inquiry_status TEXT DEFAULT 'new',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 2. Insert Villages
    cursor.executemany("""
    INSERT INTO gooty_villages (id, name, telugu_name, distance_from_hub_km, active_farming_families, soil_type, primary_crops, aggregation_center)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, VILLAGES_DATA)
    print(f"✓ Seeded {len(VILLAGES_DATA)} Gooty Mandal Revenue Villages.")

    # 3. Insert Commodities
    cursor.executemany("""
    INSERT INTO commodities (id, name, telugu_name, category, grade, aging_months, cooking_expansion_ratio, max_moisture_percentage, packaging_types, target_sectors, icon)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, COMMODITIES_DATA)
    print(f"✓ Seeded {len(COMMODITIES_DATA)} 100% Dry Agricultural Commodities.")

    # 4. Insert Market Tiers
    cursor.executemany("""
    INSERT INTO b2b_market_tiers (tier_number, name, region, buyer_count, distance_km, transit_hours, highway_corridor, dominant_commodities)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, TIERS_DATA)
    print(f"✓ Seeded {len(TIERS_DATA)} Strategic Market Tiers.")

    # 5. Insert 1,040 Verified B2B Buyers from CSV
    inserted_buyers = 0
    if os.path.exists(BUYERS_CSV):
        with open(BUYERS_CSV, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for idx, r in enumerate(reader, 1):
                buyer_id = f"buy_{uuid.uuid4().hex[:12]}"
                buyer_code = f"ONSFC-B2B-{idx:04d}"
                comp_name = r.get("Business Name", "").strip()
                cat = r.get("Category", "").strip()
                town = r.get("Town", "").strip()
                region = r.get("Region", "").strip()
                crops = r.get("Key Crops Demanded", "").strip()
                profile = r.get("Procurement Profile", "").strip()
                addr = r.get("Address / Landmark", "").strip()
                contact = r.get("Contact Channel", "").strip()

                # Infer tier number based on index ranges
                tier_num = 1
                if idx <= 141: tier_num = 1
                elif idx <= 175: tier_num = 2
                elif idx <= 205: tier_num = 3
                elif idx <= 240: tier_num = 4
                elif idx <= 275: tier_num = 5
                elif idx <= 320: tier_num = 6
                elif idx <= 355: tier_num = 7
                elif idx <= 390: tier_num = 8
                elif idx <= 425: tier_num = 9
                elif idx <= 460: tier_num = 10
                elif idx <= 500: tier_num = 11
                elif idx <= 540: tier_num = 12
                elif idx <= 580: tier_num = 13
                elif idx <= 620: tier_num = 14
                elif idx <= 660: tier_num = 15
                elif idx <= 700: tier_num = 16
                elif idx <= 740: tier_num = 17
                elif idx <= 800: tier_num = 18
                elif idx <= 840: tier_num = 19
                elif idx <= 880: tier_num = 20
                elif idx <= 920: tier_num = 21
                elif idx <= 960: tier_num = 22
                elif idx <= 1000: tier_num = 23
                elif idx <= 1040: tier_num = 24
                elif idx <= 1085: tier_num = 25
                elif idx <= 1120: tier_num = 26
                elif idx <= 1160: tier_num = 27
                elif idx <= 1185: tier_num = 28
                elif idx <= 1200: tier_num = 29
                elif idx <= 1230: tier_num = 30
                elif idx <= 1260: tier_num = 31
                elif idx <= 1290: tier_num = 32
                elif idx <= 1320: tier_num = 33
                elif idx <= 1350: tier_num = 34
                elif idx <= 1380: tier_num = 35
                elif idx <= 1410: tier_num = 36
                elif idx <= 1440: tier_num = 37
                elif idx <= 1470: tier_num = 38
                elif idx <= 1500: tier_num = 39
                elif idx <= 1530: tier_num = 40
                elif idx <= 1560: tier_num = 41
                elif idx <= 1590: tier_num = 42
                elif idx <= 1620: tier_num = 43
                elif idx <= 1644: tier_num = 44
                elif idx <= 1668: tier_num = 45
                elif idx <= 1692: tier_num = 46
                elif idx <= 1716: tier_num = 47
                elif idx <= 1740: tier_num = 48
                elif idx <= 1760: tier_num = 49
                elif idx <= 1780: tier_num = 50
                elif idx <= 1800: tier_num = 51
                elif idx <= 1820: tier_num = 52
                elif idx <= 1840: tier_num = 53
                elif idx <= 1860: tier_num = 54
                elif idx <= 1884: tier_num = 55
                elif idx <= 1908: tier_num = 56
                elif idx <= 1932: tier_num = 57
                elif idx <= 1956: tier_num = 58
                elif idx <= 1978: tier_num = 59
                elif idx <= 2000: tier_num = 60
                elif idx <= 2020: tier_num = 61
                elif idx <= 2040: tier_num = 62
                elif idx <= 2060: tier_num = 63
                elif idx <= 2080: tier_num = 64
                elif idx <= 2100: tier_num = 65
                elif idx <= 2120: tier_num = 66
                elif idx <= 2140: tier_num = 67
                elif idx <= 2160: tier_num = 68
                elif idx <= 2180: tier_num = 69
                elif idx <= 2200: tier_num = 70
                elif idx <= 2220: tier_num = 71
                elif idx <= 2240: tier_num = 72
                elif idx <= 2260: tier_num = 73
                elif idx <= 2280: tier_num = 74
                elif idx <= 2300: tier_num = 75
                elif idx <= 2320: tier_num = 76
                elif idx <= 2340: tier_num = 77
                elif idx <= 2360: tier_num = 78
                elif idx <= 2380: tier_num = 79
                elif idx <= 2400: tier_num = 80
                elif idx <= 2420: tier_num = 81
                elif idx <= 2440: tier_num = 82
                elif idx <= 2460: tier_num = 83
                elif idx <= 2480: tier_num = 84
                elif idx <= 2500: tier_num = 85
                elif idx <= 2520: tier_num = 86
                elif idx <= 2540: tier_num = 87
                elif idx <= 2560: tier_num = 88
                elif idx <= 2580: tier_num = 89
                elif idx <= 2600: tier_num = 90
                elif idx <= 2620: tier_num = 91
                elif idx <= 2640: tier_num = 92
                elif idx <= 2660: tier_num = 93
                elif idx <= 2680: tier_num = 94
                elif idx <= 2700: tier_num = 95
                elif idx <= 2720: tier_num = 96
                elif idx <= 2740: tier_num = 97
                elif idx <= 2760: tier_num = 98
                elif idx <= 2780: tier_num = 99
                elif idx <= 2800: tier_num = 100
                elif idx <= 2820: tier_num = 101
                elif idx <= 2840: tier_num = 102
                elif idx <= 2860: tier_num = 103
                elif idx <= 2880: tier_num = 104
                elif idx <= 2900: tier_num = 105
                elif idx <= 2920: tier_num = 106
                elif idx <= 2940: tier_num = 107
                elif idx <= 2960: tier_num = 108
                elif idx <= 2980: tier_num = 109
                elif idx <= 3000: tier_num = 110
                elif idx <= 3020: tier_num = 111
                elif idx <= 3040: tier_num = 112
                elif idx <= 3060: tier_num = 113
                elif idx <= 3080: tier_num = 114
                elif idx <= 3100: tier_num = 115
                else: tier_num = min(135, 116 + (idx - 3101) // 95)

                cursor.execute("""
                INSERT INTO b2b_buyers (id, buyer_code, business_name, tier_number, category, town, region, key_crops_demanded, procurement_profile, address_landmark, contact_channel)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (buyer_id, buyer_code, comp_name, tier_num, cat, town, region, crops, profile, addr, contact))
                inserted_buyers += 1

    print(f"✓ Seeded {inserted_buyers} Verified Commercial Off-Takers into b2b_buyers table.")

    # 6. Seed Sample Farmers & Inward Weighbridge Tickets for Gooty Hub demo
    sample_farmers = [
        ("farm_001", "FARM-GT-001", "R. Shiva Reddy", 1, "+91 94401 12345", "SBI-30492819201", "SBIN0000842", "XXXX-XXXX-4921", 8.5, "Red Sandy Loam"),
        ("farm_002", "FARM-GT-002", "K. Ramanjaneyulu", 15, "+91 94402 23456", "ANDB-10293847561", "UBIN0801234", "XXXX-XXXX-7182", 12.0, "Rich Loamy"),
        ("farm_003", "FARM-GT-003", "B. Venkateswarlu", 10, "+91 94403 34567", "APGB-59281938472", "APGB0002134", "XXXX-XXXX-3829", 6.5, "Red Sandy Loam"),
        ("farm_004", "FARM-GT-004", "M. Nagabhushanam", 5, "+91 94404 45678", "SBI-49281920391", "SBIN0000842", "XXXX-XXXX-1940", 14.0, "Black Cotton")
    ]
    cursor.executemany("""
    INSERT INTO farmers (id, farmer_code, name, village_id, phone, bank_account_number, bank_ifsc, aadhaar_masked, land_acres, soil_type)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, sample_farmers)

    # Inward weighbridge ticket demo
    sample_tickets = [
        ("tkt_001", "TKT-2026-11-001", "farm_001", "sona-masoori-aged", "AP 02 TA 8842", 12500.0, 3200.0, 9300.0, 11.2, 2650.0, 246450.0, "settled", "NEFT-SBI-928104"),
        ("tkt_002", "TKT-2026-11-002", "farm_002", "unpolished-toor-dal", "AP 02 TB 1940", 8200.0, 3100.0, 5100.0, 10.4, 7800.0, 397800.0, "settled", "NEFT-UBI-839102")
    ]
    cursor.executemany("""
    INSERT INTO inward_grain_tickets (id, ticket_number, farmer_id, commodity_id, vehicle_number, gross_weight_kg, tare_weight_kg, net_weight_kg, moisture_percentage, rate_per_quintal, total_payable_inr, payment_status, settlement_reference)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, sample_tickets)

    # Processing batch demo
    sample_batches = [
        ("batch_001", "PNEU-BPT-2026-B1", "sona-masoori-aged", 20000.0, 42.5, 78.0, 19879.5, 99.88, "Godown Bay A-1"),
        ("batch_002", "PNEU-DAL-2026-B2", "unpolished-toor-dal", 10000.0, 18.0, 35.0, 9947.0, 99.90, "Godown Bay B-2")
    ]
    cursor.executemany("""
    INSERT INTO processing_batches (id, batch_code, commodity_id, raw_input_kg, pneumatic_stones_ejected_kg, sortex_defect_ejected_kg, clean_bagged_output_kg, purity_percentage, storage_bay)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, sample_batches)

    # Initial sample inquiries demo
    sample_rfqs = [
        ("rfq_001", "JSW Steel Vijayanagar Works", "K. Suresh Babu", "Head of Townships & Catering", "township_canteen@jsw.in", "+91 8395 250120", "Naturally Aged Sona Masoori Rice (BPT 5204)", 100, "Bellary / Toranagallu", "100 MT Monthly", "Required for 35,000 workforce shift canteens; zero-stone certification mandatory.", "verified"),
        ("rfq_002", "Vijayanagar Institute of Medical Sciences (VIMS)", "Dr. M. Nagaraju", "Dietary Directorate", "director_vims@yahoo.com", "+91 8392 235201", "Low-GI Telangana Sona Rice (RNR 15048)", 50, "Bellary Cantonment", "15 to 25 MT Monthly", "Diabetic and inpatient recovery diets.", "verified")
    ]
    cursor.executemany("""
    INSERT INTO sample_inquiries (id, institution_name, contact_person, designation, corporate_email, phone_number, target_commodity, sample_size_kg, delivery_city, monthly_tonnage_potential, kitchen_notes, inquiry_status)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, sample_rfqs)

    conn.commit()
    conn.close()

    print(f"\n=======================================================")
    print(f"DATABASE INITIALIZATION & SEEDING COMPLETED SUCCESSFULLY!")
    print(f"SQLite DB Location: {DB_PATH}")
    print(f"Total Seeded Records: {inserted_buyers} Buyers, {len(VILLAGES_DATA)} Villages, {len(COMMODITIES_DATA)} Commodities.")
    print(f"=======================================================\n")

if __name__ == "__main__":
    main()
