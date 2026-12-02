# «هراء» PC builder — جمّعلي جهاز على قد ميزانيتي

Budget in → every compatible, in-stock build per store (Intel + AMD CPUs, NVIDIA + AMD cards,
plus "no card" APU builds), optional 120/165/240 Hz monitor taken out of the budget first.

## Website
- Live: https://ae2002001.github.io/gamma3ly/ — repo https://github.com/AE2002001/gamma3ly (public)
- GitHub Pages serves the `docs/` folder of `main` (classic branch build, no workflow file: the gh login has no
  `workflow` scope). Any push to `main` republishes in about a minute.
- The nightly task commits `docs/data.js` ("Prices YYYY-MM-DD") and pushes with the gh credential helper
  (`gh auth git-credential`, set by `gh auth setup-git`). If the gh login ever expires the push fails quietly
  (logged in `data/update.log`) and the site keeps the last prices; fix with `gh auth login`.
- `data/` (raw store dumps, logs) is git-ignored and stays on this PC.

## Run
- Automatic: Windows task **"Haraa PC Builder - update prices"** runs `auto_update.py` with pythonw (no window)
  every day at 00:05; if the PC is off then, it runs as soon as it's on. Log: `data/update.log`.
  After the update it pushes the new prices to the website (see above).
  Check it: `Get-ScheduledTaskInfo -TaskName "Haraa PC Builder - update prices"`; remove it: `Unregister-ScheduledTask`.
- By hand: `update.bat` → `scrape.py` (in-stock prices from the stores) + `parts.py` (parse → `docs/data.js`)
- Open `docs/index.html`, or preview `pc-builder` in `E:\مونتاج\.claude\launch.json` (port 8767)
- A full scrape takes ~4-5 min (polite delays; Alfrensia robots.txt asks for crawl-delay 3)

## Stores (v0.2, 5 stores)
| store | platform | how | in-stock rule |
|---|---|---|---|
| سيجما | Next.js | server-rendered `/en/search?filters={"category_id":[..],"is_stock":1}&pageSize=100&page=N` (robots blocks `/api/`, so we read the public page) | `is_stock:1` filter |
| النخيلي | OpenCart Journal3 | `www.elnekhelytechnology.com/<cat>?limit=300&fq=1&q=1` (elnekhely.com is a parked domain, not the shop) | Journal3 filter `q=1` + "Stock:" text |
| كمبيومارتس | Shopify | `/collections/<h>/products.json`, one item per in-stock variant | `variant.available` |
| الفرنسية | WooCommerce | Store API `/wp-json/wc/store/v1/products?stock_status=instock` | `is_in_stock && is_purchasable` |
| البدر | OpenCart Journal3 | category pages `?limit=300` | drop label "Out Of Stock" / "Coming Soon" / pre-order |
Sigma category ids live in `SIGMA` in scrape.py; if Sigma renames categories the counts drop to 0 → re-read them
from the "Categories" filter on sigma-computer.com/en/category/9f5039af-f5d2-4396-9ba2-8ac40277c373.
Cooler type comes from the store's own air/liquid category when it has one (`hint`), else from the title.
Safety: laptop names (Legion, Katana, ...) are dropped from CPU/GPU lists, and a CPU/card listed at under
55% of the usual price of the same model (3+ listings) is dropped as a laptop/bundle/placeholder.

## What the page shows (no 100+ lists)
- At most 5 builds. Types: Intel+NVIDIA, Intel+AMD, AMD+NVIDIA, AMD+AMD (+ "AMD من غير كارت" only when no card fits).
- Each type: «الأقوى» = highest performance inside the window. Then «الأوفر» = cheapest build of the same type with
  ≥85% of that performance and ≥2,000 EGP cheaper; added (biggest saving first) until 5 builds.
- Default = best across all stores, each card says which store; the store chips show one store's best builds.
- In "كل المحلات" every card has a row of store chips: each store's own build of the same kind (type + الأقوى/الأوفر)
  with its total, or «مفيش»; clicking one switches the card to that store's build.
- Weak CPUs never used: Core i3, Ryzen 3, and anything scoring under 65 (Ryzen 5 4500/3600, i5-10400F...).

## Build rules (docs/builder.js)
- Window: 90% of budget → budget + extra (default +3000). Monitor price counted inside.
- One build per (CPU model, card model) per store; the rest of the parts = cheapest compatible in stock.
- Socket CPU↔board; RAM type from board (LGA1700 boards: "DDR4"/"D4" in the name → DDR4, else DDR5).
- Board form factor must fit the case (ATX case takes all; mATX case takes mATX/ITX).
- RAM: 16GB dual channel (kit or 2 × single stick); 32GB from 80k, or forced by the 16GB / 32GB chips on the page.
  SSD: 480GB+, 1TB from 35k, NVMe first.
- i7/i9/K-class/Ryzen 9 and anything scoring 108+ (X3D) never go on entry boards (H410/H510/H610/H810/A520/A620).
- "من غير كارت" builds use the built-in graphics of AMD G chips (catalog.py IGPU); Intel UHD is left out.
- PSU ≥ (CPU W + card W + 75) × 1.35, min 450W; only Bronze+ or known brands.
- Cooler added when: listing is Tray, or box has no cooler, or the box cooler is weak (`cooler` in catalog.py);
  i7/i9/K-class/Ryzen 9 ("heavy") get a strong cooler (dual tower / 240mm+ AIO). Basic 80/92mm coolers never count.
- Balance filter (always on; the page toggle was removed 2026-12-02): CPU tier must be within -1/+2 of card tier.
- Page footer credit: «هراء» stamp + "فكرة وتنفيذ @AliGamingRig" + YouTube / Instagram / TikTok links.
- Left out: A320/B350/X370 boards, 11th-gen Intel on non-500 boards, used/open-box, case+PSU combos,
  unrated no-name PSUs, Intel Arc cards, Threadripper/Xeon.
- Performance index = card score + 0.35 × CPU score (catalog.py, rough; RTX 4060 = 100). Not FPS.

## Upkeep
- `data/unmatched.txt` lists every in-stock title the parser skipped — check it after store changes.
- New CPU/GPU models → add to `catalog.py` (score, watts, cooler status).
- Prices on 2026-12-02: cheapest build with a card ≈ 35k (RTX 3050 6GB ≈ 16k), so 20-30k budgets get APU builds only.
