"""
Price scraper for the PC builder tool.

Pulls in-stock PC parts from each store and writes data/raw_<store>.json.
Only items the store marks as in stock are kept.

Usage:
    python scrape.py              # all stores
    python scrape.py compumarts   # one store
"""
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")

CATS = ["cpu", "gpu", "board", "ram", "ssd", "psu", "case", "cooler", "monitor"]


def get(url, delay, as_json=False, want_headers=False):
    """GET with a polite delay and a couple of retries."""
    last = None
    for attempt in range(5):  # stores are sometimes slow at night; a store that still fails keeps its old prices
        time.sleep(delay)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=90) as r:
                body = r.read().decode("utf-8", errors="ignore")
                hdrs = dict(r.headers)
            data = json.loads(body) if as_json else body
            return (data, hdrs) if want_headers else data
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"failed {url}: {last}")


# ---------------------------------------------------------------- CompuMarts (Shopify)
COMPUMARTS = {
    "cpu": ["intel-cpu", "amd-cpu"],
    "gpu": ["pc-parts-graphic-card"],
    "board": ["pc-parts-mother-board"],
    "ram": ["pc-parts-ram-1"],
    "ssd": ["storage-ssd"],
    "psu": ["pc-parts-power-supply"],
    "case": ["pc-parts-computer-cases"],
    "cooler": ["air-cooler", "liquid-cooler"],
    "monitor": ["monitors"],
}


def scrape_compumarts():
    base = "https://www.compumarts.com"
    out, seen = [], set()
    for cat, handles in COMPUMARTS.items():
        for h in handles:
            page = 1
            while True:
                d = get(f"{base}/collections/{h}/products.json?limit=250&page={page}", 1.5, as_json=True)
                prods = d.get("products", [])
                if not prods:
                    break
                for p in prods:
                    tags = p.get("tags") or []
                    if isinstance(tags, str):
                        tags = [t.strip() for t in tags.split(",")]
                    variants = p.get("variants", [])
                    multi = len(variants) > 1
                    for v in variants:  # each in-stock variant (e.g. 512GB / 1TB) is its own item
                        if not v.get("available"):
                            continue
                        key = (cat, p["id"], v["id"])
                        if key in seen:
                            continue
                        seen.add(key)
                        vt = (v.get("title") or "").strip()
                        out.append({
                            "cat": cat,
                            "hint": {"air-cooler": "air", "liquid-cooler": "aio"}.get(h, ""),
                            "title": html.unescape(p["title"]).strip() + (f" — {vt}" if multi and vt != "Default Title" else ""),
                            "variant": vt if multi and vt != "Default Title" else "",
                            "price": float(v["price"]),
                            "url": f"{base}/products/{p['handle']}" + (f"?variant={v['id']}" if multi else ""),
                            "labels": [],
                            "extra": " ".join([p.get("product_type") or ""] + tags),
                        })
                if len(prods) < 250:
                    break
                page += 1
    return out


# ---------------------------------------------------------------- Alfrensia (WooCommerce Store API)
ALFRENSIA = {
    "cpu": [93], "gpu": [101], "board": [94], "ram": [8035], "ssd": [98],
    "psu": [103], "case": [102], "cooler": [24675, 24676], "monitor": [105],
}


