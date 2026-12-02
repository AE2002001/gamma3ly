"""
Turns data/raw_<store>.json into clean, typed parts for the builder page.

Reads every store title, works out what the part is and its specs
(socket, memory type, size, watts, refresh rate ...), drops what it can't
place, and writes:
    docs/data.js          -> window.PCB_DATA used by the page
    data/unmatched.txt   -> titles it skipped, for review
"""
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from catalog import CPU, GPU, GPU_DEFAULT_MEM, CHIPSET_SOCKET

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
WEB = ROOT / "docs"  # the site folder GitHub Pages serves
WEB.mkdir(exist_ok=True)

MIN_PRICE = {"cpu": 1000, "gpu": 3000, "board": 1500, "ram": 500, "ssd": 500,
             "psu": 600, "case": 500, "cooler": 250, "monitor": 2000}

JUNK = re.compile(r"\b(USED|OPEN BOX|REFURBISHED|LAPTOP|NOTEBOOK|DESKTOP PC|GAMING PC|"
                  r"PRE-?BUILT|ALL[- ]IN[- ]ONE)\b")
# laptop lines that show up in some stores' CPU/GPU lists without the word "laptop"
LAPTOP_NAMES = re.compile(r"\b(LEGION|ZEPHYRUS|KATANA|CYBORG|NITRO|PREDATOR|VICTUS|OMEN|IDEAPAD|THINKPAD|"
                          r"LOQ|VIVOBOOK|ZENBOOK|THINKBOOK|ASPIRE|PAVILION|INSPIRON|STEALTH|RAIDER|"
                          r"SWORD|THIN GF\d+|BRAVO|ROG STRIX [GS]\d|ROG FLOW|TUF GAMING [AF]\d{2})\b")


def U(s):
    return " " + re.sub(r"\s+", " ", s.upper().replace("™", " ").replace("®", " ")) + " "


# ------------------------------------------------------------------ CPU
def parse_cpu(title, labels):
    t = U(title)
    if "THREADRIPPER" in t or "XEON" in t or "EPYC" in t:
        return None
    key = None
    m = re.search(r"ULTRA\s*([579])\s*(?:[A-Z]+\s+){0,3}(\d{3})\s*(KF|K|F|T)?\b", t)
    if m:
        key = f"U{m.group(1)}-{m.group(2)}{m.group(3) or ''}"
    if not key:
        m = re.search(r"\bI([3579])[\s\-]*(?:PROCESSOR\s*)?(\d{4,5})\s*(KS|KF|K|F|T)?\b", t)
        if m:
            key = f"I{m.group(1)}-{m.group(2)}{m.group(3) or ''}"
    if not key:
        m = re.search(r"RYZEN\s*([3579])[\s\-]*(?:PRO\s*)?(\d{4})\s*(X3D|XT|X|GT|GE|G|F|T)?\b", t)
        if m:
            key = f"R{m.group(1)}-{m.group(2)}{m.group(3) or ''}"
    if not key or key not in CPU:
        return None
    lab = U(" ".join(labels))
    tray = ("TRAY" in t or "TRAY" in lab or ("MPK" in t and "FAN" not in t and "FAN" not in lab))
    if "FAN" in lab and ("MPK" in lab or "BOX" in lab):
        tray = False
    return {"key": key, "tray": tray}


# ------------------------------------------------------------------ GPU
def parse_gpu(title):
    t = U(title)
    if (re.search(r"\b(RISER|BRACKET|HOLDER|SUPPORT|CABLE|BACKPLATE|WATER ?BLOCK|DOCK|WIREVIEW)\b", t)
            and not re.search(r"(?<!\d)\d{1,2}\s*G(?:B|D)?\b", t)):
        return None
    mem = re.search(r"(?<!\d)(\d{1,2})\s*G(?:B|D)?\b", t)
    mem = mem.group(1) if mem else None
    m = re.search(r"\b(RTX|GTX)\s*(\d{4})\s*(TI)?\s*(SUPER)?\b", t)
    if m:
        base = f"{m.group(1)} {m.group(2)}" + (" TI" if m.group(3) else "")
        if m.group(4):
            base += " SUPER"
    else:
        m = re.search(r"\bRX\s*(\d{4})\s*(XTX|XT|GRE)?\b", t)
        if not m:
            return None
        base = f"RX {m.group(1)}" + (f" {m.group(2)}" if m.group(2) else "")
    if base in GPU:
        return {"key": base}
    if base in GPU_DEFAULT_MEM:
        size = mem if mem and f"{base} {mem}" in GPU else GPU_DEFAULT_MEM[base]
        k = f"{base} {size}"
        return {"key": k} if k in GPU else None
    return None


