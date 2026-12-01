#!/usr/bin/env python3
"""
Builds batch8a_10k.txt & batch8b_10k.txt (~100 fresh non-overlapping queries at depth 4-5)
across rich un-tapped corridors & commercial buyer sectors so unique 10-digit Indian mobile
numbers surpass 10,000+.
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
    "batch7a_10k.txt",
    "batch7b_10k.txt",
    "batch7c_10k.txt",
    "batch7d_10k.txt",
]

BATCH8_CANDIDATES = [
    # --- Mega City Food / Snack / Mithai / Kirana / Hostel Pin-Zones (Bengaluru, Hyderabad, Chennai) ---
    "wholesale provision store supermarket in Jayanagar Bengaluru",
    "wholesale provision store supermarket in Rajajinagar Bengaluru",
    "wholesale provision store supermarket in Whitefield Bengaluru",
    "wholesale provision store supermarket in Electronic City Bengaluru",
    "wholesale provision store supermarket in Marathahalli Bengaluru",
    "bakery sweets cake factory in Yelahanka Peenya Bengaluru",
    "bakery sweets cake factory in Koramangala BTM Bengaluru",
    "pg hostel mess in Vijayanagar Basaveshwaranagar Bengaluru",
    "pg hostel mess in Banashankari JP Nagar Bengaluru",
    "pg hostel mess in Kalyana Nagar Banaswadi Bengaluru",
    "wholesale grocery supermarket in Madhapur Kondapur Hyderabad",
    "wholesale grocery supermarket in Kukatpally Miyapur Hyderabad",
    "wholesale grocery supermarket in Dilsukhnagar Vanasthalipuram Hyderabad",
    "wholesale grocery supermarket in Gachibowli Attapur Hyderabad",
    "sweets mithai bakery factory in Secunderabad Ameerpet Hyderabad",
    "sweets mithai bakery factory in Kukatpally LB Nagar Hyderabad",
    "hostel pg mess in Habsiguda Uppal Hyderabad",
    "hostel pg mess in Alwal Kompally Hyderabad",
    "wholesale grocery supermarket in Velachery Adyar Chennai",
    "wholesale grocery supermarket in Anna Nagar Mogappair Chennai",
    "wholesale grocery supermarket in T Nagar Mylapore Chennai",
    "wholesale grocery supermarket in Tambaram Chromepet Chennai",
    "sweets bakery snacks in Ambattur Avadi Chennai",
    "sweets bakery snacks in T Nagar Velachery Chennai",
    "pg hostel in Thiruvanmiyur Perungudi Chennai",
    "pg hostel in Nungambakkam Egmore Chennai",

    # --- Tier-2 AP, TS, KA, TN Cities: Supermarkets, Seed/Agri Traders, Bakeries & Hostels ---
    "bakery biscuit sweets in Kurnool Nandyal Andhra Pradesh",
    "bakery biscuit sweets in Kadapa Proddatur Andhra Pradesh",
    "bakery biscuit sweets in Nellore Gudur Andhra Pradesh",
    "bakery biscuit sweets in Tirupati Chittoor Andhra Pradesh",
    "bakery biscuit sweets in Anantapur Hindupur Dharmavaram",
    "bakery biscuit sweets in Ballari Hospet Raichur Karnataka",
    "bakery biscuit sweets in Tumakuru Chitradurga Davanagere",
    "bakery biscuit sweets in Salem Erode Tiruppur Tamil Nadu",
    "bakery biscuit sweets in Vellore Hosur Krishnagiri Tamil Nadu",
    "bakery biscuit sweets in Madurai Trichy Thanjavur Tamil Nadu",
    "hostel pg mess in Anantapur Kurnool Andhra Pradesh",
    "hostel pg mess in Kadapa Proddatur Andhra Pradesh",
    "hostel pg mess in Nellore Ongole Andhra Pradesh",
    "hostel pg mess in Ballari Raichur Tumakuru Karnataka",
    "hostel pg mess in Davanagere Hubballi Belagavi Karnataka",
    "hostel pg mess in Erode Namakkal Hosur Tamil Nadu",
    "supermarket wholesale store in Hosur Vellore Kanchipuram",
    "supermarket wholesale store in Salem Erode Coimbatore",
    "supermarket wholesale store in Madurai Trichy Thanjavur",
    "supermarket wholesale store in Mysuru Tumakuru Davanagere",
    "supermarket wholesale store in Hubballi Belagavi Kalaburagi",
    "supermarket wholesale store in Khammam Suryapet Nalgonda",
    "wholesale rice dal dealer in Tirupathi Chittoor Tiruttani",
    "wholesale rice dal dealer in Kolar Chikkaballapur Doddaballapur",
    "wholesale rice dal dealer in Mandya Maddur Ramanagara",
    "wholesale rice dal dealer in Bhadravathi Shivamogga Udupi",
    "wholesale rice dal dealer in Tadepalligudem Tanuku Palakollu",
    "wholesale rice dal dealer in Eluru Machilipatnam Amalapuram",
    "wholesale rice dal dealer in Vizianagaram Anakapalle Srikakulam",
    "wholesale rice dal dealer in Bodhan Armoor Nirmal Telangana",
    "wholesale rice dal dealer in Mancherial Peddapalli Karimnagar",
    "wholesale rice dal dealer in Sangareddy Zaheerabad Medak",
    "wholesale rice dal dealer in Nagercoil Marthandam Kanyakumari",
    "wholesale rice dal dealer in Karur Pudukkottai Ariyalur",
    "wholesale rice dal dealer in Chengalpattu Mahabalipuram Maraimalai Nagar",
    "catering function hall in Madanapalle Palamaner Chittoor",
    "catering function hall in Hindupur Kadiri Dharmavaram",
    "catering function hall in Nandyal Adoni Yemmiganur",
    "catering function hall in Tumakuru Chitradurga Kolar",
    "catering function hall in Mysuru Mandya Hassan",
    "catering function hall in Kanchipuram Chengalpattu Vellore",
    "catering function hall in Tiruchirappalli Thanjavur Kumbakonam",
    "catering function hall in Dindigul Karur Sivakasi",
    "poultry farm dairy cattle feed in Villupuram Cuddalore Kallakurichi",
    "poultry farm dairy cattle feed in Tiruvannamalai Vellore Ranipet",
    "poultry farm dairy cattle feed in Thanjavur Trichy Pudukkottai",
    "poultry farm dairy cattle feed in Madurai Dindigul Theni",
    "poultry farm dairy cattle feed in Hassan Shivamogga Mandya",
    "poultry farm dairy cattle feed in Belagavi Vijayapura Bagalkot",
    "poultry farm dairy cattle feed in Nizamabad Adilabad Peddapalli",
    "poultry farm dairy cattle feed in Khammam Kothagudem Suryapet",
    "poultry farm dairy cattle feed in Vizianagaram Srikakulam Visakhapatnam",
    "poultry farm dairy cattle feed in Kakinada Rajahmundry Amalapuram",
    "spice masala chilli powder mill in Guntur Vijayawada Rajahmundry",
    "spice masala chilli powder mill in Tirunelveli Trichy Virudhunagar",
    "spice masala chilli powder mill in Davanagere Hubballi Mysuru",
    "spice masala chilli powder mill in Warangal Nizamabad Khammam",
    "oil mill groundnut sesame gingelly in Erode Kangeyam Tiruppur",
    "oil mill groundnut sesame gingelly in Madurai Virudhunagar Sivakasi",
    "oil mill groundnut sesame gingelly in Trichy Thanjavur Pudukkottai",
    "oil mill groundnut sesame gingelly in Mysuru Chamarajanagar Mandya",
    "oil mill groundnut sesame gingelly in Belagavi Bagalkot Vijayapura",
    "atta flour chakki besan mill in Mysuru Hubballi Belagavi",
    "atta flour chakki besan mill in Coimbatore Madurai Trichy",
    "atta flour chakki besan mill in Vijayawada Visakhapatnam Tirupati",
    "atta flour chakki besan mill in Warangal Karimnagar Nizamabad",
    "cold storage warehouse agro godown in Davanagere Raichur Ballari",
    "cold storage warehouse agro godown in Coimbatore Erode Madurai",
    "cold storage warehouse agro godown in Rajahmundry Kakinada Visakhapatnam",
    "cold storage warehouse agro godown in Nizamabad Warangal Khammam",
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
    for q in BATCH8_CANDIDATES:
        ql = q.strip().lower()
        if ql and ql not in seen:
            seen.add(ql)
            fresh.append(q.strip())

    mid = len(fresh) // 2
    p8a = os.path.join(DATA_DIR, "batch8a_10k.txt")
    p8b = os.path.join(DATA_DIR, "batch8b_10k.txt")
    open(p8a, "w", encoding="utf-8").write("\n".join(fresh[:mid]) + "\n")
    open(p8b, "w", encoding="utf-8").write("\n".join(fresh[mid:]) + "\n")
    print(f"✓ batch8a_10k.txt: {mid} queries | batch8b_10k.txt: {len(fresh)-mid} queries (total {len(fresh)})")


if __name__ == "__main__":
    main()
