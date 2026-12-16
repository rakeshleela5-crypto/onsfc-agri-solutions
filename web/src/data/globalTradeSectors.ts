export interface GlobalTradeSector {
  id: string;
  title: string;
  rfqProductName: string;
  canadaDeal: string;
  usDeal: string;
  southIndiaHubs: string;
  onsfcModel: string;
  badge: string;
  partnerCount: number;
  makerCount: number;
}

export const TOTAL_MULTISECTOR_PARTNERS = 5154;
export const TOTAL_MULTISECTOR_MAKERS = 5794;

export const GLOBAL_TRADE_SECTORS: GlobalTradeSector[] = [
  {
    id: 'textiles-apparel',
    title: 'Textiles & Apparel Garments',
    rfqProductName: 'Textiles & Apparel Export Consolidation (Knitwear / Woven / Home Textiles)',
    canadaDeal: '18% -> 0% Duty',
    usDeal: '$111B US Market (KA 20% Share)',
    southIndiaHubs: 'Tiruppur, Peenya, Bommasandra, Doddaballapur, Erode, Karur, Hindupur',
    onsfcModel: 'Merchant export & private-label garment aggregation from Tier-2 knitting & stitching units.',
    badge: 'Job-Rich Relief',
    partnerCount: 1158,
    makerCount: 1054,
  },
  {
    id: 'leather-footwear',
    title: 'Leather, Safety Boots & Footwear',
    rfqProductName: 'Leather, Footwear & Industrial Safety Shoe Export Lots',
    canadaDeal: '20% -> 0% Duty',
    usDeal: '$30B Labour-Intensive Cut',
    southIndiaHubs: 'Ambur, Ranipet, Vaniyambadi, Vellore, Chennai, Bengaluru',
    onsfcModel: 'Finished shoe uppers, safety footwear & leather goods consolidated for US/CA distributors.',
    badge: 'Zero Duty Export',
    partnerCount: 126,
    makerCount: 245,
  },
  {
    id: 'ev-batteries-auto',
    title: 'EV Parts, Batteries & Auto Components',
    rfqProductName: 'EV Components, Battery Packs & Precision Auto Parts',
    canadaDeal: '25% -> 0% Duty',
    usDeal: 'US Auto Parts Quota',
    southIndiaHubs: 'Bidadi, Narasapura, Vemagal, Bommasandra, Jigani, Peenya, Tumakuru, Hosur',
    onsfcModel: 'Tier-2/3 CNC precision components, wiring harnesses & EV spares sourced across Karnataka EV belt.',
    badge: '25% Tariff Slash',
    partnerCount: 242,
    makerCount: 474,
  },
  {
    id: 'aerospace-machinery-electronics',
    title: 'Aerospace, Machinery & Electronics',
    rfqProductName: 'Aerospace CNC Sub-Assemblies, Industrial Machinery & Electronics',
    canadaDeal: '9% / 8% -> 0% Duty',
    usDeal: '0% Aero (KA 65% Aero / 16% Elec)',
    southIndiaHubs: 'Devanahalli Aerospace SEZ, Belagavi, Peenya, Electronic City, Hoskote',
    onsfcModel: 'Contract aerospace machining, switchgear, transformers & PCB electronics merchant export.',
    badge: 'Karnataka #1 Cluster',
    partnerCount: 533,
    makerCount: 1157,
  },
  {
    id: 'gems-jewellery',
    title: 'Gems & Jewellery',
    rfqProductName: 'Diamond, Silver, Gold & Lab-Grown Jewellery Wholesale',
    canadaDeal: '9% -> 0% ($21.67B Mkt)',
    usDeal: '$44B US Market Access',
    southIndiaHubs: 'Bengaluru, Chennai, Coimbatore, Hyderabad, Hosur, Surat, Mumbai',
    onsfcModel: 'Wholesale silver, diamond & studded jewellery export linkage via verified buying houses.',
    badge: '$65B+ Combined Mkt',
    partnerCount: 378,
    makerCount: 462,
  },
  {
    id: 'furniture-toys-decor',
    title: 'Furniture, Wooden Toys & Coir Decor',
    rfqProductName: 'Wooden Furniture, Channapatna Toys, Coir Decor & Sports Goods',
    canadaDeal: '18% -> 0% Duty',
    usDeal: '$30B Crafts & Toys Push',
    southIndiaHubs: 'Channapatna, Mysuru, Bengaluru, Pollachi, Coimbatore, Vijayawada',
    onsfcModel: 'Solid-wood furniture, eco coir mats, artisan decor & toys aggregated for North American retail.',
    badge: '18% Tariff Relief',
    partnerCount: 321,
    makerCount: 691,
  },
  {
    id: 'generic-pharma',
    title: 'Generic Pharma, APIs & Nutraceuticals',
    rfqProductName: 'Generic Pharmaceuticals, OTC Packs, APIs & Surgical Consumables',
    canadaDeal: 'Health Supply Chains',
    usDeal: 'Tariff-Free Generics + Test Once',
    southIndiaHubs: 'Hyderabad (Pashamylaram, Jeedimetla, Bollaram), Jigani, Vizag Parawada',
    onsfcModel: 'Merchant export partnerships with WHO-GMP / EU-GMP contract pharma manufacturers.',
    badge: 'Tariff-Free Access',
    partnerCount: 334,
    makerCount: 384,
  },
  {
    id: 'marine-seafood',
    title: 'Coastal Marine & Frozen Seafood',
    rfqProductName: 'Frozen Shrimp, Prawn & Coastal Marine Seafood Containers',
    canadaDeal: 'Top India Agri/Marine Flow',
    usDeal: 'Advantageous US Marine Duties',
    southIndiaHubs: 'Mangaluru, Udupi, Malpe, Karwar, Kakinada, Bhimavaram, Nellore',
    onsfcModel: 'Cold-chain container brokerage with EIA-approved Coastal Karnataka & Andhra packers.',
    badge: 'Coastal Coast Boom',
    partnerCount: 439,
    makerCount: 401,
  },
  {
    id: 'digital-exim-logistics',
    title: 'IT Engineering & Port EXIM Logistics',
    rfqProductName: 'B2B Engineering / CAD Services & US-Canada EXIM Freight Forwarding',
    canadaDeal: '111 Services Sectors (No ENT)',
    usDeal: 'Digital Trade (Bengaluru #1)',
    southIndiaHubs: 'Bengaluru, Whitefield, Electronic City, Hyderabad, Chennai, Visakhapatnam',
    onsfcModel: 'Integrated customs clearing, CFS container consolidation & engineering outsourcing desk.',
    badge: '111 Sectors Open',
    partnerCount: 1623,
    makerCount: 926,
  },
];