# ------------------------------------------------------------------ Motherboard
def parse_board(title):
    t = U(title)
    if re.search(r"BUNDLE|COMBO|\+\s*(AMD RYZEN|INTEL CORE|RYZEN|CORE I\d|CORE ULTRA|CPU|PROCESSOR)|"
                 r"WITH\s+(AMD\s+RYZEN|INTEL\s+CORE|RYZEN|CORE I\d)", t):
        return None
    m = re.search(r"\b([ABHXZ]\d{3}E?)(AM|M|I)?(?=[\s\-/_(]|$)", t)
    if not m or m.group(1) not in CHIPSET_SOCKET:
        return None
    chip = m.group(1)
    socket = CHIPSET_SOCKET[chip]
    ff = "ATX"
    if m.group(2) in ("M", "AM") or re.search(r"MICRO[\s\-]?ATX|\bM-?ATX\b|\bMATX\b", t):
        ff = "mATX"
    if m.group(2) == "I" or re.search(r"\bITX\b|MINI[\s\-]?ITX", t):
        ff = "ITX"
    if socket in ("AM5", "LGA1851"):
        mem = "DDR5"
    elif socket in ("AM4", "LGA1200"):
        mem = "DDR4"
    else:  # LGA1700 comes in both; boards name the DDR4 version
        mem = "DDR4" if re.search(r"DDR4|\bD4\b|/D4|-D4", t) else "DDR5"
    return {"chipset": chip, "socket": socket, "mem": mem, "ff": ff}


# ------------------------------------------------------------------ RAM
def parse_ram(title):
    t = U(title)
    if re.search(r"SO-?DIMM|LAPTOP|NOTEBOOK|\bSODIMM\b", t):
        return None
    mem = "DDR5" if "DDR5" in t else "DDR4" if "DDR4" in t else None
    if not mem:  # some titles only give the speed
        mhz = re.search(r"\b(\d{4})\s*(?:MHZ|MT/S)\b", t)
        if not mhz:
            return None
        mem = "DDR5" if int(mhz.group(1)) >= 4800 else "DDR4"
    m = (re.search(r"(?<!\d)([1-4])\s*[X×*]\s*(\d{1,2})(?:\s*GB?)?\b", t)
         or re.search(r"(?<!\d)(\d{1,2})\s*GB?\s*[X×*]\s*([1-4])\b", t))
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        sticks, each = (a, b) if a <= 4 else (b, a)
        total = sticks * each
    else:
        m = re.search(r"(?<!\d)(\d{1,3})\s*GB?\b", t)
        if not m:
            return None
        total, sticks = int(m.group(1)), 1
        if re.search(r"\bKIT\b|DUAL", t) and total >= 16:
            sticks = 2
    if total < 8 or total > 128:
        return None
    return {"mem": mem, "gb": total, "sticks": sticks}


# ------------------------------------------------------------------ SSD
def parse_ssd(title):
    t = U(title)
    if re.search(r"EXTERNAL|PORTABLE|ENCLOSURE|\bUSB\b|CADDY|ADAPTER|\bSD\b|FLASH DRIVE|\bHDD\b|HARD DRIVE|\d{4,5}\s*RPM|^\s*(M\.2 )?(SSD )?HEATSINK", t):
        return None
    m = re.search(r"\b(\d(?:\.\d)?)\s*TB\b", t)
    gb = int(float(m.group(1)) * 1000) if m else None
    if not gb:
        m = re.search(r"\b(\d{3,4})\s*GB?\b", t)
        gb = int(m.group(1)) if m else None
    if not gb or gb < 240:
        return None
    nvme = bool(re.search(r"NVME|PCIE|M\.2|\bM2\b|GEN ?[345]", t)) and "SATA" not in t
    return {"gb": gb, "nvme": nvme}


