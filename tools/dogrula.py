#!/usr/bin/env python3
"""LunaOrbit fiyat dosyasi dogrulayici.

Uygulamadaki PriceFeedValidator kurallarinin aynisi + yayin oncesi ek kontroller.
Kullanim: python3 tools/dogrula.py v1/prices-TR.json [--bugun YYYY-AA-GG]
Cikis kodu 0 = gecti, 1 = uygulama dosyayi reddeder (YAYINLANAMAZ).
Uyarilar (suresi gecmis kampanya, eski verifiedAt) cikis kodunu degistirmez.
"""
import json, sys, datetime as dt
from urllib.parse import urlparse

def gun(s):
    try: return dt.date.fromisoformat(s)
    except Exception: return None

def https(u): return isinstance(u, str) and urlparse(u).scheme == "https"

def kontrol(d, bugun):
    hata, uyari = [], []
    if d.get("schemaVersion") != 1: hata.append(f"schemaVersion {d.get('schemaVersion')} desteklenmiyor")
    if not d.get("region") or len(d.get("currency", "")) != 3 or not d.get("services"): hata.append("baslik eksik")
    if d.get("isSample") is True: hata.append("isSample true: ornek veri yayinlanmaz")
    if not d.get("feedVersion") or not d.get("generatedAt"): hata.append("feedVersion/generatedAt eksik")
    sids, pids = set(), set()
    for s in d.get("services", []):
        if s["id"] in sids: hata.append(f"cift servis {s['id']}")
        sids.add(s["id"])
        for p in s.get("plans", []):
            if p["id"] in pids: hata.append(f"cift plan {p['id']}")
            pids.add(p["id"])
            fiyat = [v for v in (p.get("prices") or {}).values() if v is not None]
            if not fiyat: hata.append(f"{p['id']}: fiyat yok")
            if any(v <= 0 for v in fiyat): hata.append(f"{p['id']}: 0 ya da eksi fiyat")
            v = gun(p.get("verifiedAt", ""))
            if not v: hata.append(f"{p['id']}: verifiedAt bozuk")
            elif (bugun - v).days > 35: uyari.append(f"{p['id']}: {p['verifiedAt']} tarihinden beri kontrol edilmedi")
            if not https(p.get("sourceUrl")): hata.append(f"{p['id']}: kaynak https degil")
    bids = {b["id"] for b in d.get("banks", [])}
    for c in d.get("campaigns", []):
        ok = (c.get("bankId") in bids and c.get("channels") and c.get("serviceIds")
              and 0 < c.get("cashbackPercent", 0) <= 100 and (c.get("monthlyCap") or 1) > 0
              and gun(c.get("validUntil", "")) and https(c.get("sourceUrl")))
        if not ok: hata.append(f"kampanya {c.get('id')}: gecersiz")
        bilinmeyen = [x for x in c.get("serviceIds", []) if x not in sids]
        if bilinmeyen: hata.append(f"kampanya {c.get('id')}: bilinmeyen servis {bilinmeyen}")
        vu = gun(c.get("validUntil", ""))
        if vu and vu < bugun: uyari.append(f"kampanya {c['id']}: suresi {c['validUntil']} tarihinde bitti (cikarilmali)")
    for b in d.get("operatorBundles", []):
        ok = (b.get("operatorName") and len(b.get("serviceIds", [])) >= 2
              and all(x in sids for x in b["serviceIds"]) and b.get("price", 0) > 0
              and gun(b.get("verifiedAt", "")) and https(b.get("sourceUrl")))
        if not ok: hata.append(f"paket {b.get('id')}: gecersiz")
    return hata, uyari

if __name__ == "__main__":
    yol = sys.argv[1] if len(sys.argv) > 1 else "v1/prices-TR.json"
    bugun = dt.date.today()
    if "--bugun" in sys.argv: bugun = dt.date.fromisoformat(sys.argv[sys.argv.index("--bugun") + 1])
    d = json.load(open(yol, encoding="utf-8"))
    hata, uyari = kontrol(d, bugun)
    for h in hata: print("HATA:", h)
    for u in uyari: print("UYARI:", u)
    print("SONUC:", "GECTI" if not hata else "KALDI", f"({len(hata)} hata, {len(uyari)} uyari)")
    sys.exit(1 if hata else 0)
