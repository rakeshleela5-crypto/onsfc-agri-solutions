export type CommodityCategory =
  | 'Paddy & Rice'
  | 'Pulses & Dals'
  | 'Oilseeds & Oils'
  | 'Export Spices & Coffee'
  | 'Commercial Cash Crops'
  | 'Millets & Feed';

export const COMMODITY_CATEGORIES: CommodityCategory[] = [
  'Paddy & Rice',
  'Pulses & Dals',
  'Oilseeds & Oils',
  'Export Spices & Coffee',
  'Commercial Cash Crops',
  'Millets & Feed',
];

export interface Commodity {
  id: string;
  name: string;
  teluguName: string;
  category: CommodityCategory;
  grade: string;
  aging: string;
  cookingExpansion: string;
  specifications: string[];
  packaging: string[];
  targetSectors: string[];
  icon: string;
  isPopular?: boolean;
}

export const COMMODITIES: Commodity[] = [
  {
    id: "sona-masoori-aged",
    name: "Naturally Aged Sona Masoori Rice (BPT 5204)",
    teluguName: "నిల్వ ఉంచిన సోనా మసూరి బియ్యం (BPT 5204)",
    category: "Paddy & Rice",
    grade: "Grade-A Sortex Cleaned",
    aging: "12 to 14 Months Naturally Stored",
    cookingExpansion: "1:2.8 Volumetric Yield",
    specifications: [
      "Moisture Content: < 12.0%",
      "Purity: 100% Sortex Optical Graded",
      "Stones & Silica: 0.00% (Pneumatically Destoned)",
      "Grain Texture: Non-sticky, long, distinct grain structure"
    ],
    packaging: ["25 kg HDPE Bags", "50 kg Non-woven Bags", "1,000 kg Jumbo Silo Bags"],
    targetSectors: ["Automotive Plant Commissaries", "University Campus Hostels", "Premier Hotels & Banquets", "Temple Annadhanam Halls"],
    icon: "🌾",
    isPopular: true
  },
  {
    id: "low-gi-telangana-sona",
    name: "Low-GI Telangana Sona Rice (RNR 15048)",
    teluguName: "తక్కువ గ్లైసెమిక్ తెలంగాణ సోనా (RNR 15048)",
    category: "Paddy & Rice",
    grade: "Diabetic-Friendly Certified",
    aging: "10 to 12 Months Naturally Aged",
    cookingExpansion: "1:2.6 Volumetric Yield",
    specifications: [
      "Glycemic Index: < 55 (Clinically Tested)",
      "High Dietary Fiber & Complex Carbohydrates",
      "Broken Percentage: < 2.0%",
      "100% Chemical & Polish Residue Free"
    ],
    packaging: ["5 kg Retail Pouches", "25 kg Consumer Bags", "50 kg Hospital Packs"],
    targetSectors: ["Corporate Multi-Specialty Hospitals", "Big-4 Tech Park Wellness Canteens", "Premium Supermarket Retail"],
    icon: "🍚",
    isPopular: true
  },
  {
    id: "idli-broken-rice",
    name: "High-Gelatinization Idli Broken Rice (Nookalu / Kurunai)",
    teluguName: "ఇడ్లీ నూకలు / గుండు నూకలు",
    category: "Paddy & Rice",
    grade: "Triple-Screened Uniform Granules",
    aging: "Naturally Aged Raw Paddy Milled",
    cookingExpansion: "Superior Batter Puff & Fluff",
    specifications: [
      "Particle Sizing: Uniform 1.2mm - 1.5mm Granules",
      "Fermentation Acceleration: Active Natural Starch",
      "De-dusted: Zero Fine Flour Dust",
      "Puffing Quality: Premium for Mandakki Bhattis"
    ],
    packaging: ["25 kg Bags", "50 kg Gunny / HDPE Bags"],
    targetSectors: ["Bellary Mandakki Bhattis (Puffed Rice)", "Train Pantry Car Guilds", "QSR & Tiffin Centers", "Batter Factories"],
    icon: "🥣",
    isPopular: true
  },
  {
    id: "rice-husk-biomass",
    name: "Mill-Gate Rice Husk, 90mm Briquettes & Husk Ash",
    teluguName: "వరి ఊక, బయోమాస్ బ్రికెట్స్ మరియు బూడిద",
    category: "Paddy & Rice",
    grade: "Low-Moisture Mill-Direct Boiler Fuel",
    aging: "Continuous Daily Mill Lifting (1,911+ Rice Mills)",
    cookingExpansion: "3,400–4,200 kcal/kg GCV Fuel Output",
    specifications: [
      "Moisture Content: < 10.0% Dry Raw & Boiled Husk",
      "Clean Ash / Low Silica Slag for Fluidized-Bed Boilers",
      "Available SKUs: Loose Husk, Bagged Husk, 90mm Briquettes & Rice Husk Ash",
      "Sourced Direct Across AP, Telangana, Karnataka & Tamil Nadu Milling Bowls"
    ],
    packaging: ["10-30 MT Bulk Tipper / Truck Loads", "40 kg Compressed Gunny Bales", "90mm Jumbo Briquettes"],
    targetSectors: ["Biomass Power & Co-Gen Plants", "Paper & Kraft Mills", "Brick Kilns & AAC Block Plants", "Solvent Extraction & Dyeing Boilers", "Poultry Farms & Distilleries"],
    icon: "🔥",
    isPopular: true
  },
  {
    id: "unpolished-toor-dal",
    name: "Sortex Unpolished Toor Dal (Red Gram / Kandi Pappu)",
    teluguName: "పాలిష్ లేని నాటు కంది పప్పు",
    category: "Pulses & Dals",
    grade: "Premium Desi Bold Split",
    aging: "Fresh Kharif Dryland Crop",
    cookingExpansion: "High Water Absorption & Emulsion",
    specifications: [
      "Processing: Unpolished, Chemically Untreated, Water-washed",
      "Protein Content: > 22.5% Crude Protein",
      "Cooking Speed: Melts into thick golden sambar without sediment separation",
      "Foreign Matter: < 0.05%"
    ],
    packaging: ["25 kg PP Bags", "50 kg Heavy Woven Sacks"],
    targetSectors: ["Hospital Dietary Kitchens", "Railway Pantries", "College Hostels", "Military Messes"],
    icon: "🍲",
    isPopular: true
  },
  {
    id: "desi-bengal-gram",
    name: "Desi Bengal Gram & Roasted Chana (Senagalu & Putnalu)",
    teluguName: "దేశీ శనగలు మరియు వేయించిన పుట్నాలు",
    category: "Pulses & Dals",
    grade: "Bold Dryland Desi Chana / Besan Grade",
    aging: "Current Rabi Season Stored",
    cookingExpansion: "Maximum Aroma and Crispiness",
    specifications: [
      "Moisture: < 9.5%",
      "Besan Yield: Ultra-fine silky flour for traditional Mysore Pak & Sweets",
      "Putnalu Roasting: Crisp, golden, oil-free roasted split gram",
      "Purity: Machine Cleaned & Graded"
    ],
    packaging: ["25 kg Bags", "50 kg Bags"],
    targetSectors: ["Nandyal & Kurnool Putnalu Mills", "Traditional Sweet Manufacturers", "Wedding Caterers Guild", "Snack Giants"],
    icon: "🧆"
  },
  {
    id: "urad-dal-gota",
    name: "Pure White Urad Dal Gota (Whole Black Gram Skinned)",
    teluguName: "మినప గుండ్లు (ఉద్ది బేడలు)",
    category: "Pulses & Dals",
    grade: "Grade-1 Round Gota",
    aging: "Cool Godown Preserved",
    cookingExpansion: "High Batter Volume & Elasticity",
    specifications: [
      "Batter Yield: 1:3.2 Expansion in Wet Grinding",
      "Whiteness Index: Naturally pristine white, unbleached",
      "Admixture: < 0.1%",
      "Texture: Ideal for fluffy Chennai Medu Vadas & Idlis"
    ],
    packaging: ["25 kg Bags", "50 kg Bags"],
    targetSectors: ["Chennai HORECA & Hotel Saravana Bhavan", "Bengaluru Darshini Chains", "Cloud Kitchens"],
    icon: "🥟"
  },
  {
    id: "filtered-groundnut-oil",
    name: "Filtered Pure Groundnut Oil (Wood-Pressed / Expeller)",
    teluguName: "స్వచ్ఛమైన గానుగ వేరుశనగ నూనె",
    category: "Oilseeds & Oils",
    grade: "Food-Grade Double Filtered",
    aging: "Cold Processed from Bold Kernels",
    cookingExpansion: "High Smoke Point (> 225°C)",
    specifications: [
      "Extracted from: 100% Rayalaseema Bold Groundnut Kernels",
      "Chemicals & Solvents: Zero Added Chemicals or Preservatives",
      "Natural Aroma: Rich nutty flavor without oily aftertaste",
      "Free Fatty Acids: < 1.0%"
    ],
    packaging: ["15 Litre Food-Grade Tins", "15 Kg Metal Containers", "200 Litre Food-Grade Drums"],
    targetSectors: ["Industrial Plant Cafeterias", "Luxury Banquets & Wedding Caterers", "Namkeen & Farsan Manufacturers"],
    icon: "🫗",
    isPopular: true
  },
  {
    id: "groundnut-kernels",
    name: "Bold Groundnut Kernels (Palli / Shenga)",
    teluguName: "వేరుశనగ పప్పు (పల్లీలు / గుళ్ళు)",
    category: "Oilseeds & Oils",
    grade: "Count 50/60 & 60/70 Bold",
    aging: "Moisture Tested & Machine Decorticated",
    cookingExpansion: "High Oil Content (> 48%)",
    specifications: [
      "Aflatoxin: Certified Negative (< 4 ppb)",
      "Moisture: < 7.0%",
      "Damage / Shrivelled: < 1.5%",
      "Flavor: Sweet, crunchy, ideal for Chikki & snack roasting"
    ],
    packaging: ["50 kg Jute Bags", "50 kg Vacuum PP Bags"],
    targetSectors: ["Kovilpatti & Chittoor Chikki Manufacturers", "EXIM Export Houses", "Snack Conglomerates"],
    icon: "🥜"
  },
  {
    id: "karnataka-ragi-millets",
    name: "Karnataka Ragi & Ancient Millets (Jowar / Foxtail Korra)",
    teluguName: "రాగులు (తైదలు), జొన్నలు మరియు కొర్రలు",
    category: "Millets & Feed",
    grade: "Cleaned Native Desi Seed",
    aging: "Dry Season Harvest",
    cookingExpansion: "High Dietary Fiber & Mineral Density",
    specifications: [
      "Ragi Calcium: > 340mg per 100g",
      "Zero Grit: Multi-deck destoned and aspirator cleaned",
      "Foxtail Millet (Korra): High protein diabetic staple",
      "Jowar: Bold white grain for authentic North Karnataka rotis"
    ],
    packaging: ["25 kg Bags", "50 kg Bags"],
    targetSectors: ["Automotive Worker Dining (Toyota / TVS)", "Bengaluru Health & Wellness Brands", "Ayurvedic Ashrams"],
    icon: "🥣"
  },
  {
    id: "groundnut-haulms-bales",
    name: "Sun-Dried Groundnut Haulms, Hydraulic Bales & Shells",
    teluguName: "ఎండిన వేరుశనగ కట్టలు (పశుగ్రాసం బేల్స్) & పొట్టు",
    category: "Millets & Feed",
    grade: "Grade-A Leafy Sun-Cured Fodder & Grade-B Fuel",
    aging: "Gooty / Rayalaseema Sun-Cured (< 12% Moisture)",
    cookingExpansion: "High Digestible Protein & Fiber Roughage",
    specifications: [
      "Moisture Control: < 12.0% Sun-Dried (Zero Aflatoxin Risk)",
      "Freight Optimization: Hydraulic-Compressed Bales or Chopped 50 kg Bags",
      "Dual Grades: Leafy Dairy/Goat Fodder + Weathered Shells/Haulms for Biofuel",
      "Procurement Core: Direct from Anantapur, Gooty, Chitradurga & TN Belts"
    ],
    packaging: ["Hydraulic Compressed Bales (30-45 kg)", "Chopped 50 kg PP Bags", "10-20 MT Lorry Loads"],
    targetSectors: ["Commercial Dairy Farms & Gaushalas", "Sheep & Goat Farms / TMR Block Units", "Cattle Feed Pellet Plants", "Biomass Briquette, Mushroom & Vermicompost Units"],
    icon: "🌿",
    isPopular: true
  },
  {
    id: "guntur-teja-chilies",
    name: "Sun-Dried Red Chilies (Guntur Teja & Byadgi)",
    teluguName: "ఎండబెట్టిన ఎర్ర మిరపకాయలు (తేజ / బ్యాడగి)",
    category: "Commercial Cash Crops",
    grade: "Stemless & With Stem Sortex Selected",
    aging: "Sun-Dried under Rayalaseema Sun",
    cookingExpansion: "Intense Heat & Deep Natural Color",
    specifications: [
      "Capsaicin Level: 70,000 - 90,000 SHU (High Heat Teja)",
      "Color Value (ASTA): 120 - 160 ASTA (Deep Red Byadgi)",
      "Moisture: < 10.0%",
      "Foreign Matter: < 0.5%"
    ],
    packaging: ["10 kg Compressed Cartons", "25 kg Jute Bales"],
    targetSectors: ["Oleoresin & Spice Extraction Plants", "Pickle & Masala Giants", "HORECA Chains", "EXIM Exporters"],
    icon: "🌶️"
  },
  {
    id: "raw-kapas-cotton",
    name: "Raw Seed Cotton (Kapas) & Ginning Bales",
    teluguName: "నాటు ప్రత్తి (కపాస్) మరియు బేళ్లు",
    category: "Commercial Cash Crops",
    grade: "Medium & Long Staple (29mm - 31mm)",
    aging: "Dry Farm Gate Harvest",
    cookingExpansion: "High Micronaire 3.8 - 4.2",
    specifications: [
      "Staple Length: 29mm to 31.5mm",
      "Trash Content: < 2.5%",
      "Moisture: < 8.0%",
      "Strength: 28 to 30 g/tex"
    ],
    packaging: ["170 kg Standard Compressed Bales"],
    targetSectors: ["Spinning Mills (Coimbatore, Guntur, Bellary)", "Textile Conglomerates", "Cotton Corporation of India"],
    icon: "☁️"
  },
  {
    id: "yellow-maize-feed",
    name: "Yellow Industrial & Feed Maize (Corn)",
    teluguName: "పసుపు పచ్చ మొక్కజొన్న",
    category: "Millets & Feed",
    grade: "Feed & Starch Grade #1",
    aging: "Silo Dry Stored",
    cookingExpansion: "High Starch Content (> 68%)",
    specifications: [
      "Moisture: < 13.5%",
      "Foreign Matter: < 1.0%",
      "Broken Grains: < 3.0%",
      "Aflatoxin: < 20 ppb"
    ],
    packaging: ["50 kg Bags", "Bulk Tipping Trailers (25 MT)"],
    targetSectors: ["Jadcherla & Hosur Starch Refineries", "Aquafeed & Poultry Feed Compounders", "Snack Extruders"],
    icon: "🌽"
  },
  {
    id: "curcumin-turmeric",
    name: "Dry Curcumin-Rich Turmeric Fingers & Bulbs (Haldi)",
    teluguName: "నిజామాబాద్ / దుగ్గిరాల / ఈరోడ్ ఎండు పసుపు",
    category: "Export Spices & Coffee",
    grade: "High-Curcumin 3.0% - 5.5%+ Sortex",
    aging: "Solar & Shade Cured (< 10% Moisture)",
    cookingExpansion: "High Oleoresin & Volatile Oil Yield",
    specifications: [
      "Curcuminoid Assay: 3.0% to 5.5%+ (Nizamabad, Duggirala, Erode & Chamarajanagar)",
      "Polish: Single/Double Polished or Unpolished Mother Rhizomes",
      "Moisture: < 10.0% (Zero Mold / ETO-Free)",
      "Aligned with US-India Preferential Spice Export Corridors"
    ],
    packaging: ["25 kg Multi-Wall Kraft", "50 kg PP / Jute Bags"],
    targetSectors: ["Curcumin & Oleoresin Extractors", "US/EU Clean-Label Spice Exporters", "Nutraceutical & Pharma Houses"],
    icon: "🟡",
    isPopular: true
  },
  {
    id: "export-sesame-seeds",
    name: "Sortex White & Black Sesame Seeds (Til / Nuvvulu)",
    teluguName: "99.95% సార్టెక్స్ తెల్ల & నల్ల నువ్వులు",
    category: "Oilseeds & Oils",
    grade: "99.95% Sortex Export Purity",
    aging: "Moisture Stabilized Origin Lots",
    cookingExpansion: "Oil Content 48% - 52%",
    specifications: [
      "Purity: 99.95% Optical Color Sorted & Pneumatically Destoned",
      "FFA & Moisture: Moisture < 5.5%, Free Fatty Acids < 1.5%",
      "Belts: Srikakulam, Jagtial, Kangeyam & Tindivanam",
      "Ready for Tahini, Bakery, Cold-Pressed Gingelly & US Oilseed Export"
    ],
    packaging: ["25 kg Kraft / PP Export Bags", "50 kg Lined Sacks"],
    targetSectors: ["US/EU Bakery & Tahini Exporters", "Kangeyam Gingelly Oil Mills", "Halwa & Chikki Manufacturers"],
    icon: "⚪",
    isPopular: true
  },
  {
    id: "pepper-cardamom-coriander",
    name: "Whole Black Pepper, Cardamom, Coriander & Dry Ginger",
    teluguName: "మిరియాలు, యాలకులు, ధనియాలు & శొంఠి",
    category: "Export Spices & Coffee",
    grade: "550-600 GL Bold / Eagle Split Coriander",
    aging: "Shade-Dried Aroma Preserved",
    cookingExpansion: "Rich Piperine & Essential Oil Profile",
    specifications: [
      "Black Pepper: 550 GL - 600 GL Garbled Bold (Coorg, Hassan, Chikmagalur & Araku)",
      "Coriander & Fenugreek: Jammalamadugu, Kurnool & Virudhunagar Clean Lots",
      "Moisture: < 10.5% (Destoned & Metal-Detector Checked)",
      "Preferential US-India Spice Trade Category Compliant"
    ],
    packaging: ["25 kg Foil-Lined Cartons", "50 kg Jute / HDPE Bags"],
    targetSectors: ["Spice Grinder & Masala Conglomerates", "US/Global EXIM Spice Traders", "Extract & Essential Oil Plants"],
    icon: "🫛"
  },
  {
    id: "ball-milling-copra",
    name: "Sulfur-Free Ball & Dry Milling Copra (Coconut)",
    teluguName: "సల్ఫర్ లేని ఎండు కొబ్బరి (బాల్ & మిల్లింగ్ కోప్రా)",
    category: "Oilseeds & Oils",
    grade: "Edible Ball Copra & Milling FAQ",
    aging: "Naturally Sun/Kiln Cured (< 6% Moist)",
    cookingExpansion: "High Virgin Oil Recovery (> 65%)",
    specifications: [
      "Moisture: < 6.0% (Tiptur, Arsikere, Pollachi & Konaseema Origins)",
      "Zero Sulfur Fumigation (Clean Food-Grade Edible & VCO Lots)",
      "Oil Yield: > 65% Virgin Cold-Press / Expeller Recovery",
      "Export-Aligned Coconut & Agroforestry Product Track"
    ],
    packaging: ["25 kg Ventilated Mesh", "50 kg Gunny Sacks"],
    targetSectors: ["Virgin Coconut Oil Extractors", "Desiccated Coconut & Sweet Plants", "US Agroforestry Importers"],
    icon: "🥥"
  },
  {
    id: "raw-cashew-tamarind",
    name: "Raw In-Shell Cashew (RCN) & Dry Seedless Tamarind",
    teluguName: "జీడిపప్పు (ముడి కాయలు) & గింజ లేని చింతపండు",
    category: "Commercial Cash Crops",
    grade: "48-52 lbs KOR Cashew & Deseeded Block",
    aging: "Sun-Dried Origin Harvest",
    cookingExpansion: "Whole W240/W320 Kernel Recovery",
    specifications: [
      "Raw Cashew Nut: 48-52 lbs Out-Turn, < 9% Moisture (Panruti, Srikakulam, Kakinada)",
      "Dry Tamarind: Fiber & Seed-Free Cakes (Kadiri, Hindupur, Madakasira, Bagepalli)",
      "Clean Grade: Zero Soil & Stone Contamination",
      "Aligned with US Tree Nut & Processed Pulp Export Pathways"
    ],
    packaging: ["25 kg Cartons", "50 kg / 80 kg Jute Sacks"],
    targetSectors: ["Panruti & Palasa Cashew Processors", "Tamarind Paste & Concentrate Exporters", "Institutional HORECA Chains"],
    icon: "🌰"
  },
  {
    id: "green-coffee-nilgiri-tea",
    name: "Green Coffee Beans (Arabica/Robusta) & Nilgiri Tea",
    teluguName: "అరకు / కూర్గ్ కాఫీ గింజలు & నీలగిரி టీ ఆకు",
    category: "Export Spices & Coffee",
    grade: "washed Plantation A / Cherry AB & Orthodox",
    aging: "Estate Cured (< 11% Moisture)",
    cookingExpansion: "Single-Origin Export Roasting Profile",
    specifications: [
      "Green Coffee: Chikkamagaluru, Coorg, Hassan & Araku Valley Estate Lots",
      "Bulk Tea: Nilgiris, Coonoor & Valparai CTC / Orthodox Grades",
      "Defect-Sorted: Zero Black/Stinkers, Parchment Moisture < 11.0%",
      "Preferential US-India Coffee & Tea Market Access Track"
    ],
    packaging: ["50 kg / 60 kg Jute GrainPro Sacks", "25 kg Multi-Wall Tea Chests"],
    targetSectors: ["US/EU Specialty Coffee Roasters & Exporters", "Instant Coffee Spray-Dry Plants", "Packaged Beverage Brands"],
    icon: "☕"
  },
  {
    id: "castor-nongm-soy-moringa",
    name: "Castor Seed, Non-GM Soybean & Dry Moringa Leaf",
    teluguName: "ఆముదాలు, నాన్-GMO సోయాబీన్ & ఎండు మునగాకు",
    category: "Commercial Cash Crops",
    grade: "Non-GMO IP Certified / Bold Oil Grade",
    aging: "Shade-Dried & Silo Dry Lots",
    cookingExpansion: "High Ricinoleic Acid / >40% Protein Soy",
    specifications: [
      "Castor Seed: 47%+ Oil (Kalyandurg, Gadwal, Jadcherla & Pavagada)",
      "Non-GM Soybean: Certified Non-GMO Indian Origin (Adilabad, Nizamabad, Bidar, Haveri)",
      "Dry Moringa: Karur, Dindigul & Anantapur Shade-Dried Superfood Leaf",
      "Aligned with US Non-GM Protein, Oilseed Meal & Botanical Export Demand"
    ],
    packaging: ["25 kg Poly-Lined Kraft Bags", "50 kg HDPE Sacks"],
    targetSectors: ["Castor Oil & Sebacic Acid Exporters", "Non-GM Soy Protein & Aquafeed Mills", "US Nutraceutical & Superfood Brands"],
    icon: "🌿"
  },
  {
    id: "agro-byproducts-doc-rha-charcoal",
    name: "Oilseed DOC, Rice Husk Ash (RHA) Silica & Coconut Shell Charcoal",
    teluguName: "నూనె గింజల చెక్క (DOC), RHA సిలికా & కొబ్బరి చిప్పల బొగ్గు",
    category: "Oilseeds & Oils",
    grade: "Industrial Carbon, Silica & High-Protein Feed Grade",
    aging: "Kiln Dry & Moisture Controlled (< 8%)",
    cookingExpansion: "High Fixed Carbon / 88%+ RHA Silica / 42% Protein DOC",
    specifications: [
      "Oilseed DOC: Cottonseed & Groundnut De-Oiled Cake for Aquafeed & Dairy Plants",
      "Rice Husk Ash (RHA): 85%–92% Amorphous Silica for Rubber, Tyre & AAC Block Plants",
      "Coconut Shell Charcoal & Coir Pith Blocks: Pollachi/Konaseema Direct Kiln & Filter Carbon",
      "Tamarind Kernel Powder (TKP): Textile Sizing Starch & Pet/Cattle Feed Grade"
    ],
    packaging: ["50 kg PP Sacks", "1 MT Jumbo FIBC Bags", "5 kg Coir Coco-Peat Blocks"],
    targetSectors: ["Tyre, Rubber & AAC Cement Plants (RHA)", "Coastal Aquafeed & Dairy Mills (DOC)", "Activated Carbon & GCC/EU Coir Importers"],
    icon: "♻️",
    isPopular: true
  }
];
