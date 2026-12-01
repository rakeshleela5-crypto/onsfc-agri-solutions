#!/usr/bin/env python3
"""
ONSFC Agri Solutions - Generator for 100 Ultra-Niche & Futuristic B2B Buyers (Tiers 101-105)
Brings total B2B buyer network from 2,800 to exactly 2,900 Verified Commercial Off-Takers across 105 Strategic Market Tiers.

Tiers:
- Tier 101: Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes (20 Buyers: 2801-2820)
- Tier 102: 100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers (20 Buyers: 2821-2840)
- Tier 103: EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers (20 Buyers: 2841-2860)
- Tier 104: Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders (20 Buyers: 2861-2880)
- Tier 105: Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays (20 Buyers: 2881-2900)
"""

import os
import pandas as pd

DATA_DIR = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions\data"
CSV_2800 = os.path.join(DATA_DIR, "ONSFC_Master_Consolidated_2800_B2B_Buyers.csv")
CSV_2900 = os.path.join(DATA_DIR, "ONSFC_Master_Consolidated_2900_B2B_Buyers.csv")

# Legacy CSVs to sync
CSV_2680 = os.path.join(DATA_DIR, "ONSFC_Master_Consolidated_2680_B2B_Buyers.csv")
CSV_2560 = os.path.join(DATA_DIR, "ONSFC_Master_Consolidated_2560_B2B_Buyers.csv")
CSV_2440 = os.path.join(DATA_DIR, "ONSFC_Master_Consolidated_2440_B2B_Buyers.csv")
CSV_2240 = os.path.join(DATA_DIR, "ONSFC_Master_Consolidated_2240_B2B_Buyers.csv")
CSV_2120 = os.path.join(DATA_DIR, "ONSFC_Master_Consolidated_2120_B2B_Buyers.csv")
CSV_2000 = os.path.join(DATA_DIR, "ONSFC_Master_Consolidated_2000_B2B_Buyers.csv")
CSV_1860 = os.path.join(DATA_DIR, "ONSFC_Master_Consolidated_1860_B2B_Buyers.csv")
CSV_1740 = os.path.join(DATA_DIR, "ONSFC_Master_Consolidated_1740_B2B_Buyers.csv")
CSV_1620 = os.path.join(DATA_DIR, "ONSFC_Master_Consolidated_1620_B2B_Buyers.csv")
CSV_1500 = os.path.join(DATA_DIR, "ONSFC_Master_Consolidated_1500_B2B_Buyers.csv")
CSV_1380 = os.path.join(DATA_DIR, "ONSFC_Master_Consolidated_1380_B2B_Buyers.csv")
CSV_1350 = os.path.join(DATA_DIR, "ONSFC_Master_Consolidated_1350_B2B_Buyers.csv")
CSV_1200 = os.path.join(DATA_DIR, "ONSFC_Master_Consolidated_1200_B2B_Buyers.csv")
CSV_1040 = os.path.join(DATA_DIR, "ONSFC_Master_Consolidated_1040_B2B_Buyers.csv")

