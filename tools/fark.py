#!/usr/bin/env python3
"""Iki fiyat dosyasi arasindaki farki Turkce rapor olarak yazar (Markdown).
Kullanim: python3 tools/fark.py eski.json yeni.json
"""
import json, sys

def planlar(d):
    return {p["id"]: (s["name"], p) for s in d["services"] for p in s.get("plans", [])}

def main(a, b):
    A, B = json.load(open(a, encoding="utf-8")), json.load(open(b, encoding="utf-8"))
    pa, pb = planlar(A), planlar(B)
    out = []
    for pid in sorted(set(pa) | set(pb)):
        if pid not in pa: out.append(f"- YENI plan {pb[pid][0]} / {pid}: {pb[pid][1]['prices']} ({pb[pid][1]['sourceUrl']})")
        elif pid not in pb: out.append(f"- CIKARILDI plan {pa[pid][0]} / {pid}")
        else:
            x, y = pa[pid][1], pb[pid][1]
            if x["prices"] != y["prices"]:
                out.append(f"- FIYAT {pb[pid][0]} / {pid}: {x['prices']} -> {y['prices']} ({y['sourceUrl']}, {y['verifiedAt']})")
    ca = {c["id"]: c for c in A.get("campaigns", [])}; cb = {c["id"]: c for c in B.get("campaigns", [])}
    for cid in sorted(set(ca) | set(cb)):
        if cid not in ca: out.append(f"- YENI kampanya {cid}: %{cb[cid]['cashbackPercent']}, son {cb[cid]['validUntil']} ({cb[cid]['sourceUrl']})")
        elif cid not in cb: out.append(f"- CIKARILDI kampanya {cid}")
        else:
            keys = ["cashbackPercent", "monthlyCap", "totalCap", "validUntil", "channels", "serviceIds", "conditions"]
            deg = [k for k in keys if ca[cid].get(k) != cb[cid].get(k)]
            if deg: out.append(f"- KAMPANYA {cid} degisti: " + ", ".join(f"{k} {ca[cid].get(k)} -> {cb[cid].get(k)}" for k in deg))
    oa = {o["id"]: o for o in A.get("operatorBundles", [])}; ob = {o["id"]: o for o in B.get("operatorBundles", [])}
    for oid in sorted(set(oa) | set(ob)):
        if oid not in oa: out.append(f"- YENI operator paketi {oid}: {ob[oid]['price']}")
        elif oid not in ob: out.append(f"- CIKARILDI operator paketi {oid}")
        elif oa[oid]["price"] != ob[oid]["price"]: out.append(f"- PAKET {oid}: {oa[oid]['price']} -> {ob[oid]['price']}")
    print("\n".join(out) if out else "- Degisiklik yok")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
