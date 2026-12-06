#!/usr/bin/env python3
"""
ONSFC Agri Solutions - Phase 2 Hyper-Local Taluk & Metro-Ward Grid Generator (25k -> 50k+ Verified Mobiles)
Covers 220+ additional AP/Telangana/Karnataka/Tamil Nadu taluks, mandal HQ towns & metro pin-zones
across 14 high-mobile-yield dry-commodity commercial categories, deduped against all prior files.
"""

import os

DATA_DIR = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions\data"
OUT_FILE = os.path.join(DATA_DIR, "master_50k_phase2_queries.txt")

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
    "master_50k_south_india_queries.txt",
]

PHASE2_HUBS = [
    # Bengaluru Micro-Wards & Pin Zones
    "Indiranagar Bengaluru", "HSR Layout Bengaluru", "BTM Layout Bengaluru",
    "Marathahalli Bengaluru", "Hebbal Bengaluru", "Kengeri Bengaluru",
    "Banashankari Bengaluru", "JP Nagar Bengaluru", "Vijayanagar Bengaluru",
    "Rajajinagar Bengaluru", "Malleswaram Bengaluru", "Basavanagudi Bengaluru",
    "RT Nagar Bengaluru", "Banaswadi Bengaluru", "Hennur Bengaluru",
    "Kasturi Nagar Bengaluru", "Sarjapur Road Bengaluru", "Bannerghatta Road Bengaluru",
    "Jigani Bengaluru", "Bidadi Bengaluru", "Magadi Karnataka", "Kanakapura Karnataka",
    "Channapatna Karnataka", "Gauribidanur Karnataka", "Bagepalli Karnataka", "Chintamani Karnataka",

    # Hyderabad Micro-Wards & Pin Zones
    "Banjara Hills Hyderabad", "Jubilee Hills Hyderabad", "Gachibowli Hyderabad",
    "Kondapur Hyderabad", "Miyapur Hyderabad", "Begumpet Hyderabad",
    "Tarnaka Hyderabad", "Habsiguda Hyderabad", "Nacharam Hyderabad",
    "Katedan Hyderabad", "Attapur Hyderabad", "Tolichowki Hyderabad",
    "Mehdipatnam Hyderabad", "Malakpet Hyderabad", "Chandanagar Hyderabad",
    "Nizampet Hyderabad", "Kompally Hyderabad", "Alwal Hyderabad",
    "Hayathnagar Hyderabad", "Vikarabad Telangana", "Ghatkesar Telangana", "Bhongir Telangana",

    # Chennai Micro-Wards & Industrial Belts
    "Adyar Chennai", "Mylapore Chennai", "Porur Chennai",
    "Chromepet Chennai", "Guindy Chennai", "Kodambakkam Chennai",
    "Mogappair Chennai", "Avadi Chennai", "Poonamallee Chennai",
    "Perungudi Chennai", "Thiruvanmiyur Chennai", "Sholinganallur Chennai",
    "Kelambakkam Chennai", "Guduvanchery Chennai", "Maraimalai Nagar Chennai",
    "Gummidipoondi Tamil Nadu", "Arakkonam Tamil Nadu", "Tiruttani Tamil Nadu",

    # Andhra Pradesh Additional Mandals & Towns
    "Atmakur Kurnool Andhra Pradesh", "Pattikonda Andhra Pradesh", "Kodumur Andhra Pradesh",
    "Yerraguntla Andhra Pradesh", "Kamalapuram Andhra Pradesh", "Porumamilla Andhra Pradesh",
    "Puttaparthi Andhra Pradesh", "Madakasira Andhra Pradesh", "Bukkapatnam Andhra Pradesh",
    "Kuppam Andhra Pradesh", "Punganur Andhra Pradesh", "V Kota Andhra Pradesh",
    "Nagari Andhra Pradesh", "Bangarupalem Andhra Pradesh", "Naidupeta Andhra Pradesh",
    "Venkatagiri Andhra Pradesh", "Atmakur Nellore Andhra Pradesh", "Kandukur Andhra Pradesh",
    "Addanki Andhra Pradesh", "Darsi Andhra Pradesh", "Podili Andhra Pradesh",
    "Vinukonda Andhra Pradesh", "Sattenapalle Andhra Pradesh", "Piduguralla Andhra Pradesh",
    "Macherla Andhra Pradesh", "Chilakaluripet Andhra Pradesh", "Bapatla Andhra Pradesh",
    "Repalle Andhra Pradesh", "Mangalagiri Andhra Pradesh", "Nuzvid Andhra Pradesh",
    "Jaggayyapeta Andhra Pradesh", "Nandigama Andhra Pradesh", "Vuyyuru Andhra Pradesh",
    "Jangareddygudem Andhra Pradesh", "Kovvur Andhra Pradesh", "Nidadavole Andhra Pradesh",
    "Mandapeta Andhra Pradesh", "Ramachandrapuram Andhra Pradesh", "Peddapuram Andhra Pradesh",
    "Samalkot Andhra Pradesh", "Tuni Andhra Pradesh", "Narsipatnam Andhra Pradesh",
    "Yelamanchili Andhra Pradesh", "Bobbili Andhra Pradesh", "Parvathipuram Andhra Pradesh",
    "Palakonda Andhra Pradesh", "Tekkali Andhra Pradesh", "Narasannapeta Andhra Pradesh",

    # Telangana Additional Taluks & Towns
    "Jangaon Telangana", "Mahabubabad Telangana", "Kothagudem Telangana",
    "Bhadrachalam Telangana", "Sathupalli Telangana", "Huzurnagar Telangana",
    "Devarakonda Telangana", "Nagarkurnool Telangana", "Kalwakurthy Telangana",
    "Shadnagar Mahbubnagar Telangana", "Narayanpet Telangana", "Tandur Vikarabad Telangana",
    "Medak Telangana", "Narsapur Telangana", "Gajwel Telangana",
    "Dubbak Telangana", "Sircilla Telangana", "Jagtial Telangana",
    "Korutla Telangana", "Metpally Telangana", "Peddapalli Telangana",
    "Godavarikhani Telangana", "Manthani Telangana", "Bellampalli Telangana",
    "Nirmal Adilabad Telangana", "Bhainsa Telangana", "Asifabad Telangana",
    "Bodhan Telangana", "Banswada Telangana", "Armoor Telangana",

    # Karnataka Additional Taluks & Towns
    "Kudligi Karnataka", "Sandur Karnataka", "Harapanahalli Karnataka",
    "Hoovina Hadagali Karnataka", "Kustagi Karnataka", "Yelburga Karnataka",
    "Manvi Karnataka", "Deodurg Karnataka", "Lingsugur Karnataka",
    "Shorapur Karnataka", "Shahapur Karnataka", "Sedam Karnataka",
    "Chincholi Karnataka", "Aland Karnataka", "Humnabad Karnataka",
    "Basavakalyan Karnataka", "Bhalki Karnataka", "Aurad Karnataka",
    "Indi Karnataka", "Muddebihal Karnataka", "Sindagi Karnataka",
    "Jamkhandi Karnataka", "Mudhol Karnataka", "Gokak Karnataka",
    "Athani Karnataka", "Chikkodi Karnataka", "Bailhongal Karnataka",
    "Saundatti Karnataka", "Gadag Karnataka", "Ron Karnataka",
    "Nargund Karnataka", "Ranebennur Karnataka", "Byadagi Karnataka",
    "Savanur Karnataka", "Sagar Karnataka", "Shikaripur Karnataka",
    "Channagiri Karnataka", "Bhadravathi Karnataka", "Kadur Karnataka",
    "Tarikere Karnataka", "Arsikere Karnataka", "Channarayapatna Karnataka",
    "Holenarasipura Karnataka", "KR Nagara Karnataka", "Nanjangud Karnataka",
    "Chamarajanagar Karnataka", "Kollegal Karnataka", "Malavalli Karnataka",
    "Maddur Karnataka", "Tiptur Karnataka", "Kunigal Karnataka",
    "Pavagada Karnataka", "Koratagere Karnataka", "Madhugiri Karnataka",
    "Mulbagal Karnataka", "Bangarpet Karnataka", "Srinivaspur Karnataka",

    # Tamil Nadu Additional Taluks & Hubs
    "Mettupalayam Tamil Nadu", "Sulur Tamil Nadu", "Kangeyam Tamil Nadu",
    "Dharapuram Tamil Nadu", "Avinashi Tamil Nadu", "Bhavani Tamil Nadu",
    "Sathyamangalam Tamil Nadu", "Anthiyur Tamil Nadu", "Mettur Tamil Nadu",
    "Omalur Tamil Nadu", "Sankari Tamil Nadu", "Edappadi Tamil Nadu",
    "Paramathi Velur Tamil Nadu", "Harur Tamil Nadu", "Pappireddipatti Tamil Nadu",
    "Uthangarai Tamil Nadu", "Pochampalli Tamil Nadu", "Denkanikottai Tamil Nadu",
    "Gudiyatham Tamil Nadu", "Vaniyambadi Tamil Nadu", "Tirupattur Tamil Nadu",
    "Polur Tamil Nadu", "Arani Tamil Nadu", "Cheyyar Tamil Nadu",
    "Tindivanam Tamil Nadu", "Kallakurichi Tamil Nadu", "Ulundurpet Tamil Nadu",
    "Vriddhachalam Tamil Nadu", "Neyveli Tamil Nadu", "Chidambaram Tamil Nadu",
    "Mayiladuthurai Tamil Nadu", "Sirkazhi Tamil Nadu", "Pattukkottai Tamil Nadu",
    "Mannargudi Tamil Nadu", "Tiruvarur Tamil Nadu", "Nagapattinam Tamil Nadu",
    "Pudukkottai Tamil Nadu", "Aranthangi Tamil Nadu", "Perambalur Tamil Nadu",
    "Ariyalur Tamil Nadu", "Manapparai Tamil Nadu", "Musiri Tamil Nadu",
    "Kulithalai Tamil Nadu", "Palani Tamil Nadu", "Oddanchatram Tamil Nadu",
    "Vedasandur Tamil Nadu", "Periyakulam Tamil Nadu", "Bodinayakanur Tamil Nadu",
    "Cumbum Tamil Nadu", "Melur Tamil Nadu", "Usilampatti Tamil Nadu",
    "Thirumangalam Tamil Nadu", "Aruppukkottai Tamil Nadu", "Rajapalayam Tamil Nadu",
    "Srivilliputhur Tamil Nadu", "Sankarankovil Tamil Nadu", "Tenkasi Tamil Nadu",
    "Ambasamudram Tamil Nadu", "Valliyur Tamil Nadu", "Kanyakumari Tamil Nadu",
]

TEMPLATES = [
    "wholesale grocery kirana supermarket in {loc}",
    "wholesale rice dal grain dealer in {loc}",
    "rice mill dal mill flour mill in {loc}",
    "groundnut oil mill cold pressed oil in {loc}",
    "bakery sweets snacks namkeen in {loc}",
    "catering function hall kalyana mandapam in {loc}",
    "hostel pg mess boarding school in {loc}",
    "poultry farm cattle feed dairy farm in {loc}",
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
    for loc in PHASE2_HUBS:
        for tmpl in TEMPLATES:
            q = tmpl.format(loc=loc).strip()
            if q.lower() not in seen:
                seen.add(q.lower())
                fresh.append(q)

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(fresh) + "\n")
    print(f"✓ Phase 2 grid generated: {len(fresh)} fresh unique queries across {len(PHASE2_HUBS)} hubs -> {OUT_FILE}")


if __name__ == "__main__":
    main()
