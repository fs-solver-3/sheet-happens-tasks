"""Ravelstone Foods - August 2026 DUoS shadow bill (energy).

Builds the data deterministically, computes the golden answer and the
falls-for-every-trap answer, and writes workbook.xlsx + figures.json.

Rules follow the UKPN South Eastern Power Networks LC14 charging statement,
effective 1 April 2026 (v1.3): clauses 2.37-2.53 and Annex 1 (LV Site Specific).
"""
import json, math, random, datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(26082026)

# ---------------------------------------------------------------- tariff
RATES = {  # LV Site Specific, SEPN 2026/27, p/kWh, p/MPAN/day, p/kVA/day, p/kVArh
    "red": 11.311, "amber": 0.389, "green": 0.121,
    "cap": 8.57, "exc": 8.57, "react": 0.361,
}
FIXED = {"No Residual": 20.81, "Band 1": 46.56, "Band 2": 65.81, "Band 3": 89.87, "Band 4": 182.28}
LLFC = {"No Residual": 70, "Band 1": 71, "Band 2": 72, "Band 3": 73, "Band 4": 74}
K = 0.33   # sqrt(1/0.95^2 - 1) to two decimal places (clause 2.52)

DAYS = [dt.date(2026, 8, 1) + dt.timedelta(d) for d in range(31)]
BANK_HOL = {dt.date(2026, 8, 31)}


def band(day, sp):
    if day.weekday() >= 5:
        return "green"
    if 33 <= sp <= 38:
        return "red"
    if 15 <= sp <= 32 or 39 <= sp <= 46:
        return "amber"
    return "green"


def mpan(core12):
    primes = [3, 5, 7, 13, 17, 19, 23, 29, 31, 37, 41, 43]
    s = sum(int(c) * p for c, p in zip(core12, primes))
    return core12 + str(s % 11 % 10)


# ---------------------------------------------------------------- sites
SITES = [
    # name, residual band, MIC kVA, list of (mpan, serial, CT ratio text, multiplier)
    dict(name="Ashford", band="Band 2", mic=1200,
         meters=[(mpan("190004417362"), "K19A04217", "400/5", 80)]),
    dict(name="Sittingbourne", band="Band 2", mic=950,
         meters=[(mpan("190006120835"), "K17B11904", "500/5", 100)]),
    dict(name="Hastings", band="Band 3", mic=880,
         meters=[(mpan("190002985514"), "K18C30561", "300/5", 60),
                 (mpan("190002985523"), "K18C30577", "400/5", 80)]),
    dict(name="Crawley", band="Band 3", mic=1100,
         meters=[(mpan("190008833106"), "K20D07745", "800/5", 160)]),
    dict(name="Maidstone", band="Band 4", mic=1250,
         meters=[(mpan("190001276649"), "K16E52210", "1000/5", 200)]),
]
ASH_CHANGE = (dt.date(2026, 8, 12), 22)   # first HH (10:30) recorded on the new 600/5 CTs
ASH_NEW_MULT = 100
SIT_GAP_DAY = dt.date(2026, 8, 21)
CRAWLEY_EVENT = (dt.date(2026, 8, 1), 21)  # Sat 10:00, capacitor bank tripped on a compressor start
CRAWLEY_SWAP_DAY = dt.date(2026, 8, 1)       # this day's rows are dated month first (08/01/2026) in the download
MAID_NEW_MIC = 900
REG_MIC = {"Ashford": 1100, "Crawley": 1000}   # site register not updated for the 1 July 2026 increases
MIC_UP_FROM = dt.date(2026, 7, 1)
MTD_SHOWN = {mpan("190002985523"): ("300/5", 60)}   # meter details on file (wrong for the second incomer)
SIT_NEW_MIC = 850
ASH_EVENT = (dt.date(2026, 8, 20), 30)   # 14:30, new chiller line start-up
MAID_EVENT = (dt.date(2026, 8, 25), 28)  # 13:30, line trial after the closure