def scrape_alfrensia():
    base = "https://alfrensia.com"
    out, seen = [], set()
    for cat, ids in ALFRENSIA.items():
        for cid in ids:
            page = 1
            while True:
                url = (f"{base}/wp-json/wc/store/v1/products?category={cid}"
                       f"&per_page=100&page={page}&stock_status=instock")
                d, hdrs = get(url, 3.0, as_json=True, want_headers=True)  # robots: crawl-delay 3
                for p in d:
                    if not (p.get("is_in_stock") and p.get("is_purchasable")):
                        continue
                    pr = p.get("prices") or {}
                    try:
                        price = int(pr.get("price") or 0) / (10 ** int(pr.get("currency_minor_unit") or 0))
                    except ValueError:
                        continue
                    key = (cat, p["id"])
                    if key in seen or price <= 0:
                        continue
                    seen.add(key)
                    out.append({
                        "cat": cat,
                        "hint": {24675: "air", 24676: "aio"}.get(cid, ""),
                        "title": html.unescape(p["name"]).strip(),
                        "price": price,
                        "url": p["permalink"],
                        "labels": [],
                        "extra": " ".join(c.get("slug", "") for c in p.get("categories", [])),
                    })
                total_pages = int({k.lower(): v for k, v in hdrs.items()}.get("x-wp-totalpages", "1") or 1)
                if page >= total_pages or not d:
                    break
                page += 1
    return out


# ---------------------------------------------------------------- OpenCart / Journal3 stores (El Badr, El Nekhely)
ELBADR = {
    "cpu": ["hardware/cpu"], "gpu": ["vga"], "board": ["hardware/motherboard"],
    "ram": ["ram"], "ssd": ["hdd/ssd"], "psu": ["power-supply"],
    "case": ["hardware/cases"], "cooler": ["cooling"], "monitor": ["monitors"],
}
NEKHELY = {
    "cpu": ["processors"], "gpu": ["graphics-card"], "board": ["motherboards"],
    "ram": ["ram"], "ssd": ["ssd"], "psu": ["power-supply"],
    "case": ["cases"], "cooler": ["fans-coolers"], "monitor": ["monitors"],
}
NOT_IN_STOCK = ("out of stock", "coming soon", "pre-order", "pre order", "preorder", "call for price",
                "2-3 days", "on request")


def _opencart_blocks(page_html):
    h = re.sub(r"\s+", " ", page_html)
    start = h.find('class="main-products-wrapper"')
    if start < 0:
        return []
    end = h.find("pagination-results", start)
    h = h[start:end if end > 0 else None]
    items = []
    for b in re.split(r'class="product-layout[^"]*"', h)[1:]:
        m = re.search(r'<div class="name"> ?<a href="([^"]+)"[^>]*> ?([^<]+)', b)
        if not m:
            continue
        prices = re.findall(r'<span class="price-(?:new|normal)"> ?([^<]+)', b)
        labels = [html.unescape(x).strip() for x in
                  re.findall(r'class="product-label [^"]*"> ?<strong> ?([^<]+)', b)]
        stock = re.search(r'Stock:</span> ?<span>([^<]+)</span>', b)
        if stock:
            labels.append(html.unescape(stock.group(1)).strip())
        url = m.group(1).split("?")[0]
        items.append((url, html.unescape(m.group(2)).strip(), prices, labels))
    return items


def scrape_opencart(base, cats, in_stock_query=""):
    out, seen = [], set()
    for cat, paths in cats.items():
        for path in paths:
            page = 1
            while True:
                h = get(f"{base}/{path}?limit=300&page={page}{in_stock_query}", 1.5)
                for url, title, prices, labels in _opencart_blocks(h):
                    if any(l.lower().startswith(NOT_IN_STOCK) for l in labels):
                        continue
                    if not prices:
                        continue
                    price = float(re.sub(r"[^\d.]", "", prices[0]) or 0)
                    key = (cat, url)
                    if key in seen or price <= 0:
                        continue
                    seen.add(key)
                    out.append({"cat": cat, "title": title, "price": price, "url": url,
                                "labels": labels, "extra": ""})
                m = re.search(r"Showing \d+ to (\d+) of (\d+)", re.sub(r"\s+", " ", h))
                if not m or int(m.group(1)) >= int(m.group(2)):
                    break
                page += 1
    return out


def scrape_elbadr():
    return scrape_opencart("https://elbadrgroupeg.store", ELBADR)


def scrape_nekhely():
    # Journal3 availability filter: q=1 = In Stock
    return scrape_opencart("https://www.elnekhelytechnology.com", NEKHELY, "&fq=1&q=1")


