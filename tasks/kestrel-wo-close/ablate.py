import design as X
def cost(w, miss=()):
    m=0
    for x in X.ISSUES:
        if x["wo"]!=w or (x is X.DIE_ISSUE and "T6" not in miss): continue
        L=x["lot"]; u=L["price"]*(L["w_tab"] if "T4" in miss else L["w"] if "T7" in miss else L["wa"])
        if "T1" not in miss: u*=L["fx"]
        if L["surch"] and "T2" not in miss: u*=1.08
        if "T2x" in miss and L["sup"]=="OVE" and L["recv"]>=X.SURCH_FROM and not L["surch"] and L["item"] in X.WEIGHT: u*=1.08
        m+=x["qty"]*u*(1+X.burden_rate(L["cls"],x["date"]))
    return m+sum(f["amount"] for f in X.FIN if f["wo"]==w and ("T5" in miss or not f["total_line"]))
def line(miss=()):
    out={}
    for w in X.CLOSED:
        t=cost(w,miss); good=X.WO[w]["qty"] if "T3" in miss else X.WO[w]["good"]
        out[w]=(round(t,2),round(t/good,2),round(t-X.PRODUCTS[X.WO[w]["prod"]]["std"]*good,2))
    return out
if __name__ == "__main__":
    G=line()
    assert all(G[w]==(X.golden[w]["total"],X.golden[w]["cpu"],X.golden[w]["variance"]) for w in X.CLOSED)
    for T in ["T1","T2","T2x","T3","T4","T5","T6","T7"]:
        A=line((T,))
        print(T,[(w[-2:],round(A[w][0]-G[w][0],2),round(A[w][1]-G[w][1],2)) for w in X.CLOSED if A[w]!=G[w]])
