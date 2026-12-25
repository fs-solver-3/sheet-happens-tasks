import sys, os; sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl, datetime as dt
wb = openpyxl.load_workbook(os.path.join(os.path.dirname(os.path.abspath(__file__)), "workbook.xlsx"), data_only=True)
g = lambda s, a, c: [r for r in wb[s].iter_rows(min_row=a, max_col=c, values_only=True) if r[0] is not None]
R = {r[0]: r[1:] for r in g("Agreement", 5, 6)[:4]}; BK = (0, 500, 1000, 2000, 5000)
F = {r[0].month: r[1] for r in g("Agreement", 24, 2)}
def calc(w, z, d):
    k = .64 if d >= dt.datetime(2026, 10, 1) else .62
    q = round(min(round(max(w, b) * R[z][i] / 100 + 1e-9, 2) for i, b in enumerate(BK) if i == 4 or BK[i + 1] > w) * (1 - k) + 1e-9, 2); q = max(q, 88); return round(q + round(q * F[d.month] + 1e-9, 2) + 1e-9, 2)
bad = [r[0] for r in g("Paid bills", 5, 9) if abs(calc(r[6], r[4], r[1]) - r[7]) > .005]
log = {r[0]: r for r in g("Shipping log", 5, 7)}; W = {p: r[5] for p, r in log.items()}
for r in g("Reweighs", 5, 6):
    c = [p for p, l in log.items() if (l[4], l[3]) == (r[3], r[4]) and l[1] <= r[1] and sorted(p) == sorted(r[2])]; assert len(c) == 1, (r, c); W[c[0]] = r[5]
import design as X
o = {r[0]: calc(W[r[0]], r[3], r[1]) for r in g("Statement", 5, 6)}; t = round(sum(o.values()), 2); s = wb["Statement"].cell(7 + len(o), 6).value
print("paid bills off-rule:", len(bad), "total", t, "over", round(s - t, 2), "VERIFY", "MATCHES" if not bad and o == X.golden and abs(s - t - X.OVER) < .005 else "MISMATCH")