# ---------------------------------------------------------------- Sigma (Next.js, server-rendered search page)
SIGMA = [  # (part, category ids from Sigma's own filter list, cooler hint)
    ("cpu", ["9f515a30-0f08-42df-b372-6d0fee2fa320", "9f515a41-d376-43a2-8ca4-f03d250abfb8"], ""),
    ("gpu", ["9f515a58-468d-474a-8137-be290e2bf703", "9f515a64-ddbc-4106-afa3-b1068179002a"], ""),
    ("board", ["9f504047-9d9d-4041-98b2-b423ab431334", "9f504037-978e-40b0-b4a4-d8a03e32f782"], ""),
    ("ram", ["9f504077-5ca4-4438-9238-78da151ac5ea"], ""),          # PC Memory (not laptop)
    ("ssd", ["9f5039ed-8dd4-4a9b-a8ce-caf20ed29436"], ""),          # Storage (HDD/external dropped by the parser)
    ("psu", ["9f503bb0-e2e2-482c-9a6a-ac15542abcb1"], ""),          # Power Supply (all modular types)
    ("case", ["9f503ba3-42e3-449f-bdb8-0e687118860d"], ""),         # Case (mini / mid / full tower)
    ("cooler", ["9f5040e9-fc53-4754-9ce5-a804cefaf51e"], "aio"),    # Liquid Cooler
    ("cooler", ["9f5040da-dcc2-4551-a032-90a2c5137217"], "air"),    # AIR Cooler
    ("monitor", ["9f503a01-79d7-4a25-b3f3-63b0fd5b3094"], ""),
]
SIGMA_CARD = re.compile(r'<a title="([^"]+)" class="line-clamp-2[^"]*" href="(/en/item\?id=[^"]+)">.{0,400}?'
                        r'<p class="font-bold[^"]*">\s*([\d,.]+)', re.S)


def scrape_sigma():
    base = "https://sigma-computer.com"
    out, seen = [], set()
    for cat, ids, hint in SIGMA:
        f = urllib.parse.quote(json.dumps({"category_id": ids, "is_stock": 1}, separators=(",", ":")))
        page = 1
        while True:
            h = get(f"{base}/en/search?filters={f}&page={page}&pageSize=100", 2.0)
            cards = SIGMA_CARD.findall(h)
            new = 0
            for title, href, price in cards:
                url = base + html.unescape(href)
                key = (cat, url)
                if key in seen:
                    continue
                seen.add(key)
                new += 1
                out.append({"cat": cat, "hint": hint, "title": html.unescape(title).strip(),
                            "price": float(price.replace(",", "")), "url": url, "labels": [], "extra": ""})
            if len(cards) < 100 or not new or page > 30:
                break
            page += 1
    return out


STORES = {
    "sigma": ("سيجما", "https://sigma-computer.com", scrape_sigma),
    "elnekhely": ("النخيلي", "https://www.elnekhelytechnology.com", scrape_nekhely),
    "compumarts": ("كمبيومارتس", "https://www.compumarts.com", scrape_compumarts),
    "alfrensia": ("الفرنسية", "https://alfrensia.com", scrape_alfrensia),
    "elbadr": ("البدر", "https://elbadrgroupeg.store", scrape_elbadr),
}


def main(argv):
    wanted = argv or list(STORES)
    for sid in wanted:
        name, url, fn = STORES[sid]
        t0 = time.time()
        print(f"[{sid}] scraping ...", flush=True)
        try:
            items = fn()
        except Exception as e:  # noqa: BLE001
            print(f"[{sid}] FAILED: {e}  (keeping the previous file)")
            continue
        counts = {c: sum(1 for i in items if i["cat"] == c) for c in CATS}
        doc = {"id": sid, "name": name, "url": url,
               "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "items": items}
        (DATA / f"raw_{sid}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[{sid}] {len(items)} in-stock items in {time.time()-t0:.0f}s  {counts}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