def profile(day, sp, base, peak):
    """Factory load, primary kWh per half hour."""
    wk = day.weekday() < 5 or day in BANK_HOL and False
    hour = (sp - 1) / 2
    if day.weekday() < 5:
        if 6 <= hour < 22:
            lvl = peak * (0.86 + 0.10 * math.sin((hour - 6) / 16 * math.pi))
        else:
            lvl = base
    else:
        lvl = base * 1.15 if 7 <= hour < 15 and day.weekday() == 5 else base
    return lvl * random.uniform(0.95, 1.05)


def q(x, mult):
    """primary -> stored meter units (3 dp) -> primary as the data implies."""
    m = round(x / mult, 3)
    return m


rows = []   # (mpan, date, sp, ai_m, ri_m, re_m, status, received)
truth = {}  # mpan -> list of (day, sp, AI, RI, RE) primary, as finally valid

for s in SITES:
    for (mp, serial, ct, mult) in s["meters"]:
        truth[mp] = []
        for day in DAYS:
            for sp in range(1, 49):
                n = s["name"]
                if n == "Ashford":
                    ai = profile(day, sp, 150, 405)
                    tanp = random.uniform(0.27, 0.36)
                    ri, re_ = ai * tanp, 0.0
                elif n == "Sittingbourne":
                    ai = profile(day, sp, 120, 300)
                    tanp = random.uniform(0.34, 0.46)
                    ri, re_ = ai * tanp, 0.0
                elif n == "Hastings":
                    hour = (sp - 1) / 2
                    if mp.endswith(s["meters"][0][0][-1]) and mp == s["meters"][0][0]:
                        ai = profile(day, sp, 60, 210)
                        ri, re_ = ai * random.uniform(0.40, 0.50), 0.0
                    else:
                        ai = profile(day, sp, 45, 150)
                        if hour < 6 or hour >= 22 or day.weekday() >= 5:
                            ri, re_ = 0.0, ai * random.uniform(0.75, 0.95)   # over-compensated capacitor bank
                        else:
                            ri, re_ = ai * random.uniform(0.10, 0.20), 0.0
                elif n == "Crawley":
                    ai = profile(day, sp, 170, 440)
                    ai = min(ai, 489.0)
                    ri, re_ = ai * random.uniform(0.18, 0.25), 0.0
                    if (day, sp) == CRAWLEY_EVENT:
                        ai, ri = 448.0, 264.0
                else:  # Maidstone
                    closed = day >= dt.date(2026, 8, 8)   # compressor house shut from Sat 8 Aug
                    ai = profile(day, sp, 150, 375) if closed else profile(day, sp, 210, 505)
                    ri, re_ = ai * random.uniform(0.24, 0.31), 0.0
                    if (day, sp) == MAID_EVENT:
                        ai, ri = 452.8, 118.0
                if n == "Ashford" and (day, sp) >= ASH_CHANGE:
                    ai, ri = ai * 1.25, ri * 1.25   # chiller line load from 12 Aug
                if n == "Ashford" and (day, sp) == ASH_EVENT:
                    ai, ri = 540.0, 121.5
                if n == "Ashford" and day == ASH_CHANGE[0] and sp in (20, 21):
                    f = 0.30 if sp == 20 else 0.0   # planned outage 09:40-10:25 for the CT change
                    ai, ri = ai * f, ri * f
                m_used = mult
                if n == "Ashford" and (day, sp) >= ASH_CHANGE:
                    m_used = ASH_NEW_MULT
                ai_m, ri_m, re_m = q(ai, m_used), q(ri, m_used), q(re_, m_used)
                if n == "Crawley" and (day, sp) == CRAWLEY_EVENT:
                    ai_m, ri_m = 2.8, 1.65
                if mp == s["meters"][0][0] and n == "Hastings" and (day, sp) == (dt.date(2026, 8, 4), 34):
                    ai_m = round(ai_m + 0.001, 3)   # keeps the site total clear of a half penny
                if n == "Crawley" and (day, sp) == (dt.date(2026, 8, 3), 34):
                    ai_m = round(ai_m + 0.000, 3)   # (v8: nudge removed; total clear of a half penny without it)
                if n == "Ashford" and (day, sp) == ASH_EVENT:
                    ai_m, ri_m = 5.4, 1.215
                status = "A"
                rec = day + dt.timedelta(days=1)
                if n == "Sittingbourne" and day == SIT_GAP_DAY:
                    # comms failure: the collector first sent an estimate (copy of Friday 14 Aug)
                    status = "E"
                    rec = dt.date(2026, 8, 22)   # estimate sent while the meter could not be dialled
                rows.append([mp, day, sp, ai_m, ri_m, re_m, status, rec])
                truth[mp].append([day, sp,
                                  round(ai_m * m_used, 4), round(ri_m * m_used, 4), round(re_m * m_used, 4)])

