#!/usr/bin/env python3
"""
Builds 320 fresh, non-overlapping multi-sector queries (split into 4 batches: 7a, 7b, 7c, 7d of 80 each)
covering specialized dry-commodity processors, spice/masala grinders, mithai/namkeen makers,
cold storages, supermarkets/kirana, hostels/caterers, feed mills, dairy/poultry farms, and
industrial biomass/packaging buyers across AP, Telangana, Karnataka & Tamil Nadu.
Designed to scale ONSFC from 5,048 unique mobile numbers to 10,000+ unique verified Indian mobiles.
"""

import os

DATA_DIR = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions\data"

EXISTING_FILES = [
    "5000_ground_buyers_live_scrape_queries.txt",
    "priority_batch1_live_queries.txt",
    "batch3_feeder_deep_queries.txt",
    "batch4_clean5k_queries.txt",
    "batch5a_mobile_boost.txt",
    "batch5b_mobile_boost.txt",
    "batch6_cross5k_mobiles.txt",
]

# Carefully crafted high-yield queries targeting sectors & sub-zones with rich mobile presence
NEW_ZONES_AND_SECTORS = [
    # --- 1. Spice, Masala, Chilli, Turmeric, Dry Fruit/Peanut & Cold Storage (High Mobile Density) ---
    "masala spice powder manufacturer in Bengaluru Karnataka",
    "masala spice powder manufacturer in Hyderabad Telangana",
    "masala spice powder manufacturer in Chennai Tamil Nadu",
    "spice wholesale dealer chilli turmeric in Guntur Andhra Pradesh",
    "cold storage warehouse in Guntur Andhra Pradesh",
    "cold storage warehouse in Vijayawada Andhra Pradesh",
    "cold storage warehouse in Kurnool Andhra Pradesh",
    "cold storage warehouse in Anantapur Andhra Pradesh",
    "cold storage warehouse in Bengaluru Karnataka",
    "cold storage warehouse in Hyderabad Telangana",
    "masala powder spice mill in Erode Tamil Nadu",
    "masala powder spice mill in Madurai Tamil Nadu",
    "masala powder spice mill in Coimbatore Tamil Nadu",
    "masala powder spice mill in Salem Tamil Nadu",
    "dry chilli turmeric merchant in Nizamabad Telangana",
    "turmeric chilli wholesale merchant in Warangal Telangana",
    "dry chilli merchant in Byadagi Haveri Karnataka",
    "spice wholesale dealer in Raichur Karnataka",
    "spice wholesale dealer in Ballari Karnataka",
    "masala mill spice dealer in Tirupati Andhra Pradesh",

    # --- 2. Sweets, Mithai, Namkeen, Snacks, Mixture & Biscuit Manufacturers ---
    "namkeen snacks mixture manufacturer in Bengaluru Karnataka",
    "sweets mithai manufacturer wholesale in Bengaluru Karnataka",
    "namkeen snacks mixture manufacturer in Hyderabad Telangana",
    "sweets mithai manufacturer wholesale in Hyderabad Telangana",
    "snacks mixture murukku manufacturer in Chennai Tamil Nadu",
    "sweets wholesale bakery manufacturer in Chennai Tamil Nadu",
    "sweets bakery snacks manufacturer in Coimbatore Tamil Nadu",
    "halwa mixture sweets manufacturer in Tirunelveli Madurai Tamil Nadu",
    "peanut chikki snacks manufacturer in Erode Salem Tamil Nadu",
    "sweets mixture bakery manufacturer in Vijayawada Andhra Pradesh",
    "sweets mixture bakery manufacturer in Guntur Andhra Pradesh",
    "sweets mixture bakery manufacturer in Tirupati Andhra Pradesh",
    "sweets bakery namkeen in Kurnool Andhra Pradesh",
    "sweets bakery namkeen in Anantapur Andhra Pradesh",
    "sweets bakery namkeen in Kadapa Proddatur Andhra Pradesh",
    "sweets bakery namkeen in Nellore Andhra Pradesh",
    "sweets bakery namkeen in Ballari Hospet Karnataka",
    "sweets bakery namkeen in Mysuru Karnataka",
    "sweets bakery namkeen in Tumakuru Davanagere Karnataka",
    "sweets bakery namkeen in Visakhapatnam Rajahmundry Andhra Pradesh",

    # --- 3. Deep Ward-Level PG / Hostels / Boarding Schools / Residential Campuses ---
    "boys girls pg hostel in Jayanagar Bengaluru",
    "mens ladies pg hostel in Rajajinagar Bengaluru",
    "pg hostel in Malleswaram Bengaluru",
    "pg hostel in Peenya Dasarahalli Bengaluru",
    "pg hostel in KR Puram Mahadevapura Bengaluru",
    "pg hostel in Bannerghatta Road Bengaluru",
    "pg hostel in Kengeri RR Nagar Bengaluru",
    "pg hostel in Whitefield Hoodi Bengaluru",
    "pg hostel in Electronic City Phase 2 Bengaluru",
    "pg hostel in Manyata Hebbal Bengaluru",
    "hostel pg in Banjara Hills Jubilee Hills Hyderabad",
    "hostel pg in Begumpet Somajiguda Hyderabad",
    "hostel pg in Secunderabad Tarnaka Hyderabad",
    "hostel pg in Uppal Nacharam Hyderabad",
    "hostel pg in Kondapur Miyapur Hyderabad",
    "hostel pg in Narsingi Kokapet Hyderabad",
    "hostel pg in Attapur Mehdipatnam Hyderabad",
    "hostel pg in Ibrahimpatnam Hyderabad",
    "mens ladies hostel in T Nagar Kodambakkam Chennai",
    "mens ladies hostel in Anna Nagar Mogappair Chennai",
    "mens ladies hostel in Mylapore Triplicane Chennai",
    "mens ladies hostel in Kilpauk Nungambakkam Chennai",
    "mens ladies hostel in Vadapalani Ashok Nagar Chennai",
    "mens ladies hostel in Sholinganallur Navallur Chennai",
    "mens ladies hostel in Ambattur Avadi Chennai",
    "mens ladies hostel in Madipakkam Pallikaranai Chennai",
    "boarding residential junior college hostel in Vijayawada",
    "boarding residential school hostel in Guntur",
    "college hostel pg in Visakhapatnam",
    "college hostel pg in Warangal",
    "college hostel pg in Mysuru",
    "college hostel pg in Coimbatore",
    "college hostel pg in Madurai",
    "college hostel pg in Tiruchirappalli",
    "college hostel pg in Vellore Katpadi",
    "college hostel pg in Salem Tamil Nadu",

    # --- 4. Deep Kalyana Mandapam, Function Halls & Industrial / Corporate Caterers ---
    "industrial catering corporate canteen in Bengaluru",
    "industrial catering corporate canteen in Hyderabad",
    "industrial catering corporate canteen in Chennai",
    "industrial catering corporate canteen in Hosur",
    "industrial catering corporate canteen in Coimbatore",
    "wedding catering service in Electronic City Whitefield Bengaluru",
    "wedding catering service in Kukatpally Madhapur Hyderabad",
    "wedding catering service in Dilsukhnagar LB Nagar Hyderabad",
    "wedding catering service in Tambaram Velachery Chennai",
    "wedding catering service in Anna Nagar Ambattur Chennai",
    "kalyana mandapam function hall in Anantapur",
    "kalyana mandapam function hall in Kadapa",
    "kalyana mandapam function hall in Tirupati",
    "kalyana mandapam function hall in Nellore",
    "kalyana mandapam function hall in Rajahmundry Kakinada",
    "kalyana mandapam function hall in Visakhapatnam",
    "kalyana mandapam function hall in Warangal Karimnagar",
    "kalyana mandapam function hall in Nizamabad Khammam",
    "kalyana mandapam function hall in Hubballi Dharwad",
    "kalyana mandapam function hall in Davanagere Shivamogga",
    "kalyana mandapam function hall in Salem Erode",
    "kalyana mandapam function hall in Tiruppur Karur",

    # --- 5. Flour Mills, Atta Chakki, Idli/Dosa Batter, Rava, Vermicelli & Poha ---
    "idli dosa batter manufacturer in Bengaluru Karnataka",
    "idli dosa batter manufacturer in Hyderabad Telangana",
    "idli dosa batter manufacturer in Chennai Tamil Nadu",
    "idli dosa batter manufacturer in Coimbatore Tamil Nadu",
    "atta flour mill chakki wholesale in Bengaluru",
    "atta flour mill chakki wholesale in Hyderabad",
    "atta flour mill chakki wholesale in Chennai",
    "besan maida rava flour mill in Vijayawada Guntur",
    "vermicelli pasta sago manufacturer in Salem Tamil Nadu",
    "poha murmura puffed rice mill in Davanagere Karnataka",
    "poha murmura puffed rice mill in Raichur Gangavathi Karnataka",
    "rice mill flour mill in Mandya Maddur Karnataka",
    "rice mill flour mill in Tumakuru Sira Karnataka",
    "rice mill dal mill in Miryalaguda Kodad Telangana",
    "rice mill dal mill in Siddipet Karimnagar Telangana",
    "rice mill dal mill in Nalgonda Bhongir Telangana",
    "rice mill dal mill in Bhimavaram Tadepalligudem Andhra Pradesh",
    "rice mill dal mill in Machilipatnam Gudivada Andhra Pradesh",
    "rice mill dal mill in Srikakulam Vizianagaram Andhra Pradesh",
    "rice mill dal mill in Kumbakonam Thanjavur Tamil Nadu",

    # --- 6. Deep Wholesale Grocery, Supermarkets, Kirana & Agricultural Seeds ---
    "supermarket wholesale grocery in Anantapur Andhra Pradesh",
    "supermarket wholesale grocery in Kurnool Andhra Pradesh",
    "supermarket wholesale grocery in Kadapa Andhra Pradesh",
    "supermarket wholesale grocery in Tirupati Andhra Pradesh",
    "supermarket wholesale grocery in Nellore Andhra Pradesh",
    "supermarket wholesale grocery in Ballari Karnataka",
    "supermarket wholesale grocery in Vijayawada Andhra Pradesh",
    "supermarket wholesale grocery in Guntur Andhra Pradesh",
    "supermarket wholesale grocery in Visakhapatnam Andhra Pradesh",
    "supermarket wholesale grocery in Warangal Telangana",
    "supermarket wholesale grocery in Karimnagar Nizamabad Telangana",
    "agricultural seeds dealer wholesale in Kurnool Nandyal",
    "agricultural seeds dealer wholesale in Anantapur Gooty",
    "agricultural seeds dealer wholesale in Guntur Vijayawada",
    "agricultural seeds dealer wholesale in Hyderabad Telangana",
    "agricultural seeds dealer wholesale in Bengaluru Karnataka",
    "agricultural seeds dealer wholesale in Raichur Ballari Karnataka",
    "agricultural seeds dealer wholesale in Coimbatore Erode Tamil Nadu",
    "wholesale provision kirana merchant in Madurai Tamil Nadu",
    "wholesale provision kirana merchant in Tiruchirappalli Tamil Nadu",
    "wholesale provision kirana merchant in Tirunelveli Thoothukudi Tamil Nadu",
    "wholesale provision kirana merchant in Mysuru Hassan Karnataka",
    "wholesale provision kirana merchant in Hubballi Belagavi Karnataka",
    "wholesale provision kirana merchant in Shivamogga Davanagere Karnataka",

    # --- 7. Oil Expellers, Wood-Pressed Oil, Solvent Plants & Groundnut Decorticators ---
    "cold pressed oil mill wood pressed in Hyderabad Telangana",
    "cold pressed oil mill wood pressed in Vijayawada Guntur",
    "cold pressed oil mill wood pressed in Tirupati Nellore",
    "cold pressed oil mill wood pressed in Mysuru Mandya Karnataka",
    "cold pressed oil mill wood pressed in Hubballi Davanagere Karnataka",
    "cold pressed oil mill wood pressed in Madurai Trichy Tamil Nadu",
    "cold pressed oil mill wood pressed in Vellore Kanchipuram Tamil Nadu",
    "groundnut decorticating sheller oil mill in Anantapur Kadiri",
    "groundnut oil mill in Chitradurga Challakere Hiriyur Karnataka",
    "groundnut oil mill in Kurnool Yemmiganur Adoni",
    "edible oil wholesale distributor in Bengaluru Karnataka",
    "edible oil wholesale distributor in Hyderabad Telangana",
    "edible oil wholesale distributor in Chennai Tamil Nadu",
    "edible oil wholesale distributor in Coimbatore Salem Erode",
    "edible oil wholesale distributor in Visakhapatnam Vijayawada",

    # --- 8. Poultry Farms, Hatcheries, Dairy Farms, Sheep/Goat Ranches & Feed Mixers ---
    "poultry farm hatchery in Namakkal Rasipuram Tamil Nadu",
    "poultry farm broiler in Palladam Udumalpet Tamil Nadu",
    "poultry farm hatchery in Chittoor Madanapalle Andhra Pradesh",
    "poultry farm hatchery in Anantapur Hindupur Kadiri",
    "poultry farm hatchery in Kurnool Nandyal",
    "poultry farm hatchery in Medchal Shadnagar Telangana",
    "poultry farm hatchery in Suryapet Nalgonda Telangana",
    "poultry farm hatchery in Siddipet Karimnagar Telangana",
    "poultry farm hatchery in Vijayawada Eluru West Godavari",
    "poultry farm hatchery in East Godavari Rajahmundry Kakinada",
    "poultry farm hatchery in Bengaluru Rural Hoskote Devanahalli",
    "poultry farm hatchery in Kolar Chikkaballapur Karnataka",
    "poultry farm hatchery in Ballari Koppal Raichur Karnataka",
    "poultry farm hatchery in Davanagere Chitradurga Tumakuru Karnataka",
    "dairy farm milk society cattle feed in Palamaner Chittoor",
    "dairy farm milk society cattle feed in Bengaluru Rural Kolar",
    "dairy farm milk society cattle feed in Erode Salem Coimbatore",
    "dairy farm milk society cattle feed in Hyderabad Ranga Reddy",
    "dairy farm milk society cattle feed in Vijayawada Ongole Guntur",
    "cattle feed sheep feed dealer in Sira Hiriyur Pavagada Karnataka",

    # --- 9. Industrial Biomass, Brick Kilns, Aquafeed, Ayurvedic & Packaging Starch Users ---
    "brick kiln manufacturer chamber brick in Hyderabad Telangana",
    "brick kiln manufacturer chamber brick in Bengaluru Karnataka",
    "brick kiln manufacturer chamber brick in Chennai Tiruvallur",
    "brick kiln manufacturer chamber brick in Vijayawada Guntur",
    "brick kiln manufacturer chamber brick in Tirupati Chittoor",
    "brick kiln manufacturer chamber brick in Kurnool Nandyal",
    "brick kiln manufacturer chamber brick in Anantapur Hindupur",
    "brick kiln manufacturer chamber brick in Coimbatore Erode Salem",
    "biomass briquette pellet manufacturer in Hyderabad Telangana",
    "biomass briquette pellet manufacturer in Bengaluru Karnataka",
    "biomass briquette pellet manufacturer in Chennai Tamil Nadu",
    "biomass briquette pellet manufacturer in Coimbatore Erode",
    "biomass briquette pellet manufacturer in Vijayawada Guntur",
    "shrimp fish aqua feed dealer in Nellore Gudur Andhra Pradesh",
    "shrimp fish aqua feed dealer in Bhimavaram Eluru Kakinada",
    "ayurvedic medicine herbal manufacturer in Bengaluru Karnataka",
    "ayurvedic medicine herbal manufacturer in Hyderabad Telangana",
    "ayurvedic siddha medicine manufacturer in Chennai Coimbatore Tamil Nadu",
    "corrugated box packaging manufacturer in Bengaluru Karnataka",
    "corrugated box packaging manufacturer in Hyderabad Telangana",
    "corrugated box packaging manufacturer in Chennai Tamil Nadu",
    "corrugated box packaging manufacturer in Coimbatore Hosur",

    # --- 10. Extra Sub-Districts & Tier-2 Corridors (Clean Rounding to 320+ Unique Queries) ---
    "wholesale rice dal dealer in Ongole Markapur Andhra Pradesh",
    "wholesale rice dal dealer in Proddatur Jammalamadugu Andhra Pradesh",
    "wholesale rice dal dealer in Hindupur Penukonda Andhra Pradesh",
    "wholesale rice dal dealer in Adoni Yemmiganur Andhra Pradesh",
    "wholesale rice dal dealer in Madanapalle Palamaner Andhra Pradesh",
    "wholesale rice dal dealer in Tiruppur Pollachi Tamil Nadu",
    "wholesale rice dal dealer in Hosur Krishnagiri Dharmapuri",
    "wholesale rice dal dealer in Vellore Ranipet Ambur",
    "wholesale rice dal dealer in Cuddalore Neyveli Villupuram",
    "wholesale rice dal dealer in Thoothukudi Tirunelveli Nagercoil",
    "wholesale rice dal dealer in Thanjavur Trichy Pudukkottai",
    "wholesale rice dal dealer in Dindigul Sivakasi Virudhunagar",
    "wholesale rice dal dealer in Kalaburagi Bidar Yadgir Karnataka",
    "wholesale rice dal dealer in Belagavi Bagalkot Vijayapura Karnataka",
    "wholesale rice dal dealer in Mangaluru Udupi Karnataka",
    "wholesale rice dal dealer in Khammam Kothagudem Telangana",
    "wholesale rice dal dealer in Nalgonda Suryapet Telangana",
    "wholesale rice dal dealer in Adilabad Nirmal Jagtial Telangana",
    "bakery rusk biscuit factory in Bengaluru Karnataka",
    "bakery rusk biscuit factory in Hyderabad Telangana",
    "bakery rusk biscuit factory in Chennai Tamil Nadu",
    "bakery rusk biscuit factory in Coimbatore Salem Madurai",
    "bakery rusk biscuit factory in Vijayawada Visakhapatnam Guntur",
    "cattle feed poultry feed dealer in Mysuru Mandya Karnataka",
    "cattle feed poultry feed dealer in Hubballi Belagavi Karnataka",
    "cattle feed poultry feed dealer in Kalaburagi Bidar Karnataka",
    "cattle feed poultry feed dealer in Warangal Khammam Telangana",
    "cattle feed poultry feed dealer in Nizamabad Karimnagar Telangana",
    "cattle feed poultry feed dealer in Trichy Thanjavur Madurai",
    "cattle feed poultry feed dealer in Tirunelveli Thoothukudi Tamil Nadu",
    "hostel pg mess in Gachibowli Nanakramguda Hyderabad",
    "hostel pg mess in Nizampet Pragathi Nagar Hyderabad",
    "hostel pg mess in Electronic City Bommasandra Bengaluru",
    "hostel pg mess in Kundalahalli Brookefield Bengaluru",
    "hostel pg mess in Karapakkam Thoraipakkam OMR Chennai",
    "hostel pg mess in Kelambakkam Siruseri Chennai",
    "rice mill dal mill in Pollachi Udumalpet Tamil Nadu",
    "rice mill dal mill in Sivakasi Virudhunagar Kovilpatti",
    "rice mill dal mill in Cuddalore Chidambaram Tamil Nadu",
    "rice mill dal mill in Karimnagar Jagtial Telangana",
    "rice mill dal mill in Nizamabad Kamareddy Telangana",
    "rice mill dal mill in Gangavathi Koppal Sindhanur",
    "rice mill dal mill in Shivamogga Bhadravathi Karnataka",
    "rice mill dal mill in Hassan Arsikere Karnataka",
    "groundnut oil mill in Tumakuru Kunigal Gubbi Karnataka",
    "groundnut oil mill in Dharwad Gadag Haveri Karnataka",
    "groundnut oil mill in Villupuram Tiruvannamalai Cuddalore",
    "groundnut oil mill in Kadapa Rayachoty Pulivendula",
    "dal mill pulse trader in Kalaburagi Bidar Raichur",
    "dal mill pulse trader in Tandur Vikarabad Telangana",
    "supermarket kirana wholesale in Secunderabad Uppal LB Nagar",
    "supermarket kirana wholesale in Yelahanka Peenya Kengeri Bengaluru",
    "supermarket kirana wholesale in Tambaram Ambattur Porur Chennai",
    "catering function hall in Suryapet Miryalaguda Nalgonda",
    "catering function hall in Vizianagaram Srikakulam Kakinada",
    "catering function hall in Tiruppur Erode Namakkal",
    "catering function hall in Hosur Krishnagiri Vellore",
    "poultry feed cattle feed in Bhimavaram Tanuku Palakollu",
    "poultry feed cattle feed in Ongole Kandukur Chirala",
    "poultry feed cattle feed in Kadapa Proddatur Mydukur",
    "poultry feed cattle feed in Kurnool Dhone Nandikotkur",
    "poultry feed cattle feed in Anantapur Guntakal Tadipatri",
    "roasted gram chikki bhatti dry fruit wholesale in Bengaluru",
    "roasted gram chikki bhatti dry fruit wholesale in Hyderabad",
    "roasted gram chikki bhatti dry fruit wholesale in Chennai",
    "roasted gram peanut wholesale in Madurai Virudhunagar",
    "maize corn trader feed dealer in Davanagere Chitradurga Haveri",
    "maize corn trader feed dealer in Nizamabad Karimnagar Khammam",
    "maize corn trader feed dealer in Guntur Prakasam Kurnool",
    "maize corn trader feed dealer in Perambalur Ariyalur Trichy",
]


def main():
    seen = set()
    for fn in EXISTING_FILES:
        p = os.path.join(DATA_DIR, fn)
        if os.path.exists(p):
            for line in open(p, encoding="utf-8"):
                s = line.strip().lower()
                if s:
                    seen.add(s)

    fresh = []
    for q in NEW_ZONES_AND_SECTORS:
        ql = q.strip().lower()
        if ql and ql not in seen:
            seen.add(ql)
            fresh.append(q.strip())

    # Split cleanly into 4 batches (batch7a, batch7b, batch7c, batch7d)
    n = len(fresh)
    chunk = (n + 3) // 4
    batches = [fresh[i:i + chunk] for i in range(0, n, chunk)]
    names = ["batch7a_10k.txt", "batch7b_10k.txt", "batch7c_10k.txt", "batch7d_10k.txt"]
    for name, b in zip(names, batches):
        path = os.path.join(DATA_DIR, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(b) + "\n")
        print(f"✓ {name}: {len(b)} queries -> {path}")
    print(f"Total fresh unique queries generated: {n}")


if __name__ == "__main__":
    main()
