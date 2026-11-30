export interface MarketTier {
  tierNumber: number;
  name: string;
  region: string;
  buyerCount: number;
  distanceKm: string;
  transitHours: string;
  highway: string;
  dominantCommodities: string;
  keyBuyers: string[];
}

export const MARKET_TIERS: MarketTier[] = [
  {
    tierNumber: 1,
    name: "Local Quad-Territory",
    region: "Gooty, Guntakal, Pamidi, Ananthapuramu (AP)",
    buyerCount: 141,
    distanceKm: "0 - 50 km",
    transitHours: "20 min - 1.0 hr",
    highway: "NH-44 / NH-67 Corridor",
    dominantCommodities: "Sona Masoori Rice, Toor Dal, Raw Kapas, Groundnut Pods & Oil",
    keyBuyers: ["Gooty Rly Canteens", "Guntakal Junction Commissaries", "Pamidi Ginning Mills", "Anantapur Grain Mandi"]
  },
  {
    tierNumber: 2,
    name: "Northern High-Ticket Corridor",
    region: "Kurnool Metropolis & Mantralayam (AP)",
    buyerCount: 34,
    distanceKm: "92 km",
    transitHours: "1.5 hrs",
    highway: "NH-44 North Corridor",
    dominantCommodities: "Annadhanam Sona Masoori, Broken Rice, Damodara Peanuts, Putnalu",
    keyBuyers: ["Sri Raghavendra Swamy Matha", "IIITDM Kurnool", "Kurnool Medical College", "Damodara Oil Mills"]
  },
  {
    tierNumber: 3,
    name: "Dual Mega-Metros (QSR & Feed)",
    region: "Bengaluru (KA) & Hyderabad (TS)",
    buyerCount: 30,
    distanceKm: "290 - 300 km",
    transitHours: "4.5 hrs (Overnight)",
    highway: "NH-44 Express Haul",
    dominantCommodities: "Aged Sona Masoori (BPT 5204), RNR 15048, Yellow Maize (150k MT Silos)",
    keyBuyers: ["CTR Shri Sagar", "Vidyarthi Bhavan", "Paradise Biryani", "Suguna & Godrej Feed Silos"]
  },
  {
    tierNumber: 4,
    name: "Bengaluru Educational Campuses",
    region: "Yelahanka, Mysore Rd, Electronic City (KA)",
    buyerCount: 35,
    distanceKm: "280 - 320 km",
    transitHours: "4.5 hrs",
    highway: "NH-44 -> NICE Expressway",
    dominantCommodities: "Aged Sona Masoori, Broken Idli Rice, Unpolished Toor Dal, Karnataka Ragi",
    keyBuyers: ["RVCE Hostels", "PES University", "BMS College of Engineering", "Jain International Residential"]
  },
  {
    tierNumber: 5,
    name: "Bengaluru Healthcare Dietary & Cloud Kitchens",
    region: "Bommasandra, Whitefield, Koramangala (KA)",
    buyerCount: 35,
    distanceKm: "290 - 330 km",
    transitHours: "4.5 hrs",
    highway: "NH-44 South Artery",
    dominantCommodities: "Low-GI RNR 15048, High-Starch Broken Rice (iD Fresh), Toor Dal",
    keyBuyers: ["iD Fresh Food Factory", "Narayana Hrudayalaya", "St. John's Medical College", "Rebel Foods"]
  },
  {
    tierNumber: 6,
    name: "Hyderabad Healthcare, Cloud Kitchens & Unis",
    region: "Gachibowli, Hitec City, Shamshabad (TS)",
    buyerCount: 45,
    distanceKm: "280 - 310 km",
    transitHours: "4.5 hrs",
    highway: "NH-44 North Artery",
    dominantCommodities: "Low-GI Telangana Sona, Aged Sona Masoori, Toor Dal, Red Chilies",
    keyBuyers: ["Apollo Health City", "KIMS Hospitals", "CBIT Hostels", "VNR VJIET", "EatFit Commissaries"]
  },
  {
    tierNumber: 7,
    name: "Bengaluru Supermarket DCs & Food Mfg",
    region: "Nelamangala, Peenya, Bidadi, Harohalli (KA)",
    buyerCount: 35,
    distanceKm: "290 - 340 km",
    transitHours: "4.5 hrs",
    highway: "NH-44 -> NH-48 / NICE",
    dominantCommodities: "Packaged Staples (5kg/25kg), Besan-Grade Bengal Gram, Groundnut Kernels",
    keyBuyers: ["DMart Nelamangala DC", "Reliance Retail Hosakote DC", "MTR Foods Harohalli", "Anand Sweets"]
  },
  {
    tierNumber: 8,
    name: "Hyderabad Supermarket DCs & Food Mfg",
    region: "Medchal, Kattedan, Cherlapally, Begum Bazaar (TS)",
    buyerCount: 35,
    distanceKm: "290 - 320 km",
    transitHours: "4.5 hrs",
    highway: "NH-44 North",
    dominantCommodities: "Packaged Rice, Besan, Murmura Broken Rice (Kattedan Mills), Red Chilies",
    keyBuyers: ["Ratnadeep Supermarkets DC", "Vijetha Supermarkets DC", "G. Pulla Reddy Sweets", "Bikanervala"]
  },
  {
    tierNumber: 9,
    name: "Hyderabad Film Production Banners & Studios",
    region: "Film Nagar, Jubilee Hills, Ramoji Film City (TS)",
    buyerCount: 35,
    distanceKm: "300 - 330 km",
    transitHours: "5.0 hrs",
    highway: "NH-44 -> ORR -> NH-65",
    dominantCommodities: "Aged Sona Masoori, Breakfast Broken Rice, Toor Dal, Desi Besan, Peanuts",
    keyBuyers: ["Ramoji Film City Commissaries", "Annapurna Studios", "Suresh Productions", "Mythri Movie Makers"]
  },
  {
    tierNumber: 10,
    name: "Bengaluru Film Production Banners & Studios",
    region: "Basavanagudi, Gandhinagar, Bidadi Film City (KA)",
    buyerCount: 35,
    distanceKm: "290 - 320 km",
    transitHours: "4.5 hrs",
    highway: "NH-44 -> NICE Highway",
    dominantCommodities: "Aged Sona Masoori, Native Ragi (Daily Ragi Mudde), Toor Dal, Shenga Peanuts",
    keyBuyers: ["Hombale Films Catering", "Rockline Studios", "Kanteerava Studios", "Innovative Film City"]
  },
  {
    tierNumber: 11,
    name: "Hyderabad HORECA & Iconic Biryani Empires",
    region: "Old City, Secunderabad, Banjara Hills (TS)",
    buyerCount: 40,
    distanceKm: "300 - 310 km",
    transitHours: "4.5 hrs",
    highway: "NH-44 Direct Expressway",
    dominantCommodities: "Naturally Aged Sona Masoori, High-Protein Toor Dal, Filtered Groundnut Oil",
    keyBuyers: ["Bawarchi RTC X Roads", "Hotel Shadab", "Shah Ghouse Chain", "Chutneys Chain", "Minerva Coffee"]
  },
  {
    tierNumber: 12,
    name: "Bengaluru HORECA & Heritage Food Chains",
    region: "Jayanagar, Indiranagar, Malleshwaram (KA)",
    buyerCount: 40,
    distanceKm: "290 - 310 km",
    transitHours: "4.5 hrs",
    highway: "NH-44 Direct Expressway",
    dominantCommodities: "Aged BPT 5204, High-Gelatinization Broken Rice, Unpolished Toor Dal",
    keyBuyers: ["Nagarjuna Andhra Restaurants", "Meghana Foods Chain", "Udupi Sri Krishna Bhavan", "Maiyas"]
  },
  {
    tierNumber: 13,
    name: "Agricultural EXIM Houses & Merchant Exporters",
    region: "Chennai Port, Krishnapatnam Port, Kakinada (AP/TN)",
    buyerCount: 40,
    distanceKm: "280 - 450 km",
    transitHours: "5.0 - 8.0 hrs",
    highway: "NH-67 / NH-40 Port Trunks",
    dominantCommodities: "Raw Kapas & Cotton Bales, Bold Peanuts (HPS), Red Chilies, Non-Basmati Rice",
    keyBuyers: ["ITC Agri Business Division", "Olam Agri India", "Adani Wilmar Port Silos", "Cargill India"]
  },
  {
    tierNumber: 14,
    name: "Sovereign, Divine & Heavy Industrial Off-Takers",
    region: "Tirumala (TTD), Singareni Collieries, BHEL, DRDO",
    buyerCount: 40,
    distanceKm: "180 - 320 km",
    transitHours: "3.5 - 5.0 hrs",
    highway: "NH-40 / NH-44 Expressways",
    dominantCommodities: "Sacred Annadhanam Sona Masoori, High-Protein Dals, Pure Cooking Oil",
    keyBuyers: ["TTD Nitya Annaprasadam (100k meals/day)", "Singareni Collieries (SCCL)", "BHEL Ramachandrapuram", "DRDO"]
  },
  {
    tierNumber: 15,
    name: "Mega-Conventions, Prisons, Ethanol & SEZs",
    region: "Central Jails, HITEX, BIEC, Ethanol Plants",
    buyerCount: 40,
    distanceKm: "80 - 310 km",
    transitHours: "1.5 - 5.0 hrs",
    highway: "Regional Express Corridors",
    dominantCommodities: "High-Starch Broken Rice (Ethanol/Murmura), Standard Sona Masoori, Yellow Corn",
    keyBuyers: ["Cherlapally Central Prison", "Bengaluru Central Prison (Parappana Agrahara)", "HITEX Exhibition Centre", "Kurnool Distilleries"]
  },
  {
    tierNumber: 16,
    name: "Industrial Starch, Dairy Feed, Breweries & RTE",
    region: "Dharmapuri, Chittoor, Jadcherla, Bengaluru (KA/TN)",
    buyerCount: 40,
    distanceKm: "200 - 320 km",
    transitHours: "3.5 - 5.0 hrs",
    highway: "NH-44 Southern Industrial Belt",
    dominantCommodities: "Industrial Broken Rice (Starch/Brewing), Yellow Feed Maize, Groundnut De-oiled Cake",
    keyBuyers: ["United Breweries (Heineken)", "Amrit Feeds", "Keventer Agro", "TajSATS Flight Kitchens"]
  },
  {
    tierNumber: 17,
    name: "Aquafeed, Snack Giants, Spinning Mills & Pharma",
    region: "Nellore, Bhimavaram, Guntur, Hyderabad (AP/TS)",
    buyerCount: 40,
    distanceKm: "180 - 380 km",
    transitHours: "3.5 - 6.5 hrs",
    highway: "NH-544D / NH-16 Coastal Trunks",
    dominantCommodities: "De-oiled Groundnut Cake (Shrimp Feed), Raw Kapas Bales, Maize Starch, Red Chilies",
    keyBuyers: ["Avanti Feeds Limited", "Haldiram's / Bikaji South", "Guntur Spinning Mills", "Dr. Reddy's Laboratories"]
  },
  {
    tierNumber: 18,
    name: "Defense Depots, Ashrams, Paperboard Starch & Pets",
    region: "ASC Supply Depots, Isha Yoga, Art of Living, ITC",
    buyerCount: 60,
    distanceKm: "90 - 450 km",
    transitHours: "1.5 - 7.5 hrs",
    highway: "Interstate Highway Trunks",
    dominantCommodities: "Destoned Sona Masoori, Unpolished Pulses, Pure Groundnut Oil, Industrial Tapioca/Maize Starch",
    keyBuyers: ["Army Supply Corps (ASC Depot Bengaluru)", "Art of Living Annapoorna", "Isha Foundation Canteens", "ITC Paperboards Bhadrachalam"]
  },
  {
    tierNumber: 19,
    name: "Tirupati Commercial Ecosystem",
    region: "Tirupati Pilgrimage & University Basin (AP)",
    buyerCount: 40,
    distanceKm: "240 km",
    transitHours: "4.0 hrs",
    highway: "NH-716 Direct Artery",
    dominantCommodities: "Naturally Aged Sona Masoori, High-Protein Toor Dal, Filtered Groundnut Oil, Broken Rice",
    keyBuyers: ["Sri Venkateswara University (SVU)", "Mohan Babu University (12k students)", "SVIMS Hospital Kitchen", "Bhimas Deluxe Group"]
  },
  {
    tierNumber: 20,
    name: "Greater Chennai Metropolitan Ecosystem",
    region: "Chennai Urban Agglomeration, Guindy, Koyambedu (TN)",
    buyerCount: 40,
    distanceKm: "370 km",
    transitHours: "6.5 hrs (Overnight)",
    highway: "NH-40 / NH-716 & NH-48",
    dominantCommodities: "High-Amylose Broken Rice (Kurunai Arisi), Urad Dal Gota, Sortex Toor Dal, Besan",
    keyBuyers: ["Hotel Saravana Bhavan Central Commissary", "Murugan Idli Shop Commissary", "IIT Madras Hostels", "Koyambedu KWMC Merchants Guild"]
  },
  {
    tierNumber: 21,
    name: "Kurnool & Nandyal Sacred Twin-District",
    region: "Kurnool Metropolis & Nandyal Agricultural Basin (AP)",
    buyerCount: 40,
    distanceKm: "80 - 90 km",
    transitHours: "1.2 hrs (Rapid Shuttle)",
    highway: "NH-44 & NH-544D",
    dominantCommodities: "Aged Sona Masoori, High-Starch Broken Rice (Uggani Murmura), Desi Chana (Putnalu Roasteries)",
    keyBuyers: ["Rayalaseema University (RU)", "Santhiram Medical College (1,000 beds)", "SPY Agro Industries (300 MT/day)", "Mahanandi Annadhanam"]
  },
  {
    tierNumber: 22,
    name: "Kadapa & Chittoor Sacred Rayalaseema Belt",
    region: "Kadapa Cement Corridor & Chittoor Agro Belt (AP)",
    buyerCount: 40,
    distanceKm: "145 - 240 km",
    transitHours: "2.5 - 4.0 hrs",
    highway: "NH-40 & NH-67",
    dominantCommodities: "Aged Sona Masoori, Sortex Toor Dal, Broken Rice, UltraTech & Dalmia Townships, Temple Prasadam",
    keyBuyers: ["UltraTech Andhra Cement Works (5,000 workers)", "Yogi Vemana University (YVU)", "MITS Madanapalle", "Sri Srikalahasteeswara Temple"]
  },
  {
    tierNumber: 23,
    name: "The 1,000-Buyer Macro-Summit",
    region: "Automotive Plants, Rail Pantries, Big-4 Tech Parks, Hospitals",
    buyerCount: 40,
    distanceKm: "25 - 300 km",
    transitHours: "25 min - 4.5 hrs",
    highway: "NH-44 / NH-67 Expressway Hub",
    dominantCommodities: "100% Destoned Sona Masoori (Zero Stones), Low-GI RNR 15048, High-Gelatinization Broken Rice",
    keyBuyers: ["KIA Motors India (Penukonda - 65 km)", "IRCTC Guntakal Base Kitchen (25 km)", "Sodexo South Corporate Dining", "Apollo Hospitals"]
  },
  {
    tierNumber: 24,
    name: "Bellary & Vijayanagara Strategic Corridor",
    region: "Bellary City, Toranagallu, Sandur & Hampi (KA)",
    buyerCount: 40,
    distanceKm: "75 - 85 km",
    transitHours: "1 hr 15 min",
    highway: "NH-67 Direct Expressway",
    dominantCommodities: "Aged Sona Masoori, Low-GI Rice, High-Starch Broken Rice (Mandakki Bhattis), Sortex Toor Dal, Groundnut Oil",
    keyBuyers: ["JSW Steel Vijayanagar Works (35,000 staff)", "Vijayanagar Institute of Medical Sciences (VIMS)", "Sri Virupaksha Temple Hampi", "Sri Kumaraswamy Temple Sandur"]
  },
  {
    tierNumber: 25,
    name: "Bellary-Toranagallu-Hospet Heavy Industry & Dal Millers Syndicate",
    region: "Ballari, Toranagallu, Sandur & Hospet Industrial Belt (KA)",
    buyerCount: 45,
    distanceKm: "65 - 145 km",
    transitHours: "1.0 - 2.2 hrs",
    highway: "NH-67 Heavy Freight Corridor",
    dominantCommodities: "Aged Sona Masoori Rice (150 MT/mo), Sortex Toor Dal, Raw Desi Chana, Broken Rice, Sesame Seeds",
    keyBuyers: ["Kirloskar Ferrous Industries (KFIL)", "Baldota Group (MSPL Limited)", "BMM Ispat Limited", "Siruguppa Rice Millers Association", "Ballari Dal Millers Syndicate", "Evolve Back Hampi Luxury Palace"]
  },
  {
    tierNumber: 26,
    name: "Rayalaseema Cement Triangle, RTPP & Academic Hub",
    region: "Jammalamadugu, Yerraguntla, Muddanur, Proddatur & Kadapa (AP)",
    buyerCount: 35,
    distanceKm: "45 - 140 km",
    transitHours: "50 min - 2.5 hrs",
    highway: "SH-Corridor & NH-40",
    dominantCommodities: "Naturally Aged Sona Masoori, Sortex Toor Dal, Desi Chana, High-Starch Broken Rice, Cottonseed",
    keyBuyers: ["Dalmia Bharat Cement Complex", "Zuari Cement (Heidelberg Materials)", "Bharathi Cement (Vicat)", "Rayalaseema Thermal Power Plant (RTPP)", "RGUKT IIIT RK Valley (7,500 students)", "Proddatur Wholesale Grain Guild"]
  },
  {
    tierNumber: 27,
    name: "Penukonda Kia Ancillaries, Puttaparthi Ashram & Hindupur Garment Hub",
    region: "Penukonda, Puttaparthi, Hindupur & Devanahalli (AP/KA)",
    buyerCount: 40,
    distanceKm: "75 - 165 km",
    transitHours: "1.2 - 2.8 hrs",
    highway: "NH-44 Expressway South",
    dominantCommodities: "Certified Stone-Free Sona Masoori, Low-Moisture Sortex Pulses, Pure White Urad Gota, Export Bales",
    keyBuyers: ["Hyundai Mobis India Plant", "Lear Automotive Workforce Canteen", "Sri Sathya Sai Central Canteens (Prasanthi Nilayam)", "Page Industries (Jockey 8,000 workers)", "Berger Paints Mega Plant", "BIAL Cargo Logistics Hub"]
  },
  {
    tierNumber: 28,
    name: "Mega Pilgrimage Annadhanam Trusts & Sovereign Correctional Tenders",
    region: "Srisailam, Ahobilam, Mahanandi, Yaganti & Central Jails (AP/KA)",
    buyerCount: 25,
    distanceKm: "20 - 180 km",
    transitHours: "25 min - 3.5 hrs",
    highway: "NH-44, NH-40 & Pilgrimage Arteries",
    dominantCommodities: "Sacred Nitya Annadhanam Sona Masoori (100 MT/mo), High-Protein Toor Dal, Black Sesame, Jaggery",
    keyBuyers: ["Srisailam Jyotirlinga Devasthanam (40k pilgrims/day)", "Ahobilam Sri Lakshmi Narasimha Mutt", "Mahanandiswara Swamy Devasthanam", "Bellary Central Jail", "Kadapa Central Prison", "Police Training College (PTC)"]
  },
  {
    tierNumber: 29,
    name: "Institutional Facility Management & Contract Catering Giants",
    region: "Bengaluru, Hyderabad, Penukonda & Toranagallu Corporate Hubs",
    buyerCount: 15,
    distanceKm: "75 - 310 km",
    transitHours: "1.2 - 4.5 hrs",
    highway: "NH-44 Express Haul & IT Corridors",
    dominantCommodities: "Naturally Aged Sona Masoori (200+ MT/mo contract lines), Triple-Cleaned Sortex Toor Dal, Desi Chana",
    keyBuyers: ["Sodexo India (South Division)", "Compass Group India (Foodies / Eurest)", "Elior India (Megabite)", "Nagarjuna Institutional Catering", "HungerBox Supply Network", "FreshMenu Central Commissary"]
  },
  {
    tierNumber: 30,
    name: "Nandyal Putnalu (Roasted Gram) Mega Processing Hub",
    region: "Sanjeeva Nagar Industrial Area & Bypass, Nandyal (AP)",
    buyerCount: 30,
    distanceKm: "75 km",
    transitHours: "1.1 hrs",
    highway: "NH-544D Express Artery",
    dominantCommodities: "Raw Desi Bengal Gram (Chana / Senagalu - 750 MT/mo), High-Density Chana, Whole Toor",
    keyBuyers: ["Sri Srinivasa Fried Gram & Dal Mill", "Sri Balaji Putnalu Industries", "Sri Gayathri Dal & Fried Gram Mill", "Shanti Dal & Putnalu Works", "Sri Venkateswara Agro Industries", "Nandyal Daria Dal Millers Association"]
  },
  {
    tierNumber: 31,
    name: "Adoni Cotton Ginning, Pressing & Solvent Extraction Hub",
    region: "Adoni Industrial Area, Yemmiganur & Alur Roads (AP)",
    buyerCount: 30,
    distanceKm: "70 km",
    transitHours: "1.0 hr",
    highway: "SH-Pattikonda Corridor",
    dominantCommodities: "Raw Seed Cotton (Kapas - 1,200 MT/mo), 29-31mm Cotton Bales, Groundnut Pods, De-oiled Cake",
    keyBuyers: ["Adoni Ginning & Pressing Works", "Sri Venkateswara Cotton Mills", "Rayalaseema Cotton & Oil Mills", "Kishan Agro Industries Adoni", "Adoni Industrial Ginning Syndicate"]
  },
  {
    tierNumber: 32,
    name: "Ballari & Davanagere Mandakki (Puffed Rice) Bhattis",
    region: "Cowl Bazaar Ballari & Davanagere Industrial Area (KA)",
    buyerCount: 30,
    distanceKm: "75 - 180 km",
    transitHours: "1.2 - 2.8 hrs",
    highway: "NH-67 & NH-48 Corridor",
    dominantCommodities: "High-Gelatinization Coarse Paddy (450 MT/mo), High-Starch Idli Broken Rice, Yellow Maize",
    keyBuyers: ["Sri Raghavendra Mandakki Bhatti", "Karnataka Puffed Rice Roasteries", "Cowl Bazaar Murmura Manufacturers", "Davanagere Benne Mandakki Works", "Ballari Puffed Rice Guild"]
  },
  {
    tierNumber: 33,
    name: "Guntur & Rayalaseema Spice Oleoresins & Masala Blenders",
    region: "Guntur Mirchi Yard, Autonagar & Tenali Highway (AP)",
    buyerCount: 30,
    distanceKm: "120 - 320 km",
    transitHours: "2.0 - 4.5 hrs",
    highway: "NH-544D & Grand Trunk Road",
    dominantCommodities: "Sun-Dried Red Chillies (Teja & Byadgi - 350 MT/mo), Black Sesame Seeds, Coriander",
    keyBuyers: ["ITC Spices Division Guntur", "Vasant Masala Processing", "Rayalaseema Spice Blenders", "Guntur Mirchi Yard Consortium", "Priya Foods Processing Hub"]
  },
  {
    tierNumber: 34,
    name: "Sovereign Social Welfare Residential Gurukulams (AP & KA)",
    region: "Anantapur, Kurnool, Nandyal, Kadapa & Ballari (AP/KA)",
    buyerCount: 30,
    distanceKm: "15 - 120 km",
    transitHours: "20 min - 2.0 hrs",
    highway: "Rayalaseema & North Karnataka Grid",
    dominantCommodities: "Naturally Aged Sona Masoori (BPT 5204 - 600 MT/mo), Sortex Toor Dal, Filtered Groundnut Oil",
    keyBuyers: ["APSWREIS Dr. B.R. Ambedkar Gurukulam Gooty", "KREIS Morarji Desai Residential School Ballari", "AP BC Welfare Residential College Kurnool", "Kasturba Gandhi Balika Vidyalaya (KGBV) Anantapur", "Tribal Welfare Residential School Ahobilam"]
  },
  {
    tierNumber: 35,
    name: "Sovereign & Industrial Fertilizer, Biochar & Soil Amendment Manufacturers",
    region: "Kakinada, Visakhapatnam, Bengaluru, Ballari, Hyderabad & Chennai",
    buyerCount: 30,
    distanceKm: "75 - 450 km",
    transitHours: "1.2 - 8.0 hrs",
    highway: "Interstate Industrial Highway Grid",
    dominantCommodities: "Groundnut Shells (150 MT/mo), Rice Husk Ash (90% Silica), De-Oiled Oilseed Cakes, Pulse Chaff",
    keyBuyers: ["Coromandel International (Kakinada / Vizag)", "Paradeep Phosphates / Zuari Agro", "Multiplex Group Bio-Tech (Peenya / Ballari)", "Madras Fertilizers Limited (MFL)", "T.Stanes & Co", "IPL Biologicals", "National Fertilizers Limited (NFL)"]
  },
  {
    tierNumber: 36,
    name: "Packaged Batter, Ready-To-Eat (RTE) & Papad Giants",
    region: "Bengaluru, Hyderabad, Chennai, Hosur & Chittoor",
    buyerCount: 30,
    distanceKm: "65 - 370 km",
    transitHours: "1.0 - 6.5 hrs",
    highway: "NH-44 & NH-40 Express Belts",
    dominantCommodities: "High-Gelatinization Idli Broken Rice (400 MT/mo), Whole White Urad Gota, Sortex Toor Dal, Desi Chana",
    keyBuyers: ["iD Fresh Food (Whitefield & Hoskote)", "MTR Foods (Orkla India)", "Lijjat Papad (Hyderabad & Bengaluru)", "Maiyas Foods", "Aachi Foods", "Priya Foods", "Haldiram's Regional Co-Packing Hub"]
  },
  {
    tierNumber: 37,
    name: "Commercial Poultry Integrators & Compound Cattle Feed Mills",
    region: "Anantapur, Chittoor, Jadcherla, Ballari, Hyderabad & Namakkal",
    buyerCount: 30,
    distanceKm: "25 - 320 km",
    transitHours: "30 min - 5.0 hrs",
    highway: "NH-44, NH-67 & Regional Highway Grid",
    dominantCommodities: "Yellow Feed Maize (4,500 MT/mo), Cottonseed Meal, De-Oiled Groundnut Cake (DOC)",
    keyBuyers: ["Suguna Foods (Anantapur & Chittoor)", "Godrej Agrovet (Jadcherla & Chittoor)", "Venky's (VH Group)", "Heritage Foods Feed Mill", "Dodla Dairy Feed Plant", "CP Foods India", "KMF Nandini Feeds (Ballari)"]
  },
  {
    tierNumber: 38,
    name: "Modern Trade Private-Label Aggregators & Quick-Commerce Hubs",
    region: "Shamshabad, Nelamangala, Medchal, Whitefield & Electronic City",
    buyerCount: 30,
    distanceKm: "75 - 310 km",
    transitHours: "1.2 - 4.5 hrs",
    highway: "Expressway Hub to National DCs",
    dominantCommodities: "100% De-stoned Sona Masoori Rice, Sortex Toor Dal, Low-GI Rice, Desi Chana",
    keyBuyers: ["Avenue Supermarts (DMart Master DCs)", "Reliance Retail (Smart Bazaar & JioMart)", "Tata Consumer Products (Tata Sampann)", "BigBasket Mother DCs", "Zepto South Hub", "Blinkit Central DCs", "Instamart (Swiggy)"]
  },
  {
    tierNumber: 39,
    name: "Grain-Based Bio-Ethanol Distilleries & Industrial Breweries",
    region: "Nelamangala, Sangareddy, Dharwad, Belagavi, Kadapa & Kurnool",
    buyerCount: 30,
    distanceKm: "45 - 340 km",
    transitHours: "50 min - 5.5 hrs",
    highway: "Interstate Heavy Industrial Grid",
    dominantCommodities: "Industrial Broken Rice (Starch Mash - 2,500 MT/mo), Coarse Yellow Maize, Distilling Grains",
    keyBuyers: ["United Breweries (Heineken - Mallya Brewery)", "Radico Khaitan Grain Distillery", "Pioneer Distilleries (Diageo)", "Rayalaseema Bio-Ethanol Consortium", "Carlsberg India Brewery", "AB InBev (Crown Beers)", "Godavari Bio-Refineries"]
  },
  {
    tierNumber: 40,
    name: "Sovereign Midday Meal (PM-POSHAN) & Centralized Feeding Foundations",
    region: "Ballari, Hyderabad, Bengaluru, Hubli, Tirupati & Nacharam",
    buyerCount: 30,
    distanceKm: "75 - 310 km",
    transitHours: "1.2 - 4.5 hrs",
    highway: "NH-67 & NH-44 Express Grid",
    dominantCommodities: "Naturally Aged Sona Masoori Rice (1,500 MT/mo), Sortex Toor Dal, Ragi, Roasted Chana",
    keyBuyers: ["The Akshaya Patra Foundation (Ballari Mega Kitchen)", "Akshaya Patra (Hyderabad & Bengaluru)", "The Adamya Chetana Trust", "AP Foods (Balamrutham Corporation)", "Naandi Foundation", "Annamrita Foundation", "Sri Sathya Sai Central Kitchen (Puttaparthi)"]
  },
  {
    tierNumber: 41,
    name: "Corn Wet-Milling, Starch Refineries & Pharmaceutical Excipients",
    region: "Haveri, Gokak, Jadcherla, Hyderabad, Bengaluru & Chennai",
    buyerCount: 30,
    distanceKm: "140 - 350 km",
    transitHours: "2.0 - 6.0 hrs",
    highway: "Industrial High-Speed Transport Belts",
    dominantCommodities: "Yellow Feed Maize (3,000 MT/mo), High-Starch Broken Rice, Pharma-Grade Corn Starch",
    keyBuyers: ["Gujarat Ambuja Exports (Shiggaon Corn Wet-Milling)", "Roquette India (Riddhi Siddhi)", "Dr. Reddy's Laboratories (Bachupally)", "Aurobindo Pharma (Jadcherla SEZ)", "Granules India", "Micro Labs (Dolo 650)", "Hetero Drugs"]
  },
  {
    tierNumber: 42,
    name: "In-Flight Airline Flight Kitchens & Super-Specialty Medical Health Cities",
    region: "Kempegowda (BLR), Rajiv Gandhi (HYD), Bommasandra, Vellore & Jubilee Hills",
    buyerCount: 30,
    distanceKm: "65 - 300 km",
    transitHours: "1.0 - 4.5 hrs",
    highway: "Airport Expressways & Medical Corridors",
    dominantCommodities: "100% Zero-Stone Sona Masoori, Low-GI Telangana Sona (RNR 15048), Triple-Cleaned Dals",
    keyBuyers: ["TajSATS Air Catering (BLR & HYD Airports)", "Oberoi Flight Services", "Narayana Health City (5,000 beds)", "CMC Vellore Central Dietary", "Manipal Hospitals Commissary", "Apollo Hospitals Jubilee Hills", "Yashoda Hospitals Hitec City"]
  },
  {
    tierNumber: 43,
    name: "Export Ring-Spinning Mills & Composite Denim Weaving Conglomerates",
    region: "Hindupur, Guntur, Mahbubnagar, Coimbatore, Dindigul & Ballari",
    buyerCount: 30,
    distanceKm: "45 - 360 km",
    transitHours: "50 min - 6.0 hrs",
    highway: "NH-44 & NH-544D Textile Corridors",
    dominantCommodities: "29-31mm Machine-Cleaned Raw Cotton Bales (2,000 Bales/mo), High-Strength Shankar-6 Kapas",
    keyBuyers: ["Precot Meridian (Hindupur Cotton Complex)", "Super Spinning Mills (Hindupur)", "Kallam Textiles (Guntur)", "Suryalakshmi Cotton Mills (Mahbubnagar Denim)", "Arvind Limited", "Raymond Silver Spark (Gauribidanur)", "KPR Mill Limited"]
  },
  {
    tierNumber: 44,
    name: "Armed Forces Base Supply Depots (ASC) & Paramilitary Academies",
    region: "Secunderabad, Bengaluru, Dundigal, Yelahanka, Visakhapatnam & Hakimpet",
    buyerCount: 24,
    distanceKm: "80 - 450 km",
    transitHours: "1.5 - 7.5 hrs",
    highway: "Defense Logistics & Highway Corridors",
    dominantCommodities: "Naturally Aged Sona Masoori Rice (BPT 5204), Sortex Unpolished Toor Dal, Desi Bengal Gram & Roasted Chana, Double Filtered Pure Groundnut Oil",
    keyBuyers: ["Base Supply Depot (BSD ASC) Secunderabad", "Army Supply Depot (ASC) Bengaluru", "Air Force Academy (AFA) Dundigal", "SVPNPA National Police Academy", "CRPF Group Centres (Yelahanka & Hyderabad)", "CISF NISA Hakimpet", "Eastern Naval Command Supply Depot"]
  },
  {
    tierNumber: 45,
    name: "Global Biscuit, Confectionery & FMCG Food Parks",
    region: "Bidadi, Nelamangala, Malur, Sri City, Harohalli & Tumkur",
    buyerCount: 24,
    distanceKm: "95 - 340 km",
    transitHours: "1.5 - 5.0 hrs",
    highway: "Mega Food Park High-Speed Belts",
    dominantCommodities: "High-Gelatinization Broken Rice (800 MT/mo), Yellow Food Maize Starch (1,200 MT/mo), Refined Groundnut Oil, Desi Besan",
    keyBuyers: ["Britannia Industries (Bidadi Mega Food Park)", "Parle Products (Nelamangala & Hubballi)", "ITC Sunfeast (Malur & Bollaram)", "Mondelez India Cadbury (Sri City SEZ)", "Mrs. Bector's (Cremica Food Hub)", "UNIBIC Foods", "Haldiram Snacks (Tumkur)"]
  },
  {
    tierNumber: 46,
    name: "Mega Coastal Aquaculture & Shrimp Feed Conglomerates",
    region: "Kovvur, Ravulapalem, Nellore, Singarayakonda, Bhimavaram & Gudivada",
    buyerCount: 24,
    distanceKm: "180 - 420 km",
    transitHours: "3.5 - 7.0 hrs",
    highway: "NH-67 / NH-40 / NH-16 Coastal Trunks",
    dominantCommodities: "High-Protein De-Oiled Groundnut Cake (48-52% Protein), High-Gel Broken Rice Starch Pellet Binder, Cottonseed Meal, Maize Grits",
    keyBuyers: ["Avanti Feeds (Kovvur & Ravulapalem Mega Plants)", "The Waterbase Limited (Nellore)", "Devi Sea Foods (Singarayakonda)", "Growel Feeds (Mudinepalli & Bhimavaram)", "Godrej Agrovet Aquafeed", "CP Aquaculture India (Nellore & Chennai)", "Sheng Long Bio-Tech"]
  },
  {
    tierNumber: 47,
    name: "Industrial Paperboard, Packaging & Fluting Adhesive Mills",
    region: "Bhadrachalam, Bollaram, Dandeli, Nanjangud, Erode, Sivakasi & Rajahmundry",
    buyerCount: 24,
    distanceKm: "60 - 480 km",
    transitHours: "1.0 - 8.0 hrs",
    highway: "Industrial Rail & Highway Grid",
    dominantCommodities: "High-Viscosity Broken Rice Starch Slurry, Native Yellow Maize Starch, High-Silica Rice Husk Ash (85-95% Amorphous Silica), Groundnut Shell Biomass Fuel",
    keyBuyers: ["ITC Paperboards & Specialty Papers (Bhadrachalam & Bollaram)", "West Coast Paper Mills (Dandeli)", "Sri Rayalaseema Paper Mills (Kurnool)", "South India Paper Mills (Nanjangud)", "Seshasayee Paper & Boards (Erode)", "TNPL (Karur & Trichy)", "B&B Triplewall Containers"]
  },
  {
    tierNumber: 48,
    name: "Traditional Ayurvedic & Herbal Nutraceutical Conglomerates",
    region: "Makali (Bengaluru), Nanjangud, Chinnatekur (Kurnool), Coimbatore, Udupi & Charminar",
    buyerCount: 24,
    distanceKm: "40 - 380 km",
    transitHours: "45 min - 6.5 hrs",
    highway: "NH-44 & Heritage Ayurvedic Hubs",
    dominantCommodities: "Pesticide-Free Naturally Aged Sona Masoori Rice (>12 Months Aged), Pure Cold-Pressed / Wood-Pressed Groundnut Oil, Pure White Urad Dal Gota, Desi Bengal Gram, Sun-Dried Red Chillies",
    keyBuyers: ["The Himalaya Drug Company (Makali Global HQ)", "Kottakkal Arya Vaidya Sala (Bengaluru & Hyderabad)", "The Arya Vaidya Pharmacy (AVP Coimbatore)", "Dabur India (Nanjangud Plant)", "Patanjali Mega Food & Herbal Park (Kurnool)", "Cholayil (Medimix Tada)", "Sri Sri Tattva"]
  },
  {
    tierNumber: 49,
    name: "Pet Food & Companion Animal Nutrition Conglomerates",
    region: "Jadcherla (NH-44), Dobbaspet, Shamshabad, Tumkur & Bengaluru",
    buyerCount: 20,
    distanceKm: "90 - 320 km",
    transitHours: "1.5 - 5.0 hrs",
    highway: "NH-44 Expressway & Industrial Parks",
    dominantCommodities: "Coarse Yellow Feed Maize (2,500 MT/mo), High-Gelatinization Broken Rice, De-Oiled Groundnut Meal DOC",
    keyBuyers: ["Mars Petcare India (Pedigree & Whiskas Mega Plant, Jadcherla NH-44)", "Drools Pet Food (Dobbaspet & Medchal)", "The Himalaya Drug Company (Animal Health)", "Royal Canin South Logistics", "IB Group (ABIS Pet Food)", "Petvigo Nutritional Products", "Gnawlers South Hub"]
  },
  {
    tierNumber: 50,
    name: "Ferrous & Non-Ferrous Foundries & Green Sand Casting Core Binders",
    region: "Coimbatore, Belagavi, Ballari, Gudur, Sholinghur & Chennai",
    buyerCount: 20,
    distanceKm: "80 - 460 km",
    transitHours: "1.5 - 7.5 hrs",
    highway: "Heavy Industrial Foundry Corridors",
    dominantCommodities: "Pre-Gelatinized Yellow Corn Flour Core Binder, Broken Rice Starch Dextrin, Pulverized Groundnut Shell Carbon Additive",
    keyBuyers: ["Lakshmi Machine Works (LMW Foundry, Coimbatore)", "Craftsman Automation", "Indo Shell Mould", "Belgaum Ferrocast", "Ashok Iron Works (Belagavi)", "Nelcast Limited (Gudur & Ponneri)", "Brakes India (Sholinghur)", "Kirloskar Ferrous (Koppal)"]
  },
  {
    tierNumber: 51,
    name: "MDF, Particle Board, Laminate & Plywood Resin Extenders",
    region: "Srikalahasti (Chittoor), Visakhapatnam, Gummidipoondi, Peenya & Dobbaspet",
    buyerCount: 20,
    distanceKm: "80 - 450 km",
    transitHours: "1.5 - 7.0 hrs",
    highway: "Timber & Engineered Panel Belts",
    dominantCommodities: "Ultra-Fine Broken Rice Flour Resin Extender (800 MT/mo), Native Yellow Maize Starch, Cold-Water Soluble Binders",
    keyBuyers: ["Greenpanel Industries (India's Largest MDF Mega Plant, Srikalahasti)", "Rushil Decor (VIR Laminates & MDF, Visakhapatnam)", "Century Plyboards (Gummidipoondi)", "Greenply Industries (Sri City)", "Action TESA (Peenya)", "Merino Industries", "Archidply"]
  },
  {
    tierNumber: 52,
    name: "Apex State Milk Federations & Cooperative Cattle Feed Compounders",
    region: "Rajankunte (BLR), Vadlamudi (Guntur), Dharwad, Lalapet & Erode",
    buyerCount: 20,
    distanceKm: "70 - 420 km",
    transitHours: "1.2 - 6.5 hrs",
    highway: "Interstate Cooperative Dairy Network",
    dominantCommodities: "Coarse Yellow Feed Maize (3,000 MT/mo), High-Protein Cottonseed Cake, De-Oiled Groundnut Meal DOC, Pulse Milling Chaff",
    keyBuyers: ["Karnataka Milk Federation (KMF Nandini Mega Plants: Rajankunte, Dharwad, Hassan, Gubbi)", "AP Dairy Development Federation (Vijaya Dairy Vadlamudi)", "TSDDCF (Vijaya Dairy Lalapet)", "Aavin Feed Plants (Erode & Ambur)", "Sangam Dairy (Vadlamudi)", "Mulukanoor Dairy"]
  },
  {
    tierNumber: 53,
    name: "Industrial Biomass Pelletizers & Thermal Power Co-Firing Plants",
    region: "Muddanur, Pamidi (18 km from Gooty), Tadipatri, Ballari & NTPC Kudgi",
    buyerCount: 20,
    distanceKm: "18 - 360 km",
    transitHours: "25 min - 5.5 hrs",
    highway: "Decarbonization Bio-Energy Arteries",
    dominantCommodities: "Groundnut Shells / Hulls (3,000 MT/mo, GCV 4,000 kcal/kg), Dry Cotton Stalks, Pulse Husk, Compressed 8mm Agro-Pellets",
    keyBuyers: ["Rayalaseema Bio-Energy Briquette Consortium", "Anantapur Biomass Pellets Cluster (Pamidi NH-44)", "Sri Balaji Biomass (Tadipatri)", "NTPC Kudgi (2,400 MW Biomass Cell)", "NTPC Ramagundam", "APGENCO RTPS Muddanur", "UltraTech Cement (Tadipatri)", "Dalmia Cement"]
  },
  {
    tierNumber: 54,
    name: "Mining Slurry Explosives & Technical Pyrotechnic Starch Consortia",
    region: "Singareni Coalfields, Sandur Iron Ore, Peddakandukuru & Sivakasi",
    buyerCount: 20,
    distanceKm: "90 - 480 km",
    transitHours: "1.5 - 8.0 hrs",
    highway: "Mining & Pyrotechnic Heavy Belts",
    dominantCommodities: "Technical-Grade Broken Rice Starch Protective Colloid, High-Viscosity Yellow Corn Starch, Combustible Green Pyrotechnic Dextrin",
    keyBuyers: ["Solar Industries India (Singareni & Ballari Mining Depots)", "Premier Explosives (Peddakandukuru Plant)", "Keltech Energies (Belagavi)", "IDL Explosives (Gulf Oil Sanathnagar)", "Sivakasi Green Fireworks Consortium", "Standard Fireworks", "Sri Kaliswari Fireworks"]
  },
  {
    tierNumber: 55,
    name: "Automotive Tyre, Rubber & Green Silica Conglomerates",
    region: "Chennai, Sangareddy (Medak), Arakkonam, Mysuru & Madurai",
    buyerCount: 24,
    distanceKm: "80 - 450 km",
    transitHours: "1.5 - 7.5 hrs",
    highway: "Automotive & Tyre Manufacturing Hubs",
    dominantCommodities: "Rice Husk Ash Reactive Amorphous Silica (Green Tyres), Ultra-Fine Yellow Corn Starch & Broken Rice Anti-Tack Agent",
    keyBuyers: ["MRF Limited (Tiruvottiyur & Ankanpally Mega Plants)", "Apollo Tyres (Oragadam & Perambra)", "JK Tyre & Industries (Mysuru Plants)", "CEAT Limited (Sriperumbudur)", "TVS Srichakra (Madurai)", "Michelin India", "Bridgestone India"]
  },
  {
    tierNumber: 56,
    name: "Oil & Gas Deep Drilling Fluids & Lost Circulation Material (LCM) Consortia",
    region: "Kakinada Deepwater Port, Rajahmundry, KG Basin & Chennai",
    buyerCount: 24,
    distanceKm: "180 - 460 km",
    transitHours: "3.5 - 8.0 hrs",
    highway: "Offshore & Onshore Petroleum Bases",
    dominantCommodities: "Coarsely Crushed Groundnut Shell Lost Circulation Material (LCM), Drilling-Grade Broken Rice Starch, Pre-Gelatinized Maize Starch",
    keyBuyers: ["ONGC (Rajahmundry Asset Mud Base & Kakinada Offshore Base)", "Halliburton Offshore Services", "Baker Hughes India", "SLB (Schlumberger KG Mud Center)", "Cairn Oil & Gas / Vedanta (Ravva Base)", "Reliance Industries (KG-D6 Gadimoga)"]
  },
  {
    tierNumber: 57,
    name: "Textile Warp Sizing Mills, Denim Finishing & Powerloom Clusters",
    region: "Rayadurgam (42 km from Gooty), Tiruppur, Erode, Salem, Belagavi & Siricilla",
    buyerCount: 24,
    distanceKm: "42 - 380 km",
    transitHours: "45 min - 6.5 hrs",
    highway: "Powerloom & Denim Weaving Arteries",
    dominantCommodities: "High-Viscosity Yellow Corn Starch (1,200 MT/mo), Broken Rice Sizing Flour, Pure Filtered Groundnut Oil Yarn Lubricant",
    keyBuyers: ["Rayadurgam Denim & Powerloom Consortium (42 km from Gooty)", "Rayadurgam Jeans Washing Association", "Tiruppur Export Sizing Mills", "Somanur Modern Sizing Cluster", "Pallipalayam Sizing Association", "Siricilla Mega Textile Park", "Surat of South Weaving Hub"]
  },
  {
    tierNumber: 58,
    name: "Mosquito Coils, Incense & Pyrotechnic Agarbatti Manufacturers",
    region: "Malur, Mysuru, Dobbaspet, Chamarajpet (BLR), Hyderabad & Pamidi",
    buyerCount: 24,
    distanceKm: "18 - 340 km",
    transitHours: "25 min - 5.5 hrs",
    highway: "Perfumery & Pest Control Clusters",
    dominantCommodities: "Finely Pulverized Groundnut Shell Powder (1,500 MT/mo), Corn Cob Fluff, Broken Rice Starch Adhesive Binding Paste",
    keyBuyers: ["Godrej Consumer Products (GoodKnight Mosquito Coils, Malur & Cherlapally)", "Reckitt Benckiser (Mortein Coils)", "N. Ranga Rao & Sons (Cycle Pure Agarbatti Global HQ & Hebbal, Mysuru)", "Moksh Agarbatti (Peenya)", "Zed Black (Kattedan)", "TTD SV Agarbatti Works"]
  },
  {
    tierNumber: 59,
    name: "Steel Continuous Casting Refractories & High-Alumina Tundish Flux",
    region: "Ranipet, Hosur, Toranagallu (JSW Steel), Visakhapatnam & Ballari",
    buyerCount: 22,
    distanceKm: "60 - 480 km",
    transitHours: "1.0 - 8.0 hrs",
    highway: "Steel Refractory Freight Belts",
    dominantCommodities: "Rice Husk Ash High-Silica Tundish Insulating Powder (1,000 MT/mo, >1,400°C Melting Point), Groundnut Shell Burnout Pore Additive",
    keyBuyers: ["Carborundum Universal (CUMI Murugappa Group, Ranipet & Hosur)", "Vesuvius India (Vizag & JSW Vijayanagar Onsite)", "RHI Magnesita India", "IFGL Refractories (Toranagallu)", "Dalmia Bharat Refractories", "RINL Vizag Steel Refractory Auxiliaries"]
  },
  {
    tierNumber: 60,
    name: "Industrial Liquid Glucose, Sorbitol & Starch Sweetener Refineries",
    region: "Gokak, Shiggaon, Patancheru, Sri City (Colgate), Hosur (HUL) & Gooty Hub",
    buyerCount: 22,
    distanceKm: "0 - 360 km",
    transitHours: "Instant - 6.0 hrs",
    highway: "Agro-Biochemical Refining Grid",
    dominantCommodities: "Coarse Yellow Food Maize (3,500 MT/mo), High-Amylose Broken Rice, USP-Grade Sorbitol 70% & Liquid Glucose Feedstock",
    keyBuyers: ["Roquette India (Gokak Refining Complex & Peenya Hub)", "Gulshan Polyols (Dobbaspet)", "Gujarat Ambuja Exports (Shiggaon Sweetener Refinery)", "Gayatri Bio-Organics", "Colgate-Palmolive (Sri City Oral Care)", "Hindustan Unilever (Hosur)", "GSK Consumer (Rajahmundry)"]
  }
];
