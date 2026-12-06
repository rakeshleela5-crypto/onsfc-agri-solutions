#!/usr/bin/env python3
"""
ONSFC Agri Solutions - 50,000+ Verified B2B Buyer Master Query Matrix Generator
Generates a comprehensive city x sector x sub-zone South India search grid
covering ~1,500+ non-overlapping deep queries across Andhra Pradesh, Telangana,
Karnataka & Tamil Nadu (deduped against all prior runs) targeting 50,000+ live
Google Maps phone/mobile/email verified dry-commodity buyers.
"""

import os

DATA_DIR = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions\data"
OUT_FILE = os.path.join(DATA_DIR, "master_50k_south_india_queries.txt")

PRIOR_FILES = [
    "5000_ground_buyers_live_scrape_queries.txt",
    "priority_batch1_live_queries.txt",
    "batch3_feeder_deep_queries.txt",
    "batch4_clean5k_queries.txt",
    "batch5a_mobile_boost.txt",
    "batch5b_mobile_boost.txt",
    "batch6_cross5k_mobiles.txt",
    "batch7a_10k.txt",
    "batch7b_10k.txt",
    "batch7c_10k.txt",
    "batch7d_10k.txt",
    "batch8a_10k.txt",
    "batch8b_10k.txt",
    "batch9_rayalaseema_cross10k.txt",
    "batch10_metro_cross10k.txt",
]

LOCATIONS = [
    # Andhra Pradesh (Rayalaseema + Coastal + North AP)
    "Anantapur Andhra Pradesh", "Gooty Andhra Pradesh", "Guntakal Andhra Pradesh",
    "Tadipatri Andhra Pradesh", "Dharmavaram Andhra Pradesh", "Kadiri Andhra Pradesh",
    "Hindupur Andhra Pradesh", "Penukonda Andhra Pradesh", "Rayadurgam Andhra Pradesh",
    "Kalyandurg Andhra Pradesh", "Uravakonda Andhra Pradesh", "Madakasira Andhra Pradesh",
    "Kurnool Andhra Pradesh", "Nandyal Andhra Pradesh", "Adoni Andhra Pradesh",
    "Yemmiganur Andhra Pradesh", "Dhone Andhra Pradesh", "Allagadda Andhra Pradesh",
    "Banaganapalle Andhra Pradesh", "Koilkuntla Andhra Pradesh", "Nandikotkur Andhra Pradesh",
    "Kadapa Andhra Pradesh", "Proddatur Andhra Pradesh", "Pulivendula Andhra Pradesh",
    "Jammalamadugu Andhra Pradesh", "Mydukur Andhra Pradesh", "Rayachoty Andhra Pradesh",
    "Rajampet Andhra Pradesh", "Badvel Andhra Pradesh",
    "Tirupati Andhra Pradesh", "Chittoor Andhra Pradesh", "Madanapalle Andhra Pradesh",
    "Palamaner Andhra Pradesh", "Srikalahasti Andhra Pradesh", "Puttur Andhra Pradesh",
    "Nellore Andhra Pradesh", "Gudur Andhra Pradesh", "Kavali Andhra Pradesh",
    "Sullurpeta Andhra Pradesh", "Ongole Andhra Pradesh", "Chirala Andhra Pradesh",
    "Markapur Andhra Pradesh", "Guntur Andhra Pradesh", "Tenali Andhra Pradesh",
    "Narasaraopet Andhra Pradesh", "Vijayawada Andhra Pradesh", "Machilipatnam Andhra Pradesh",
    "Gudivada Andhra Pradesh", "Eluru Andhra Pradesh", "Bhimavaram Andhra Pradesh",
    "Tadepalligudem Andhra Pradesh", "Tanuku Andhra Pradesh", "Rajahmundry Andhra Pradesh",
    "Kakinada Andhra Pradesh", "Amalapuram Andhra Pradesh", "Visakhapatnam Andhra Pradesh",
    "Anakapalle Andhra Pradesh", "Vizianagaram Andhra Pradesh", "Srikakulam Andhra Pradesh",

    # Telangana (Hyderabad Hubs + All Key Districts)
    "Begum Bazaar Hyderabad", "Kukatpally Hyderabad", "Madhapur Hyderabad",
    "Ameerpet Hyderabad", "Dilsukhnagar Hyderabad", "LB Nagar Hyderabad",
    "Secunderabad Telangana", "Uppal Hyderabad", "Jeedimetla Hyderabad",
    "Medchal Telangana", "Shadnagar Telangana", "Shamshabad Telangana",
    "Sangareddy Telangana", "Patancheru Telangana", "Mahbubnagar Telangana",
    "Jadcherla Telangana", "Wanaparthy Telangana", "Gadwal Telangana",
    "Nalgonda Telangana", "Suryapet Telangana", "Miryalaguda Telangana",
    "Kodad Telangana", "Khammam Telangana", "Warangal Telangana",
    "Karimnagar Telangana", "Siddipet Telangana", "Nizamabad Telangana",
    "Kamareddy Telangana", "Adilabad Telangana", "Nirmal Telangana",
    "Mancherial Telangana", "Tandur Telangana",

    # Karnataka (Bengaluru Zones + Tungabhadra/North/Central/South KA)
    "Yeshwanthpur Bengaluru", "Peenya Bengaluru", "Electronic City Bengaluru",
    "Whitefield Bengaluru", "Koramangala Bengaluru", "Jayanagar Bengaluru",
    "Yelahanka Bengaluru", "KR Puram Bengaluru", "Bommasandra Bengaluru",
    "Hoskote Karnataka", "Devanahalli Karnataka", "Doddaballapur Karnataka",
    "Nelamangala Karnataka", "Tumakuru Karnataka", "Sira Karnataka",
    "Chitradurga Karnataka", "Hiriyur Karnataka", "Challakere Karnataka",
    "Davanagere Karnataka", "Harihar Karnataka", "Ballari Karnataka",
    "Hospet Karnataka", "Siruguppa Karnataka", "Gangavathi Karnataka",
    "Sindhanur Karnataka", "Koppal Karnataka", "Raichur Karnataka",
    "Kalaburagi Karnataka", "Yadgir Karnataka", "Bidar Karnataka",
    "Vijayapura Karnataka", "Bagalkot Karnataka", "Belagavi Karnataka",
    "Hubballi Karnataka", "Dharwad Karnataka", "Haveri Karnataka",
    "Shivamogga Karnataka", "Hassan Karnataka", "Mandya Karnataka",
    "Mysuru Karnataka", "Kolar Karnataka", "Chikkaballapur Karnataka",
    "Ramanagara Karnataka", "Udupi Karnataka", "Mangaluru Karnataka",

    # Tamil Nadu (Chennai Zones + Egg/Broiler/Textile/Rice Capitals)
    "Koyambedu Chennai", "George Town Chennai", "Ambattur Chennai",
    "Velachery Chennai", "Tambaram Chennai", "T Nagar Chennai",
    "Anna Nagar Chennai", "OMR Sholinganallur Chennai", "Red Hills Chennai",
    "Sriperumbudur Tamil Nadu", "Kanchipuram Tamil Nadu", "Tiruvallur Tamil Nadu",
    "Chengalpattu Tamil Nadu", "Hosur Tamil Nadu", "Krishnagiri Tamil Nadu",
    "Dharmapuri Tamil Nadu", "Vellore Tamil Nadu", "Ranipet Tamil Nadu",
    "Ambur Tamil Nadu", "Tiruvannamalai Tamil Nadu", "Villupuram Tamil Nadu",
    "Cuddalore Tamil Nadu", "Salem Tamil Nadu", "Attur Tamil Nadu",
    "Namakkal Tamil Nadu", "Rasipuram Tamil Nadu", "Tiruchengode Tamil Nadu",
    "Erode Tamil Nadu", "Perundurai Tamil Nadu", "Gobichettipalayam Tamil Nadu",
    "Tiruppur Tamil Nadu", "Palladam Tamil Nadu", "Coimbatore Tamil Nadu",
    "Pollachi Tamil Nadu", "Udumalpet Tamil Nadu", "Karur Tamil Nadu",
    "Dindigul Tamil Nadu", "Madurai Tamil Nadu", "Theni Tamil Nadu",
    "Virudhunagar Tamil Nadu", "Sivakasi Tamil Nadu", "Kovilpatti Tamil Nadu",
    "Tiruchirappalli Tamil Nadu", "Thanjavur Tamil Nadu", "Kumbakonam Tamil Nadu",
    "Tirunelveli Tamil Nadu", "Thoothukudi Tamil Nadu", "Nagercoil Tamil Nadu",
    "Pondicherry India",
]

