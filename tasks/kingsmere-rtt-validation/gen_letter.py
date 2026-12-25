"""Render signoff.png: the signed weekly validation sign-off, pasted as a picture on the Validation tab."""
import os, subprocess, design as X
D = os.path.dirname(os.path.abspath(__file__))
rows = "".join(f"<tr><td class=l>{p['id']}</td><td class=l>{p['nhs']}</td><td>{p['spec']}</td><td>{p['isp_date']:%d/%m/%Y}</td><td class=l>Harlow Vale Treatment Centre (insourcing)</td></tr>" for p in X.T4)
html = f"""<!doctype html><html><head><meta charset=utf-8><style>
body{{margin:0;background:#d9d9d3;font-family:Arial,Helvetica,sans-serif}}
.pg{{width:780px;margin:12px;background:#fcfcf8;padding:28px 38px 24px 38px;box-shadow:1px 2px 4px #999;transform:rotate(0.35deg);color:#1b1b1b}}
.org{{font:bold 15px Arial;color:#2a4d7a}} .sub{{font:12px Arial;color:#555;margin-bottom:14px}}
h3{{font:bold 15px Arial;margin:10px 0 6px 0}} p{{font:13.5px/1.45 Georgia,serif;margin:6px 0}}
table{{border-collapse:collapse;margin:8px 0 10px 0;font:12.5px Arial}} td,th{{border:1px solid #777;padding:4px 8px;text-align:center}}
th{{background:#e7e7e0}} td.l{{text-align:left}}
.sig{{display:flex;justify-content:space-between;margin-top:16px;font:12.5px Arial}} .sig div{{width:46%}}
.ink{{font:italic 23px 'Segoe Script','Brush Script MT',cursive;color:#1f3a7a;height:28px}}
.ref{{font:10.5px Arial;color:#666;margin-top:12px}}
</style></head><body><div class=pg>
<div class=org>Kingsmere University Hospitals NHS Trust</div>
<div class=sub>Elective Access Team &middot; RTT validation &middot; week ending 30/09/2026</div>
<h3>Validation sign-off &ndash; pathways closed on review</h3>
<p>The pathways below were reviewed against the independent sector insourcing returns. Each patient received first definitive treatment on the date shown, so the RTT clock stopped on that date. The PAS outcome has not yet been keyed.</p>
<table><tr><th>Pathway</th><th>NHS number</th><th>Spec</th><th>Treated</th><th>Provider</th></tr>{rows}</table>
<p>All other pathways reviewed this week remain open as reported.</p>
<div class=sig><div><div class=ink>J. Pemberton</div>Jo Pemberton<br>RTT Validation Lead</div>
<div><div class=ink>A. Osei</div>Dr Amara Osei<br>Deputy Director of Operations, Planned Care</div></div>
<div class=ref>KUH/EAT/VAL/2026-39 &middot; Signed 01/10/2026</div>
</div></body></html>"""
open(os.path.join(D, "signoff.html"), "w").write(html)
subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars", "--window-size=860,410",
                "--screenshot=" + os.path.join(D, "signoff.png"), "file://" + os.path.join(D, "signoff.html")], capture_output=True)
print("signoff.png", os.path.getsize(os.path.join(D, "signoff.png")))
