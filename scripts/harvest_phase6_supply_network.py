#!/usr/bin/env python3
"""
ONSFC Agri Solutions - Phase 6: 4-State Crop-Origin Supply Network Harvester
Reuses core Google Maps endpoint extraction from fast_gmaps_harvest.py to harvest ONLY
public B2B agricultural supply-side aggregators across 151 famous origin crop belts:
- Farmer Producer Organizations (FPOs / FPCs)
- PACS & Primary Agricultural Cooperative Societies
- APMC / AMC Market Yards & Commission Agents (Adhatiyas / Produce Brokers)
- Groundnut Decorticators, Cotton Ginning & Maize Dryers
- Seed, Fertilizer, Pesticide & Krishi Seva Kendras (village farmer touchpoints)
- Rural Weighbridges & Produce Collection Centers

Stores raw output strictly in isolated supply checkpoint files (data/_phase6_supply_raw.csv
and data/_phase6_supply_hashes.json), keeping verified B2B Buyer datasets untouched.
"""

import argparse
import csv
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd

ROOT = r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
SCRIPTS_DIR = os.path.join(ROOT, "scripts")
DATA_DIR = os.path.join(ROOT, "data")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import fast_gmaps_harvest as fgh  # noqa: E402

QUERY_FILE = os.path.join(DATA_DIR, "master_phase6_farmer_supply_grid.txt")
RAW_SUPPLY_CSV = os.path.join(DATA_DIR, "_phase6_supply_raw.csv")
STATE_FILE = os.path.join(DATA_DIR, "_phase6_supply_hashes.json")