# ------------------------------------------------------------------ PSU
GOOD_PSU = re.compile(r"CORSAIR|SEASONIC|COOLER ?MASTER|DEEPCOOL|THERMALTAKE|BE QUIET|ANTEC|"
                      r"\bXPG\b|LIAN ?LI|\bASUS\b|\bMSI\b|GIGABYTE|AORUS|NZXT|\bFSP\b|SUPER ?FLOWER|"
                      r"\bEVGA\b|MONTECH|\bSILVERSTONE\b|ASROCK|\bTUF\b")


def parse_psu(title):
    t = U(title)
    if re.search(r"^\s*\S*\s*(CABLE|EXTENSION)|CABLE KIT|EXTENSION CABLE|SLEEVED CABLE|TESTER|ADAPTER|"
                 r"\bCASE\b|TOWER|COMBO", t):
        return None
    m = re.search(r"(?<!\d)(\d{3,4})\s*(?:W\b|WATT)", t) or re.search(r"[A-Z](\d{3,4})\b", t)
    if not m:
        return None
    w = int(m.group(1))
    if w < 300 or w > 2000:
        return None
    t = t.replace("BROZE", "BRONZE")
    rating = next((r for r in ("TITANIUM", "PLATINUM", "GOLD", "SILVER", "BRONZE") if r in t), None)
    if not rating and not GOOD_PSU.search(t):
        return None  # unrated no-name PSUs are not worth putting in a build
    return {"watts": w, "rating": (rating or "").title()}


# ------------------------------------------------------------------ Case
def parse_case(title):
    t = U(title)
    if re.search(r"CASE FANS?\b|\bFAN KIT\b|FANS? PACK|POWER SUPPLY|\+\s*\S*\s*PSU|\b\d{3,4}\s*W\b|BUNDLE|COMBO|"
                 r"\bSTAND\b|HOLDER|BRACKET|HANDLE|PANEL KIT", t):
        return None
    if re.search(r"^\s*(\d+\s*X\s*)?(ARGB|RGB)?\s*FANS?\b", t):
        return None
    # a plain "ATX" (not Micro-/M-/Mini-/E-ATX) means it takes full ATX boards
    plain_atx = re.search(r"(?<!MICRO )(?<!MICRO-)(?<!M-)(?<!M )(?<!E-)(?<!MINI-)(?<!MINI )\bATX\b", t)
    if plain_atx or re.search(r"E-?ATX|MID[\s\-]?TOWER|FULL[\s\-]?TOWER|SUPER TOWER", t) and not re.search(r"\bM-?ATX|MICRO", t):
        return {"ff": "ATX"}
    if re.search(r"MICRO[\s\-]?ATX|\bM-?ATX\b|\bMATX\b|\bM ATX\b|MICRO TOWER", t):
        return {"ff": "mATX"}
    if re.search(r"MINI[\s\-]?ITX|\bITX\b", t):
        return {"ff": "ITX"}
    if re.search(r"MINI TOWER|\bMINI\b", t):
        return {"ff": "mATX"}
    return {"ff": "ATX"}


# ------------------------------------------------------------------ CPU cooler
STRONG_AIR = re.compile(r"AK620|AK700|ASSASSIN|PEERLESS|PHANTOM SPIRIT|FROZN A620|AG620|DARK ROCK PRO|"
                        r"PRETOR|FREEZER 4U|FROST COMMANDER|SILVER SOUL|"
                        r"NH-D15|DUAL[\s\-]?TOWER|TWIN TOWER|FUMA|MUGEN|AS500 PLUS|ROYAL KNIGHT|"
                        r"\bPA120\b|\bFC140\b|\bLT720\b")


