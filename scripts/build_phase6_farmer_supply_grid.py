#!/usr/bin/env python3
"""
ONSFC Agri Solutions - Phase 6: 4-State Crop-Origin Supply Network Query Grid
Generates clean Google Maps public B2B search queries across 155+ famous crop-producing
towns/mandals in Andhra Pradesh, Telangana, Karnataka, Tamil Nadu & Puducherry.

Targets ONLY public commercial & institutional agri-supply aggregators:
- FPOs / Farmer Producer Companies (FPCs)
- PACS & Primary Agricultural Cooperative Societies
- APMC / AMC Market Yards & Commission Agents (Adhatiyas / Origin Brokers)
- Groundnut Decorticators, Cotton/Maize/Chilli Origin Aggregators
- Seed, Fertilizer, Pesticide & Krishi Seva Kendras (village farmer touchpoints)
- Rural Weighbridges & Produce Collection Centers
"""

import os

ROOT = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
OUT_FILE = os.path.join(ROOT, "data", "master_phase6_farmer_supply_grid.txt")

CROP_BELTS = [
    # ANDHRA PRADESH (Groundnut, Sona Masoori, Bengal Gram, Chillies, Maize, Turmeric, Cotton)
    ("Gooty Andhra Pradesh", "Groundnut, Bengal Gram, Toor Dal, Maize"),
    ("Anantapur Andhra Pradesh", "Groundnut, Red Gram, Maize, Millet"),
    ("Kadiri Andhra Pradesh", "Groundnut, Tamarind, Red Gram"),
    ("Kalyandurg Andhra Pradesh", "Groundnut, Red Gram, Castor"),
    ("Rayadurg Andhra Pradesh", "Groundnut, Cotton, Bengal Gram"),
    ("Madakasira Andhra Pradesh", "Groundnut, Ragi, Tamarind"),
    ("Uravakonda Andhra Pradesh", "Bengal Gram, Groundnut, Cotton"),
    ("Tadipatri Andhra Pradesh", "Bengal Gram, Cotton, Red Gram, Maize"),
    ("Dharmavaram Andhra Pradesh", "Groundnut, Red Gram, Cotton"),
    ("Hindupur Andhra Pradesh", "Maize, Groundnut, Tamarind, Ragi"),
    ("Kurnool Andhra Pradesh", "Sona Masoori Rice, Groundnut, Maize, Cotton, Onion"),
    ("Adoni Andhra Pradesh", "Cotton, Groundnut, Red Gram, Millets"),
    ("Yemmiganur Andhra Pradesh", "Sona Masoori Rice, Groundnut, Chilli, Cotton"),
    ("Nandyal Andhra Pradesh", "Sona Masoori Rice, Bengal Gram, Maize, Black Gram"),
    ("Allagadda Andhra Pradesh", "Sona Masoori Rice, Maize, Black Gram"),
    ("Dhone Andhra Pradesh", "Bengal Gram, Red Gram, Groundnut, Bajra"),
    ("Bethamcherla Andhra Pradesh", "Bengal Gram, Red Gram, Bajra, Millet"),
    ("Nandikotkur Andhra Pradesh", "Maize, Paddy, Bengal Gram"),
    ("Proddatur Andhra Pradesh", "Bengal Gram, Groundnut, Turmeric, Chilli"),
    ("Kadapa Andhra Pradesh", "Groundnut, Turmeric, Bengal Gram, Paddy"),
    ("Mydukur Andhra Pradesh", "Turmeric, Groundnut, Red Gram"),
    ("Jammalamadugu Andhra Pradesh", "Bengal Gram, Cotton, Coriander"),
    ("Ongole Andhra Pradesh", "Bengal Gram, Red Gram, Maize, Chilli"),
    ("Kandukur Andhra Pradesh", "Bengal Gram, Red Gram, Millet"),
    ("Markapur Andhra Pradesh", "Red Gram, Chilli, Cotton, Maize"),
    ("Chirala Andhra Pradesh", "Paddy, Black Gram, Groundnut"),
    ("Guntur Andhra Pradesh", "Teja/Guntur Chillies, Cotton, Maize, Pulses"),
    ("Narasaraopet Andhra Pradesh", "Chillies, Cotton, Red Gram"),
    ("Chilakaluripet Andhra Pradesh", "Chillies, Cotton, Red Gram"),
    ("Sattenapalli Andhra Pradesh", "Chillies, Cotton, Maize"),
    ("Piduguralla Andhra Pradesh", "Cotton, Red Gram, Chillies"),
    ("Macherla Andhra Pradesh", "Cotton, Red Gram, Maize"),
    ("Tenali Andhra Pradesh", "Paddy, Black Gram, Turmeric"),
    ("Duggirala Andhra Pradesh", "Turmeric, Paddy, Black Gram"),
    ("Bapatla Andhra Pradesh", "Paddy, Black Gram, Groundnut"),
    ("Vijayawada Andhra Pradesh", "Paddy, Pulses, Maize"),
    ("Gudivada Andhra Pradesh", "Paddy, Black Gram, Green Gram"),
    ("Machilipatnam Andhra Pradesh", "Paddy, Black Gram, Oilseeds"),
    ("Eluru Andhra Pradesh", "Paddy, Maize, Oilseeds"),
    ("Tadepalligudem Andhra Pradesh", "Paddy, Broken Rice, Maize"),
    ("Tanuku Andhra Pradesh", "Paddy, Rice Bran, Black Gram"),
    ("Bhimavaram Andhra Pradesh", "Paddy, Aquafeed Broken Rice, Black Gram"),
    ("Mandapeta Andhra Pradesh", "Paddy, Broken Rice"),
    ("Kakinada Andhra Pradesh", "Paddy, Oilseeds, Cashew"),
    ("Amalapuram Andhra Pradesh", "Paddy, Coconut, Pulses"),
    ("Tirupati Andhra Pradesh", "Groundnut, Paddy, Ragi"),
    ("Chittoor Andhra Pradesh", "Groundnut, Ragi, Tamarind"),
    ("Srikakulam Andhra Pradesh", "Paddy, Maize, Sesame, Cashew"),
    ("Palasa Andhra Pradesh", "Raw Cashew Nut (RCN), Copra, Sesame"),
    ("Araku Valley Andhra Pradesh", "Arabica Coffee, Black Pepper, Turmeric"),
    ("Anakapalli Andhra Pradesh", "Sesame, Paddy, Millets, Turmeric"),
    ("Rajahmundry Andhra Pradesh", "Coconut/Copra, Dry Chillies, Black Gram"),
    ("Vizianagaram Andhra Pradesh", "Maize, Paddy, Sesame, Millet"),

    # TELANGANA (Fine Rice, Maize, Turmeric, Cotton, Tandur Toor Dal, Groundnut)
    ("Miryalaguda Telangana", "Sona Masoori / RNR Paddy, Pulses"),
    ("Suryapet Telangana", "Fine Paddy, Groundnut, Red Gram"),
    ("Nalgonda Telangana", "Paddy, Cotton, Red Gram, Groundnut"),
    ("Kodad Telangana", "Fine Paddy, Chillies, Cotton"),
    ("Huzurnagar Telangana", "Fine Paddy, Pulses"),
    ("Khammam Telangana", "Chillies, Cotton, Maize, Paddy"),
    ("Madhira Telangana", "Cotton, Chillies, Paddy"),
    ("Nizamabad Telangana", "Turmeric, Maize, Paddy, Soyabean"),
    ("Armoor Telangana", "Turmeric, Maize, Paddy"),
    ("Korutla Telangana", "Turmeric, Sesame, Maize, Paddy"),
    ("Metpally Telangana", "Turmeric, Sesame, Maize, Soyabean"),
    ("Bodhan Telangana", "Paddy, Soyabean, Maize"),
    ("Kamareddy Telangana", "Maize, Soyabean, Paddy"),
    ("Banswada Telangana", "Paddy, Soyabean, Bengal Gram"),
    ("Jagtial Telangana", "Paddy, Maize, Turmeric, Sesame"),
    ("Karimnagar Telangana", "Maize, Fine Paddy, Cotton"),
    ("Huzurabad Telangana", "Cotton, Paddy, Maize"),
    ("Peddapalli Telangana", "Paddy, Maize, Cotton"),
    ("Mancherial Telangana", "Paddy, Cotton, Black Gram"),
    ("Adilabad Telangana", "Cotton, Soyabean, Red Gram, Bengal Gram"),
    ("Nirmal Telangana", "Soyabean, Maize, Cotton, Bengal Gram"),
    ("Tandur Telangana", "Tandur Red Gram (Toor Dal), Green Gram, Black Gram"),
    ("Vikarabad Telangana", "Red Gram, Maize, Black Gram"),
    ("Zaheerabad Telangana", "Red Gram, Bengal Gram, Black Gram, Jowar"),
    ("Sangareddy Telangana", "Red Gram, Maize, Cotton"),
    ("Siddipet Telangana", "Maize, Paddy, Cotton"),
    ("Gajwel Telangana", "Maize, Paddy, Pulses"),
    ("Medak Telangana", "Paddy, Maize, Pulses"),
    ("Warangal Telangana", "Wonder Hot Chillies, Cotton, Maize, Paddy"),
    ("Jangaon Telangana", "Paddy, Cotton, Maize, Red Gram"),
    ("Mahabubabad Telangana", "Chillies, Maize, Paddy"),
    ("Jadcherla Telangana", "Maize, Groundnut, Red Gram, Castor"),
    ("Mahbubnagar Telangana", "Paddy, Groundnut, Red Gram, Castor"),
    ("Wanaparthy Telangana", "Groundnut, Paddy, Castor"),
    ("Gadwal Telangana", "Groundnut, Cotton, Sona Masoori Paddy, Castor"),
    ("Nagarkurnool Telangana", "Groundnut, Maize, Cotton, Castor"),

    # KARNATAKA (Tur/Chana Bowl, Tungabhadra Rice, Ragi, Maize, Groundnut, Byadgi Chilli)
    ("Bagepalli Karnataka", "Ragi, Maize, Groundnut, Tamarind, Red Gram"),
    ("Chikkaballapur Karnataka", "Ragi, Maize, Groundnut"),
    ("Gauribidanur Karnataka", "Maize, Ragi, Groundnut"),
    ("Chintamani Karnataka", "Groundnut, Ragi, Tamarind, Maize"),
    ("Kolar Karnataka", "Ragi, Maize, Red Gram"),
    ("Tumakuru Karnataka", "Ragi, Groundnut, Copra, Tamarind"),
    ("Sira Karnataka", "Groundnut, Ragi, Red Gram"),
    ("Pavagada Karnataka", "Groundnut, Red Gram, Castor"),
    ("Madhugiri Karnataka", "Groundnut, Ragi, Tamarind"),
    ("Tiptur Karnataka", "Copra, Ragi, Maize"),
    ("Hassan Karnataka", "Maize, Ragi, Coffee, Spices, Black Pepper"),
    ("Chikkamagaluru Karnataka", "Coffee (Arabica/Robusta), Black Pepper, Cardamom, Dry Ginger"),
    ("Madikeri Coorg Karnataka", "Coffee, Black Pepper, Cardamom, Dry Ginger"),
    ("Sakleshpur Karnataka", "Coffee, Black Pepper, Cardamom"),
    ("Chamarajanagar Karnataka", "Turmeric, Black Gram, Jowar, Maize"),
    ("Mysuru Karnataka", "Turmeric, Ragi, Copra, Groundnut"),
    ("Sirsi Karnataka", "Black Pepper, Cardamom, Dry Ginger, Areca"),
    ("Arsikere Karnataka", "Copra, Ragi, Maize"),
    ("Mandya Karnataka", "Paddy, Ragi, Oilseeds"),
    ("Chitradurga Karnataka", "Groundnut, Maize, Onion, Ragi"),
    ("Challakere Karnataka", "Groundnut (Oil & Seed Hub), Red Gram, Castor"),
    ("Hiriyur Karnataka", "Groundnut, Cotton, Maize"),
    ("Davanagere Karnataka", "Maize, Paddy, Areca"),
    ("Harihar Karnataka", "Maize, Paddy, Cotton"),
    ("Haveri Karnataka", "Byadgi Chillies, Maize, Cotton, Soyabean"),
    ("Byadgi Karnataka", "Byadgi Chillies, Spices"),
    ("Ranebennur Karnataka", "Maize, Cotton, Hybrid Seeds, Chillies"),
    ("Gadag Karnataka", "Bengal Gram, Groundnut, Cotton, Chillies, Green Gram"),
    ("Hubballi Karnataka", "Bengal Gram, Cotton, Maize, Groundnut"),
    ("Dharwad Karnataka", "Soyabean, Bengal Gram, Cotton, Groundnut"),
    ("Belagavi Karnataka", "Maize, Soyabean, Bengal Gram, Groundnut"),
    ("Gangavathi Karnataka", "Sona Masoori / Poha Paddy, Maize"),
    ("Sindhanur Karnataka", "Sona Masoori Paddy, Cotton, Bengal Gram"),
    ("Koppal Karnataka", "Paddy, Maize, Bengal Gram, Groundnut"),
    ("Ballari Karnataka", "Cotton, Paddy, Bengal Gram, Chillies"),
    ("Siruguppa Karnataka", "Paddy, Cotton, Chillies"),
    ("Raichur Karnataka", "Paddy, Cotton, Red Gram, Bengal Gram, Groundnut"),
    ("Manvi Karnataka", "Paddy, Cotton, Red Gram"),
    ("Kalaburagi Karnataka", "Red Gram (GI Gulbarga Toor Dal), Bengal Gram, Green Gram"),
    ("Sedam Karnataka", "Red Gram, Bengal Gram, Black Gram"),
    ("Yadgir Karnataka", "Red Gram, Cotton, Paddy, Groundnut"),
    ("Bidar Karnataka", "Red Gram, Bengal Gram, Black Gram, Soyabean"),
    ("Vijayapura Karnataka", "Bengal Gram, Red Gram, Maize, Jowar"),

    # TAMIL NADU & PUDUCHERRY (Delta Rice, Maize, Turmeric, Groundnut, Pulses, Cotton)
    ("Perambalur Tamil Nadu", "Maize, Cotton, Onion"),
    ("Ariyalur Tamil Nadu", "Maize, Groundnut, Cashew, Cotton"),
    ("Salem Tamil Nadu", "Maize, Tapioca/Sago, Cotton, Pulses"),
    ("Attur Salem Tamil Nadu", "Maize, Cotton, Tapioca"),
    ("Namakkal Tamil Nadu", "Maize, Sorghum, Groundnut, Feed Crops"),
    ("Dharmapuri Tamil Nadu", "Ragi, Horse Gram, Red Gram, Tamarind, Groundnut"),
    ("Krishnagiri Tamil Nadu", "Ragi, Tamarind, Groundnut, Red Gram"),
    ("Dindigul Tamil Nadu", "Maize, Cotton, Chillies, Groundnut"),
    ("Pollachi Tamil Nadu", "Copra, Groundnut, Cotton, Maize"),
    ("Coimbatore Tamil Nadu", "Cotton, Maize, Groundnut, Spices"),
    ("Udumalpet Tamil Nadu", "Maize, Cotton, Copra, Pulses"),
    ("Erode Tamil Nadu", "Erode Turmeric, Groundnut, Sesame, Maize"),
    ("Gobichettipalayam Tamil Nadu", "Paddy, Turmeric, Groundnut"),
    ("Kangeyam Tamil Nadu", "Copra, Sesame/Gingelly, Oilseeds"),
    ("Arani Tamil Nadu", "Arani Paddy / Rice, Groundnut"),
    ("Tiruvannamalai Tamil Nadu", "Groundnut, Paddy, Black Gram"),
    ("Villupuram Tamil Nadu", "Groundnut, Black Gram, Paddy, Millet"),
    ("Tindivanam Tamil Nadu", "Groundnut, Black Gram, Sesame"),
    ("Panruti Tamil Nadu", "Cashew, Groundnut, Jackfruit/Pulses"),
    ("Cuddalore Tamil Nadu", "Groundnut, Paddy, Black Gram"),
    ("Thanjavur Tamil Nadu", "Cauvery Delta Paddy, Black Gram, Green Gram, Sesame"),
    ("Ooty Nilgiris Tamil Nadu", "Nilgiri Tea, Coffee, Black Pepper, Spices"),
    ("Coonoor Nilgiris Tamil Nadu", "Nilgiri Orthodox Tea, Coffee, Spices"),
    ("Valparai Tamil Nadu", "Tea, Coffee, Cardamom, Black Pepper"),
    ("Karur Tamil Nadu", "Dry Moringa Leaf, Sesame, Groundnut, Pulses"),
    ("Kumbakonam Tamil Nadu", "Paddy, Black Gram, Green Gram"),
    ("Tiruvarur Tamil Nadu", "Paddy, Black Gram, Green Gram, Cotton"),
    ("Mannargudi Tamil Nadu", "Paddy, Black Gram, Sesame"),
    ("Mayiladuthurai Tamil Nadu", "Paddy, Black Gram, Green Gram"),
    ("Madurai Tamil Nadu", "Paddy, Cotton, Chillies, Pulses"),
    ("Theni Tamil Nadu", "Maize, Cardamom, Spices, Cotton"),
    ("Virudhunagar Tamil Nadu", "Black Gram, Green Gram, Chillies, Cotton, Spices"),
    ("Kovilpatti Tamil Nadu", "Maize, Chillies, Black Gram, Cotton"),
    ("Tirunelveli Tamil Nadu", "Paddy, Black Gram, Green Gram, Chillies"),
    ("Puducherry India", "Paddy, Groundnut, Black Gram"),
]