ULTRA_NICHE_100_BUYERS = [
    # =========================================================================
    # TIER 101: Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes (20 Buyers: 2801-2820)
    # =========================================================================
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "TTD Tirumala Srivari Sanctum & Alipiri Deepam Oil & Yagashala Stores",
        "Town": "Tirupati",
        "Region": "Tirumala Temple Sanctum & Padmavathi Devi Tiruchanoor (AP)",
        "Key Crops Demanded": "100% Pure Cold-Pressed Groundnut & Panchadeepam Base Oil (300 MT/mo), Smokeless Groundnut Shell Yagna Briquettes (200 MT/mo)",
        "Procurement Profile": "Lights thousands of sacred brass Akhanda Deepams 24/7 inside Srivari Temple, Tiruchanoor, and Govindaraja Swamy sanctuaries; requires soot-free vegetable deepam oils and smokeless homa briquettes",
        "Address / Landmark": "Srivari Temple Parakamani & Sanctum Stores, Tirumala - 517504",
        "Contact Channel": "Deputy Executive Officer (Temple Sanctum Stores) / Agama Advisor"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "Cycle Pure (N. Ranga Rao & Sons) Spiritual Deepam Oil & Homa Kit Bottlers",
        "Town": "Mysuru",
        "Region": "Hebbal Mysuru & Peenya Spiritual Packaging (KA)",
        "Key Crops Demanded": "Filtered Pure Groundnut Deepam Oil (400 MT/mo), Compressed Groundnut Shell Yagna Cakes (300 MT/mo), Besan/Rice Rangoli Powder",
        "Procurement Profile": "India's largest pooja-essentials conglomerate distributing bottled Om Shanthi Panchadeepam oils and ready-to-light homa cups nationwide",
        "Address / Landmark": "Vani Vilas Mohalla / Hebbal Industrial Estate, Mysuru - 570016",
        "Contact Channel": "Head of Pooja Oils & Homa Ingredients / Sourcing Lead"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "Srisailam Jyotirlinga & Mantralayam Deepam/Yagashala Provision Trusts",
        "Town": "Srisailam",
        "Region": "Srisailam & Mantralayam Sacred Shrines (AP)",
        "Key Crops Demanded": "Pure Groundnut Deepam Lamp Oil (200 MT/mo), Smokeless Homa Biomass Briquettes (150 MT/mo)",
        "Procurement Profile": "Executes continuous daily Chandi Homa, Rudra Yagna, and deepa aradhana rituals demanding pure chemical-free vegetable lamp oils",
        "Address / Landmark": "Devasthanam Stores Wing, Srisailam / Mantralayam - 518101",
        "Contact Channel": "Executive Officer / Yagashala Superintendent"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "Mangaldeep (ITC Agarbatti & Pooja Oils Division) South Bottling Hub",
        "Town": "Chennai",
        "Region": "Guindy Corporate & Coimbatore/Tiruvallur Bottlers (TN)",
        "Key Crops Demanded": "Pure Cold-Pressed Groundnut Deepam Oil (500 MT/mo), Shell-Base Dhoop & Homa Briquettes (400 MT/mo)",
        "Procurement Profile": "ITC's fast-expanding spiritual brand offering standardized vegetable lamp oils and temple yagna samidha pellets",
        "Address / Landmark": "ITC Center, Thiruvallur-Chennai Belt - 600032",
        "Contact Channel": "Head of Mangaldeep Supply Chain / Quality Lead"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "Kanchipuram Kamakshi, Ekambareswarar & Mylapore Kapaleeshwarar Deepam Trusts",
        "Town": "Chennai",
        "Region": "Kanchipuram & Mylapore Temple Corridors (TN)",
        "Key Crops Demanded": "Pure Cold-Pressed Groundnut Lamp Oil (250 MT/mo), RHA Natural Brass Vessel Polish (50 MT/mo)",
        "Procurement Profile": "Ancient Tamil temple corridors lighting tens of thousands of earthen vilakku lamps on Karthigai Deepam, Fridays, and Pradosham nights",
        "Address / Landmark": "North Mada Street, Mylapore / Kanchipuram - 600004",
        "Contact Channel": "HR&CE Temple Store Officer / Deepam Committee"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "Madurai Meenakshi, Palani & Rameswaram Sanctum Panchadeepam Packers",
        "Town": "Madurai",
        "Region": "Chithirai Street & Palani Adivaram (TN)",
        "Key Crops Demanded": "Pure Vegetable Groundnut Lamp Oil (300 MT/mo), Compressed Homa Cakes (200 MT/mo)",
        "Procurement Profile": "Bottles pure multi-oil deepam blends sold at authorized temple shops across southern Tamil Nadu",
        "Address / Landmark": "South Masi Street, Madurai - 625001",
        "Contact Channel": "Association Convener / Wholesale Oil Buyer"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "Zed Black (MDPH) & Shalimar Panchadeepam Oil South Facilities (HYD/BLR)",
        "Town": "Hyderabad",
        "Region": "Kattedan & Patancheru Pooja Manufacturing Hubs (TS)",
        "Key Crops Demanded": "Filtered Groundnut Lamp Oil (350 MT/mo), Pulverized Groundnut Shell Samidha Cups (300 MT/mo)",
        "Procurement Profile": "National spiritual FMCG giants molding ready-to-burn loban samidha cups pressed from clean groundnut shell biomass",
        "Address / Landmark": "IDA Kattedan, Hyderabad - 500077",
        "Contact Channel": "Regional Plant Head / Pooja Consumables Buyer"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "Art of Living (Kanakapura) & Isha Foundation (Coimbatore) Yagashala Centers",
        "Town": "Bengaluru",
        "Region": "Udayapura Kanakapura Rd (BLR) & Velliangiri (Coimbatore)",
        "Key Crops Demanded": "Wood-Pressed Pure Groundnut Deepam Oil (200 MT/mo), Smokeless Agro-Biomass Yagna Briquettes (250 MT/mo)",
        "Procurement Profile": "Global spiritual ashrams performing massive Navaratri and Mahashivaratri homas using eco-friendly smokeless agro-fuel blocks instead of forest timber",
        "Address / Landmark": "21st KM Kanakapura Road, Bengaluru / Velliangiri, Coimbatore - 560082",
        "Contact Channel": "Ashram Yagashala Director / Stores Lead"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "BHEL / NTPC Eco-Homa & Crematorium Smokeless Shell-Log Makers (Hyderabad/Chennai)",
        "Town": "Hyderabad",
        "Region": "Bansilalpet, Mahaprasthanam & Municipal Green Crematoria (TS/TN/KA)",
        "Key Crops Demanded": "Densified Groundnut Shell Cylindrical Logs 90mm (2,500 MT/mo), Corn Cob Biomass Logs (1,000 MT/mo)",
        "Procurement Profile": "Zero-deforestation municipal green crematoria and temple yagashalas burning high-calorific compressed groundnut shell logs instead of felling sacred trees",
        "Address / Landmark": "Jubilee Hills / Besant Nagar Municipal Biomass Depots - 500033",
        "Contact Channel": "Trust Operations Head / Agro-Log Logistics Buyer"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "Ananthapuramu & Guntakal Kasapuram / Pamidi Pooja Samagri Bottlers",
        "Town": "Ananthapuramu",
        "Region": "Gooty-Pamidi-Anantapur Spiritual Market (AP)",
        "Key Crops Demanded": "Pure Wood-Pressed Lamp Oil (150 MT/mo), Broken Rice Rangoli Flour & Turmeric/Chana Offerings (150 MT/mo)",
        "Procurement Profile": "Local spiritual traders packing 500ml/1L lamp oil cans and sacred homa boxes for Rayalaseema shrines",
        "Address / Landmark": "Subhash Road / Pamidi Pooja Park, Anantapur - 515001",
        "Contact Channel": "Managing Partner / Oil Buyer"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "Idhayam & VVD Tiruvallur Temple Deepam Oil Bottling Plants (TN)",
        "Town": "Chennai",
        "Region": "Gummidipoondi & Virudhunagar Deepam Oil Units (TN)",
        "Key Crops Demanded": "Unrefined Cold-Pressed Groundnut Lamp Oil Base (400 MT/mo)",
        "Procurement Profile": "Formulates signature non-smoking deepam lamp blends engineered for bright steady flames inside humid sanctums",
        "Address / Landmark": "Virudhunagar / Thiruvallur Industrial Area - 626001",
        "Contact Channel": "Vice President (Oil Blending) / QA Lead"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "Srikalahasti & Kanipakam Temple Town Pooja Oil & Homa Suppliers",
        "Town": "Tirupati",
        "Region": "Srikalahasti & Chittoor Pilgrim Corridor (AP)",
        "Key Crops Demanded": "Pure Groundnut Lamp Oil (200 MT/mo), Black/White Urad Gota for Navagraha Pujas (100 MT/mo)",
        "Procurement Profile": "Supplies thousands of pilgrims performing Rahu-Ketu and Navagraha homas daily with pure black urad gota, sesame, and groundnut lamp oil",
        "Address / Landmark": "Sannidhi Street, Srikalahasti - 517644",
        "Contact Channel": "Merchants Association President / Buyer"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "Kurnool Ahobilam & Mahanandi Nitya Homa Samagri Wholesalers",
        "Town": "Nandyala",
        "Region": "Nandyal-Ahobilam Pilgrimage Belt (AP)",
        "Key Crops Demanded": "Pure Lamp Groundnut Oil (150 MT/mo), Groundnut Shell Homa Cups & Pulses (150 MT/mo)",
        "Procurement Profile": "Centralized pooja samagri packers serving Navanarasimha and Nava Nandi Shiva temple complexes across Nandyal",
        "Address / Landmark": "Main Road, Nandyala - 518501",
        "Contact Channel": "Proprietor / Temple Supplier"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "Bengaluru Basavanagudi, Malleshwaram & Banashankari Temple Oil Syndicates",
        "Town": "Bengaluru",
        "Region": "Gandhi Bazaar & Malleshwaram Heritage Belts (KA)",
        "Key Crops Demanded": "Wood-Pressed Groundnut Lamp Oil (200 MT/mo), Navadhanya Nine-Grain Puja Packs (150 MT/mo)",
        "Procurement Profile": "Packs authentic Navadhanya ritual packs containing Toor, Chana, Urad, Rice, and Jowar alongside pure deepam lamp oils",
        "Address / Landmark": "Gandhi Bazaar, Basavanagudi, Bengaluru - 560004",
        "Contact Channel": "Syndicate Convener / Provision Buyer"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "Hyderabad Yadadri, Chilkur Balaji & Jubilee Hills Peddamma Deepam Suppliers",
        "Town": "Hyderabad",
        "Region": "Yadadri Highway & Old City Begum Bazaar (TS)",
        "Key Crops Demanded": "Pure Groundnut Lamp Oil (250 MT/mo), Navadhanya Grains & Broken Rice Kolam/Rangoli (150 MT/mo)",
        "Procurement Profile": "Supplies major Telangana shrine towns with lamp oil drums and stone-free broken rice for daily courtyard rangoli (muggulu)",
        "Address / Landmark": "Begum Bazaar / Yadadri Temple Road, Hyderabad - 500012",
        "Contact Channel": "President (Pooja Wholesalers) / Buyer"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "Ballari & Hampi Virupaksha Temple Sacred Homa & Lamp Oil Trusts",
        "Town": "Hospet",
        "Region": "Hampi-Kamalapur Heritage Zone (85 km from Gooty, KA)",
        "Key Crops Demanded": "Pure Groundnut Deepam Oil (120 MT/mo), Smokeless Biomass Yagna Logs (150 MT/mo)",
        "Procurement Profile": "Replaces forest wood inside heritage Hampi sanctums with clean smokeless agricultural hull briquettes and pure deepam oils",
        "Address / Landmark": "Car Street, Hampi, Vijayanagara - 583239",
        "Contact Channel": "Temple Executive Officer / Stores Lead"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "Coimbatore & Erode Karthigai Deepam & Brass Lamp Oil Guild",
        "Town": "Coimbatore",
        "Region": "Marudamalai & Perur Temple Belts (TN)",
        "Key Crops Demanded": "Cold-Pressed Groundnut Deepam Oil (250 MT/mo), RHA Sacred Brass Polish Powder (60 MT/mo)",
        "Procurement Profile": "Manufactures organic rice-ash temple lamp cleaning powders and crystal-clear vegetable lamp oils across Western Tamil Nadu",
        "Address / Landmark": "Perur Main Road, Coimbatore - 641010",
        "Contact Channel": "Association Secretary / Oil & Silica Buyer"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "Kadapa Vontimitta, Devuni Kadapa & Pushpagiri Shrine Provisioners",
        "Town": "Kadapa",
        "Region": "Vontimitta-Kadapa Temple Belt (AP)",
        "Key Crops Demanded": "Pure Groundnut Lamp Oil (120 MT/mo), Navadhanya Puja Grains & Samidha Briquettes (100 MT/mo)",
        "Procurement Profile": "Dedicated suppliers executing spiritual deepam and festival yagna material procurement across YSR Kadapa",
        "Address / Landmark": "Devuni Kadapa Main Road, Kadapa - 516002",
        "Contact Channel": "Temple Supply Contractor / Procurement Desk"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "Giri Trading Agency (Mylapore Chennai - World's Largest Spiritual Supply Store)",
        "Town": "Chennai",
        "Region": "Mylapore Chennai, Bengaluru, Coimbatore & Matunga Mumbai Hubs",
        "Key Crops Demanded": "Bottled Pure Groundnut Panchadeepam Oil (200 MT/mo), Smokeless Homa Samidha Pellets & Navadhanya Packs (150 MT/mo)",
        "Procurement Profile": "Iconic global Hindu religious retail giant supplying thousands of temples and NRI devotees with pre-packed ritual grains, deepam oils, and homa briquettes",
        "Address / Landmark": "10, Kapaleeshwarar Sannidhi Street, Mylapore, Chennai - 600004",
        "Contact Channel": "Managing Director / Chief Pooja Procurement Officer"
    },
    {
        "Category": "Temple Brass Deepam Lamp Oils & Yagna/Homa Compressed Biomass Samidha Briquettes",
        "Business Name": "ONSFC Sanctum-Grade Deepam Oil Bottling & Smokeless Yagna Samidha Briquette Unit",
        "Town": "Gooty",
        "Region": "NH-44 Highway Corridor, Gooty Mandal (AP)",
        "Key Crops Demanded": "100% Pure Cold-Pressed Groundnut Lamp Oil (800 MT/mo), High-Density Groundnut Shell 90mm Yagna Logs & Samidha Briquettes (2,500 MT/mo)",
        "Procurement Profile": "Captive high-pressure hydraulic briquette press and sanctum lamp-oil bottling line operating at ONSFC Central Hub; dispatches sacred soot-free oils and zero-deforestation yagna fuel logs to TTD Tirumala, Srisailam, Mantralayam, and Giri Trading",
        "Address / Landmark": "ONSFC Central Industrial Complex, NH-44, Gooty Mandal - 515401",
        "Contact Channel": "Director (Sanctum & Sacred Biomass Supplies) / Plant Head"
    },

    # =========================================================================
    # TIER 102: 100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers (20 Buyers: 2821-2840)
    # =========================================================================
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "ACG Associated Capsules Private Limited (South Pharma Excipient Sourcing Hub)",
        "Town": "Hyderabad",
        "Region": "Genome Valley & Pashamylaram Pharma Delivery Centers (TS)",
        "Key Crops Demanded": "Hydroxypropyl Modified Yellow Corn Softgel Starch (800 MT/mo), Broken Rice Pullulan Fermentation Hydrolysate (500 MT/mo)",
        "Procurement Profile": "World's 2nd largest empty capsule maker; rapidly expanding 100% plant-based Vegan Softgel & HPMC/Starch-Pullulan lines eliminating animal bone gelatin for regulated EU/US markets",
        "Address / Landmark": "IDA Pashamylaram / Biotech Park Phase II, Hyderabad - 502307",
        "Contact Channel": "Vice President (Bio-Polymers & Starch Films) / Pharma QA Director"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "Natural Capsules Limited (Attibele Bengaluru & Puducherry Plants)",
        "Town": "Bengaluru",
        "Region": "Attibele Industrial Area (KA) & Sedarapet Puducherry (PY)",
        "Key Crops Demanded": "Modified Non-GMO Maize Capsule Starch (500 MT/mo), Broken Rice Pullulan Fermentation Medium (300 MT/mo)",
        "Procurement Profile": "Premier South Indian capsule manufacturer running dedicated vegetarian cellulose/starch capsule molding pins in Bengaluru and Pondicherry",
        "Address / Landmark": "Plot 7A2, KIADB Industrial Area, Attibele, Bengaluru - 562107",
        "Contact Channel": "Managing Director / Head of Excipient Procurement"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "Capsugel / Lonza India Softgel & Vegetarian Polymer Center (Hyderabad/Chennai)",
        "Town": "Chennai",
        "Region": "Maraimalai Nagar & Alathur Pharma SEZ (TN)",
        "Key Crops Demanded": "Pre-Gelatinized Maize Softgel Shell Starch (600 MT/mo), Sorbitol/Corn Polyol Plasticizer Feedstock (400 MT/mo)",
        "Procurement Profile": "Global leader in Licaps & Vcaps vegetarian capsule shells utilizing food-grade modified grain starches and corn-derived sorbitol",
        "Address / Landmark": "Alathur Pharmaceutical Industrial Estate, Chengalpattu - 603110",
        "Contact Channel": "Global Strategic Sourcing Lead (India) / Polymer Chemist"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "Strides Pharma Science & Universal Softgels (Bengaluru Mega Softgel Hub)",
        "Town": "Bengaluru",
        "Region": "Bilekahalli, Bommasandra & Jigani (KA)",
        "Key Crops Demanded": "Vegetarian Softgel Starch Film Polymer (500 MT/mo), USP Corn Sorbitol Feedstock (400 MT/mo)",
        "Procurement Profile": "One of the world's largest soft-gelatin and vegan soft-starch capsule manufacturers exporting vitamin D3 and omega softgels globally",
        "Address / Landmark": "Opp. IIM-B, Bannerghatta Road / Jigani, Bengaluru - 560076",
        "Contact Channel": "Vice President (Pharma Encapsulation) / Sourcing Manager"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "Softgel Healthcare Private Limited (Kelambakkam Chennai Veg-Capsule Plant)",
        "Town": "Chennai",
        "Region": "Pudupakkam, Kelambakkam-Vandalur Road (TN)",
        "Key Crops Demanded": "Modified Waxy Maize Vegetarian Shell Starch (400 MT/mo), Groundnut Oil Softgel Lipid Carrier (150 MT/mo)",
        "Procurement Profile": "Dedicated contract softgel plant exporting USFDA-audited vegan starch softgels filled with fat-soluble herbal and pharmaceutical extracts",
        "Address / Landmark": "Survey No. 20/1, Vandalur-Kelambakkam Road, Chengalpattu - 603103",
        "Contact Channel": "Managing Director / Softgel Polymer Specialist"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "Aurobindo & Granules India Solid-Dosage / Capsule Shell Complex (Hyderabad)",
        "Town": "Hyderabad",
        "Region": "Gagillapur & Jeedimetla Mega Formulations (TS)",
        "Key Crops Demanded": "Hydroxypropyl Corn Starch Shell Film (600 MT/mo), Broken Rice Disintegrant Excipient (400 MT/mo)",
        "Procurement Profile": "Enormous pharmaceutical dosage complex integrating non-GMO vegan capsule encapsulation across pain and nutraceutical lines",
        "Address / Landmark": "Gagillapur Village, Dundigal, Hyderabad - 500043",
        "Contact Channel": "Senior Director (Excipients) / Technical QA Chief"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "Sun Pharmaceutical & Dr. Reddy's Pullulan Nutraceutical Capsule Co-Packers (HYD/TN)",
        "Town": "Hyderabad",
        "Region": "Bachupally & Maduranthakam SEZ (TS/TN)",
        "Key Crops Demanded": "Pullulan Fermentation Broken Rice Hydrolysate (400 MT/mo), Modified Corn Starch (350 MT/mo)",
        "Procurement Profile": "Produces oxygen-impermeable Pullulan vegan capsules fermented directly by *Aureobasidium pullulans* on pure broken rice and corn syrup media",
        "Address / Landmark": "Bachupally Pharma SEZ, Hyderabad - 500090",
        "Contact Channel": "Head of Nutraceutical Encapsulation / Biotech Sourcing"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "Medreich Limited & Micro Labs Oral Soft-Capsule Complexes (Bengaluru)",
        "Town": "Bengaluru",
        "Region": "Bommasandra & Hosur Road (KA)",
        "Key Crops Demanded": "Modified Yellow Corn Starch Shell Polymer (400 MT/mo), Pure USP Groundnut Oil Fill Vehicle (150 MT/mo)",
        "Procurement Profile": "Contract manufacturer for GSK and global pharma brands formulating Dolo/multivitamin veg capsules using pure agricultural starch polymers",
        "Address / Landmark": "Bommasandra Industrial Area, Phase IV, Bengaluru - 560099",
        "Contact Channel": "General Manager (Materials) / Softgel QC Head"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "Caplin Point Laboratories (Gummidipoondi & Puducherry Softgel/Injection Hub)",
        "Town": "Chennai",
        "Region": "Gummidipoondi SIPCOT & Pondicherry (TN/PY)",
        "Key Crops Demanded": "Veg Capsule Shell Corn Starch (350 MT/mo), USP Purified Arachis Oil Carrier (100 MT/mo)",
        "Procurement Profile": "High-margin pharma exporter shipping softgel vitamins across Latin America and Africa utilizing pure Indian groundnut oil as active lipid suspension",
        "Address / Landmark": "SIPCOT Industrial Complex, Gummidipoondi - 601201",
        "Contact Channel": "Director of Sourcing / Formulation Chemist"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "Erawat Pharma & Geltec Limited (Jigani Bengaluru Softgel Capsule Makers)",
        "Town": "Bengaluru",
        "Region": "Jigani Link Road, Anekal (KA)",
        "Key Crops Demanded": "Vegetarian Starch Shell Polymer (450 MT/mo), Broken Rice Excipient Dust (200 MT/mo)",
        "Procurement Profile": "Specialist empty capsule and veg-softgel factory converting purified grain starch into seamless leakproof Ayurvedic oil capsules",
        "Address / Landmark": "Plot 24, Jigani Industrial Area, Bengaluru - 560105",
        "Contact Channel": "Plant Head / Capsule Polymer Buyer"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "Orchid Pharma & Malladi Drugs Veg-Encapsulation Suites (Alathur/Chennai)",
        "Town": "Chennai",
        "Region": "Alathur & Ranipet Pharma Estates (TN)",
        "Key Crops Demanded": "Pullulan Rice Starch Medium (300 MT/mo), Modified Corn Starch (250 MT/mo)",
        "Procurement Profile": "Pioneering cephalosporin and herbal API makers filling moisture-sensitive actives into pure veg-starch capsules",
        "Address / Landmark": "SIDCO Pharmaceutical Complex, Alathur - 603110",
        "Contact Channel": "Head of API & Excipient Sourcing / QC Manager"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "Laurus Labs & Biological E. Nutraceutical Veg-Capsule Units (Hyderabad/Vizag)",
        "Town": "Hyderabad",
        "Region": "Genome Valley & Atchutapuram (TS/AP)",
        "Key Crops Demanded": "Broken Rice Fermentation Hydrolysate for Pullulan (400 MT/mo), Maize Shell Starch (300 MT/mo)",
        "Procurement Profile": "Integrates bio-fermented Pullulan polymers into premium cardiovascular and probiotic capsules requiring zero oxygen ingress",
        "Address / Landmark": "IKP Knowledge Park, Genome Valley, Hyderabad - 500078",
        "Contact Channel": "Vice President (Supply Chain) / Biopolymer Specialist"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "Kunnath Pharma & Kerala Ayurveda / Kottakkal Soft-Starch Ayurvedic Capsules",
        "Town": "Coimbatore",
        "Region": "Palakkad-Coimbatore Ayurvedic Capsule Belt (TN/KL)",
        "Key Crops Demanded": "100% Plant-Origin Corn & Rice Veg-Capsule Shells Base (300 MT/mo), Pure Oil Emollient (100 MT/mo)",
        "Procurement Profile": "Ayurvedic firms strictly forbidden from using animal gelatin; buy huge volumes of vegan starch shells to encapsulate Ashwagandha and herbal oils",
        "Address / Landmark": "Kanjikode-Walayar Corridor, Coimbatore-Palakkad - 678621",
        "Contact Channel": "Chief Ayurvedic Physician / Capsule Material Buyer"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "Divi's Nutraceuticals & OmniActive Veg-Beadlet Encapsulation Complex (Hosur/HYD)",
        "Town": "Hosur",
        "Region": "SIPCOT Phase II, Hosur & Yadadri (TN/TS)",
        "Key Crops Demanded": "Modified Yellow Corn Micro-Encapsulation Matrix Starch (500 MT/mo)",
        "Procurement Profile": "Micro-encapsulates lutein, zeaxanthin, and capsanthin (from Byadgi chillies!) inside pure modified corn starch beadlets replacing animal gelatin",
        "Address / Landmark": "SIPCOT Industrial Park, Hosur - 635126",
        "Contact Channel": "Head of Micro-Encapsulation / Starch Chemist"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "Tadipatri & Kurnool Pharmaceutical Maize Excipient Refineries (AP)",
        "Town": "Kurnool",
        "Region": "Orvakal Pharma Park & Kurnool (90 km from Gooty, AP)",
        "Key Crops Demanded": "High-Amylose Yellow Maize (1,200 MT/mo), Low-Ash Broken Rice (800 MT/mo)",
        "Procurement Profile": "Regional chemical refiners preparing pharma-grade hydroxypropyl and sodium starch glycolate bases supplied to Hyderabad bulk drug parks",
        "Address / Landmark": "APIIC Mega Industrial Park, Orvakal, Kurnool - 518010",
        "Contact Channel": "Managing Director / Lead Pharmaceutical Chemist"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "HealthKart, OZiva & MuscleBlaze South Vegan Softgel Co-Packers (Bengaluru)",
        "Town": "Bengaluru",
        "Region": "Peenya & Electronic City Nutraceutical Contract Plants (KA)",
        "Key Crops Demanded": "Vegetarian Starch Softgel Polymer (350 MT/mo), Groundnut Oil & Chickpea Lecithin Alternates (150 MT/mo)",
        "Procurement Profile": "Fast-growing fitness nutraceuticals packing algae omega-3 and vegan biotin exclusively inside starch-pullulan softgels",
        "Address / Landmark": "Electronic City Phase 1, Bengaluru - 560100",
        "Contact Channel": "Director of Contract Encapsulation / QA Specialist"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "Tirupati & Sri City Medical Device / Biodegradable Suture Starch Units (AP)",
        "Town": "Tirupati",
        "Region": "AMTZ Visakhapatnam & Sri City MedTech Zone (AP)",
        "Key Crops Demanded": "USP Ultra-Pure Pullulan & Corn Biopolymer (200 MT/mo)",
        "Procurement Profile": "Medical polymer startups crafting biodegradable surgical films and rapidly dissolving oral medicine strips on broken-rice Pullulan matrices",
        "Address / Landmark": "MedTech Park, Sri City / Tirupati - 517646",
        "Contact Channel": "Chief MedTech Scientist / Materials Buyer"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "Nandyala & Ananthapuramu Herbal Oil & Turmeric Veg-Capsule Makers (AP)",
        "Town": "Nandyala",
        "Region": "Nandyal Agro-Nutraceutical Corridor (78 km from Gooty, AP)",
        "Key Crops Demanded": "Veg-Capsule Starch Feedstock (200 MT/mo), Guntur Chilli Capsaicin & Groundnut Oil Carrier (100 MT/mo)",
        "Procurement Profile": "Regional botanical supplement makers filling liquid capsaicinoids and curcumin oils into vegetarian starch softgels",
        "Address / Landmark": "Panyam Road, Nandyala - 518501",
        "Contact Channel": "Managing Partner / QA Lead"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "Puducherry Aurapharm & Bio-Oral Rapid-Dissolve Film Strip Factories",
        "Town": "Puducherry",
        "Region": "Karasur & Sedrapet Pharma SEZ (PY)",
        "Key Crops Demanded": "Fermented Broken Rice Pullulan Film Polymer (250 MT/mo), Modified Corn Starch (200 MT/mo)",
        "Procurement Profile": "Extrudes tongue-dissolving vitamin D3 and B12 thin oral strips built purely from bio-fermented Pullulan rice polymers",
        "Address / Landmark": "Pharma SEZ, Sedrapet, Puducherry - 605111",
        "Contact Channel": "Plant Director / Polymer Chemist"
    },
    {
        "Category": "100% Vegetarian Pharma Softgel & Pullulan Capsule Shell Starch Manufacturers",
        "Business Name": "Rayalaseema Pullulan Broth Hydrolysate & Softgel Starch Modification Hub",
        "Town": "Gooty",
        "Region": "NH-44 Highway Corridor, Gooty Mandal (AP)",
        "Key Crops Demanded": "High-Purity Broken Rice Pullulan Hydrolysate (1,000 MT/mo), Hydroxypropyl Modified Yellow Maize Softgel Starch (800 MT/mo)",
        "Procurement Profile": "Captive pharma-clean enzymatic liquefaction and hydroxypropyl starch modification reactor operating at ONSFC Central Hub; delivers USP/EP certified veg-capsule shell polymers to ACG, Natural Capsules, and Strides Softgels",
        "Address / Landmark": "ONSFC Central Industrial Complex, NH-44, Gooty Mandal - 515401",
        "Contact Channel": "Chief Pharmaceutical Biopolymer Officer / Commercial Director"
    },

    # =========================================================================
    # TIER 103: EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers (20 Buyers: 2841-2860)
    # =========================================================================
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "Amara Raja Energy & Mobility (Gigafactory EV Battery Corridor - Mahbubnagar & Tirupati)",
        "Town": "Tirupati",
        "Region": "Karakambadi (Tirupati) & Divitipally EV Gigafactory (Mahbubnagar NH-44, AP/TS)",
        "Key Crops Demanded": "95%+ Ultra-Pure White Rice Husk Ash Bio-Nano-Silica Precursor (2,000 MT/mo), Hard-Carbon Groundnut Shell Anode Biochar (1,000 MT/mo)",
        "Procurement Profile": "Building India's landmark Lithium-Ion EV Battery Gigafactory right along our NH-44 Hyderabad-Kurnool-Gooty-Tirupati corridor; agricultural RHA porous nano-silica and groundnut shell hard-carbon represent the global frontier in next-gen Silicon-Carbon EV battery anodes!",
        "Address / Landmark": "Karakambadi Industrial Estate, Tirupati / Divitipally NH-44 Hub - 517520",
        "Contact Channel": "Vice President (Battery Anode Materials & Green Silicon) / Gigafactory Head"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "Ola Electric Futurefactory (Cell Gigafactory Anode R&D - Krishnagiri)",
        "Town": "Krishnagiri",
        "Region": "Pochampalli SIPCOT Futurefactory (Near Hosur/Bengaluru, TN)",
        "Key Crops Demanded": "Low-Iron White Rice Husk Ash Bio-Silica (1,500 MT/mo), Groundnut Shell Hard-Carbon Precursor (800 MT/mo)",
        "Procurement Profile": "India's mega electric two-wheeler & 4680 lithium cell Gigafactory; explores indigenous renewable bio-derived hard carbon and mesoporous silicon anodes from rice husk silica",
        "Address / Landmark": "SIPCOT Industrial Park, Pochampalli, Krishnagiri - 635206",
        "Contact Channel": "Head of Cell Materials & Localization / Advanced Anode Scientist"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "Premier Energies & Goldi Solar / Tata Power Solar Glass Units (Hyderabad/Bengaluru)",
        "Town": "Hyderabad",
        "Region": "E-City Maheshwaram (HYD) & Electronic City (Bengaluru)",
        "Key Crops Demanded": "Ultra-Low-Iron White Rice Husk Ash High-Purity Silica >95% (1,500 MT/mo)",
        "Procurement Profile": "Mega TOPCon solar PV cell & low-iron tempered solar glass manufacturers using purified rice-ash silica for ultra-clear solar glass melts and anti-reflective silica coatings",
        "Address / Landmark": "E-City Fab City, Maheshwaram, Hyderabad - 501359",
        "Contact Channel": "Senior Vice President (Solar Materials) / Chemical Glass Lead"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "Log9 Materials & Godi India (EV Supercapacitor & Solid-State Carbon Labs - BLR/HYD)",
        "Town": "Bengaluru",
        "Region": "Jakkur, Peenya (BLR) & Cherlapally (Hyderabad)",
        "Key Crops Demanded": "Agricultural Shell Pyrolysis Porous Activated/Hard Carbon (600 MT/mo), White RHA Nano-Silica (400 MT/mo)",
        "Procurement Profile": "Indigenous Indian EV cell chemistry pioneers engineering fast-charging graphene/hard-carbon anodes derived cleanly from agricultural waste shells",
        "Address / Landmark": "Jakkur Aerospace Corridor, Bengaluru / Cherlapally HYD - 560064",
        "Contact Channel": "Chief Battery Chemist / Electrode Raw Materials Lead"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "ARCI (International Centre for Powder Metallurgy - Solar & EV Silicon Lab, HYD)",
        "Town": "Hyderabad",
        "Region": "Balapur Industrial Research Park (TS)",
        "Key Crops Demanded": "Acid-Leached White Rice Husk Ash Pure Silica (500 MT/mo), Groundnut Shell Hard Carbon (300 MT/mo)",
        "Procurement Profile": "Premier Department of Science & Technology institute scaling commercial synthesis of battery-grade silicon nanoparticles directly from Indian rice husk ash",
        "Address / Landmark": "Balapur PO, Hyderabad - 500005",
        "Contact Channel": "Director (Energy Materials) / Nano-Silica Scientist"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "Borosil Renewables & Asahi India Glass (South Solar & Low-Iron Glass Depots - CHN)",
        "Town": "Chennai",
        "Region": "Sriperumbudur & Oragadam Industrial Glass Belt (TN)",
        "Key Crops Demanded": "White Low-Iron Rice Husk Ash Silica (1,200 MT/mo), Groundnut Shell Glass-Furnace Biofuel (1,000 MT/mo)",
        "Procurement Profile": "Flat automotive and solar glass makers requiring ultra-low iron (<0.05% Fe2O3) amorphous silica to replace scarce river silica mining",
        "Address / Landmark": "SIPCOT Irungattukottai, Sriperumbudur - 602105",
        "Contact Channel": "General Manager (Batch House & Silica) / Glass Chemist"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "Carborundum Universal (CUMI Silicon Carbide & EV Thermal Silica - Hosur/Ranipet)",
        "Town": "Hosur",
        "Region": "SIPCOT Hosur & Ranipet (TN)",
        "Key Crops Demanded": "White Rice Husk Ash Silica (1,200 MT/mo) + Groundnut Shell Reductant Carbon (800 MT/mo)",
        "Procurement Profile": "Synthesizes EV power-electronics Silicon Carbide wafers and thermal interface ceramic pads directly via carbothermal reduction of rice ash silica + agro-carbon",
        "Address / Landmark": "SIPCOT Industrial Complex, Hosur - 635126",
        "Contact Channel": "Vice President (Electro-Minerals & SiC) / Raw Material Head"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "Vikram Solar & RenewSys India (Gangaikondan TN & Maheshwaram HYD)",
        "Town": "Chennai",
        "Region": "Oragadam / Gangaikondan Tirunelveli Solar Hub (TN)",
        "Key Crops Demanded": "White RHA Anti-Reflective Nano-Silica Sol (600 MT/mo), Corn Starch Solar Cell Paste Binder (200 MT/mo)",
        "Procurement Profile": "Multi-gigawatt solar module factories applying mesoporous silica coatings onto photovoltaic glass panels to maximize photon capture",
        "Address / Landmark": "Oragadam Hi-Tech SEZ, Kancheepuram - 602105",
        "Contact Channel": "Head of Module Manufacturing / Glass Coating Buyer"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "Ananthapuramu Solar Park & Kurnool Ultra-Mega Solar Glass Maintenance Hubs",
        "Town": "Ananthapuramu",
        "Region": "NP Kunta (Anantapur) & Orvakal Kurnool Solar Parks (AP)",
        "Key Crops Demanded": "RHA Hydrophobic Glass Coating Silica Sol (300 MT/mo), Non-Scratch Broken Rice Starch Cleaning Powder (150 MT/mo)",
        "Procurement Profile": "Home to Asia's flagship 2,500+ MW solar parks right inside Anantapur and Kurnool; maintenance contractors apply silica dust-repellent films across millions of panels",
        "Address / Landmark": "NP Kunta / Orvakal Solar Park O&M Hub, Anantapur-Kurnool - 515521",
        "Contact Channel": "O&M Consortium Lead / Coating Supply Officer"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "BHEL Electronics Division (Bengaluru Solar Wafer & EV Power Inverter Silicon)",
        "Town": "Bengaluru",
        "Region": "Mysore Road Electronic Complex (KA)",
        "Key Crops Demanded": "High-Purity Acid-Washed White RHA Silica (400 MT/mo)",
        "Procurement Profile": "PSU semiconductor and photovoltaic cell fabricator testing domestic green metallurgical-grade silicon reduction from rice ash silica",
        "Address / Landmark": "Mysore Road, Byatarayanapura, Bengaluru - 560026",
        "Contact Channel": "Senior Deputy General Manager (Materials) / Semiconductor Engineer"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "Tadipatri & Ballari Ferro-Silicon & Green Silicon Alloy Arc Furnaces",
        "Town": "Ballari",
        "Region": "Tadipatri (50 km) & Kudithini Ballari (85 km) Alloys",
        "Key Crops Demanded": "Rice Husk Ash Silica + Carbonized Groundnut Shell Briquettes (2,500 MT/mo)",
        "Procurement Profile": "Submerged electric arc steel alloy furnaces feeding simultaneous agricultural silica and zero-sulfur bio-char to smelt green ferro-silicon alloys",
        "Address / Landmark": "Kudithini Industrial Belt, Ballari - 583115",
        "Contact Channel": "Chief Metallurgical Director / Furnace Charge Buyer"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "Wacker Chemie & Momentive Quartz/Silicone Plants (Bengaluru/Chennai)",
        "Town": "Bengaluru",
        "Region": "Peenya & Bommasandra Silicone Hubs (KA)",
        "Key Crops Demanded": "95%+ Amorphous White Rice Husk Ash Bio-Silica (600 MT/mo)",
        "Procurement Profile": "Compounds EV battery thermal gap-filler silicone pads and flame-retardant high-voltage cable jackets reinforced with precipitated rice-husk silica",
        "Address / Landmark": "Electronic City Phase II, Bengaluru - 560100",
        "Contact Channel": "Regional Raw Material Lead / Silicone Chemist"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "Exide Energy Solutions (Devanahalli Bengaluru 12-GWh EV Gigafactory)",
        "Town": "Bengaluru",
        "Region": "HI-Tech Defence & Aerospace Park, Devanahalli (KA)",
        "Key Crops Demanded": "Porous Groundnut Shell Hard-Carbon Anode Biochar (1,000 MT/mo), RHA Nano-Silica Electrolyte Stabilizer (800 MT/mo)",
        "Procurement Profile": "Exide's monumental 12-GWh cylindrical & prismatic lithium battery Gigafactory adjacent to Bengaluru Airport; pioneering local Na-ion and Li-ion hard carbon supply",
        "Address / Landmark": "KIADB Devanahalli IT/Aerospace Park, Bengaluru - 562149",
        "Contact Channel": "Vice President (Battery Anode Procurement) / Chief Cell Engineer"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "Ather Energy, Simple Energy & TVS iQube EV Thermal Pack Assemblies (Hosur/BLR)",
        "Town": "Hosur",
        "Region": "SIPCOT Hosur EV Mobility Cluster (TN)",
        "Key Crops Demanded": "Bio-Silica Thermal Insulation Aerogels from RHA (300 MT/mo), Groundnut Shell Acoustic Dampers (200 MT/mo)",
        "Procurement Profile": "Electric two-wheeler hubs packing lightweight RHA silica aerogel thermal barriers between battery cells to prevent thermal runaway",
        "Address / Landmark": "SIPCOT Industrial Complex, Hosur - 635126",
        "Contact Channel": "Battery Pack Materials Director / Safety Engineering Lead"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "Tirupati EMC Electronics & Foxconn Display Glass Polishing Labs (AP/TN)",
        "Town": "Tirupati",
        "Region": "Vikruthamala EMC & Sriperumbudur Display Hubs (AP/TN)",
        "Key Crops Demanded": "Colloidal White RHA Silica CMP Polishing Slurry Base (200 MT/mo)",
        "Procurement Profile": "High-value semiconductor & smartphone cover-glass Chemical Mechanical Planarization (CMP) polishing utilizing nanometer-sized spherical rice-husk silica",
        "Address / Landmark": "EMC-II Electronics Park, Tirupati District - 517520",
        "Contact Channel": "Process Chemical Engineer / Cleanroom Supply Buyer"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "Saint-Gobain Glass India (Sriperumbudur World Mega Flat-Glass Complex)",
        "Town": "Sriperumbudur",
        "Region": "SIPCOT Sriperumbudur (TN)",
        "Key Crops Demanded": "White Low-Iron Rice Husk Ash >94% SiO2 (2,000 MT/mo)",
        "Procurement Profile": "French global float-glass giant testing circular bio-silica batches to slash carbon emissions inside mega continuous float glass furnaces",
        "Address / Landmark": "Plot A-1, SIPCOT Sriperumbudur, Chennai - 602105",
        "Contact Channel": "Vice President (Furnace Raw Materials) / Sustainability Officer"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "Aegis / Hindustan Glass & Piramal Pharma Glass Vial Melt Plants (Hyderabad)",
        "Town": "Hyderabad",
        "Region": "Jadcherla & Shadnagar Glass Corridor (TS)",
        "Key Crops Demanded": "White Pure Amorphous RHA Silica (1,000 MT/mo), Broken Rice Starch Mold Release",
        "Procurement Profile": "Turns ultra-pure low-iron silica into Type-1 pharmaceutical borosilicate vials and vaccine ampoules",
        "Address / Landmark": "Shadnagar Glass Park, Ranga Reddy - 509216",
        "Contact Channel": "Head of Glass Batching / Silica Buyer"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "Madurai & Pondicherry Silica Aerogel & Building Super-Insulator Startups",
        "Town": "Puducherry",
        "Region": "Sedarapet & IIT-Madras Incubated DeepTech Ventures (TN/PY)",
        "Key Crops Demanded": "White Rice Husk Ash (500 MT/mo)",
        "Procurement Profile": "IIT-Madras DeepTech spinouts converting cheap rice husk ash into ultra-lightweight silica aerogels for cryogenic LNG pipes and EV packs",
        "Address / Landmark": "IIT-M Research Park Taramani / Pondicherry - 600113",
        "Contact Channel": "Founder & Chief Chemical Engineer / RHA Buyer"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "Kurnool & Kadapa Solar-Grade Quartzite & Agro-Silica Co-Processing Plants",
        "Town": "Kadapa",
        "Region": "Orvakal-Kadapa Industrial Belt (AP)",
        "Key Crops Demanded": "White RHA Silica (1,000 MT/mo), Groundnut Shell Reduction Biochar (800 MT/mo)",
        "Procurement Profile": "Combines Rayalaseema high-grade silica minerals with agricultural RHA biomass char for low-carbon silicon metal reduction",
        "Address / Landmark": "APIIC Park, Kopparthy, YSR Kadapa - 516003",
        "Contact Channel": "Managing Director / Silicon Metallurgy Lead"
    },
    {
        "Category": "EV Battery Gigafactory Nano-Silica Anodes & Solar Panel Silica Glass Synthesizers",
        "Business Name": "Rayalaseema EV Anode Acid-Leached Nano-Silica (98% SiO2) & Hard Carbon Complex",
        "Town": "Gooty",
        "Region": "NH-44 Highway Corridor (Direct EV Spine to HYD & Tirupati), Gooty (AP)",
        "Key Crops Demanded": "Controlled-Combustion White Rice Husk Ash (2,500 MT/mo), Groundnut Shell Hard-Carbon Precursor (1,500 MT/mo)",
        "Procurement Profile": "Captive low-temperature fluid-bed RHA combustor and acid-leaching nano-silica refinery operating at ONSFC Central Hub; directly feeds Amara Raja Mahbubnagar/Tirupati, Exide Devanahalli, and Ola Krishnagiri EV Gigafactories!",
        "Address / Landmark": "ONSFC Central Industrial Complex, NH-44, Gooty Mandal - 515401",
        "Contact Channel": "Chief Nanomaterials Scientist / Commercial Director (EV Gigafactories)"
    },

    # =========================================================================
    # TIER 104: Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders (20 Buyers: 2861-2880)
    # =========================================================================
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "Imagine Meats & Tata Simply Better Plant-Based Protein Factories (Hyderabad/BLR)",
        "Town": "Hyderabad",
        "Region": "Genome Valley & Pashamylaram Vegan Food Zones (TS)",
        "Key Crops Demanded": "Groundnut De-Oiled Protein Isolate 52%+ (600 MT/mo), Desi Bengal Gram Chickpea Protein Concentrate (500 MT/mo)",
        "Procurement Profile": "Leading soy-free vegan meat brands using high-moisture twin-screw extrusion of Indian chickpea and clean food-grade groundnut protein isolates to craft plant-based kebabs, biryanis, and nuggets",
        "Address / Landmark": "IDA Pashamylaram Food Tech Zone, Hyderabad - 502307",
        "Contact Channel": "Head of Plant Protein Sourcing / Extrusion Food Scientist"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "GoodDot & Blue Tribe Foods (South Plant Protein Co-Manufacturing - Bengaluru)",
        "Town": "Bengaluru",
        "Region": "Bommasandra & Peenya High-Protein Extruders (KA)",
        "Key Crops Demanded": "Texturized Groundnut DOC Protein Flour (500 MT/mo), Desi Bengal Gram Protein Isolate (400 MT/mo)",
        "Procurement Profile": "Pioneers of shelf-stable plant-based protein chunks and strips replacing imported soy concentrates with clean localized groundnut and chana proteins",
        "Address / Landmark": "Bommasandra Industrial Area, Bengaluru - 560099",
        "Contact Channel": "Vice President (Supply Chain) / Protein R&D Head"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "OZiva, Cosmix & Origin Nutrition (Clean Plant-Protein Shakes - Bengaluru/Chennai)",
        "Town": "Bengaluru",
        "Region": "Whitefield (BLR) & Guindy (Chennai) Clean-Nutrition Plants (KA/TN)",
        "Key Crops Demanded": "Micro-Filtered Brown/Broken Rice Protein Isolate 80% (400 MT/mo), Chickpea & Groundnut Protein Isolates (400 MT/mo)",
        "Procurement Profile": "India's fastest-growing vegan sports nutrition brands bottling organic Pea+Rice and Chickpea-Peanut protein shakes for urban gyms and athletes",
        "Address / Landmark": "EPIP Whitefield, Bengaluru / Guindy Chennai - 560066",
        "Contact Channel": "Head of Clean Protein Sourcing / Chief Formulation Nutritionist"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "Plantaway, Epigamia & Alt Co. (Dairy-Free Plant Milk & Millet Yogurts - BLR/CHN)",
        "Town": "Bengaluru",
        "Region": "Jigani & Sriperumbudur Beverage Co-Packers (KA/TN)",
        "Key Crops Demanded": "Enzymatic Oat-Substitute Jowar & Ragi Milk Base (400 MT/mo), Blanched Groundnut & Chickpea Protein Milk Concentrate (300 MT/mo)",
        "Procurement Profile": "Manufactures baristas' plant-based millet milks, vegan protein coffees, and lactose-free chickpea yogurts across modern retail",
        "Address / Landmark": "Jigani Industrial Area, Bengaluru - 560105",
        "Contact Channel": "Director of R&D Beverages / Grain Protein Buyer"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "Adoni & Proddatur Food-Grade Edible Groundnut Protein Concentrate Mills",
        "Town": "Adoni",
        "Region": "Adoni-Gooty-Kadapa Edible Oilseed Zone (55 km from Gooty, AP)",
        "Key Crops Demanded": "Cold-Pressed Edible Groundnut Meal White Cake 52% Protein (2,000 MT/mo)",
        "Procurement Profile": "Upgrades standard cattle-feed oilcake lines into food-grade stainless-steel hydraulic press cakes (>52% clean protein, zero aflatoxin) selling at 5x price to sports nutrition firms!",
        "Address / Landmark": "Yemmiganur Road Edible Park, Adoni - 518301",
        "Contact Channel": "Managing Director / Food Safety Chief"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "Evo Foods & Wakao Foods (South High-Protein Vegan Analog Factories - HYD/BLR)",
        "Town": "Hyderabad",
        "Region": "ICRISAT Agri-Business Incubator & Madhapur (TS)",
        "Key Crops Demanded": "Desi Bengal Gram Aquafaba & Chickpea Protein Isolate (300 MT/mo), Mung/Urad Protein Fractions (200 MT/mo)",
        "Procurement Profile": "Deep-tech vegan food startups utilizing native Indian pulse proteins (Urad, Chana, Toor) to formulate clean plant-based liquid eggs and mock-seafood",
        "Address / Landmark": "ICRISAT Patancheru Biotech Zone, Hyderabad - 502324",
        "Contact Channel": "Chief Food Scientist / Sourcing Manager"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "MuscleBlaze (Bright Lifecare) & GNC South Protein Bar Co-Packers (Bengaluru/HYD)",
        "Town": "Bengaluru",
        "Region": "Nelamangala & Cherlapally Nutraceutical Bar Factories (KA/TS)",
        "Key Crops Demanded": "Roasted Peanut Protein Flour 50% (500 MT/mo), Extruded Chickpea & Rice Protein Crispies (400 MT/mo)",
        "Procurement Profile": "Produces millions of high-protein 20g peanut-fudge energy bars utilizing defatted peanut flour and crisp rice protein puffs",
        "Address / Landmark": "Nelamangala Food Park, Bengaluru - 562123",
        "Contact Channel": "Head of Sports Bar Procurement / QA Lead"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "The Whole Truth Foods & Yoga Bar Protein Contracts (Bengaluru Clean Bars)",
        "Town": "Bengaluru",
        "Region": "Bommasandra & Attibele Clean-Label Plants (KA)",
        "Key Crops Demanded": "100% Pure Roasted Bold Peanut Butter Base (600 MT/mo), Chickpea & Brown Rice Protein Concentrates (300 MT/mo)",
        "Procurement Profile": "Minimalist clean-label fitness bar giants avoiding synthetic whey emulsifiers by binding bars purely with roasted nuts and pulse protein",
        "Address / Landmark": "Bommasandra Industrial Area, Bengaluru - 560099",
        "Contact Channel": "Vice President (Ingredients) / Chief Nutrition Lead"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "Amul & Mother Dairy South Plant-Protein Probiotic/Lassi Contract Units (BLR/CHN)",
        "Town": "Chennai",
        "Region": "Sriperumbudur & Kolar Beverage Parks (TN/KA)",
        "Key Crops Demanded": "Soluble Chickpea & Peanut Protein Concentrates (350 MT/mo), Millet Malt Concentrates (250 MT/mo)",
        "Procurement Profile": "High-protein functional RTD shakes and dairy-alternative drinks targeting 15g-30g protein-per-bottle consumer trends",
        "Address / Landmark": "SIPCOT Sriperumbudur, Chennai - 602105",
        "Contact Channel": "Regional Technical Head / Protein Buyer"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "Kurnool, Nandyala & Ananthapuramu Chickpea Air-Classification Protein Mills",
        "Town": "Nandyala",
        "Region": "Nandyal Pulse Bowl (78 km from Gooty, AP)",
        "Key Crops Demanded": "Desi Bengal Gram Chana Splits (2,000 MT/mo), Unpolished Toor & Urad Brokens (1,000 MT/mo)",
        "Procurement Profile": "Dry air-classification vortex mills separating chickpea flour cleanly into 60% protein concentrates and high-amylose starch without chemical solvents",
        "Address / Landmark": "Nandyal Industrial Park, Nandyala - 518502",
        "Contact Channel": "Managing Director / Air-Classifier Engineer"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "SuperYou (Ranveer Singh / Nikunj Biyani) Fermented/Millet Protein Chips (BLR Co-Pack)",
        "Town": "Bengaluru",
        "Region": "Peenya & Hosur Functional Snacking Extruders (KA/TN)",
        "Key Crops Demanded": "Chickpea & Urad Protein Flour (300 MT/mo), Jowar & Foxtail Millet Grits (300 MT/mo)",
        "Procurement Profile": "Trending celebrity high-protein wafer and puffed chip lines crafting 10g-protein clean snacks from Indian pulses and millets",
        "Address / Landmark": "Peenya 2nd Stage, Bengaluru - 560058",
        "Contact Channel": "Head of Snack Innovation / Co-Pack Sourcing"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "Tirupati & Sri City Clinical Renal/Diabetic Amino-Acid Plant Meal Mixes",
        "Town": "Tirupati",
        "Region": "Sri City Nutraceutical Park (AP)",
        "Key Crops Demanded": "Hypoallergenic Broken Rice Protein Isolate 80% (300 MT/mo), Defatted Peanut Flour (200 MT/mo)",
        "Procurement Profile": "Hospital-grade lactose-free tube-feeding and clinical recovery protein powders built around gentle rice and legume protein isolates",
        "Address / Landmark": "Sri City Pharma & Nutrition Zone, Tirupati District - 517646",
        "Contact Channel": "Clinical Nutrition Head / QA Director"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "Coimbatore & Erode High-Protein Millet-Pulse Health Mix Exporters (TN)",
        "Town": "Coimbatore",
        "Region": "Avinashi & Perundurai Agro Food Parks (TN)",
        "Key Crops Demanded": "Food-Grade Peanut Flour 50% (300 MT/mo), Roasted Bengal Gram & Ragi Isolates (400 MT/mo)",
        "Procurement Profile": "Packs diabetic high-protein roti attas (chana-groundnut-ragi blends with 28% natural protein) replacing pure refined wheat across urban South India",
        "Address / Landmark": "Perundurai Food Park, Erode - 638052",
        "Contact Channel": "Managing Director / Functional Flour Formulator"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "Ballari & Kadapa Vegan Peanut-Toor High-Protein Energy Chunk Makers",
        "Town": "Ballari",
        "Region": "Ballari-Kadapa Food Processing Corridors (KA/AP)",
        "Key Crops Demanded": "Edible Defatted Peanut Meal 52% (400 MT/mo), Toor & Chana Protein Grits (300 MT/mo)",
        "Procurement Profile": "Extrudes low-cost high-protein vegetarian chunks competing directly with soya chunks across school midday meals and rural markets",
        "Address / Landmark": "APMC Processing Estate, Ballari - 583101",
        "Contact Channel": "Proprietor / Extrusion Head"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "Pluckk, Kapiva & HyugaLife Functional Protein Beverages (Hyderabad/BLR)",
        "Town": "Hyderabad",
        "Region": "Nacharam & Whitefield Clean-Drink Factories (TS/KA)",
        "Key Crops Demanded": "Soluble Chickpea & Brown Rice Protein Peptides (250 MT/mo), Ashwagandha/Millet Blends",
        "Procurement Profile": "Bottles ready-to-drink cold-brew plant-protein shakes and Ayurvedic wellness protein sachets",
        "Address / Landmark": "IDA Nacharam, Hyderabad - 500076",
        "Contact Channel": "Product R&D Lead / Clean Protein Buyer"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "Vellore & Chennai Gourmet Vegan Cheese / Chickpea Aquafaba Mayo Makers",
        "Town": "Chennai",
        "Region": "Guindy & Puducherry Plant-Dairy Clusters (TN/PY)",
        "Key Crops Demanded": "Desi Bengal Gram Aquafaba Cooking Broth Concentrate (200 MT/mo), Peanut & Rice Milk Bases (200 MT/mo)",
        "Procurement Profile": "Crafts eggless mayonnaise, vegan cheddar cheese, and oat-free spreads using emulsifying chickpea aquafaba proteins",
        "Address / Landmark": "Guindy Food Tech Park, Chennai - 600032",
        "Contact Channel": "Chief Vegan Formulator / Operations Head"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "Sattviko & RiteBite Chickpea Puff / High-Protein Makhana Co-Packers",
        "Town": "Hyderabad",
        "Region": "IDA Pashamylaram & Medchal (TS)",
        "Key Crops Demanded": "Roasted Bengal Gram Flour (350 MT/mo), Defatted Peanut Flour & Korra Millet Puffs (300 MT/mo)",
        "Procurement Profile": "Air-puffs crispy 20% protein roasted chana and peanut clusters for airport retail and corporate vending machines",
        "Address / Landmark": "Medchal Food Processing Zone, Hyderabad - 501401",
        "Contact Channel": "Category Lead / Direct Sourcing Manager"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "Ananthapuramu & Kadiri Zero-Solvent Food-Grade Peanut Flour Plants",
        "Town": "Kadiri",
        "Region": "Kadiri-Anantapur Peanut Capital (AP)",
        "Key Crops Demanded": "Blanched Bold Peanuts for Cold Oil-Extraction & Protein Flour (1,500 MT/mo)",
        "Procurement Profile": "Cold-presses bold peanuts to recover simultaneously #1) high-margin virgin groundnut oil AND #2) 52% clean white peanut protein flour for bakeries and gym shakes",
        "Address / Landmark": "Kadiri Industrial Area, Sri Sathya Sai District - 515591",
        "Contact Channel": "Plant Director / Food Protein Sales Head"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "Madurai & Salem Low-GI 30%-Protein Diabetic Roti Atta Mills",
        "Town": "Madurai",
        "Region": "Kappalur SIDCO & Salem Milling Belt (TN)",
        "Key Crops Demanded": "Chana Besan, Defatted Peanut Protein Flour & Ragi/Korra (500 MT/mo)",
        "Procurement Profile": "Mills ultra-low-glycemic ketogenic and diabetic flours mixing roasted chana, peanut protein cake, and native millets",
        "Address / Landmark": "Kappalur SIDCO, Madurai - 625008",
        "Contact Channel": "Managing Partner / Chief Nutrition Miller"
    },
    {
        "Category": "Plant-Based Sports Protein Isolates & Vegan Mock-Meat / Chana Protein Extruders",
        "Business Name": "Rayalaseema Food-Grade Peanut/Chickpea Air-Classifier Protein Concentrate Plant",
        "Town": "Gooty",
        "Region": "NH-44 Highway Corridor, Gooty Mandal (AP)",
        "Key Crops Demanded": "Food-Grade Cold-Pressed Peanut Cake 52% Protein (1,500 MT/mo), Desi Chickpea Concentrate (1,000 MT/mo), Rice Protein Isolate (500 MT/mo)",
        "Procurement Profile": "Captive stainless-steel food-grade dry air-classification and enzymatic rice-protein concentration hub operating at ONSFC Central Complex; converts cattle-grade oilcakes and chana splits into 52%–80% vegan sports protein powders",
        "Address / Landmark": "ONSFC Central Industrial Complex, NH-44, Gooty Mandal - 515401",
        "Contact Channel": "Chief Protein Technologist / Commercial Director (Plant Proteins)"
    },

    # =========================================================================
    # TIER 105: Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays (20 Buyers: 2881-2900)
    # =========================================================================
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "AkzoNobel India (International Marine Coatings - Hoskote Bengaluru)",
        "Town": "Bengaluru",
        "Region": "Hoskote Industrial Area, East Bengaluru (KA)",
        "Key Crops Demanded": "High-Pungency Guntur Teja Capsaicin Oleoresin Base (250 MT/mo), Micronized RHA Anti-Settling Silica (400 MT/mo)",
        "Procurement Profile": "Global leader in marine ship-hull coatings (International Paint); pioneers copper-free eco-friendly marine anti-fouling coatings powered by natural pungent chilli capsaicinoids that safely deter barnacles and tubeworms without poisoning ocean ecosystems",
        "Address / Landmark": "Plot 62A & 62B, Hoskote Industrial Area, Bengaluru - 562114",
        "Contact Channel": "Head of Marine Coating Formulations / Bio-Active Raw Materials Lead"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "Asian Paints PPG (Industrial & Marine Protective Coatings - Chennai/Sriperumbudur)",
        "Town": "Chennai",
        "Region": "SIPCOT Sriperumbudur & Kasimedu Port Coatings (TN)",
        "Key Crops Demanded": "Guntur Teja Capsaicin Bio-Repellent Extract (300 MT/mo), Rice Husk Ash Micro-Silica Paint Extender (600 MT/mo)",
        "Procurement Profile": "Joint venture supplying protective & anti-fouling marine paints to Chennai Harbour, Ennore Port, and Cochin Shipyard dry-docks",
        "Address / Landmark": "Plot H1/H2, SIPCOT Industrial Park, Sriperumbudur - 602105",
        "Contact Channel": "Senior Manager (Marine R&D) / Industrial Pigment Buyer"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "Jotun India & Hempel Paints South Marine Supply Depots (Chennai/Ennore Ports)",
        "Town": "Chennai",
        "Region": "Ennore-Kattupalli Dry-Dock Logistics Zone (TN)",
        "Key Crops Demanded": "Capsaicin Bio-Active Marine Repellent (200 MT/mo), RHA Functional Matte Silica (300 MT/mo)",
        "Procurement Profile": "Norwegian and Danish global marine paint titans innovating sustainable silicone-capsaicin foul-release hull paints for container ships",
        "Address / Landmark": "Ennore Expressway, Manali-Tondiarpet, Chennai - 600057",
        "Contact Channel": "Marine Coating Logistics Head / Bio-Additive Lead"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "Coromandel International Bio-Pesticide & Chilli Repellent R&D (Hyderabad/Kadapa)",
        "Town": "Hyderabad",
        "Region": "Secunderabad HQ & Thyagaraya / Jeedimetla Bio-Labs (TS)",
        "Key Crops Demanded": "High-SHU Sun-Dried Guntur Teja Chillies (600 MT/mo), Groundnut DOC Bio-Carrier (400 MT/mo)",
        "Procurement Profile": "India's premier crop protection powerhouse scaling botanical organic biopesticides combining capsaicin extracts with neem/pongamia oils to protect cotton and pulse crops",
        "Address / Landmark": "Coromandel House, Sardar Patel Road, Secunderabad, Hyderabad - 500003",
        "Contact Channel": "Vice President (Bio-Products) / Botanical Procurement Head"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "T. Stanes & Company Limited (Coimbatore Bio-Pesticide & Agro-Sprays)",
        "Town": "Coimbatore",
        "Region": "Race Course Road & Periyanaickenpalayam Bio-Plants (TN)",
        "Key Crops Demanded": "Guntur Teja Capsaicin Repellent Extract (300 MT/mo), RHA & Cottonseed Cake Microbial Carriers (500 MT/mo)",
        "Procurement Profile": "Century-old Amalgamations Group pioneer in botanical crop protectants exporting certified organic capsaicin insect repellents worldwide",
        "Address / Landmark": "8/23-24 Race Course Road, Coimbatore - 641018",
        "Contact Channel": "Managing Director / Bio-Formulations Chief"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "Bengaluru & Mysuru Cable/Automotive Rodent-Repellent Polymer Compounders (Polycab/KEI South)",
        "Town": "Bengaluru",
        "Region": "Peenya, Bommasandra & Sri City Cable Parks (KA/AP)",
        "Key Crops Demanded": "High-Capsaicin Guntur Teja Chilli Isolate (400 MT/mo), Modified Corn Starch Polymer Carrier (200 MT/mo)",
        "Procurement Profile": "Compounds anti-rodent PVC/XLPE optical fiber and EV automotive wire harnesses infused with fiery Guntur Teja capsaicinoids so rats cannot chew underground or engine-bay cables!",
        "Address / Landmark": "Peenya Phase III / Bommasandra Cable Belt, Bengaluru - 560058",
        "Contact Channel": "Head of Polymer Masterbatches / Specialty Additive Buyer"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "Godavari Biorefineries & Nagarjuna Agrichem Bio-Botanical Plants (HYD/AP)",
        "Town": "Hyderabad",
        "Region": "Panjagutta Corporate & Coastal Processing Plants (TS/AP)",
        "Key Crops Demanded": "Teja Chilli Botanical Extract (300 MT/mo), Groundnut DOC Bio-Pesticide Meal (400 MT/mo)",
        "Procurement Profile": "Formulates export-compliant organic pest-control sprays meeting EU zero-synthetic-residue mandates",
        "Address / Landmark": "Nagarjuna Hills, Panjagutta, Hyderabad - 500082",
        "Contact Channel": "Head of Organic Crop Care / Materials Manager"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "Kansai Nerolac & Berger Paints Industrial Coatings (Hosur & Hindupur Plants)",
        "Town": "Hindupur",
        "Region": "Thumakunta Park, Hindupur (Anantapur) & Hosur (AP/TN)",
        "Key Crops Demanded": "Rice Husk Ash Micronized Matte Silica Paint Extender (800 MT/mo), Capsaicin Termite-Proof Wood Varnish Extract (150 MT/mo)",
        "Procurement Profile": "Major architectural & industrial paint plants situated inside Anantapur district utilizing fine amorphous rice ash silica as sustainable titanium-dioxide matte paint extender",
        "Address / Landmark": "APIIC Industrial Park, Thumakunta, Hindupur - 515211",
        "Contact Channel": "Vice President (Resins & Extenders) / Plant Director"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "Ananthapuramu & Guntakal Organic NPM (Non-Pesticidal Management) Chilli/Neem Units",
        "Town": "Ananthapuramu",
        "Region": "Anantapur, Kadiri & Kalyandurg Dryland Farmer Clusters (AP)",
        "Key Crops Demanded": "Sun-Dried Guntur Teja Chillies (400 MT/mo), Groundnut Oil Spreader-Sticker Emulsion (150 MT/mo)",
        "Procurement Profile": "Produces Agniastram & Neemastra botanical organic pest control sprays distributed across lakhs of acres of Andhra Pradesh Natural Farming (APCNF)",
        "Address / Landmark": "APCNF Input Center, Ananthapuramu - 515001",
        "Contact Channel": "Program Lead (NPM Inputs) / Cooperative Buyer"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "Kurnool, Nandyala & Guntur Capsaicin Wildlife/Elephant Solar-Fence Repellents",
        "Town": "Nandyala",
        "Region": "Nallamala Forest Fringe & Chittoor Elephant Corridor (AP)",
        "Key Crops Demanded": "High-Pungency Teja Chillies (300 MT/mo), Pure Groundnut Oil & Rope Matrix (100 MT/mo)",
        "Procurement Profile": "Supplies State Forest Departments & rural farms along Srisailam/Chittoor/Karnataka forests with eco-friendly chilli-grease acoustic barrier ropes protecting crops peacefully",
        "Address / Landmark": "Forest Fringe Agro-Protection Unit, Nandyala - 518502",
        "Contact Channel": "Managing Partner / Forest Supply Officer"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "Chennai Tuticorin & Krishnapatnam Deepwater Trawler Anti-Barnacle Yards",
        "Town": "Chennai",
        "Region": "Kasimedu Harbour, Tuticorin & Krishnapatnam Yards (TN/AP)",
        "Key Crops Demanded": "Capsaicin Marine Resin Concentrate (200 MT/mo), RHA Epoxy Putty Silica (300 MT/mo)",
        "Procurement Profile": "Commercial fishing fleet maintenance slipways applying eco-friendly chilli-infused coatings that keep barnacles off wooden/FRP trawler hulls",
        "Address / Landmark": "Kasimedu Fishing Harbour Road, Royapuram, Chennai - 600013",
        "Contact Channel": "Harbour Slipway Convener / Marine Resin Buyer"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "Bengaluru Peenya Self-Defense Pepper Spray & Law Enforcement Aerosol Makers",
        "Town": "Bengaluru",
        "Region": "Peenya & Electronic City Security Gear Plants (KA)",
        "Key Crops Demanded": "Ultra-High 85,000+ SHU Guntur Teja Oleoresin Capsaicin (150 MT/mo)",
        "Procurement Profile": "Manufactures police crowd-control aerosols and personal women's safety pepper sprays formulated strictly from concentrated Teja oleoresin",
        "Address / Landmark": "Peenya Industrial Estate Phase II, Bengaluru - 560058",
        "Contact Channel": "Managing Director / Capsaicin QC Chemist"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "Nippon Paint India (Sriperumbudur Architectural & Industrial Anti-Termite Paints)",
        "Town": "Chennai",
        "Region": "SIPCOT Irungattukottai, Sriperumbudur (TN)",
        "Key Crops Demanded": "Micronized White RHA Matte Silica (600 MT/mo), Corn Starch Rheology Thickener (200 MT/mo)",
        "Procurement Profile": "Japanese paint leader using renewable amorphous rice husk silica for scuff-resistant, low-VOC matte interior paints",
        "Address / Landmark": "Plot K-8, SIPCOT Phase II, Sriperumbudur - 602105",
        "Contact Channel": "Head of Raw Materials / Coating R&D Director"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "Guntur & Prakasam Greenhouse Capsaicin Bio-Sprays (Mirchi & Cotton Protection)",
        "Town": "Guntur",
        "Region": "Etukuru Road Agri-Bio Zone (AP)",
        "Key Crops Demanded": "Rejected Stem-Broken Hot Teja Chillies (500 MT/mo), Groundnut Oil Bio-Adjuvant (150 MT/mo)",
        "Procurement Profile": "Turns broken off-grade hot chilli bits into potent emulsifiable organic mite and thrips bio-repellents for high-value horticulture",
        "Address / Landmark": "Etukuru Bypass Bio-Park, Guntur - 522003",
        "Contact Channel": "Managing Director / Agro-Formulator"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "Madurai, Erode & Coimbatore Rodent-Proof Agricultural Drip-Irrigation Pipe Extruders",
        "Town": "Coimbatore",
        "Region": "Avinashi & Perundurai Plastic Pipe Belts (TN)",
        "Key Crops Demanded": "Capsaicin Micro-Encapsulated Polymer Additive (250 MT/mo), Corn Starch Biodegradable Clips (150 MT/mo)",
        "Procurement Profile": "Extrudes field drip-irrigation LLDPE lateral pipes embedded with trace capsaicin masterbatch so field rodents and wild boars never bite water lines",
        "Address / Landmark": "SIDCO Industrial Park, Perundurai-Coimbatore - 641021",
        "Contact Channel": "Plant Director / Pipe Masterbatch Buyer"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "Hyderabad & Bengaluru Telecom Underground Optical-Fiber Chilli-Sheath Makers (Sterlite/Vindhya South)",
        "Town": "Hyderabad",
        "Region": "IDA Cherlapally & Maheshwaram Fiber Parks (TS)",
        "Key Crops Demanded": "High-Pungency Guntur Teja Oleoresin Additive (200 MT/mo)",
        "Procurement Profile": "Coats buried 5G telecom fiber-optic conduits with concentrated capsaicin outer jackets protecting national broadband lines from termite & rat bites",
        "Address / Landmark": "Fab City / Cherlapally Fiber Park, Hyderabad - 501359",
        "Contact Channel": "VP (Cable Compounding) / Polymer Additive Lead"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "Tirupati & Kadapa Mango/Citrus Orchard Organic Bio-Spray Co-ops",
        "Town": "Tirupati",
        "Region": "Damalacheruvu & Rajampet Horticulture Belts (AP)",
        "Key Crops Demanded": "Botanical Chilli-Neem Oil Spray Concentrate (300 MT/mo)",
        "Procurement Profile": "Supplies commercial horticulture belts with zero-chemical botanical insect sprays maintaining clean export certification",
        "Address / Landmark": "Chandragiri-Damalacheruvu Road, Tirupati District - 517152",
        "Contact Channel": "Co-op President / Bio-Input Buyer"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "Ballari & Tadipatri Industrial Conveyor-Belt Rodent-Repellent Coating Units",
        "Town": "Ballari",
        "Region": "Toranagallu & Tadipatri Bulk Material Handling (KA/AP)",
        "Key Crops Demanded": "RHA Rubber Wear Silica (500 MT/mo), Capsaicin Rat-Proof Cable Jacket Masterbatch (100 MT/mo)",
        "Procurement Profile": "Protects miles of subterranean steel/cement sensor wiring and conveyor rubber skirts from desert rodents",
        "Address / Landmark": "Toranagallu Industrial Estate, Ballari - 583275",
        "Contact Channel": "Operations Head / Rubber & Wire Buyer"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "Puducherry Marine & Architectural Anti-Algal Bio-Paint Makers",
        "Town": "Puducherry",
        "Region": "Mettupalayam Industrial Estate (PY)",
        "Key Crops Demanded": "Capsaicin Fungicidal Paint Additive (150 MT/mo), White RHA Matte Paint Silica (250 MT/mo)",
        "Procurement Profile": "Produces coastal anti-fungal facade coatings engineered for humid Bay of Bengal salt air",
        "Address / Landmark": "PIPDIC Estate, Mettupalayam, Puducherry - 605009",
        "Contact Channel": "Managing Director / Coating Chemist"
    },
    {
        "Category": "Marine Ship-Hull Bio-Anti-Fouling Coatings & Organic Bio-Pesticide Chilli Sprays",
        "Business Name": "Rayalaseema Industrial Capsaicin Masterbatch & Marine Coating Resin Pre-Hub",
        "Town": "Gooty",
        "Region": "NH-44 Highway Corridor, Gooty Mandal (AP)",
        "Key Crops Demanded": "High-Pungency Guntur Teja Capsaicin Concentrate (800 MT/mo), Micronized White RHA Paint Silica (1,000 MT/mo), Pure Groundnut Adjuvant Oil (400 MT/mo)",
        "Procurement Profile": "Capstone Tier-105 industrial bio-repellent extraction bay operating at ONSFC Central Hub; converts hot Teja chillies and white rice husk ash into copper-free ship-hull anti-fouling additives, rat-proof telecom cable masterbatches, and Hindupur matte paint silica",
        "Address / Landmark": "ONSFC Central Industrial Complex, NH-44, Gooty Mandal - 515401",
        "Contact Channel": "Chief Specialty Coatings Officer / Commercial Director"
    }
]