# Sittingbourne 21 Aug: estimate = 14 Aug values, actual arrives 24 Aug (appended at the end of the download)
sit = SITES[1]["meters"][0]
sit_mp, sit_mult = sit[0], sit[3]
est_src = {r[2]: r for r in rows if r[0] == sit_mp and r[1] == dt.date(2026, 8, 14)}
appended = []
for r in rows:
    if r[0] == sit_mp and r[1] == SIT_GAP_DAY:
        actual = (r[3], r[4], r[5])
        src = est_src[r[2]]
        r[3], r[4], r[5] = src[3], src[4], src[5]          # estimate shown in the main block
        # actual day was heavier: line 3 changeover ran a double shift
        a_ai = round(actual[0] * (1.22 if 15 <= r[2] <= 44 else 1.0), 3)
        a_ri = round(actual[1] * (1.30 if 15 <= r[2] <= 44 else 1.0), 3)
        appended.append([sit_mp, r[1], r[2], a_ai, a_ri, 0.0, "A", dt.date(2026, 8, 24)])
rows.extend(appended)
# truth for Sittingbourne 21 Aug = the actual (appended) rows
tsit = truth[sit_mp]
for a in appended:
    for t in tsit:
        if t[0] == a[1] and t[1] == a[2]:
            t[2], t[3], t[4] = round(a[3] * sit_mult, 4), round(a[4] * sit_mult, 4), 0.0


# ---------------------------------------------------------------- calculators
def series_from_rows(mp, mult_fn, pick):
    """Build HH primary series from the download rows. pick: 'actual'|'all'|'first'."""
    out = []
    seen = {}
    for r in rows:
        if r[0] != mp:
            continue
        key = (r[1], r[2])
        if pick == "actual":
            if r[6] == "E" and any(x[0] == mp and (x[1], x[2]) == key and x[6] == "A" for x in appended):
                continue
        if pick == "first" and key in seen:
            continue
        seen[key] = 1
        m = mult_fn(r[1], r[2])
        out.append([r[1], r[2], round(r[3] * m, 4), round(r[4] * m, 4), round(r[5] * m, 4)])
    return out


def aggregate(series_list):
    acc = {}
    for ser in series_list:
        for d, sp, ai, ri, re_ in ser:
            a = acc.setdefault((d, sp), [0.0, 0.0, 0.0])
            a[0] += ai; a[1] += ri; a[2] += re_
    return [[d, sp, *v] for (d, sp), v in sorted(acc.items())]


def chargeable_kvarh(ser):
    return sum(max(max(ri, re_) - K * ai, 0.0) for _, _, ai, ri, re_ in ser)


def max_kva(ser):
    return max(2 * math.sqrt(ai ** 2 + max(ri, re_) ** 2) for _, _, ai, ri, re_ in ser)


def band_kwh(ser):
    b = {"red": 0.0, "amber": 0.0, "green": 0.0}
    for d, sp, ai, *_ in ser:
        b[band(d, sp)] += ai
    return b


