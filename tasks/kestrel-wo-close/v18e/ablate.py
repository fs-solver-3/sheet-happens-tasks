import design as X
def cost(w, miss=()):
    m=0
    for x in X.ISSUES:
        owner=x["wo"]
        if x is X.TX_ISSUE and "T5" not in miss: owner="WO-26417"
        if x.get("owner") and x.get("otrap") not in miss: owner=x["owner"]
        if owner!=w: continue
        if x is X.DIE_ISSUE and "T10" not in miss: continue
        if x.get("dup") and "T13" not in miss: continue
        L=x["lot"] if "T15" in miss else x.get("true_lot",x["lot"]); u=L["price"]*(L["w_tab"] if "T4" in miss else L["w"])
        if "T1" not in miss: u*=L["fx"]
        if L.get("ipv") and "T21" not in miss: u*=L["ipv"]/L["price"]
        if L["surch"] and "T2" not in miss and not ("T20" in miss and L.get("swap")): u*=1.08
        if "T2x" in miss and L["sup"]=="OVE" and L["recv"]>=X.SURCH_FROM and not L["surch"]: u*=1.08  # received-date misread
        r=X.burden_rate(L["cls"],x["date"],rev="T17" not in miss)
        q=x["qty"] if "T12" in miss else x.get("true_qty",x["qty"])
        m+=q*u*(1+r)
    m+=sum(f["amount"] for f in X.FIN if f["wo"]==w and ("T6" in miss or not f["total_line"]) and ("T8" in miss or not f.get("misposted")))
    return m
def line(miss=()):
    out={}
    for w in X.CLOSED:
        t=cost(w,miss); good=X.WO[w]["qty"] if "T3" in miss else X.WO[w]["good"] - (0 if "T7" in miss else X.QA_SCRAP.get(w,0)) + (sum(r["qty"] for r in X.FG if r["wo"]==w and r.get("misfiled")) if "T9" in miss else 0) + (sum(r["qty"] for r in X.FG if r["wo"]==w and r.get("rerec")) if "T11" in miss else 0)
        out[w]=(round(t,2),round(t/good,2),round(t-X.PRODUCTS[X.WO[w]["prod"]]["std"]*good,2))
    return out
if __name__ == '__main__':
    G=line()
    for T in ["T1","T2","T2x","T3","T4","T5","T6","T7","T8","T9","T10","T11","T12","T13","T14","T15","T16","T17","T20","T21"]:
        A=line((T,))
        hit=[(w,round(A[w][0]-G[w][0],2),round(A[w][1]-G[w][1],2)) for w in X.CLOSED if abs(A[w][0]-G[w][0])>0.005 or abs(A[w][1]-G[w][1])>0.005]
        print(T, hit)
    N=line(("T1","T2","T3","T4","T5","T6"))
    print("naive==draft?", all(abs(N[w][0]-X.naive[w]["total"])<0.01 for w in X.CLOSED))