WEAK_AIR = re.compile(r"\b(80|92)\s*MM\b|\b[23]\s*(?:X\s*)?(?:\d\s*MM\s*)?HEAT\s*-?PIPES?\b|\b[23] DIRECT TOUCH|"
                      r"SE-80\d|SE-90\d|DK-0\d|LOW[\s\-]?PROFILE|^\s*INTEL\s+LGA|\bSTOCK\b|\bIS-\d|TOP[\s\-]?FLOW")


def parse_cooler(title, hint=""):
    """tier: 0 = basic (not better than a box cooler), 1 = decent tower / small AIO, 2 = strong.
    hint = "air" / "aio" when the store's own category already says what it is."""
    t = U(title).replace("COOLER MASTER", "CM").replace("COOLERMASTER", "CM")
    if re.search(r"THERMAL (PASTE|PADS?|COMPOUND|GREASE)|\bPASTE\b|\bPADS?\b|LAPTOP|NOTEBOOK|BRACKET|"
                 r"CONTACT FRAME|\bBCF\b|ANTI[\s\-]?BEND|BACKPLATE|MOUNTING|\bHUB\b|CONTROLLER|CASE FANS?\b|"
                 r"\bGPU\b|\bVGA\b|RAM COOL|\bSSD\b|M\.2|\bSTAND\b|FAN KIT|FANS? PACK|SINGLE PACK|TRIPLE PACK|"
                 r"\b\d-PACK\b", t):
        return None
    looks_aio = re.search(r"\bAIO\b|LIQUID|\b(240|280|360|420)\s*(MM)?\b", t)
    if hint != "aio" and re.search(r"FOR PC CASE|INTERCONNECT|DAISY|RING BLADE|\b\d\s*FANS\b", t):
        return None
    # a plain case fan (stores sometimes file them under coolers)
    if re.search(r"\bFANS?\b", t) and not re.search(r"TOWER|HEAT ?-?PIPE|AIR COOLER|CPU COOLER|CPU AIR|CPU FAN|"
                                                   r"\bCOOLER\b", t) and not looks_aio:
        return None
    if hint == "aio" and not looks_aio and not re.search(r"WATER|KRAKEN|GALAHAD|\bLC\b|RYUJIN|RYUO", t):
        return None
    aio = hint == "aio" or (hint != "air" and bool(re.search(r"\bAIO\b|LIQUID|WATER ?COOL|KRAKEN|GALAHAD|"
                                                             r"\bLC\b|RYUJIN|RYUO", t)))
    size = re.search(r"\b(120|240|280|360|420)\s*(?:MM)?\b", t)
    size = int(size.group(1)) if size else 0
    if aio:
        if size == 0:
            m = re.search(r"\b(?:LS|LT|LE|LD|LA)(\d)\d0\b", t)
            size = int(m.group(1)) * 120 if m and m.group(1) in "123" else 240
        return {"type": "aio", "tier": 2 if size >= 240 else 1}
    if hint != "air" and not re.search(r"\bCPU\b|AIR COOL|TOWER|HEATSINK|HEAT ?PIPE|\bCOOLER\b|\bAK\d|\bAG\d|"
                                       r"HYPER 212|\bGAMMAXX\b|ASSASSIN|PHANTOM SPIRIT|FROZN", t):
        return None
    if re.search(r"^\s*(\d+\s*X\s*)?(ARGB|RGB|PWM)?\s*\d*\s*(MM)?\s*FANS?\b", t):
        return None
    if STRONG_AIR.search(t):
        tier = 2
    elif WEAK_AIR.search(t):
        tier = 0
    else:
        tdp = re.search(r"\b(\d{2,3})\s*W\b", t)
        tier = 0 if tdp and int(tdp.group(1)) < 130 else 1
    return {"type": "air", "tier": tier}