EXTRA_SUPPLY_GEO = [
    ("gooty", (15.1180, 77.6360)), ("kalyandurg", (14.5503, 77.1066)),
    ("rayadurg", (14.6961, 76.8542)), ("madakasira", (13.9396, 77.2747)),
    ("uravakonda", (14.9461, 77.2597)), ("tadipatri", (14.9070, 78.0092)),
    ("dharmavaram", (14.4142, 77.7205)), ("hindupur", (13.8281, 77.4914)),
    ("yemmiganur", (15.7336, 77.4820)), ("allagadda", (15.1306, 78.5103)),
    ("dhone", (15.3949, 77.8712)), ("bethamcherla", (15.4536, 78.1497)),
    ("nandikotkur", (15.8553, 78.2669)), ("mydukur", (14.7253, 78.7322)),
    ("jammalamadugu", (14.8464, 78.3811)), ("kandukur", (15.2165, 79.9041)),
    ("markapur", (15.7350, 79.2700)), ("chirala", (15.8238, 80.3522)),
    ("narasaraopet", (16.2367, 80.0540)), ("sattenapalli", (16.3962, 80.1514)),
    ("piduguralla", (16.4765, 79.8891)), ("macherla", (16.4770, 79.4393)),
    ("duggirala", (16.3292, 80.6253)), ("bapatla", (15.9044, 80.4675)),
    ("nuzvid", (16.7875, 80.8461)), ("huzurnagar", (16.8975, 79.8783)),
    ("madhira", (16.9214, 80.3711)), ("armoor", (18.7897, 78.2897)),
    ("banswada", (18.3789, 77.8825)), ("huzurabad", (18.2036, 79.4139)),
    ("peddapalli", (18.6131, 79.3736)), ("mancherial", (18.8714, 79.4443)),
    ("nirmal", (19.0964, 78.3430)), ("tandur", (17.2456, 77.5756)),
    ("vikarabad", (17.3364, 77.9048)), ("sangareddy", (17.6194, 78.0816)),
    ("gajwel", (17.8508, 78.6808)), ("medak", (18.0453, 78.2608)),
    ("jangaon", (17.7231, 79.1517)), ("mahabubabad", (17.5975, 80.0022)),
    ("wanaparthy", (16.3614, 78.0628)), ("gadwal", (16.2339, 77.8017)),
    ("nagarkurnool", (16.4814, 78.3164)), ("bagepalli", (13.7820, 77.7910)),
    ("chikkaballapur", (13.4355, 77.7315)), ("gauribidanur", (13.6111, 77.5170)),
    ("chintamani", (13.4017, 78.0550)), ("kolar", (13.1362, 78.1291)),
    ("sira", (13.7411, 76.9042)), ("pavagada", (14.1003, 77.2800)),
    ("madhugiri", (13.6611, 77.2117)), ("tiptur", (13.2564, 76.4778)),
    ("arsikere", (13.3144, 76.2564)), ("hiriyur", (13.9436, 76.6161)),
    ("haveri", (14.7951, 75.3991)), ("ranebennur", (14.6203, 75.6228)),
    ("gadag", (15.4315, 75.6355)), ("koppal", (15.3450, 76.1548)),
    ("siruguppa", (15.6361, 76.8925)), ("manvi", (15.9917, 77.0506)),
    ("sedam", (17.1778, 77.2869)), ("yadgir", (16.7703, 77.1376)),
    ("perambalur", (11.2342, 78.8807)), ("ariyalur", (11.1401, 79.0786)),
    ("dharmapuri", (12.1211, 78.1582)), ("krishnagiri", (12.5186, 78.2137)),
    ("udumalpet", (10.5881, 77.2478)), ("gobichettipalayam", (11.4547, 77.4422)),
    ("mannargudi", (10.6650, 79.4508)), ("tiruvarur", (10.7726, 79.6368)),
    ("mayiladuthurai", (11.1035, 79.6550)), ("kumbakonam", (10.9602, 79.3845)),
    ("araku", (18.3273, 82.8775)), ("palasa", (18.7726, 84.4101)),
    ("anakapalli", (17.6860, 83.0080)), ("korutla", (18.8215, 78.7119)),
    ("metpally", (18.8297, 78.5877)), ("chikkamagaluru", (13.3161, 75.7720)),
    ("madikeri", (12.4244, 75.7382)), ("coorg", (12.4244, 75.7382)),
    ("sakleshpur", (12.9442, 75.7866)), ("chamarajanagar", (11.9261, 76.9437)),
    ("sirsi", (14.6196, 74.8354)), ("ooty", (11.4102, 76.6950)),
    ("nilgiris", (11.4102, 76.6950)), ("coonoor", (11.3530, 76.7959)),
    ("valparai", (10.3269, 76.9512)), ("karur", (10.9601, 78.0766)),
    ("panruti", (11.7744, 79.5529)), ("kangeyam", (11.0056, 77.5612)),
    ("pollachi", (10.6609, 77.0048)), ("kochi", (9.9312, 76.2673)),
    ("kollam", (8.8932, 76.6141)), ("sangli", (16.8524, 74.5815)),
    ("navi mumbai", (19.0330, 73.0297)), ("mumbai", (19.0760, 72.8777)),
    ("ahmedabad", (23.0225, 72.5714)), ("pune", (18.5204, 73.8567)),
    ("karnal", (29.6857, 76.9905)), ("indore", (22.7196, 75.8577)),
    ("jaipur", (26.9124, 75.7873)), ("delhi", (28.7041, 77.1025)),
    ("miryalaguda", (16.8760, 79.5660)), ("thoothukudi", (8.7642, 78.1348)),
    ("peenya", (13.0285, 77.5197)), ("bommasandra", (12.8160, 77.6940)),
    ("jigani", (12.7850, 77.6400)), ("electronic city", (12.8452, 77.6602)),
    ("whitefield", (12.9698, 77.7500)), ("dabaspet", (13.2310, 77.2410)),
    ("bidadi", (12.7980, 77.3820)), ("narasapura", (13.1330, 78.0060)),
    ("vemagal", (13.1920, 78.0210)), ("malur", (13.0038, 77.9403)),
    ("doddaballapur", (13.2957, 77.5422)), ("devanahalli", (13.2470, 77.7127)),
    ("nelamangala", (13.0997, 77.3944)), ("hoskote", (13.0707, 77.7981)),
    ("channapatna", (12.6518, 77.2067)), ("ambur", (12.7905, 78.7167)),
    ("ranipet", (12.9277, 79.3193)), ("vaniyambadi", (12.6825, 78.6197)),
    ("yelahanka", (13.1007, 77.5963)), ("hebbal", (13.0358, 77.5970)),
    ("karwar", (14.8138, 74.1297)), ("kundapura", (13.6214, 74.6900)),
    ("malpe", (13.3526, 74.7037)), ("bhatkal", (13.9852, 74.5572)),
    ("bollaram", (17.5540, 78.3480)), ("amritsar", (31.6340, 74.8723)),
    ("belagavi", (15.8497, 74.4977)), ("attibele", (12.7796, 77.7717)),
    ("surat", (21.1702, 72.8311)), ("thrissur", (10.5276, 76.2144)),
    ("kondapalli", (16.6186, 80.5289)), ("etikoppaka", (17.4935, 82.7429)),
    ("machilipatnam", (16.1875, 81.1389)), ("pochampally", (17.3472, 78.8172)),
    ("somanur", (11.0901, 77.1856)), ("chromepet", (12.9516, 80.1462)),
    ("pallavaram", (12.9675, 80.1491)), ("ambattur", (13.1143, 80.1548)),
    ("guindy", (13.0067, 80.2206)), ("pydibhimavaram", (18.1489, 83.6211)),
    ("amalapuram", (16.5775, 82.0031)), ("narsapur", (16.4337, 81.7005)),
    ("rameswaram", (9.2876, 79.3129)), ("nagapattinam", (10.7672, 79.8449)),
    ("cuddalore", (11.7480, 79.7714)), ("alappuzha", (9.4981, 76.3388)),
    ("pernambut", (12.9367, 78.7164)), ("kushaiguda", (17.4793, 78.5798)),
    ("balanagar", (17.4694, 78.4485)), ("gaddapotharam", (17.5931, 78.3742)),
    ("kazipally", (17.5750, 78.3483)), ("nilambur", (11.2794, 76.2248)),
    ("alathur", (12.6481, 80.1462)), ("periamet", (13.0819, 80.2673)),
    ("kurichi", (10.9585, 76.9690)), ("kakkalur", (13.1286, 79.9325)),
    ("repalle", (16.0176, 80.8315)), ("nizampatnam", (15.9080, 80.6694)),
    ("honnavar", (14.2797, 74.4439)), ("mulki", (13.0908, 74.7945)),
    ("tenkasi", (8.9590, 77.3152)), ("hunsur", (12.3075, 76.2869)),
    ("uppal", (17.4018, 78.5602)), ("gurugram", (28.4595, 77.0266)),
    ("noida", (28.5355, 77.3910)), ("kolkata", (22.5726, 88.3639)),
    ("kanpur", (26.4499, 80.3319)), ("agra", (27.1767, 78.0081)),
    ("ludhiana", (30.9010, 75.8573)), ("rajkot", (22.3039, 70.8022)),
    ("vadodara", (22.3072, 73.1812)), ("toronto", (43.6532, -79.3832)),
    ("mississauga", (43.5890, -79.6441)), ("brampton", (43.7315, -79.7624)),
    ("vancouver", (49.2827, -123.1207)), ("montreal", (45.5017, -73.5673)),
    ("new york", (40.7128, -74.0060)), ("edison nj", (40.5187, -74.4121)),
    ("los angeles", (34.0522, -118.2437)), ("chicago", (41.8781, -87.6298)),
    ("houston", (29.7604, -95.3698)),
    # Missed AP / Telangana / Karnataka / Tamil Nadu Rice Milling & Husk Boiler Hubs
    ("bhimavaram", (16.5449, 81.5212)), ("tadepalligudem", (16.8146, 81.5272)),
    ("tanuku", (16.7544, 81.6819)), ("eluru", (16.7107, 81.0952)),
    ("palakollu", (16.5171, 81.7240)), ("mandapeta", (16.8634, 81.9261)),
    ("samalkot", (17.0531, 82.1695)), ("ramachandrapuram", (16.8357, 82.0257)),
    ("rajahmundry", (17.0005, 81.8040)), ("kakinada", (16.9891, 82.2475)),
    ("gudivada", (16.4345, 80.9931)), ("tenali", (16.2379, 80.6440)),
    ("vijayawada", (16.5062, 80.6480)), ("guntur", (16.3067, 80.4365)),
    ("nellore", (14.4426, 79.9865)), ("nandyal", (15.4777, 78.4873)),
    ("kurnool", (15.8281, 78.0373)), ("adoni", (15.6279, 77.2750)),
    ("srikakulam", (18.2949, 83.8938)), ("vizianagaram", (18.1067, 83.3956)),
    ("ongole", (15.5057, 80.0499)), ("visakhapatnam", (17.6868, 83.2185)),
    ("suryapet", (17.1415, 79.6236)), ("kodad", (16.9977, 79.9693)),
    ("nalgonda", (17.0575, 79.2690)), ("nizamabad", (18.6725, 78.0941)),
    ("bodhan", (18.6624, 77.9022)), ("kamareddy", (18.3204, 78.3340)),
    ("karimnagar", (18.4386, 79.1288)), ("jagtial", (18.7895, 78.9120)),
    ("warangal", (17.9689, 79.5941)), ("khammam", (17.2473, 80.1514)),
    ("siddipet", (18.1019, 78.8520)), ("patancheru", (17.5287, 78.2667)),
    ("gangavathi", (15.4319, 76.5281)), ("sindhanur", (15.7745, 76.7549)),
    ("karatagi", (15.5453, 76.4326)), ("raichur", (16.2120, 77.3439)),
    ("ballari", (15.1394, 76.9214)), ("davanagere", (14.4644, 75.9218)),
    ("harihar", (14.5137, 75.8058)), ("mandya", (12.5218, 76.8951)),
    ("maddur", (12.5844, 77.0439)), ("shivamogga", (13.9299, 75.5681)),
    ("hassan", (13.0072, 76.0962)), ("hubballi", (15.3647, 75.1240)),
    ("thanjavur", (10.7870, 79.1378)), ("pattukkottai", (10.4254, 79.3193)),
    ("arni", (12.6713, 79.2866)), ("arani", (12.6713, 79.2866)),
    ("vellore", (12.9165, 79.1325)), ("villupuram", (11.9401, 79.4861)),
    ("kallakurichi", (11.7384, 78.9639)), ("tiruvannamalai", (12.2253, 79.0747)),
    ("salem", (11.6643, 78.1460)), ("erode", (11.3410, 77.7172)),
    ("tiruppur", (11.1085, 77.3411)), ("namakkal", (11.2189, 78.1672)),
    ("madurai", (9.9252, 78.1198)), ("pudukkottai", (10.3833, 78.8001)),
    # Missed Rayalaseema / KA / TN / Gujarat Groundnut & Dairy Fodder Hubs
    ("anantapur", (14.6819, 77.6006)), ("kadiri", (14.1112, 78.1620)),
    ("penukonda", (14.0827, 77.5936)), ("proddatur", (14.7502, 78.5481)),
    ("pulivendula", (14.4222, 78.2256)), ("madanapalle", (13.5503, 78.5029)),
    ("chittoor", (13.2172, 79.1003)), ("tirupati", (13.6288, 79.4192)),
    ("challakere", (14.3168, 76.6524)), ("chitradurga", (14.2251, 76.3980)),
    ("tumakuru", (13.3379, 77.1173)), ("ramanagara", (12.7150, 77.2813)),
    ("kanakapura", (12.5462, 77.4199)), ("dharwad", (15.4589, 75.0078)),
    ("gokak", (16.1691, 74.8239)), ("tindivanam", (12.2300, 79.6522)),
    ("coimbatore", (11.0168, 76.9558)), ("palladam", (10.9912, 77.2856)),
    ("kanchipuram", (12.8342, 79.7036)), ("dindigul", (10.3673, 77.9803)),
    ("tiruchirappalli", (10.7905, 78.7047)), ("shadnagar", (17.0717, 78.2044)),
    ("medchal", (17.6297, 78.4814)), ("hyderabad", (17.3850, 78.4867)),
    ("mysuru", (12.2958, 76.6394)), ("chennai", (13.0827, 80.2707)),
    ("bengaluru", (12.9716, 77.5946)), ("junagadh", (21.5222, 70.4579)),
    ("gondal", (21.9612, 70.7988)), ("amreli", (21.6015, 71.2204)),
    ("jamnagar", (22.4707, 70.0577)), ("anand", (22.5645, 72.9289)),
    ("mehsana", (23.5880, 72.3693)), ("palanpur", (24.1724, 72.4346)),
    # Missed Tracks 10-15 Ceramics / Granite / Chemicals / Castings / Plastics Hubs + US/CA Cities
    ("morbi", (22.8120, 70.8236)), ("karaikal", (10.9254, 79.8380)),
    ("peddapuram", (17.0768, 82.1380)), ("firozabad", (27.1591, 78.3957)),
    ("chimakurthy", (15.5818, 79.8648)), ("ilkal", (15.9628, 76.1180)),
    ("vapi", (20.3893, 72.9106)), ("ankleshwar", (21.6264, 73.0152)),
    ("jeedimetla", (17.5143, 78.4526)), ("pashamylaram", (17.5425, 78.1870)),
    ("mettur", (11.7863, 77.8007)), ("daman", (20.3974, 72.8328)),
    ("sri city", (13.5530, 80.0080)), ("panipat", (29.3909, 76.9635)),
    ("dallas", (32.7767, -96.7970)), ("atlanta", (33.7490, -84.3880)),
    ("newark nj", (40.7357, -74.1724)), ("calgary", (51.0447, -114.0719)),
    # Full South India Industrial Estates (TN/KA/AP/TS/KL)
    ("avinashi", (11.1924, 77.2686)), ("sivakasi", (9.4533, 77.8024)),
    ("rajapalayam", (9.4515, 77.5543)), ("sriperumbudur", (12.9674, 79.9419)),
    ("oragadam", (12.8300, 79.9500)), ("kasimedu", (13.1246, 80.2965)),
    ("ennore", (13.2146, 80.3203)), ("nagari", (13.3264, 79.5861)),
    ("gudur", (14.1463, 79.8504)), ("kavali", (14.9132, 79.9930)),
    ("gajuwaka", (17.6897, 83.2089)), ("sircilla", (18.3894, 78.8110)),
    ("cherlapally", (17.4660, 78.6004)), ("nacharam", (17.4326, 78.5544)),
    ("udupi", (13.3409, 74.7421)), ("kannur", (11.8745, 75.3704)),
    ("kozhikode", (11.2588, 75.7804)), ("ernakulam", (9.9816, 76.2999)),
    ("kalamassery", (10.0531, 76.3220)), ("aroor", (9.8740, 76.3025)),
    ("neendakara", (8.9383, 76.5403)),
    # EU 27 + UK Top Importer Port & Wholesale Hubs
    ("london", (51.5072, -0.1276)), ("birmingham", (52.4862, -1.8904)),
    ("manchester", (53.4808, -2.2426)), ("frankfurt", (50.1109, 8.6821)),
    ("hamburg", (53.5488, 9.9872)), ("munich", (48.1351, 11.5820)),
    ("dusseldorf", (51.2277, 6.7735)), ("rotterdam", (51.9244, 4.4777)),
    ("amsterdam", (52.3676, 4.9041)), ("antwerp", (51.2194, 4.4025)),
    ("brussels", (50.8503, 4.3517)), ("paris", (48.8566, 2.3522)),
    ("milan", (45.4642, 9.1900)), ("rome", (41.9028, 12.4964)),
    ("madrid", (40.4168, -3.7038)), ("barcelona", (41.3874, 2.1686)),
    ("warsaw", (52.2297, 21.0122)),
    # GCC Gulf Major Trading & Food/Fodder/Tile/Granite Re-Export Hubs
    ("dubai", (25.2048, 55.2708)), ("jebel ali", (24.9857, 55.0273)),
    ("abu dhabi", (24.4539, 54.3773)), ("sharjah", (25.3463, 55.4209)),
    ("riyadh", (24.7136, 46.6753)), ("jeddah", (21.4858, 39.1925)),
    ("dammam", (26.4207, 50.0888)), ("doha", (25.2854, 51.5310)),
    ("muscat", (23.5880, 58.3829)), ("kuwait city", (29.3759, 47.9774)),
]


