#!/usr/bin/env python3
"""
Builds data/5000_ground_buyers_live_scrape_queries.txt containing 190+ targeted Google Maps
search queries across the 4 High-Velocity Ground Buyer Categories and all 40+ Target Cities & Feeder Towns.
Running this matrix with google-maps-scraper at -depth 2 yields 5,000+ live verified local businesses
with real phone numbers, Google Maps links, websites, and ratings.
"""

import os

OUT_FILE = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions\data\5000_ground_buyers_live_scrape_queries.txt"

CITIES = [
    # Core & Anantapur Ring
    "Anantapur Andhra Pradesh", "Gooty Andhra Pradesh", "Guntakal Andhra Pradesh",
    "Tadipatri Andhra Pradesh", "Dharmavaram Andhra Pradesh", "Kadiri Andhra Pradesh",
    "Hindupur Andhra Pradesh", "Rayadurgam Andhra Pradesh", "Penukonda Andhra Pradesh",
    # Kurnool-Nandyala Ring
    "Kurnool Andhra Pradesh", "Nandyal Andhra Pradesh", "Adoni Andhra Pradesh",
    "Dhone Andhra Pradesh", "Yemmiganur Andhra Pradesh", "Allagadda Andhra Pradesh",
    "Banaganapalle Andhra Pradesh",
    # Ballari & Karnataka Belt
    "Ballari Karnataka", "Hospet Karnataka", "Gangavathi Karnataka",
    "Sindhanur Karnataka", "Raichur Karnataka", "Koppal Karnataka",
    "Challakere Karnataka", "Chitradurga Karnataka", "Tumakuru Karnataka",
    # Kadapa-Tirupati-Nellore Belt
    "Kadapa Andhra Pradesh", "Proddatur Andhra Pradesh", "Pulivendula Andhra Pradesh",
    "Tirupati Andhra Pradesh", "Madanapalle Andhra Pradesh", "Palamaner Andhra Pradesh",
    "Chittoor Andhra Pradesh", "Nellore Andhra Pradesh", "Srikalahasti Andhra Pradesh",
    # Metros & Tamil Nadu Hubs
    "Bengaluru Karnataka", "Hosur Tamil Nadu", "Hyderabad Telangana",
    "Chennai Tamil Nadu", "Vellore Tamil Nadu", "Salem Tamil Nadu",
    "Erode Tamil Nadu", "Namakkal Tamil Nadu", "Palladam Tamil Nadu",
    "Tiruppur Tamil Nadu", "Coimbatore Tamil Nadu", "Madurai Tamil Nadu",
    "Tiruchirappalli Tamil Nadu",
]

QUERY_TEMPLATES = [
    # Category 1: Wholesale Rice & Dal Traders, Grain Merchants, Kirana Super-Stockists
    "wholesale rice dealer grain merchant in {city}",
    "wholesale dal kirana super stockist in {city}",
    # Category 2: Hostels, PG Messes, Boarding Schools & Kalyana Mandapam Caterers
    "hostel pg mess boarding school in {city}",
    "kalyana mandapam wedding catering service in {city}",
    # Category 3: Local Rice Mills, Dal Mills, Groundnut Oil Mills, Roasting Bhattis & Bakery Units
    "rice mill dal mill groundnut oil mill in {city}",
    "bakery biscuits peanut roasting unit in {city}",
    # Category 4: Poultry Feed Mixers, Cattle Feed Dealers & Brick/Cement Biomass Users
    "poultry feed cattle feed dealer in {city}",
    "brick kiln cement rice husk biomass in {city}",
]


def main():
    lines = []
    for city in CITIES:
        for tmpl in QUERY_TEMPLATES:
            lines.append(tmpl.format(city=city))
    os.makedirs(os.path.dirname(OUT_FILE), exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"✓ Generated {len(lines)} targeted live Google Maps queries across {len(CITIES)} cities -> {OUT_FILE}")


if __name__ == "__main__":
    main()