# ------------------------------------------------------------------ Monitor
def parse_monitor(title):
    t = U(title)
    if re.search(r"PORTABLE|ZENSCREEN|TOUCH|MONITOR ARM|MOUNT KIT|^\s*\S*\s*(STAND|BRACKET|CABLE|ARM)\b|"
                 r"LAPTOP|CLEAN", t):
        return None
    hz = [int(x) for x in re.findall(r"\b(\d{2,3})\s*HZ\b", t)]
    if not hz:
        return None
    hz = max(hz)
    if re.search(r"\b4K\b|UHD|2160", t):
        res = "4K"
    elif re.search(r"QHD|\b2K\b|1440", t):
        res = "QHD"
    elif re.search(r"FHD|FULL ?HD|1080", t):
        res = "FHD"
    else:
        res = "?"
    size = re.search(r"(?<![\d.])(\d{2}(?:\.\d{1,2})?)\s*(?:\"|”|″|''|INCH|IN\b|-INCH)", t)
    size = float(size.group(1)) if size else None
    if size and (size < 21 or size > 34):
        return None
    return {"hz": hz, "res": res, "size": size}


PARSERS = {"gpu": parse_gpu, "board": parse_board, "ram": parse_ram, "ssd": parse_ssd,
           "psu": parse_psu, "case": parse_case, "cooler": parse_cooler, "monitor": parse_monitor}


def build():
    stores, unmatched = [], []
    for f in sorted(DATA.glob("raw_*.json")):
        raw = json.loads(f.read_text(encoding="utf-8"))
        parts = {c: [] for c in MIN_PRICE}
        seen = set()
        for it in raw["items"]:
            cat, title, price = it["cat"], it["title"], it["price"]
            if price < MIN_PRICE[cat] or JUNK.search(U(title)):
                continue
            if cat in ("cpu", "gpu") and LAPTOP_NAMES.search(U(title)):
                continue
            text = title
            if it.get("variant"):  # Shopify variant: the product title may list every size
                base = title.rsplit(" — ", 1)[0]
                text = re.sub(r"(?<!\d)\d+(?:\.\d+)?\s*(?:GB|TB|G)\b\s*/?", " ", base, flags=re.I) + " " + it["variant"]
            elif cat in ("ssd", "ram") and re.search(r"\d\s*(GB|TB)\s*/\s*\d", title, re.I):
                unmatched.append(f"{raw['id']:<11} {cat:<8} {price:>9,.0f}  {title}  [several sizes, one price]")
                continue
            if cat == "cpu":
                spec = parse_cpu(text, it.get("labels") or [])
            elif cat == "cooler":
                spec = parse_cooler(text, it.get("hint", ""))
            else:
                spec = PARSERS[cat](text)
            if not spec:
                unmatched.append(f"{raw['id']:<11} {cat:<8} {price:>9,.0f}  {title}")
                continue
            key = (cat, it["url"])
            if key in seen:
                continue
            seen.add(key)
            parts[cat].append({"t": title, "p": round(price), "u": it["url"], **spec})
        for c in parts:
            parts[c].sort(key=lambda x: x["p"])
        stores.append({"id": raw["id"], "name": raw["name"], "url": raw["url"],
                       "fetched_at": raw["fetched_at"], "parts": parts})
        print(f"{raw['id']:<11}", {c: len(v) for c, v in parts.items()})

    # Price sanity for CPUs and cards: a listing far below the usual price of the same model
    # is a laptop/bundle/placeholder, not the part itself.
    for cat in ("cpu", "gpu"):
        by_key = {}
        for s in stores:
            for x in s["parts"][cat]:
                by_key.setdefault(x["key"], []).append(x["p"])
        med = {k: sorted(v)[len(v) // 2] for k, v in by_key.items()}
        for s in stores:
            keep = []
            for x in s["parts"][cat]:
                if len(by_key[x["key"]]) >= 3 and x["p"] < 0.55 * med[x["key"]]:
                    unmatched.append(f"{s['id']:<11} {cat:<8} {x['p']:>9,.0f}  {x['t']}  [too cheap for {x['key']}]")
                else:
                    keep.append(x)
            s["parts"][cat] = keep

    doc = {"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "cpus": CPU, "gpus": GPU, "stores": stores}
    (WEB / "data.js").write_text("window.PCB_DATA = " + json.dumps(doc, ensure_ascii=False) + ";\n",
                                 encoding="utf-8")
    (DATA / "unmatched.txt").write_text("\n".join(sorted(unmatched)), encoding="utf-8")
    print(f"unmatched titles: {len(unmatched)}  -> data/unmatched.txt")


if __name__ == "__main__":
    build()