def supply_geo_for_query(q: str) -> tuple[float, float]:
    ql = q.lower()
    for key, coords in EXTRA_SUPPLY_GEO:
        if key in ql:
            return coords
    return fgh.geo_for_query(q)


def fetch_supply_query(q: str) -> tuple[str, str, list[dict], bool]:
    qid = fgh.query_hash(q)
    lat, lon = supply_geo_for_query(q)
    rows = []
    seen_local = set()

    # Fetch up to 60 top listings per specific crop-belt query (rural hubs average 10-40)
    for offset in (0, 20, 40):
        pb = (
            f"!4m12!1m3!1d3826.902183192154!2d{lon:.4f}!3d{lat:.4f}"
            f"!2m3!1f0!2f0!3f0!3m2!1i600!2i800!4f13.0!7i20!8i{offset}"
            f"!10b1!12m22!1m3!18b1!30b1!34e1!2m3!5m1!6e2!20e3!4b0!10b1!12b1!13b1"
            f"!16b1!17m1!3e1!20m3!5e2!6b1!14b1!46m1!1b0!96b1!19m4!2m3!1i360!2i120!4i8"
        )
        url = "https://maps.google.com/search?" + urllib.parse.urlencode({
            "tbm": "map", "authuser": "0", "hl": "en", "q": q, "pb": pb,
        })

        raw = ""
        last_err = None
        for attempt in range(3):
            try:
                req = urllib.request.Request(
                    url,
                    headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:131.0) Gecko/20100101 Firefox/131.0"},
                )
                with urllib.request.urlopen(req, timeout=18) as resp:
                    raw = resp.read().decode("utf-8", errors="ignore")
                last_err = None
                break
            except Exception as exc:
                last_err = exc
                time.sleep(1.2 * (attempt + 1))

        if last_err is not None or "\n" not in raw:
            return (q, qid, rows, offset > 0)

        try:
            data = json.loads(raw.split("\n", 1)[1])
            items = data[0][1] if data and isinstance(data[0], list) and len(data[0]) > 1 else []
        except Exception:
            break

        if not items or len(items) < 2:
            break

        page_added = 0
        for item in items[1:]:
            if not isinstance(item, list) or len(item) <= 14 or not isinstance(item[14], list):
                continue
            row = fgh.extract_rows_from_business(qid, item[14])
            if not row:
                continue
            row["source_query"] = q
            key = (row["title"].lower(), row["phone"], row["address"].lower())
            if key not in seen_local:
                seen_local.add(key)
                rows.append(row)
                page_added += 1

        if len(items) < 21 or page_added == 0:
            break

    return (q, qid, rows, True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=14)
    parser.add_argument("--batch-size", type=int, default=150)
    parser.add_argument("--max-queries", type=int, default=0)
    parser.add_argument("--query-file", type=str, default=QUERY_FILE)
    args = parser.parse_args()

    completed = set()
    if os.path.exists(STATE_FILE):
        try:
            completed = set(json.load(open(STATE_FILE, encoding="utf-8")))
        except Exception:
            completed = set()

    qpath = args.query_file if os.path.isabs(args.query_file) else os.path.join(ROOT, args.query_file)
    with open(qpath, encoding="utf-8") as f:
        all_qs = [line.strip() for line in f if line.strip()]

    queue = [q for q in all_qs if fgh.query_hash(q) not in completed]
    if args.max_queries > 0:
        queue = queue[: args.max_queries]

    print(
        f"Starting Phase 6 4-State Supply Aggregator Harvest -> Total Grid: {len(all_qs)} "
        f"| Completed: {len(completed)} | Pending: {len(queue)}",
        flush=True,
    )
    if not queue:
        return

    fields = fgh.CSV_HEADERS + ["source_query"]
    need_header = not os.path.exists(RAW_SUPPLY_CSV) or os.path.getsize(RAW_SUPPLY_CSV) == 0
    seen_keys = set()
    if not need_header:
        try:
            prev = pd.read_csv(RAW_SUPPLY_CSV, usecols=["title", "phone", "address"], dtype=str).fillna("")
            seen_keys = set(zip(prev["title"].str.lower(), prev["phone"], prev["address"].str.lower()))
        except Exception:
            seen_keys = set()

    total_batches = (len(queue) + args.batch_size - 1) // args.batch_size
    for b_idx in range(total_batches):
        batch = queue[b_idx * args.batch_size : (b_idx + 1) * args.batch_size]
        if not fgh.wait_for_maps_https():
            print("Network unreachable. Stopping cleanly at checkpoint.", flush=True)
            break

        t0 = time.time()
        batch_rows = []
        ok_cnt = 0
        fail_cnt = 0
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futs = [pool.submit(fetch_supply_query, q) for q in batch]
            for fut in as_completed(futs):
                _, qid, rows, ok = fut.result()
                if ok:
                    ok_cnt += 1
                    completed.add(qid)
                else:
                    fail_cnt += 1
                for r in rows:
                    key = (r["title"].lower(), r["phone"], r["address"].lower())
                    if key not in seen_keys:
                        seen_keys.add(key)
                        batch_rows.append(r)

        if batch_rows:
            mode = "w" if need_header else "a"
            enc = "utf-8-sig" if need_header else "utf-8"
            with open(RAW_SUPPLY_CSV, mode, newline="", encoding=enc) as cf:
                writer = csv.DictWriter(cf, fieldnames=fields)
                if need_header:
                    writer.writeheader()
                    need_header = False
                writer.writerows(batch_rows)

        with open(STATE_FILE, "w", encoding="utf-8") as sf:
            json.dump(sorted(completed), sf)

        print(
            f"[SupplyBatch {b_idx+1}/{total_batches} | {len(batch)}q] {time.time()-t0:.1f}s "
            f"| ok={ok_cnt} fail={fail_cnt} | +{len(batch_rows)} unique supply places (Total keys={len(seen_keys)})",
            flush=True,
        )
        if fail_cnt > len(batch) * 0.25:
            print("Cooling down 25s on transient errors...", flush=True)
            time.sleep(25)
        else:
            time.sleep(1.0)


if __name__ == "__main__":
    main()
