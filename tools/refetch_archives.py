"""Re-read archive copies and amazon.jobs closed pages whose first capture was stored as undecoded gzip bytes, and retry temporary archive errors once."""
import concurrent.futures as cf, json, re
import collect_pages as p
def fix(r):
    t = r.get("text") or ""; junk = len(re.findall(r"\b(the|and|to)\b", t)) < 8
    if r.get("status") == "ok" and not junk or r.get("status") in ("no archive",): return r
    if "HTTPError 4" in str(r.get("status")): return r
    try:
        u = r.get("archive"); 
        if u: s = p.fetch(u.replace("/http", "id_/http", 1))
        elif r.get("mirror"): s = p.fetch(r["url"])
        else: return p.one(dict(company_name=r["company"], title=r["title"], locations=r["loc"].split("; "), date_posted=1790000000, terms=r["terms"], url=r["url"], active=r["simplify_active"], sponsorship=r["simplify_sponsorship"], degrees=r["degrees"], id=r["id"]), "wayback") | {"posted": r["posted"]}
        t, d, x = p.parse(r["url"], s); return {**r, "off_title": t, "text": x[:20000], "status": "ok" if len(x) > 700 else "thin page", **({"posted": d, "posted_src": "page"} if d else {})}
    except Exception as e: return {**r, "status": f"{type(e).__name__} {getattr(e, 'code', '')}"}
if __name__ == "__main__":
    for n in ("wayback", "wayback_past", "mirror1", "mirror2"):
        f = p.RAW / f"pages_{n}.json"; L = json.loads(f.read_text())
        with cf.ThreadPoolExecutor(3) as ex: O = list(ex.map(fix, L))
        f.write_text(json.dumps(O, ensure_ascii=False))
        for a, b in zip(L, O):
            if a is not b: print(n, b["company"], b["status"], b.get("off_title") or b["title"], len(b.get("text", "")), b.get("posted"), flush=True)