SUPPLY_TEMPLATES = [
    "farmer producer organization in {loc}",
    "farmer producer company in {loc}",
    "fpo agriculture in {loc}",
    "primary agricultural cooperative society in {loc}",
    "pacs society in {loc}",
    "agricultural cooperative society in {loc}",
    "apmc market yard in {loc}",
    "agricultural market committee in {loc}",
    "commission agent mandi in {loc}",
    "grain commission agent in {loc}",
    "agriculture produce broker in {loc}",
    "groundnut merchant broker in {loc}",
    "groundnut decorticator in {loc}",
    "groundnut sheller in {loc}",
    "cotton commission agent in {loc}",
    "cotton ginning yard in {loc}",
    "chilli commission agent in {loc}",
    "maize trader wholesale in {loc}",
    "paddy procurement center in {loc}",
    "pulse broker dal trader in {loc}",
    "seed dealer agriculture in {loc}",
    "fertilizer dealer in {loc}",
    "pesticide seed shop in {loc}",
    "krishi seva kendra in {loc}",
    "agro center seeds in {loc}",
    "rythu kendra agriculture in {loc}",
    "weighbridge dharmakanta in {loc}",
    "agro produce collection center in {loc}",
]


def main():
    import pandas as pd

    queries = []
    seen = set()

    def add_q(q: str):
        q = " ".join(str(q).split()).strip()
        ql = q.lower()
        if q and ql not in seen:
            seen.add(ql)
            queries.append(q)

    # First prioritize direct Google Maps lookups for official 4-state SFAC registered FPOs
    sfac_csv = os.path.join(ROOT, "data", "supply", "ONSFC_Supply_Pack_1_SFAC_Official_FPOs_4State.csv")
    sfac_added = 0
    if os.path.exists(sfac_csv):
        sfac_df = pd.read_csv(sfac_csv, dtype=str).fillna("")
        for _, r in sfac_df.iterrows():
            fn = r.get("fpo_name", "").strip()
            dist = r.get("district", "").strip()
            st = r.get("state_region", "").strip()
            if fn:
                add_q(f"{fn} {dist} {st}")
                sfac_added += 1

    for loc, _ in CROP_BELTS:
        for tmpl in SUPPLY_TEMPLATES:
            add_q(tmpl.format(loc=loc))

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        for q in queries:
            f.write(q + "\n")

    print(
        f"✓ Generated {len(queries)} targeted 4-state Supply-Aggregator queries "
        f"({sfac_added} Official SFAC FPO lookups + {len(CROP_BELTS)} origin crop belts) -> {OUT_FILE}"
    )


if __name__ == "__main__":
    main()
