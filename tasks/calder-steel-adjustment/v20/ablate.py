import design as X
def line(miss=()):
    avg = {(0,0): X.Q2_AVG, (1,0): X.Q2_PUB, (0,1): X.Q2_COMM, (1,1): X.Q2_COMM_PUB}[("T2" in miss, "T13" in miss)]
    q3asn = {s["asn"] for s in X.SHIP if X.Q3a <= s["date"] <= X.Q3b}
    out = {}
    for cp in X.SHIPPING:
        dkey = (lambda s: s["invdate"]) if "T3" in miss else (lambda s: X.shown(s) if (s in X.N7 and "N7" in miss) or (s in (X.DK1, X.DK2) and "N3" in miss) else s["date"])
        q = sum(s["qty"] for s in X.SHIP if (s["cust"].startswith("NVS") if "T5" in miss else s["cust"] == "NVS-LAN")
                and s["cpart"] == cp and X.Q3a <= dkey(s) <= X.Q3b and ("T6" in miss or not s["nc"])
                and not (s is X.MK1 and "T7" in miss) and not (s is X.MK2 and "T8" in miss) and ("T10" in miss or not s.get("void")))
        if "N1" in miss: q += sum(s["qty"] for s in X.SHIP if s["asn"] in X.REPOST and s["cpart"] == cp)
        if "N5" in miss: q -= sum(s["qty"] for s in X.N5 if s["cpart"] == cp)
        if "T4" in miss:      # nets every return dated in Q3 (incl. the one against a June shipment)
            q -= sum(r["qty"] for r in X.RMAS if r["cust"] == "NVS-LAN" and r["cpart"] == cp and X.Q3a <= r["date"] <= X.Q3b)
        elif "T4b" in miss:   # nets no returns
            pass
        else:
            q -= sum(r["qty"] for r in X.RMAS if r["cust"] == "NVS-LAN" and r["cpart"] == cp and r["asn"] in q3asn)
        a = X.adj(cp, avg, cap="T1" in miss, as_listed="T11" in miss)
        out[cp] = (q, a, X.amt(q, a))
    tot = X.hu(sum(X.Decimal(repr(v[2])) for v in out.values()))
    return out, tot, X.hu(X.Decimal(repr(tot)) - X.Decimal(repr(X.INTERIM)))
if __name__ == "__main__":
    G, gt, gb = line()
    for T in ["T1", "T2", "T3", "T4", "T4b", "T5", "T6", "T7", "T8", "T10", "T13", "N1", "N3", "N5", "N7"]:
        A, at, ab = line((T,))
        hit = [(cp, A[cp][0] - G[cp][0], round(A[cp][1] - G[cp][1], 4), round(A[cp][2] - G[cp][2], 2)) for cp in X.SHIPPING if A[cp] != G[cp]]
        print(T, "total", round(at - gt, 2), hit)
