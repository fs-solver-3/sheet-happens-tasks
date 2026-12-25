"""v3 - Harborne invoice HL-24117, answer by consignee. A: re-posted loads (pallet labels overlap). B: returns filed under a
transposed consignment (date + labels prove it). D: whole-row struck CV entry on the Zone map, region fallback. E: letter picture.
Support: Marrick account rate, cancelled booking."""
import random, datetime as dt
D = dt.date; FUEL = 0.09; INVOICE_NO = "HL-24117"; INV_DATE = D(2026, 11, 23); WEEK = D(2026, 11, 16)
RATE = {"A": 62.0, "B": 78.0, "C": 95.0}; ACCT = {"Marrick Stores": 70.0}
def r2(x): return round(x + 1e-9, 2)
# area: (region, zone in map); CV row is struck
ZMAP = {"B": ("Midlands", "A"), "BN": ("South East", "C"), "BS": ("South West", "B"), "CA": ("North West", "C"), "CF": ("Wales", "B"), "CV": ("Midlands", "B"),
 "CW": ("North West", "A"), "DE": ("Midlands", "A"), "EX": ("South West", "C"), "GL": ("South West", "B"), "IP": ("East", "C"), "LE": ("Midlands", "B"),
 "LN": ("East", "B"), "LS": ("Yorkshire", "B"), "M": ("North West", "A"), "NE": ("North East", "C"), "NG": ("Midlands", "B"), "NN": ("Midlands", "B"),
 "NR": ("East", "C"), "OX": ("South East", "B"), "PL": ("South West", "C"), "PR": ("North West", "B"), "RG": ("South East", "B"), "S": ("Yorkshire", "A"),
 "SA": ("Wales", "C"), "ST": ("Midlands", "A"), "TQ": ("South West", "C"), "TR": ("South West", "C"), "WV": ("Midlands", "A"), "YO": ("Yorkshire", "B")}
REGION = {"East": "C", "Midlands": "A", "North East": "C", "North West": "B", "South East": "B", "South West": "C", "Wales": "C", "Yorkshire": "B"}
STRUCK = "CV"; LETTER = ("EX", "TQ")
def area(pc): return pc.split()[0].rstrip("0123456789")
CUST = {  # name: town, postcode, km
 "Oakleigh Tiles": ("Leek", "ST13 6LP", 18), "Marrick Stores": ("Gateshead", "NE8 3HU", 278), "Hartwell Homeware": ("Rugby", "CV21 1QN", 98),
 "Brindle & Co": ("Coventry", "CV6 5RS", 92), "Arden Floors": ("Leamington Spa", "CV31 3NF", 101), "Avon Tile Depot": ("Stratford-upon-Avon", "CV37 9NJ", 109),
 "Dartmoor Kilns": ("Bovey Tracey", "TQ13 9AL", 312), "Exe Valley Tiles": ("Exeter", "EX2 8PW", 288), "Plymouth Build Supplies": ("Plymouth", "PL6 7BQ", 356),
 "Garrick Trade": ("Stafford", "ST16 3DE", 25), "Fenwick Supply": ("Northampton", "NN5 7QP", 126), "Trent Vale Tiles": ("Lincoln", "LN6 3QX", 143),
 "Severn Bathrooms": ("Gloucester", "GL2 5EU", 154), "Pennine Floors": ("Leeds", "LS11 5TD", 137), "Thames Interiors": ("Reading", "RG2 0TG", 220),
 "Ouse Home Centre": ("York", "YO30 4XL", 173), "Soar Supplies": ("Leicester", "LE4 9LN", 84)}
