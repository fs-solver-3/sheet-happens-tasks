"""v4 - Tarrant Valley LTL statement check for Brannock Fixtures. D: unwritten weight-break (deficit) rating, proven by the paid history.
B: two reweigh certificates filed under transposed PROs (scale date + pieces and ZIP prove it). C: discount changes by pickup date."""
import random, datetime as dt
D = dt.date; FUELS = {1: .184, 2: .186, 3: .191, 4: .195, 5: .198, 6: .202, 7: .206, 8: .211, 9: .215, 10: .215}; MIN = 88.0; STMT = "TV-60418"
BRK = [0, 500, 1000, 2000, 5000]
RATES = {1: [61.20, 49.80, 39.40, 33.10, 24.90], 2: [74.60, 60.90, 47.70, 40.30, 30.20], 3: [89.10, 72.40, 57.60, 48.20, 36.50], 4: [104.80, 85.30, 67.20, 56.90, 42.70]}
DISC = [(D(2026, 1, 1), 0.62), (D(2026, 10, 1), 0.64)]
def r2(x): return round(x + 1e-9, 2)
def charge(w, z, day, deficit=True, newdisc=True, fuel=True):
    d = [p for s, p in DISC if s <= day][-1] if newdisc else DISC[0][1]
    own = max(i for i, b in enumerate(BRK) if b <= w); R = RATES[z]
    g = [r2(max(w, BRK[i]) * R[i] / 100) for i in (range(own, 5) if deficit else [own])]
    line = max(r2(min(g) * (1 - d)), MIN); return r2(line + r2(line * FUELS[day.month])) if fuel else line
# pro suffix: (zone, bol weight, role)  roles: D deficit, N plain, O plain in October
S = {1:(2,610,"N"),2:(1,930,"D"),3:(3,2610,"N"),4:(2,1790,"D"),5:(4,460,"D"),6:(1,1240,"N"),7:(3,4120,"D"),8:(2,320,"N"),9:(4,1830,"D"),10:(1,3010,"N"),
 11:(2,960,"D"),12:(3,1310,"B"),13:(1,2280,"B"),14:(4,710,"N"),15:(2,4350,"D"),16:(1,1150,"N"),17:(3,945,"D"),18:(2,2900,"N"),19:(4,1420,"N"),20:(1,1760,"D"),
 21:(2,1290,"B"),22:(3,655,"N"),23:(1,2450,"N"),24:(2,1380,"R"),25:(4,2150,"N"),26:(3,1100,"R"),27:(1,590,"O"),28:(2,2350,"O"),29:(3,1210,"O"),30:(4,3050,"O"),31:(2,2240,"B"),32:(1,1330,"O"),33:(3,690,"O")}
def day(k): return D(2026, 9, 28) if k <= 13 else D(2026, 9, 29) if k <= 20 else D(2026, 9, 30) if k <= 26 else D(2026, 10, 1) if k <= 31 else D(2026, 10, 2)
CITY = {1: [("Dayton, OH", "45402"), ("Fort Wayne, IN", "46802"), ("Toledo, OH", "43604")], 2: [("Louisville, KY", "40202"), ("Grand Rapids, MI", "49503"), ("Pittsburgh, PA", "15222")],
 3: [("Nashville, TN", "37203"), ("Milwaukee, WI", "53202"), ("St. Louis, MO", "63103")], 4: [("Kansas City, MO", "64106"), ("Atlanta, GA", "30303"), ("Charlotte, NC", "28202")]}
B = []
rng = random.Random(418)
for k, (z, w, role) in S.items():
    c = CITY[z][k % 3]; B.append(dict(pro=f"4811{k:02d}", k=k, zone=z, w=w, role=role, day=day(k), city=c[0], zip=c[1], pcs=2 + (k * 7) % 11))
BY = {b["pro"]: b for b in B}
# certificates: filed under, true pro, certified weight, scale date
CERT = [("481124", "481124", 1510, D(2026, 9, 30)), ("481121", "481112", 1180, D(2026, 9, 28)), ("481131", "481113", 2090, D(2026, 9, 28)), ("481126", "481126", 1240, D(2026, 9, 30))]
for f, t, w, d in CERT:
    assert d >= BY[t]["day"]
    if f != t: assert d < BY[f]["day"] and sorted(f) == sorted(t) and (BY[f]["pcs"], BY[f]["zip"]) != (BY[t]["pcs"], BY[t]["zip"])
def solve(miss=()):
    o = {}
    for b in B:
        w = b["w"]
        for f, t, cw, d in CERT:
            if (f if "B" in miss else t) == b["pro"]: w = cw if "R" not in miss else w
        o[b["pro"]] = charge(w, b["zone"], b["day"], "D" not in miss, "C" not in miss)
    t = r2(sum(o.values())); return o, t
BILLED = {b["pro"]: charge(b["w"], b["zone"], b["day"], False, False, False) for b in B}; NL = r2(sum(BILLED.values())); FB = r2(NL * .215); TB = r2(NL + FB)
golden, GT = solve(); naive, NT = solve("DBC"); OVER = r2(TB - GT)
HIST = []; d = D(2026, 1, 5); pro = 470200
while d < D(2026, 9, 1):
    if d.weekday() < 5:
        for _ in range(rng.randint(1, 2)):
            z = rng.randint(1, 4); w = rng.choice([rng.randint(150, 4900), rng.randint(300, 2400)]); pro += rng.randint(9, 33); c = rng.choice(CITY[z])
            HIST.append((str(pro), d, c[0], c[1], z, rng.randint(1, 14), w, charge(w, z, d), d + dt.timedelta(days=28)))
    d += dt.timedelta(days=1)
NDEF = sum(charge(h[6], h[4], h[1], False) != h[7] for h in HIST)
for b in B:
    p = b["pro"]; df = charge(b["w"], b["zone"], b["day"], False) != charge(b["w"], b["zone"], b["day"])
    assert df == (b["role"] == "D"), (p, b["role"], df)
if __name__ == "__main__":
    print("billed", TB, "golden", GT, "over", OVER, "naive", NT, "hist", len(HIST), "deficit rows", NDEF)