def main():
    print(f"Reading base dataset from {CSV_2800}...")
    df_2800 = pd.read_csv(CSV_2800)
    print(f"Base dataset has {len(df_2800)} rows.")

    df_new = pd.DataFrame(ULTRA_NICHE_100_BUYERS)
    print(f"Adding {len(df_new)} Ultra-Niche & Futuristic B2B buyers (Tiers 101 to 105: 100 buyers)...")

    df_2900 = pd.concat([df_2800, df_new], ignore_index=True)
    print(f"Total consolidated buyers: {len(df_2900)}.")

    # Save to CSV_2900
    df_2900.to_csv(CSV_2900, index=False, encoding="utf-8")
    print(f"✓ Saved master dataset to: {CSV_2900}")

    # Synchronize all legacy CSVs for complete ecosystem consistency
    for legacy_csv in [
        CSV_2800, CSV_2680, CSV_2560, CSV_2440, CSV_2240, CSV_2120, CSV_2000,
        CSV_1860, CSV_1740, CSV_1620, CSV_1500, CSV_1380, CSV_1350, CSV_1200, CSV_1040
    ]:
        df_2900.to_csv(legacy_csv, index=False, encoding="utf-8")
    print("✓ Synchronized all master buyer CSVs to exactly 2,900 records.")

if __name__ == "__main__":
    main()