L = [ # consignee, pallets
 "Oakleigh Tiles,7", "Oakleigh Tiles,5", "Marrick Stores,9", "Hartwell Homeware,6", "Fenwick Supply,18", "Soar Supplies,8", "Soar Supplies,5",
 "Dartmoor Kilns,11", "Brindle & Co,9", "Fenwick Supply,11", "Fenwick Supply,7", "Severn Bathrooms,13", "Thames Interiors,12",
 "Trent Vale Tiles,14", "Garrick Trade,6", "Arden Floors,8", "Hartwell Homeware,9", "Trent Vale Tiles,6", "Trent Vale Tiles,8",
 "Plymouth Build Supplies,8", "Pennine Floors,15", "Avon Tile Depot,7", "Exe Valley Tiles,10", "Brindle & Co,4", "Severn Bathrooms,6", "Oakleigh Tiles,9", "Pennine Floors,5",
 "Soar Supplies,7", "Thames Interiors,5", "Arden Floors,6", "Ouse Home Centre,16", "Hartwell Homeware,5", "Ouse Home Centre,4", "Avon Tile Depot,3"]
LINES = []
def day(k): return 16 if k <= 13 else 17 if k <= 19 else 18 if k == 20 else 19 if k <= 27 else 20
for k, s in enumerate(L, 1):
    n, p = s.split(","); LINES.append(dict(id=f"HL-61{k:02d}", name=n, pal=int(p), day=D(2026, 11, day(k))))
BY = {l["id"]: l for l in LINES}
REPOST = {"HL-6105": ("HL-6110", "HL-6111"), "HL-6114": ("HL-6118", "HL-6119")}
PIECES = [p for v in REPOST.values() for p in v]
CANCEL = "HL-6115"
# load refs and pallet labels
lab = 40121; load = {}; ln = 4402
for l in LINES:
    key = (l["name"], l["day"])
    if key not in load: load[key] = f"L-{ln}"; ln += 3
    l["load"] = load[key]
    if l["id"] in PIECES or l["id"] == CANCEL: continue
    l["lab"] = (lab, lab + l["pal"] - 1); lab += l["pal"]
for t, ps in REPOST.items():
    s = BY[t]["lab"][0]
    for p in ps: BY[p]["lab"] = (s, s + BY[p]["pal"] - 1); s += BY[p]["pal"]
    assert s - 1 == BY[t]["lab"][1] and len({BY[x]["load"] for x in (t,) + ps}) == 1
# returns: (filed under, true, pallets, date)
RETURNS = [("HL-6107", "HL-6107", 2, D(2026, 11, 18)), ("HL-6121", "HL-6112", 4, D(2026, 11, 18)), ("HL-6131", "HL-6113", 5, D(2026, 11, 18)),
           ("HL-6120", "HL-6120", 1, D(2026, 11, 20)), ("HL-6126", "HL-6126", 3, D(2026, 11, 23))]
for f, t, n, d in RETURNS:
    assert d > BY[t]["day"]
    if f != t: assert d < BY[f]["day"] and sorted(f) == sorted(t)
def zone(name, miss):
    a = area(CUST[name][1]); z = ZMAP[a][1]
    if a == STRUCK and "D" not in miss: z = REGION[ZMAP[a][0]]
    if a in LETTER and "E" not in miss: z = "B"
    return z
def solve(miss=()):
    out = {}
    for n in CUST:
        pal = sum(l["pal"] for l in LINES if l["name"] == n and not (l["id"] in PIECES and "A" not in miss) and not (l["id"] == CANCEL and "X" not in miss))
        for f, t, k, d in RETURNS:
            if BY[f if "B" in miss else t]["name"] == n: pal -= k
        z = zone(n, miss); rt = ACCT[n] if n in ACCT and "M" not in miss else RATE[z]
        out[n] = (z, pal, r2(r2(pal * rt) * (1 + FUEL)))
    tot = r2(sum(v[2] for v in out.values())); return out, tot, r2(INVOICED - tot)
