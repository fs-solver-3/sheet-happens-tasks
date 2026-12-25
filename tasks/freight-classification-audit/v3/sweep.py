"""Generic checks a solver might run; uses only workbook.xlsx."""
import sys, os, itertools, collections; sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
wb = openpyxl.load_workbook(os.path.join(os.path.dirname(os.path.abspath(__file__)), "workbook.xlsx"), data_only=True)
g = lambda s, a: [r for r in wb[s].iter_rows(min_row=a, values_only=True) if r[0]]
inv = [r for r in g("Invoice", 5) if str(r[0]).startswith("HL-")]; pod = {r[0]: r for r in g("POD returns", 5)}; log = {r[3]: r for r in g("Despatch log", 3)}; ret = g("Returns log", 5)
lab = lambda s: (int(s.split("-")[0][1:]), int(s.split("-")[-1][1:]))
print("identical invoice rows:", [k for k, v in collections.Counter(r[1:] for r in inv).items() if v > 1])
grp = collections.defaultdict(list); [grp[r[2]].append(r) for r in inv]
print("line = sum of others in load:", [(a[0], [x[0] for x in c]) for v in grp.values() for a in v for k in (2, 3) for c in itertools.combinations([x for x in v if x != a], k) if sum(x[4] for x in c) == a[4]])
P = [(k, *lab(r[4])) for k, r in pod.items()]
print("label overlaps:", [(a[0], b[0]) for a, b in itertools.combinations(P, 2) if a[1] <= b[2] and b[1] <= a[2]])
print("same signer+time+day:", [v for v in (lambda d: [d[k] for k in d if len(d[k]) > 1])({(r[1], r[5], r[6]): [x[0] for x in pod.values() if (x[1], x[5], x[6]) == (r[1], r[5], r[6])] for r in pod.values()})])
print("returned before collected:", [r[1] for r in ret if r[0] < log[r[1]][0]], "| before delivered:", [r[1] for r in ret if r[0] < pod[r[1]][1]])
print("return labels outside own POD:", [r[1] for r in ret if not (lab(pod[r[1]][4])[0] <= lab(r[3])[0] and lab(r[3])[1] <= lab(pod[r[1]][4])[1])])
print("no POD:", [r[0] for r in inv if r[0] not in pod], "| cancelled:", [r[0] for r in inv if log[r[0]][8] == "Cancelled"])
print("struck cells:", [(w.title, c.coordinate) for w in wb for row in w.iter_rows() for c in row if c.value is not None and c.font.strike])
print("images:", [n for n in __import__("zipfile").ZipFile(os.path.join(os.path.dirname(os.path.abspath(__file__)), "workbook.xlsx")).namelist() if "media" in n])
