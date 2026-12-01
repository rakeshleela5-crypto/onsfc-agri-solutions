#!/usr/bin/env python3
"""
Generates 150 high-mobile-density queries (split into batch5a: 75, batch5b: 75)
targeting specific metro sub-zones, rice belts, poultry/cattle feed corridors, and PG/caterer clusters
to push unique verified Indian mobile numbers past 5,000+.
"""

import os

DATA_DIR = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions\data"

QUERIES_150 = [
    # --- Bengaluru Mega Sub-Zones (High Mobile Density) ---
    "wholesale rice dealer in Yeshwanthpur Bengaluru",
    "wholesale dal grain merchant in Kalasipalyam Bengaluru",
    "mens hostel pg mess in Koramangala Bengaluru",
    "mens ladies pg hostel in BTM Layout Bengaluru",
    "pg hostel mess in Marathahalli Bengaluru",
    "pg hostel in HSR Layout Bengaluru",
    "pg hostel mess in Yelahanka Bengaluru",
    "catering service kalyana mantapa in Jayanagar Bengaluru",
    "wedding catering service in Rajajinagar Bengaluru",
    "catering service in Malleswaram Bengaluru",
    "cold pressed groundnut oil mill in Bengaluru",
    "flour mill besan dal mill in Peenya Bengaluru",
    "bakery biscuit manufacturer in Kengeri Bengaluru",
    "poultry feed cattle feed dealer in Yelahanka Bengaluru",
    "poultry feed cattle feed in Nelamangala Karnataka",
    "rice mill cattle feed in Doddaballapur Karnataka",
    "poultry feed cattle feed in Devanahalli Karnataka",
    "wholesale grain rice in Ramanagara Karnataka",
    "cattle feed poultry feed in Kanakapura Karnataka",
    "wholesale rice dal dealer in Tumakuru Road Bengaluru",

    # --- Hyderabad Mega Sub-Zones (High Mobile Density) ---
    "wholesale rice merchant in Osmangunj Hyderabad",
    "wholesale dal kirana trader in Malakpet Hyderabad",
    "wholesale grain trader in Bowenpally Hyderabad",
    "boys girls hostel pg in Ameerpet Hyderabad",
    "hostel pg mess in Dilsukhnagar Hyderabad",
    "hostel pg mess in LB Nagar Hyderabad",
    "pg hostel mess in Gachibowli Hyderabad",
    "pg hostel mess in Kondapur Hyderabad",
    "hostel pg mess in Miyapur Hyderabad",
    "function hall catering service in Secunderabad",
    "kalyana mandapam catering in Uppal Hyderabad",
    "groundnut oil mill in Katedan Hyderabad",
    "dal mill flour mill in Nacharam Hyderabad",
    "bakery biscuits manufacturer in Cherlapally Hyderabad",
    "cattle feed dealer in Hayathnagar Hyderabad",
    "poultry feed dealer in Ibrahimpatnam Telangana",
    "poultry feed dealer in Patancheru Telangana",
    "poultry feed cattle feed in Bhongir Telangana",
    "poultry feed cattle feed in Siddipet Telangana",
    "rice mill poultry feed in Miryalaguda Telangana",
    "rice mill dal mill in Khammam Telangana",
    "rice mill poultry feed in Nizamabad Telangana",
    "rice mill cattle feed in Mahbubnagar Telangana",
    "poultry feed dealer in Jadcherla Telangana",
    "groundnut oil mill wholesale grain in Wanaparthy Telangana",
    "wholesale grain oil mill in Gadwal Telangana",

    # --- Chennai & Tamil Nadu Mega Grain / Rice / Feed / Catering Belts ---
    "wholesale rice merchant in Koyambedu Chennai",
    "wholesale dal grain merchant in Parrys Chennai",
    "mens ladies hostel in Velachery Chennai",
    "mens ladies hostel in Adyar Chennai",
    "pg hostel in Anna Nagar Chennai",
    "pg hostel in Guindy Chennai",
    "catering service kalyana mandapam in T Nagar Chennai",
    "wedding catering service in Mylapore Chennai",
    "poultry feed cattle feed in Ambattur Chennai",
    "rice mill oil mill in Thiruvallur Tamil Nadu",
    "rice mill cattle feed in Villupuram Tamil Nadu",
    "rice mill wholesale grain in Tindivanam Tamil Nadu",
    "rice mill wholesale grain in Thanjavur Tamil Nadu",
    "rice mill boiled rice in Kumbakonam Tamil Nadu",
    "rice mill wholesale dal in Tiruvannamalai Tamil Nadu",
    "groundnut oil mill in Tiruvannamalai Tamil Nadu",
    "poultry feed cattle feed in Rasipuram Namakkal",
    "poultry feed mill in Tiruchengode Namakkal",
    "broiler poultry feed in Udumalpet Tamil Nadu",
    "poultry feed cattle feed in Avinashi Tiruppur",
    "marachekku groundnut oil mill in Coimbatore",
    "hostel pg mess in Peelamedu Coimbatore",
    "catering service kalyana mandapam in Coimbatore",
    "marachekku oil mill in Salem Tamil Nadu",
    "sago starch dal mill in Attur Salem",
    "poultry feed cattle feed in Attur Salem",
    "wholesale rice dal dealer in Gobichettipalayam Erode",
    "groundnut oil mill cattle feed in Bhavani Erode",
    "rice mill dal mill in Theni Tamil Nadu",
    "chikki groundnut mill in Kovilpatti Tamil Nadu",

    # --- Rayalaseema & Karnataka Deep Towns (High-Turnover Local Buyers) ---
    "wholesale rice dal dealer in Kurnool",
    "kalyana mandapam function hall in Kurnool",
    "cattle feed poultry feed in Kurnool",
    "rice mill dal mill in Nandyal",
    "kalyana mandapam catering in Nandyal",
    "groundnut oil mill in Kadiri",
    "function hall catering in Kadiri",
    "wholesale kirana rice merchant in Hindupur",
    "groundnut oil mill dal mill in Hindupur",
    "function hall catering in Proddatur",
    "rice mill groundnut oil mill in Proddatur",
    "cattle feed poultry feed in Proddatur",
    "wholesale rice dal dealer in Tadipatri",
    "function hall catering in Tadipatri",
    "wholesale rice dal merchant in Dharmavaram",
    "function hall catering in Dharmavaram",
    "wholesale rice merchant in Adoni",
    "groundnut oil mill in Adoni",
    "wholesale rice merchant in Tirupati",
    "hostel pg mess in Tirupati",
    "cattle feed dealer in Tirupati",
    "wholesale rice dal in Chittoor",
    "poultry feed cattle feed in Chittoor",
    "wholesale rice dal in Madanapalle",
    "cattle feed dairy feed in Madanapalle",
    "wholesale rice merchant in Nellore",
    "function hall catering in Nellore",
    "rice mill aqua feed in Nellore",
    "wholesale rice merchant in Kadapa",
    "function hall catering in Kadapa",
    "poultry feed cattle feed in Kadapa",
    "wholesale rice merchant in Anantapur",
    "function hall catering in Anantapur",
    "poultry feed cattle feed in Anantapur",
    "wholesale rice dal merchant in Ballari",
    "kalyana mantapa catering in Ballari",
    "poultry feed cattle feed in Ballari",
    "rice mill dal mill in Hospet",
    "function hall catering in Hospet",
    "poultry feed cattle feed in Gangavathi",
    "rice mill dal mill in Sindhanur",
    "poultry feed cattle feed in Chitradurga",
    "function hall catering in Chitradurga",
    "wholesale rice dal merchant in Tumakuru",
    "poultry feed cattle feed in Tumakuru",

    # --- AP Coastal Rice / Pulse / Chilli / Poultry Corridor ---
    "wholesale rice merchant in Vijayawada Andhra Pradesh",
    "wholesale dal kirana super stockist in Vijayawada",
    "hostel pg mess in Vijayawada Andhra Pradesh",
    "rice mill dal mill in Vijayawada Andhra Pradesh",
    "poultry feed cattle feed in Vijayawada Andhra Pradesh",
    "wholesale rice merchant in Guntur Andhra Pradesh",
    "dal mill dry chilli merchant in Guntur Andhra Pradesh",
    "function hall catering in Guntur Andhra Pradesh",
    "poultry feed cattle feed in Guntur Andhra Pradesh",
    "wholesale rice dal merchant in Ongole Andhra Pradesh",
    "function hall catering in Ongole Andhra Pradesh",
    "rice mill oil mill in Ongole Andhra Pradesh",
    "rice mill wholesale grain in Eluru Andhra Pradesh",
    "aqua feed poultry feed in Bhimavaram Andhra Pradesh",
    "rice mill wholesale grain in Rajahmundry Andhra Pradesh",
    "poultry feed cattle feed in Rajahmundry Andhra Pradesh",
    "rice mill oil mill in Kakinada Andhra Pradesh",
    "rice mill poultry feed in Gudivada Andhra Pradesh",
    "rice mill dal mill in Narasaraopet Andhra Pradesh",
    "wholesale grain rice mill in Markapur Andhra Pradesh",

    # --- Extra Karnataka Grain / Dal / Feed Belts ---
    "rice mill cattle feed in Koppal Karnataka",
    "dal mill oil mill in Koppal Karnataka",
    "toor dal mill wholesale in Yadgir Karnataka",
    "rice mill oil mill in Kushtagi Karnataka",
    "wholesale grain oil mill in Harihar Karnataka",
    "poultry feed cattle feed in Davanagere Karnataka",
    "function hall catering in Davanagere Karnataka",
    "hostel pg mess in Mysuru Karnataka",
    "function hall catering in Mysuru Karnataka",
    "poultry feed cattle feed in Mysuru Karnataka",
    "dal mill rice mill in Hubballi Karnataka",
    "function hall catering in Hubballi Karnataka",
    "wholesale grain rice mill in Hassan Karnataka",
    "poultry feed cattle feed in Hassan Karnataka",
    "cattle feed dairy feed in Kolar Karnataka",
]


def main():
    mid = len(QUERIES_150) // 2
    p5a = os.path.join(DATA_DIR, "batch5a_mobile_boost.txt")
    p5b = os.path.join(DATA_DIR, "batch5b_mobile_boost.txt")
    with open(p5a, "w", encoding="utf-8") as f:
        f.write("\n".join(QUERIES_150[:mid]) + "\n")
    with open(p5b, "w", encoding="utf-8") as f:
        f.write("\n".join(QUERIES_150[mid:]) + "\n")
    print(f"✓ Wrote {mid} queries -> {p5a}")
    print(f"✓ Wrote {len(QUERIES_150) - mid} queries -> {p5b}")


if __name__ == "__main__":
    main()