FREIGHT = r2(sum(l["pal"] * RATE[ZMAP[area(CUST[l["name"]][1])][1]] for l in LINES)); FUEL_INV = r2(FREIGHT * FUEL); INVOICED = r2(FREIGHT + FUEL_INV)
golden, G_TOTAL, G_SHORT = solve(); naive, N_TOTAL, N_SHORT = solve("ABDEXM")
# ---------- noise ----------
rng = random.Random(2611)
TOWN = {"Derby": ("DE", 56), "Nottingham": ("NG", 85), "Leicester": ("LE", 84), "Birmingham": ("B", 73), "Wolverhampton": ("WV", 55), "Crewe": ("CW", 27), "Manchester": ("M", 72),
 "Leeds": ("LS", 137), "Sheffield": ("S", 82), "York": ("YO", 173), "Bristol": ("BS", 205), "Gloucester": ("GL", 154), "Reading": ("RG", 220), "Oxford": ("OX", 178), "Cardiff": ("CF", 232),
 "Swansea": ("SA", 262), "Norwich": ("NR", 285), "Ipswich": ("IP", 290), "Newcastle": ("NE", 280), "Carlisle": ("CA", 232), "Truro": ("TR", 412), "Torquay": ("TQ", 330), "Barnstaple": ("EX", 320),
 "Plymouth": ("PL", 356), "Brighton": ("BN", 315), "Lincoln": ("LN", 143), "Preston": ("PR", 118)}
PFX = ["Tile", "Build", "Home", "Bathroom", "Floor", "Trade", "Interiors", "DIY"]; SFX = ["Centre", "Depot", "Ltd", "Warehouse", "Direct", "Store", "Merchants"]
cons = [(n, v[0], v[1], v[2]) for n, v in CUST.items()]; used = set(CUST)
while len(cons) < 110:
    t = rng.choice(list(TOWN)); n = f"{t} {rng.choice(PFX)} {rng.choice(SFX)}"
    if n in used: continue
    used.add(n); a, km = TOWN[t]; cons.append((n, t, f"{a}{rng.randint(1, 29)} {rng.randint(1, 9)}{rng.choice('ABDEFGHJLN')}{rng.choice('PQRSTUWXYZ')}", km + rng.randint(-4, 4)))
rng.shuffle(cons); CONS = []; c = 1000
for r in cons: c += rng.randint(1, 5); CONS.append((f"C-{c}",) + r)
CODE = {r[1]: r[0] for r in CONS}
raw = []; d = D(2026, 1, 5)
while d <= D(2026, 11, 20):
    if d.weekday() < 5:
        for _ in range(rng.randint(2, 5)):
            car = rng.choices(["Harborne Logistics", "Delmont Freight", "Kerr Pallet Network"], [5, 3, 2])[0]; k = rng.choice(CONS)
            if car[0] == "H" and d >= WEEK: continue
            raw.append([d, "", car, "", k[0], k[1], rng.randint(3, 22), "Main works" if rng.random() < .7 else "Longton store", "Cancelled" if rng.random() < .025 else "Collected", ""])
        for l in LINES:
            if l["day"] == d: raw.append([d, "", "Harborne Logistics", l["id"], CODE[l["name"]], l["name"], l["pal"], "Main works", "Cancelled" if l["id"] == CANCEL else "Collected", l["load"]])
    d += dt.timedelta(days=1)
pre = [r for r in raw if r[2][0] == "H" and not r[3]]
for k, r in enumerate(pre): r[3] = f"HL-{6100 - len(pre) + k}"; r[9] = f"L-{4399 - 3 * (len(pre) - 1 - k)}"
nx = {"Delmont Freight": 81000, "Kerr Pallet Network": 330000}
for k, r in enumerate(raw):
    r[1] = f"B{40101 + k}"
    if not r[3]: nx[r[2]] += rng.randint(1, 3); r[3] = ("DF" if r[2][0] == "D" else "KPN-") + str(nx[r[2]])
LOG = raw
if __name__ == "__main__":
    print("invoiced", INVOICED, "payable", G_TOTAL, "short", G_SHORT, "naive", N_TOTAL, "rows", len(LOG))
    for n in CUST: print(n, golden[n], naive[n])