SECTOR_TEMPLATES = [
    "wholesale rice grain pulses dealer in {loc}",
    "kirana supermarket wholesale grocery in {loc}",
    "rice mill dal mill flour mill in {loc}",
    "groundnut oil mill cold pressed oil in {loc}",
    "bakery biscuit sweets namkeen factory in {loc}",
    "spice masala chilli turmeric trader in {loc}",
    "hostel pg mess boarding school in {loc}",
    "kalyana mandapam catering service in {loc}",
    "poultry farm hatchery poultry feed in {loc}",
    "cattle feed dairy farm animal feed in {loc}",
    "agricultural seed warehouse cold storage in {loc}",
    "brick kiln biomass briquette boiler fuel in {loc}",
]


def main():
    seen = set()
    for fn in PRIOR_FILES:
        p = os.path.join(DATA_DIR, fn)
        if os.path.exists(p):
            for line in open(p, encoding="utf-8"):
                s = line.strip().lower()
                if s:
                    seen.add(s)

    fresh = []
    for loc in LOCATIONS:
        for tmpl in SECTOR_TEMPLATES:
            q = tmpl.format(loc=loc).strip()
            if q.lower() not in seen:
                seen.add(q.lower())
                fresh.append(q)

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(fresh) + "\n")
    print(f"✓ Generated {len(fresh)} unique South India 50k+ expansion queries across {len(LOCATIONS)} hubs -> {OUT_FILE}")


if __name__ == "__main__":
    main()