def duos_pence(n_mpan, fixed, mic, exc_kva, bands, kvarh):
    return (n_mpan * fixed * 31 + mic * RATES["cap"] * 31 + exc_kva * RATES["exc"] * 31
            + sum(bands[k] * RATES[k] for k in bands) + kvarh * RATES["react"])


def site_result(name, ser, n_mpan, fixed, mic, kvarh=None, mkva=None):
    kwh = sum(x[2] for x in ser)
    kv = chargeable_kvarh(ser) if kvarh is None else kvarh
    mk = max_kva(ser) if mkva is None else mkva
    exc = max(mk - mic, 0.0)
    p = duos_pence(n_mpan, fixed, mic, exc, band_kwh(ser), kv)
    return dict(site=name, kwh=kwh, kvarh=kv, max_kva=mk, cap_kva=mic, exc_kva=exc, gbp=p / 100.0, pence=p)


def golden():
    res = []
    for s in SITES:
        fixed = FIXED[s["band"]]
        sers = []
        for (mp, _, _, mult) in s["meters"]:
            if s["name"] == "Ashford":
                fn = lambda d, sp, m=mult: ASH_NEW_MULT if (d, sp) >= ASH_CHANGE else m
            else:
                fn = lambda d, sp, m=mult: m
            sers.append(series_from_rows(mp, fn, "actual"))
        ser = aggregate(sers) if len(sers) > 1 else sers[0]
        res.append(site_result(s["name"], ser, len(s["meters"]), fixed, s["mic"]))
    return res


def trap_answer():
    """Falls for every trap: Ashford one multiplier; Sittingbourne sums every row;
    Hastings per MPAN then added; Crawley kVA from kW; Maidstone MIC 900 from the register."""
    res = []
    for s in SITES:
        fixed = FIXED[s["band"]]
        n = s["name"]
        if n == "Hastings":
            sers = [series_from_rows(mp, lambda d, sp, m=MTD_SHOWN.get(mp, (None, mult))[1]: m, "actual") for (mp, _, _, mult) in s["meters"]]
            agg = aggregate(sers)
            kv = sum(chargeable_kvarh(x) for x in sers)
            mk = sum(max_kva(x) for x in sers)
            res.append(site_result(n, agg, 2, fixed, s["mic"], kvarh=kv, mkva=mk))
            continue
        mp, _, _, mult = s["meters"][0]
        ser = series_from_rows(mp, lambda d, sp, m=mult: m, "all")
        if n == "Crawley":
            ser = [x for x in ser if x[0] != CRAWLEY_SWAP_DAY]   # out-of-month rows dropped
            mk = max(2 * x[2] for x in ser)
            res.append(site_result(n, ser, 1, fixed, REG_MIC[n], mkva=mk))
        elif n == "Maidstone":
            res.append(site_result(n, ser, 1, fixed, MAID_NEW_MIC))
        elif n == "Sittingbourne":
            res.append(site_result(n, ser, 1, fixed, SIT_NEW_MIC))
        else:
            res.append(site_result(n, ser, 1, fixed, REG_MIC.get(n, s["mic"])))
    return res


if __name__ == "__main__":
    g, t = golden(), trap_answer()
    for a, b in zip(g, t):
        print(a["site"])
        for k in ("kwh", "kvarh", "max_kva", "cap_kva", "exc_kva", "gbp"):
            print(f"   {k:8s} golden {a[k]:14.4f}   trap {b[k]:14.4f}")
        frac = (a["pence"] * 1) % 1
        print(f"   pence frac {frac:.3f}  (avoid ~0.5)")
    print("TOTAL golden", round(sum(round(x['gbp'], 2) for x in g), 2), " trap", round(sum(round(x['gbp'], 2) for x in t), 2))
    json.dump({"golden": g, "trap": t}, open(os.path.join(HERE, "figures.json"), "w"), indent=1, default=str)
