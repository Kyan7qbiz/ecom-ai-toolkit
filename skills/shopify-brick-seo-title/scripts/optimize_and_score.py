import argparse
import csv
import io
import re
import statistics
from collections import Counter
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

CORE_KW_RE = re.compile(
    r"\b(building\s+block\s+set|building\s+set|building\s+kit|building\s+blocks|block\s+set|model\s+kit|brick\s+set)\b",
    re.I,
)
SUBCAT_KW_RE = re.compile(
    r"\b(technic|mechanical|engineering|supercar|hypercar|speed\s+car|race\s+car|sports\s+car|grand\s+tourer|"
    r"formula|endurance|roadster|coupe|suv|modular|medieval|castle|architecture|botanical|floral|flower|"
    r"book\s+nook|bookend|military|fighter|naval|sailing\s+ship|pirate|ship\s+model|submarine|tank|aircraft|"
    r"sci-fi|mech|fantasy|wizard|display|led|light-up|rc|motorized|train|locomotive|motorcycle|construction|"
    r"vehicle|animal|gift|collectible|street\s+view|home\s+decor|muscle|pickup|camper)\b",
    re.I,
)
LEGO_TM_RE = re.compile(r"\b(lego|leg0)\b|乐高", re.I)

# Ordered longest-first IP desensitization map (for unlicensed products)
IP_REPLACEMENTS = [
    (r"\bMaserati\s+GranTurismo\b", "Italian Grand Tourer Sports Car"),
    (r"\bLamborghini\s+Aventador\s+SVJ\b", "Italian V12 Flagship Hypercar"),
    (r"\bLamborghini\s+Urus\b", "Italian Performance Luxury SUV"),
    (r"\bLamborghini\s+V12\b", "Italian V12 Supercar"),
    (r"\bLamborghini\b", "Italian Supercar"),
    (r"\bFerrari\s+Daytona\s+SP3\b", "Italian V12 Targa Hypercar"),
    (r"\bFerrari\s+Purosangue\b", "Italian V12 Luxury SUV"),
    (r"\bFerrari\s+599XX\s+Evo\b", "Italian V12 Track Race Car"),
    (r"\bFerrari\s+FXX[\-\s]?K\s+V2\b", "Italian Hybrid Track Hypercar"),
    (r"\bFerrari\s+SF90\b", "Italian Hybrid Supercar"),
    (r"\bFerrari\s+SP3\b", "Italian V12 Hypercar"),
    (r"\bFerrari\s+F1\s+Car\b", "Italian Open-Wheel Race Car"),
    (r"\bFerrari\b", "Italian Supercar"),
    (r"\bMcLaren\s+P1\s+GTR\b", "British Hybrid Track Hypercar"),
    (r"\bMcLaren\s+Sabre\b", "British Limited Hypercar"),
    (r"\bMcLaren\s+F1\s+Car\b", "British Open-Wheel Race Car"),
    (r"\bMcLaren\b", "British Hypercar"),
    (r"\bPorsche\s+917\b", "Classic Endurance Race Car"),
    (r"\bPorsche\s+911\b", "German Rear-Engine Sports Car"),
    (r"\bPorsche\b", "German Sports Car"),
    (r"\bMercedes[\-\s]Benz\s+G[\-\s]Class\b", "German Luxury 4x4 Off-Road SUV"),
    (r"\bMercedes[\-\s]Benz\s+G700\b", "German Luxury 6x6 Off-Road SUV"),
    (r"\bMercedes[\-\s]Benz\s+280\s+SL\b", "Classic German Roadster Convertible"),
    (r"\bMercedes[\-\s]Benz\b", "German Luxury"),
    (r"\bAMG\s+GT[\-\s]?R\b", "German Performance GT Coupe"),
    (r"\bAMG\b", "German Performance"),
    (r"\bAudi\s+R8\b", "German V10 Supercar"),
    (r"\bAudi\s+RS6\b", "German Performance Wagon"),
    (r"\bAudi\b", "German Performance"),
    (r"\bBMW\s+M4\s+GT3\b", "German GT3 Endurance Race Car"),
    (r"\bBMW\s+X6\b", "German Performance Coupe SUV"),
    (r"\bBMW\b", "German Performance"),
    (r"\bRolls[\-\s]Royce\s+Cullinan\b", "British Ultra-Luxury SUV"),
    (r"\bRolls[\-\s]Royce\s+Boat\s+Tail\b", "British Bespoke Luxury Convertible"),
    (r"\bRolls[\-\s]Royce\b", "British Luxury"),
    (r"\bKTM\s+GTR\b", "Track-Focused Lightweight Supercar"),
    (r"\bKTM\b", "Track-Focused"),
    (r"\bKawasaki\s+H2\s+SX\s+SE\b", "Supercharged Sport Touring Motorcycle"),
    (r"\bKawasaki\b", "Japanese Sport"),
    (r"\bMazda\s+RX[\-\s]?7\b", "Japanese Rotary Sports Coupe"),
    (r"\bMazda\s+787B\b", "Japanese Le Mans Rotary Legend"),
    (r"\bMazda\b", "Japanese"),
    (r"\bCamaro\b", "American V8 Muscle Coupe"),
    (r"\bDodge\s+Police\s+Car\b", "American Muscle Police Cruiser"),
    (r"\bDodge\b", "American Muscle"),
    (r"\bRam\s+Police\s+Car\b", "Heavy-Duty Pickup Police Truck"),
    (r"\b1950\s+Mercury\s+Coupe\b", "1950s Classic American Custom Coupe"),
    (r"\bMercury\s+Coupe\b", "Classic American Custom Coupe"),
    (r"\bF1\s+Engine\b", "Open-Wheel Formula Engine"),
    (r"\bF1\s+Car\b", "Open-Wheel Race Car"),
    (r"\bFormula\s+1\b", "Open-Wheel Formula"),
    (r"\bF1\b", "Open-Wheel Formula"),
    (r"\bHarry\s+Potter\s+Bookend\b", "Wizard Academy Bookend"),
    (r"\bHarry\s+Potter\b", "Wizard Academy"),
    (r"\bGryffindor\s+Common\s+Room\b", "Crimson Lion Dormitory Common Room"),
    (r"\bRavenclaw\s+Common\s+Room\b", "Blue Eagle Tower Common Room"),
    (r"\bSlytherin\s+Common\s+Room\b", "Emerald Serpent Dungeon Common Room"),
    (r"\bHufflepuff\s+Common\s+Room\b", "Golden Badger Basement Common Room"),
    (r"\bBuckbeak\s+the\s+Hippogriff\b", "Winged Hippogriff Fantasy Creature"),
    (r"\bLord\s+of\s+the\s+Rings\s+Bookends\b", "Middle-Earth Inspired Fantasy Bookends"),
    (r"\bLord\s+of\s+the\s+Rings\b", "Middle-Earth Inspired Fantasy"),
    (r"\bBlack\s+Pearl\s+Pirate\s+Ship\b", "Cursed Ghost Pirate Ship"),
    (r"\bBlack\s+Pearl\b", "Cursed Ghost Pirate Ship"),
    (r"\bQueen\s+Anne['’]s\s+Revenge\b", "Crimson Captain Pirate Warship"),
    (r"\bFlying\s+Dutchman\b", "Phantom Ghost Pirate Ship"),
    (r"\bDale['’]s\s+RV\b", "Apocalypse Survivor Camper RV"),
    (r"\bSukhoi\s+Su[\-\s]?57\b", "Su-57"),
    (r"\bMikoyan\s+MiG[\-\s]?29\b", "MiG-29"),
    (r"\bGranTurismo\b", "Grand Tourer"),
    (r"\bMaserati\b", "Italian GT"),
]

# Residual IP audit regex (strict, excludes generic words)
IP_AUDIT_RE = re.compile(
    r"\b(ferrari|lamborghini|lambo|maserati|granturismo|porsche|bugatti|mclaren|mercedes|amg|audi|bmw|"
    r"ford|mustang|dodge|charger|chevy|chevrolet|camaro|corvette|toyota|mazda|nissan|ktm|kawasaki|"
    r"rolls[\-\s]royce|mercury|ram\s+police|harry\s+potter|hogwarts|gryffindor|ravenclaw|hufflepuff|"
    r"slytherin|buckbeak|lord\s+of\s+the\s+rings|rivendell|star\s+wars|disney|marvel|avengers|batman|"
    r"black\s+pearl|flying\s+dutchman|queen\s+anne['’]?s\s+revenge|dale['’]?s\s+rv|f1|formula\s+1|"
    r"sukhoi|mikoyan|lego|leg0|technic)\b",
    re.I,
)

# High-risk IP regex for Title/SEO scoring flag (excludes 'technic' which is tracked separately if desensitized)
IP_FLAG_RE = re.compile(
    r"\b(ferrari|lamborghini|lambo|maserati|granturismo|porsche|bugatti|mclaren|mercedes|amg|audi|bmw|"
    r"ford|mustang|dodge|charger|chevy|chevrolet|camaro|corvette|toyota|mazda|nissan|ktm|kawasaki|"
    r"rolls[\-\s]royce|mercury|ram\s+police|harry\s+potter|hogwarts|gryffindor|ravenclaw|hufflepuff|"
    r"slytherin|buckbeak|lord\s+of\s+the\s+rings|rivendell|star\s+wars|disney|marvel|avengers|batman|"
    r"black\s+pearl|flying\s+dutchman|queen\s+anne['’]?s\s+revenge|dale['’]?s\s+rv|f1|formula\s+1|"
    r"sukhoi|mikoyan)\b",
    re.I,
)

LOWER_NOUN_RE = re.compile(
    r"\b(fighter|bomber|helicopter|submarine|supercar|racing car|muscle car|sports car|bookend|bookends|knight)$"
)
COLLISION_PATTERNS = [
    re.compile(r"\b([a-zA-Z]{3,})\s+\1\b", re.I),
    re.compile(r"lights\s+light-up", re.I),
    re.compile(r"lighting\s+kit\s+light-up", re.I),
    re.compile(r"bookend\s+book\s+nook", re.I),
]
PRE_SKU_RE = re.compile(r"^(ZZ|ZYBL-|ZY|BK|MX)", re.I)


def has_any(text_low, keywords):
    return any(k in text_low for k in keywords)


def is_utility_row(row):
    typ = (row.get("Type") or "").strip().lower()
    t = (row.get("Title") or "").strip().lower()
    return typ == "utility" or "extra shipping fee" in t or "test link only" in t


def desensitize_text(text):
    out = text
    for pat, repl in IP_REPLACEMENTS:
        out = re.sub(pat, repl, out, flags=re.I)
    out = re.sub(r"\bTechnic\b", "Mechanical", out, flags=re.I)
    out = re.sub(r"\s+", " ", out).strip()
    return out


def slugify_handle(text):
    s = text.lower()
    s = re.sub(r"['’]", "", s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    s = re.sub(r"-{2,}", "-", s)
    return s[:90].strip("-")


def extract_meta(row, brand_fallback="MOC"):
    body_txt = re.sub(r"<[^>]+>", "\n", row.get("Body (HTML)") or "")
    body_flat = re.sub(r"\s+", " ", body_txt).strip()
    bm = re.search(
        r"Brand:\s*([^\n<]+?)(?:\s+Model Number:|\s+Brick Count:|\s+Color Box:|$)",
        body_flat,
        re.I,
    )
    mm = re.search(r"Model Number:\s*([^\s,<]+)", body_flat, re.I)
    pm = re.search(r"Brick Count:\s*([\d,]+)\s*(?:pcs|pieces|pc)?", body_flat, re.I)

    vendor = (row.get("Vendor") or "").strip()
    sku = (row.get("Variant SKU") or "").strip()
    title = (row.get("Title") or "").strip()
    tags = (row.get("Tags") or "").strip()

    b_brand = bm.group(1).strip() if bm else ""
    b_model = mm.group(1).strip() if mm else ""
    b_pcs = pm.group(1).replace(",", "") if pm else ""

    used_fallback = False
    if b_brand and b_brand.lower() != "other":
        brand = b_brand
    elif vendor and vendor.lower() != "other":
        brand = vendor
    else:
        brand = brand_fallback
        used_fallback = True

    if b_model:
        model = b_model
    elif sku:
        if brand == "MOC" and sku.upper().startswith("MOC-"):
            model = sku[4:]
        else:
            model = sku
    else:
        model = ""

    if not b_pcs:
        for src in (title, body_flat, tags):
            m = re.search(r"\b(\d{1,2}[,\s]?\d{3}|\d{2,4})\s*(?:pcs|pieces|pc|blocks|bricks|parts)\b", src, re.I)
            if m:
                cand = re.sub(r"[,\s]", "", m.group(1))
                if cand.isdigit() and 30 <= int(cand) <= 30000:
                    b_pcs = cand
                    break

    pcs_int = int(b_pcs) if (b_pcs and b_pcs.isdigit() and int(b_pcs) > 0) else None
    orig_blob = (title + " " + body_flat[:160]).lower()
    sm = re.search(r"\b(1\s*[:/]\s*(?:6|8|10|12|14|16|18|20|24|32|35|48|72|100|125|200|250|350|500|700|800|1000|2000))\b", title)
    scale = sm.group(1).replace(" ", "").replace("/", ":") if sm else ""
    has_led = has_any(orig_blob, ["led light", "lighting kit", "with light"])
    has_motor = has_any(orig_blob, ["with motor", "motorized", "motorised", "remote control"])

    return {
        "brand": brand,
        "used_fallback": used_fallback,
        "model": model,
        "sku": sku,
        "pcs_int": pcs_int,
        "scale": scale,
        "has_led": has_led,
        "has_motor": has_motor,
        "body_flat": body_flat,
    }


def clean_product_name(title, brand, model, do_desensitize=False):
    name = title.replace("\u00a0", " ")
    name = re.sub(r"\s+", " ", name).strip()
    name = re.sub(r"^(\d+:\d+)\s+The\s+", r"\1 ", name, flags=re.I)
    if re.match(r"^The\s+", name, flags=re.I):
        rest = re.sub(r"^The\s+", "", name, flags=re.I).strip()
        if rest and not re.match(r"^(One Ring|Lord of the Rings)", rest, re.I):
            name = rest
    for w_low, w_cap in [
        (r"\bfighter\b", "Fighter"),
        (r"\bbomber\b", "Bomber"),
        (r"\bhelicopter\b", "Helicopter"),
        (r"\bsubmarine\b", "Submarine"),
        (r"\bsupercar\b", "Supercar"),
        (r"\bracing car\b", "Racing Car"),
        (r"\bmuscle car\b", "Muscle Car"),
        (r"\bsports car\b", "Sports Car"),
        (r"\bbookend\b", "Bookend"),
        (r"\bbookends\b", "Bookends"),
        (r"\bknight\b", "Knight"),
    ]:
        name = re.sub(w_low, w_cap, name)
    if brand and name.lower().startswith(brand.lower() + " "):
        name = name[len(brand):].strip()
    if model and name.lower().startswith(model.lower() + " "):
        name = name[len(model):].strip()
    if do_desensitize:
        name = desensitize_text(name)
    return name.strip()


def pick_suffix(name, typ, pcs_int, do_desensitize=False):
    nl = name.lower()
    mech = "Mechanical" if do_desensitize else "Technic"
    if has_any(nl, ["building set", "building kit", "building blocks", "block set", "model kit", "brick set"]):
        return "", ""
    if has_any(nl, ["bookend", "book nook"]):
        return "Display Building Set", "Building Set"
    if "book" in nl and typ == "Botanical & Decor":
        return "Book Nook Building Set", "Book Nook Set"
    if has_any(nl, ["led light", "lighting kit"]):
        return "Display Building Set", "Building Set"
    if has_any(nl, ["neon "]):
        return "LED Light-Up Building Set", "LED Building Set"
    if has_any(nl, ["halloween", "haunted house"]):
        return "Display Building Set", "Building Set"
    if has_any(nl, ["christmas", "santa"]):
        return "Gift Building Set", "Building Set"
    if has_any(nl, ["hippogriff", "gryffindor", "ravenclaw", "hufflepuff", "slytherin", "hogwarts", "harry potter", "wizard academy", "common room"]):
        return "Fantasy Display Building Set", "Fantasy Set"

    if typ == "Vehicles & Technic" or has_any(
        nl, ["supercar", "hypercar", "sports car", "grand tourer", "formula", "gt3", "motorcycle", "cafe racer", "locomotive", "train", "crane", "excavator", "loader", "truck", "pickup", "suv"]
    ):
        is_motor = has_any(nl, ["motorized", "motorised", "remote control", "with motor", "rc "])
        if has_any(nl, ["engine", "turbofan"]):
            return ("Model Building Kit", "Building Kit") if "engine" in nl else ("Engine Model Building Kit", "Model Kit")
        if has_any(nl, ["locomotive", "train", "gwr ", "br 101", "br 221", "br 211", "bb 15000", "class 9000", "norfolk", "big boy"]):
            return ("Model Building Set", "Building Set") if has_any(nl, ["locomotive", "train"]) else ("Train Model Building Set", "Train Set")
        if has_any(nl, ["motorcycle", "cafe racer", "1000rr", "cruiser", "scooter", "bike"]):
            return ("Model Building Kit", "Model Kit") if "motorcycle" in nl else ("Motorcycle Model Building Kit", "Model Kit")
        if has_any(nl, ["crane", "excavator", "loader", "bulldozer", "forklift", "mixer", "grader", "digger", "dump truck"]):
            return ("RC Construction Building Set" if is_motor else f"{mech} Construction Building Set"), "Building Set"
        if re.search(r"\brv\b", nl) or has_any(nl, ["camper", "motorhome", "mail truck", "vintage c1"]):
            return "Vehicle Model Building Set", "Building Set"
        if has_any(nl, ["truck", "trailer", "pickup", "van", "tractor", "suv", "jeep", "police car", "police cruiser", "taxi"]):
            return (f"{mech} Building Set" if "model)" in nl else f"{mech} Model Building Set"), "Building Set"
        if has_any(nl, ["formula", "open-wheel", "mp4", "racing", "race car"]):
            return (f"{mech} Building Kit" if ("race car" in nl and "model)" in nl) else (f"{mech} Model Building Kit" if "race car" in nl else f"{mech} Race Car Building Set")), "Race Car Set"
        if has_any(nl, ["supercar", "sports car", "hypercar", "grand tourer", "coupe", "roadster", "convertible", "gt ", "gtr", "dmc", "c1"]):
            if pcs_int and pcs_int <= 550:
                return ("Building Set" if "sports car" in nl else "Speed Car Building Set"), "Building Set"
            if "model)" in nl:
                return (f"{mech} Building Kit" if has_any(nl, ["supercar", "hypercar", "sports car"]) else f"{mech} Supercar Building Kit"), "Building Kit"
            return (f"{mech} Model Building Kit" if has_any(nl, ["supercar", "hypercar", "sports car"]) else f"{mech} Supercar Building Set"), "Building Kit"
        return f"{mech} Vehicle Building Set", "Building Set"

    if typ == "Military & Ships":
        if has_any(nl, ["fighter", "bomber", "helicopter", "aircraft", "chinook", "tomcat", "hawkeye", "flying shark", "rafale", "sr-71", "sr-72", "p-51", "f-14", "f-15", "f-16", "f-18", "f-22", "f-35", "j-15", "j-20", "j-36", "j-50", "su-57", "mig-29", "b-2", "tu-160", "ch-47", "ch-53", "hh-60", "wz-10", "hurricane"]):
            return ("Military Model Building Kit", "Model Kit") if has_any(nl, ["fighter", "bomber", "helicopter", "aircraft"]) else ("Fighter Jet Building Kit", "Aircraft Kit")
        if has_any(nl, ["submarine", "u-boat", "ssn", "jiaolong"]):
            return "Naval Model Building Kit", "Model Kit"
        if has_any(nl, ["tank", "panzer", "tiger", "leopard", "abrams", "t-34", "t-90", "artillery", "howitzer", "missile", "armored", "carrier", "apc", "ifv", "rocket", "launcher", "gun", "rifle", "pistol", "sniper", "atomic bomb"]):
            return ("Military Model Building Kit", "Model Kit") if has_any(nl, ["tank", "rifle", "gun", "pistol", "bomb", "artillery"]) else ("Military Building Block Set", "Building Set")
        if has_any(nl, ["ship", "warship", "battleship", "destroyer", "cruiser", "frigate", "victory", "clipper", "yacht", "boat", "pirate", "vessel", "fleet", "galleon", "schooner"]):
            return ("Display Model Building Kit", "Model Kit") if has_any(nl, ["ship", "warship", "battleship", "boat", "yacht"]) else ("Sailing Ship Building Set", "Ship Model Set")
        return "Military Model Building Set", "Building Set"

    if typ == "Architecture":
        if has_any(nl, ["castle", "fortress", "keep", "outpost", "citadel", "stronghold", "tower"]):
            return ("Medieval Building Block Set", "Building Set") if has_any(nl, ["castle", "fortress", "tower"]) else ("Castle Architecture Building Set", "Building Set")
        if has_any(nl, ["cathedral", "church", "abbey", "notre dame", "palace", "bank", "opera", "museum", "hall", "temple", "shrine", "pagoda", "capitol", "bridge", "clock", "library", "hsbc"]):
            return "Architecture Display Building Set", "Architecture Set"
        if has_any(nl, ["bar", "club", "shop", "store", "cafe", "bakery", "tavern", "inn", "house", "mansion", "villa", "cabin", "office", "station", "bedroom", "workshop", "studio", "pharmacy", "cinema", "theater", "restaurant", "market", "bazaar", "city", "street"]):
            return "Modular Building Set", "Modular Set"
        return "Architecture Building Block Set", "Building Set"

    if typ == "Botanical & Decor":
        if has_any(nl, ["flower", "rose", "tulip", "orchid", "bouquet", "floral", "succulent", "bonsai", "plant", "potted", "lotus", "lily", "sunflower", "blossom", "daisy", "peony", "iris", "garden", "tree", "sakura", "bamboo", "mushroom"]):
            return ("Botanical Decor Building Set", "Botanical Set") if has_any(nl, ["flower", "floral", "bouquet", "rose", "tulip", "plant"]) else ("Botanical Flower Building Set", "Botanical Set")
        if has_any(nl, ["cat", "dog", "bear", "bee", "ladybug", "mantis", "bird", "parrot", "owl", "fox", "deer", "dragon", "butterfly", "frog", "turtle", "whale", "shark", "fish", "penguin", "rabbit", "animal", "insect"]):
            return "Animal Display Building Set", "Building Set"
        return "Home Decor Building Block Set", "Building Set"

    if typ == "Fantasy & Sci-Fi":
        if has_any(nl, ["helmet", "mask"]):
            return "Collectible Model Building Kit", "Model Kit"
        if has_any(nl, ["mech", "robot", "trooper", "titan", "reaper", "gundam", "cyborg", "armor"]):
            return "Sci-Fi Mech Building Kit", "Mech Model Kit"
        if has_any(nl, ["lagrange", "starship", "spaceship", "space ", "shuttle", "planet", "aircraft", "roller coaster", "galaxy", "ufo", "rocket"]):
            return "Sci-Fi Model Building Set", "Sci-Fi Set"
        if has_any(nl, ["castle", "dragon", "elf", "elven", "wizard", "magic", "witch", "vampire", "ghost", "haunted", "halloween", "dungeon", "steampunk"]):
            return "Fantasy Display Building Set", "Fantasy Set"
        return "Sci-Fi & Fantasy Building Set", "Building Set"

    if typ == "Gifts & Deals":
        if has_any(nl, ["christmas", "santa", "holiday"]):
            return "Gift Building Set", "Building Set"
        if has_any(nl, ["halloween", "haunted"]):
            return "Display Building Set", "Building Set"
        return "Gift Building Block Set", "Building Set"

    return "Building Block Set", "Building Set"


def optimize_pair(row, meta, do_desensitize=False):
    old_t = (row.get("Title") or "").strip()
    typ = (row.get("Type") or "").strip()
    brand, model, pcs_int = meta["brand"], meta["model"], meta["pcs_int"]
    clean_name = clean_product_name(old_t, brand, model, do_desensitize=do_desensitize)
    long_sfx, short_sfx = pick_suffix(clean_name, typ, pcs_int, do_desensitize=do_desensitize)

    prefix = " ".join(p for p in [brand, model, clean_name] if p).strip()
    full_core = f"{prefix} {long_sfx}".strip() if long_sfx else prefix
    new_t = f"{full_core} | {pcs_int:,} PCS" if pcs_int else full_core

    pcs_sfx = f" | {pcs_int:,} PCS" if pcs_int else ""
    cand0 = f"{prefix} {short_sfx}{pcs_sfx}".strip() if short_sfx else f"{prefix}{pcs_sfx}"
    cand1 = f"{prefix} {short_sfx}".strip() if short_sfx else prefix
    cand2 = f"{prefix}{pcs_sfx}"
    if len(cand0) <= 68:
        new_s = cand0
    elif len(cand1) <= 68:
        new_s = cand1
    elif len(cand2) <= 70:
        new_s = cand2
    else:
        new_s = prefix

    # Enforce hard trademark & duplicate-word safety
    new_t = LEGO_TM_RE.sub("Brick", new_t)
    new_s = LEGO_TM_RE.sub("Brick", new_s)
    new_t = re.sub(r"\b([a-zA-Z]{3,})\s+\1\b", r"\1", new_t, flags=re.I)
    new_s = re.sub(r"\b([a-zA-Z]{3,})\s+\1\b", r"\1", new_s, flags=re.I)
    return new_t.strip(), new_s.strip(), clean_name


def grade_of(score):
    if score >= 95:
        return "S"
    if score >= 85:
        return "A"
    if score >= 70:
        return "B"
    if score >= 50:
        return "C"
    return "D"


def detect_ip_hits(text, regex=IP_FLAG_RE):
    return sorted(set(m.group(0) for m in regex.finditer(text or "")))


def score_item(title, seo_title, meta, title_counts, seo_counts):
    codes = []
    t = (title or "").strip()
    s = (seo_title or "").strip()
    tl = t.lower()
    sl = s.lower()

    d_struct = 0
    brand, model, sku = meta["brand"], meta["model"], meta["sku"]
    if brand and brand.lower() != "other" and brand.lower() in tl:
        d_struct += 8
    elif "other" in tl.split()[:2]:
        codes.append("GENERIC_BRAND")
    else:
        codes.append("NO_BRAND")

    if model and model.lower() in tl:
        d_struct += 10
    elif sku and PRE_SKU_RE.match(sku) and sku.lower() in tl:
        d_struct += 4
        codes.append("PREFIXED_SKU_ONLY")
    else:
        codes.append("NO_MODEL")

    rem = re.sub(re.escape(brand), "", t, flags=re.I) if brand else t
    rem = re.sub(re.escape(model), "", rem, flags=re.I) if model else rem
    rem = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff]+", " ", rem).strip()
    if len(rem.split()) >= 1:
        d_struct += 7
    else:
        codes.append("NO_NAME")

    d_kw = 0
    if CORE_KW_RE.search(t):
        d_kw += 12
    else:
        codes.append("NO_CORE_KW")
    if SUBCAT_KW_RE.search(t):
        d_kw += 8
    else:
        codes.append("NO_SUBCAT_KW")

    d_spec = 0
    if meta["pcs_int"]:
        if re.search(r"\b\d[\d,]*\s*(?:pcs|pieces)\b", t, re.I):
            d_spec += 10
        else:
            codes.append("NO_PCS")
    else:
        d_spec += 7
        codes.append("PCS_NOT_IN_SRC")

    feat_ok = True
    if meta["scale"] and meta["scale"].lower() not in tl.replace(" ", ""):
        feat_ok = False
    if meta["has_led"] and not has_any(tl, ["led", "light"]):
        feat_ok = False
    if meta["has_motor"] and not has_any(tl, ["motor", "rc ", "remote control"]):
        feat_ok = False
    if feat_ok:
        d_spec += 5
    else:
        codes.append("MISSING_SCALE_OR_FEAT")

    d_len = 0
    slen, tlen = len(s), len(t)
    if slen == 0:
        codes.append("SEO_EMPTY")
    elif 35 <= slen <= 65:
        d_len += 10
    elif 66 <= slen <= 70:
        d_len += 7
        codes.append("SEO_NEAR_LIMIT")
    elif 25 <= slen <= 34:
        d_len += 4
        codes.append("SEO_SHORT")
    elif 71 <= slen <= 78:
        d_len += 4
        codes.append("SEO_LONG")
    else:
        codes.append("SEO_SHORT" if slen < 25 else "SEO_LONG")

    if 45 <= tlen <= 100:
        d_len += 5
    elif 30 <= tlen <= 44 or 101 <= tlen <= 125:
        d_len += 3
        codes.append("TITLE_SHORT" if tlen < 45 else "TITLE_LONG")
    else:
        codes.append("TITLE_SHORT" if tlen < 30 else "TITLE_LONG")

    d_uniq = 0
    if t and title_counts.get(tl, 0) == 1:
        d_uniq += 5
    else:
        codes.append("DUP_TITLE")
    if s and seo_counts.get(sl, 0) == 1:
        d_uniq += 5
    elif s:
        codes.append("DUP_SEO_TITLE")

    d_clean = 0
    if not any(pat.search(t) or pat.search(s) for pat in COLLISION_PATTERNS):
        d_clean += 4
    else:
        codes.append("REPEATED_WORD")

    if not re.match(r"^(?:The\s+|\d+:\d+\s+The\s+)", t, re.I) and "  " not in t and "\u00a0" not in t:
        d_clean += 3
    else:
        codes.append("LEADING_THE_OR_SPACE")

    core_part = t.split("|")[0].strip()
    if not LOWER_NOUN_RE.search(core_part):
        d_clean += 3
    else:
        codes.append("BAD_CASING")

    if LEGO_TM_RE.search(t) or LEGO_TM_RE.search(s):
        d_tm = 0
        codes.append("LEGO_TM")
    else:
        d_tm = 5

    total = d_struct + d_kw + d_spec + d_len + d_uniq + d_clean + d_tm
    ip_hits = detect_ip_hits(t, IP_FLAG_RE)
    return {
        "total": total,
        "grade": grade_of(total),
        "struct": d_struct,
        "kw": d_kw,
        "spec": d_spec,
        "len": d_len,
        "uniq": d_uniq,
        "clean": d_clean,
        "tm": d_tm,
        "codes": codes,
        "ip_hits": ip_hits,
    }


def scan_residual_ip(rows, handle_to_safe_name):
    """Group ALL CSV rows by Handle and detect lingering IP words in Handle, Tags, Body (HTML), Image Alt Text."""
    by_handle = {}
    for r in rows:
        h = (r.get("Handle") or "").strip()
        if not h:
            continue
        rec = by_handle.setdefault(h, {"vendor": "", "sku": "", "title": "", "h_hits": set(), "tg_hits": set(), "bd_hits": set(), "alt_hits": set(), "alt_cnt": 0})
        if (r.get("Title") or "").strip():
            rec["vendor"] = r.get("Vendor", "")
            rec["sku"] = r.get("Variant SKU", "")
            rec["title"] = r.get("Title", "")
            rec["h_hits"].update(x.lower() for x in detect_ip_hits(h, IP_AUDIT_RE))
            rec["tg_hits"].update(x.lower() for x in detect_ip_hits(r.get("Tags", ""), IP_AUDIT_RE))
            bd = re.sub(r"<[^>]+>", " ", r.get("Body (HTML)") or "")
            rec["bd_hits"].update(x.lower() for x in detect_ip_hits(bd, IP_AUDIT_RE))
        alt = r.get("Image Alt Text") or ""
        if alt.strip():
            ah = [x.lower() for x in detect_ip_hits(alt, IP_AUDIT_RE)]
            if ah:
                rec["alt_hits"].update(ah)
                rec["alt_cnt"] += 1

    out = []
    for h, rec in by_handle.items():
        if rec["h_hits"] or rec["tg_hits"] or rec["bd_hits"] or rec["alt_hits"]:
            # Determine risk level: high if anything besides 'technic' appears
            all_terms = rec["h_hits"] | rec["tg_hits"] | rec["bd_hits"] | rec["alt_hits"]
            high_terms = sorted(all_terms - {"technic"})
            risk = "高危(需处理)" if high_terms else "低危(仅technic标签)"
            redir_from = ""
            redir_to = ""
            if rec["h_hits"] - {"technic"}:
                safe_name = handle_to_safe_name.get(h, "")
                new_slug = slugify_handle(safe_name) if safe_name else ""
                if new_slug:
                    redir_from = f"/products/{h}"
                    redir_to = f"/products/{new_slug}"
            out.append([
                risk,
                h,
                rec["vendor"],
                rec["sku"],
                ", ".join(sorted(rec["h_hits"])),
                ", ".join(sorted(rec["tg_hits"])),
                ", ".join(sorted(rec["bd_hits"])),
                f"{', '.join(sorted(rec['alt_hits']))} ({rec['alt_cnt']}张)" if rec["alt_hits"] else "",
                redir_from,
                redir_to,
            ])
    out.sort(key=lambda x: (0 if "高危" in x[0] else 1, 0 if x[8] else 1, x[1]))
    return out


def write_excel(out_xlsx, results, skipped, residual_rows, desensitized, brand_fallback):
    wb = Workbook()
    NAVY = "1F4E78"
    thin = Side(border_style="thin", color="D9D9D9")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    hdr_font = Font(name="Microsoft YaHei", size=10, bold=True, color="FFFFFF")
    hdr_fill = PatternFill("solid", fgColor=NAVY)
    body_font = Font(name="Microsoft YaHei", size=9.5, color="111111")
    bold_font = Font(name="Microsoft YaHei", size=9.5, bold=True, color="0F172A")
    center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    left = Alignment(horizontal="left", vertical="center", wrap_text=True)

    # Sheet 1: 总览与得分分布
    ws0 = wb.active
    ws0.title = "总览与得分分布"
    ws0.append(["指标", "优化前 (BEFORE)", "优化后 (AFTER)", "提升幅度 / 说明"])
    for ci, w in enumerate([32, 20, 20, 36], 1):
        c = ws0.cell(row=1, column=ci)
        c.font = hdr_font
        c.fill = hdr_fill
        c.alignment = center
        c.border = border
        ws0.column_dimensions[get_column_letter(ci)].width = w
    ws0.row_dimensions[1].height = 26

    bef_totals = [r["before"]["total"] for r in results]
    aft_totals = [r["after"]["total"] for r in results]
    avg_b = sum(bef_totals) / len(bef_totals) if bef_totals else 0
    avg_a = sum(aft_totals) / len(aft_totals) if aft_totals else 0
    med_b = statistics.median(bef_totals) if bef_totals else 0
    med_a = statistics.median(aft_totals) if aft_totals else 0
    des_cnt = sum(1 for r in results if r["was_desensitized"])
    high_res_cnt = sum(1 for x in residual_rows if "高危" in x[0])
    redir_cnt = sum(1 for x in residual_rows if x[8])

    summary_rows = [
        ["参评商品数（已跳过Utility）", len(results), len(results), f"跳过 Utility 行: {len(skipped)} 条"],
        ["全站平均分 (满分100)", round(avg_b, 1), round(avg_a, 1), f"+{avg_a - avg_b:.1f} 分"],
        ["中位数得分", round(med_b, 1), round(med_a, 1), f"+{med_a - med_b:.1f} 分"],
        ["最低分 / 最高分", f"{min(bef_totals)} / {max(bef_totals)}", f"{min(aft_totals)} / {max(aft_totals)}", ""],
    ]
    for g in ["S", "A", "B", "C", "D"]:
        cb = sum(1 for r in results if r["before"]["grade"] == g)
        ca = sum(1 for r in results if r["after"]["grade"] == g)
        label = {"S": "S 级 (95–100)", "A": "A 级 (85–94)", "B": "B 级 (70–84)", "C": "C 级 (50–69)", "D": "D 级 (0–49)"}[g]
        summary_rows.append([label, f"{cb} ({cb/len(results)*100:.1f}%)", f"{ca} ({ca/len(results)*100:.1f}%)", f"{ca - cb:+d} 款"])

    dims = [
        ("核心结构 (满分25)", "struct", 25),
        ("搜索热词 (满分20)", "kw", 20),
        ("规格锚点 PCS/功能 (满分15)", "spec", 15),
        ("长度与SERP友好 (满分15)", "len", 15),
        ("全站唯一性 (满分10)", "uniq", 10),
        ("清洁度可读性 (满分10)", "clean", 10),
        ("商标合规 无LEGO (满分5)", "tm", 5),
    ]
    summary_rows.append(["--- 七维度均分 ---", "", "", ""])
    for lbl, key, mx in dims:
        db = sum(r["before"][key] for r in results) / len(results)
        da = sum(r["after"][key] for r in results) / len(results)
        summary_rows.append([lbl, round(db, 2), round(da, 2), f"+{da - db:.2f} / 满分{mx}"])

    summary_rows.append(["--- 商标脱敏与残留排查 ---", "", "", ""])
    summary_rows.append(["IP 脱敏开关 (--desensitize-ip)", "已开启" if desensitized else "未开启", f"改写 {des_cnt} 款", "国别+引擎+车型安全描述写法"])
    summary_rows.append(["Title/SEO 含 LEGO 违规词", sum(1 for r in results if "LEGO_TM" in r["before"]["codes"]), sum(1 for r in results if "LEGO_TM" in r["after"]["codes"]), "硬合规否决项（必须为 0）"])
    summary_rows.append(["Title 优化后仍含 IP_REVIEW 词", sum(1 for r in results if r["before"]["ip_hits"]), sum(1 for r in results if r["after"]["ip_hits"]), "目标：0（或仅剩你确认已授权款）"])
    summary_rows.append([f"原Vendor=Other 替换为 {brand_fallback}", "-", sum(1 for r in results if r["meta"]["used_fallback"]), f"原表品牌为 Other 的商品已替换"])
    summary_rows.append(["Handle/正文/Tags/Alt 残留高危IP", "-", f"{high_res_cnt} 款", f"其中 {redir_cnt} 款附 301 重定向建议（见Sheet4）"])

    for ri, row in enumerate(summary_rows, 2):
        ws0.append(row)
        is_sep = str(row[0]).startswith("---")
        for ci in range(1, 5):
            c = ws0.cell(row=ri, column=ci)
            c.border = border
            c.font = bold_font if (is_sep or ci == 1 or ri in (2, 3)) else body_font
            c.alignment = left if ci in (1, 4) else center
            if is_sep:
                c.fill = PatternFill("solid", fgColor="E8EEF5")
        ws0.row_dimensions[ri].height = 22

    # Sheet 2: 逐品跑分对比明细
    ws1 = wb.create_sheet("逐品跑分对比明细")
    h1 = [
        "Handle (未改)", "Vendor", "识别品牌", "官方货号", "颗粒数", "Type",
        "原 Title", "新 Title (脱敏+SEO)", "原 SEO Title", "新 SEO Title",
        "优化前分", "优化后分", "提分", "后等级",
        "结构/25", "热词/20", "规格/15", "长度/15", "唯一/10", "清洁/10", "合规/5",
        "是否脱敏", "优化后扣分码", "剩余IP词"
    ]
    w1 = [24, 12, 14, 10, 8, 16, 30, 52, 22, 46, 8, 8, 7, 7, 7, 7, 7, 7, 7, 7, 7, 10, 20, 16]
    ws1.append(h1)
    for ci, (h, w) in enumerate(zip(h1, w1), 1):
        c = ws1.cell(row=1, column=ci)
        c.font = hdr_font
        c.fill = hdr_fill
        c.alignment = center
        c.border = border
        ws1.column_dimensions[get_column_letter(ci)].width = w
    ws1.row_dimensions[1].height = 28
    ws1.freeze_panes = "G2"

    for ri, r in enumerate(results, 2):
        b, a, m = r["before"], r["after"], r["meta"]
        row = [
            r["handle"], r["vendor"], m["brand"], m["model"], m["pcs_int"] or "", r["type"],
            r["old_title"], r["new_title"], r["old_seo"], r["new_seo"],
            b["total"], a["total"], a["total"] - b["total"], a["grade"],
            a["struct"], a["kw"], a["spec"], a["len"], a["uniq"], a["clean"], a["tm"],
            "已脱敏" if r["was_desensitized"] else "", ", ".join(a["codes"]), ", ".join(a["ip_hits"]),
        ]
        ws1.append(row)
        for ci in range(1, len(h1) + 1):
            c = ws1.cell(row=ri, column=ci)
            c.border = border
            c.font = bold_font if ci in (8, 12, 14) else body_font
            c.alignment = center if ci in (2, 3, 4, 5, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22) else left
            if ci == 14:
                fg = {"S": "D9EAD3", "A": "E2EFDA", "B": "FFF2CC", "C": "FCE4D6", "D": "F4CCCC"}[a["grade"]]
                c.fill = PatternFill("solid", fgColor=fg)
            if ci == 22 and r["was_desensitized"]:
                c.fill = PatternFill("solid", fgColor="DBEAFE")
            if ci == 24 and a["ip_hits"]:
                c.fill = PatternFill("solid", fgColor="FCE4D6")
        ws1.row_dimensions[ri].height = 26
    ws1.auto_filter.ref = f"A1:{get_column_letter(len(h1))}{len(results)+1}"

    # Sheet 3: 待人工复核清单
    ws2 = wb.create_sheet("待人工复核清单")
    h2 = ["原因标签", "Handle", "Vendor", "识别品牌/货号", "优化后分", "等级", "新 Title", "说明"]
    w2 = [20, 24, 13, 20, 9, 7, 52, 36]
    ws2.append(h2)
    for ci, (h, w) in enumerate(zip(h2, w2), 1):
        c = ws2.cell(row=1, column=ci)
        c.font = hdr_font
        c.fill = hdr_fill
        c.alignment = center
        c.border = border
        ws2.column_dimensions[get_column_letter(ci)].width = w
    ws2.row_dimensions[1].height = 26
    ws2.freeze_panes = "A2"

    review_rows = []
    for r in skipped:
        review_rows.append(["SKIP(Utility)", r["handle"], r["vendor"], r["sku"], "-", "-", r["old_title"], "功能性/测试链接，原样跳过未修改"])
    for r in results:
        a, m = r["after"], r["meta"]
        if "LEGO_TM" in a["codes"]:
            review_rows.append(["LEGO_TM(高危)", r["handle"], r["vendor"], f"{m['brand']} {m['model']}", a["total"], a["grade"], r["new_title"], "命中违规商标词，必须整改"])
        if a["ip_hits"]:
            review_rows.append(["剩余IP_REVIEW", r["handle"], r["vendor"], f"{m['brand']} {m['model']}", a["total"], a["grade"], r["new_title"], "未自动脱敏词: " + ", ".join(a["ip_hits"])])
        if a["total"] < 85:
            review_rows.append(["SCORE<85", r["handle"], r["vendor"], f"{m['brand']} {m['model']}", a["total"], a["grade"], r["new_title"], "扣分: " + ", ".join(a["codes"])])
        if m["used_fallback"]:
            review_rows.append([f"Other→{brand_fallback}", r["handle"], r["vendor"], f"{m['brand']} {m['model']}", a["total"], a["grade"], r["new_title"], "原表Vendor/品牌为Other，已按规则替换"])

    for ri, row in enumerate(review_rows, 2):
        ws2.append(row)
        for ci in range(1, len(h2) + 1):
            c = ws2.cell(row=ri, column=ci)
            c.border = border
            c.font = bold_font if ci == 1 else body_font
            c.alignment = center if ci in (1, 3, 5, 6) else left
            if ci == 1:
                fg = "F4CCCC" if "LEGO" in row[0] or "剩余IP" in row[0] else ("FCE4D6" if "SCORE" in row[0] else "E8EEF5")
                c.fill = PatternFill("solid", fgColor=fg)
        ws2.row_dimensions[ri].height = 24
    ws2.auto_filter.ref = f"A1:{get_column_letter(len(h2))}{max(2, len(review_rows)+1)}"

    # Sheet 4: IP残留与301重定向清单
    ws3 = wb.create_sheet("IP残留与301重定向清单")
    h3 = ["风险等级", "原 Handle (未改)", "Vendor", "SKU", "Handle命中词", "Tags命中词", "Body正文命中词", "Image Alt命中词", "Redirect from (301旧链)", "Redirect to (建议新链)"]
    w3 = [17, 28, 12, 11, 20, 18, 22, 22, 34, 40]
    ws3.append(h3)
    for ci, (h, w) in enumerate(zip(h3, w3), 1):
        c = ws3.cell(row=1, column=ci)
        c.font = hdr_font
        c.fill = hdr_fill
        c.alignment = center
        c.border = border
        ws3.column_dimensions[get_column_letter(ci)].width = w
    ws3.row_dimensions[1].height = 28
    ws3.freeze_panes = "C2"

    for ri, row in enumerate(residual_rows, 2):
        ws3.append(row)
        for ci in range(1, len(h3) + 1):
            c = ws3.cell(row=ri, column=ci)
            c.border = border
            c.font = bold_font if ci == 1 else body_font
            c.alignment = center if ci in (1, 3, 4) else left
            if ci == 1:
                c.fill = PatternFill("solid", fgColor="FCE4D6" if "高危" in row[0] else "F2F2F2")
            if ci in (9, 10) and row[ci - 1]:
                c.fill = PatternFill("solid", fgColor="FFF2CC")
        ws3.row_dimensions[ri].height = 24
    ws3.auto_filter.ref = f"A1:{get_column_letter(len(h3))}{max(2, len(residual_rows)+1)}"

    wb.save(out_xlsx)


def main():
    ap = argparse.ArgumentParser(description="Optimize, IP-desensitize & 100-pt score Shopify brick SEO titles")
    ap.add_argument("input_csv", help="Path to Shopify / Matrixify exported product CSV")
    ap.add_argument("--out-dir", default="", help="Output directory (defaults to input CSV folder)")
    ap.add_argument("--score-only", action="store_true", help="Only score current titles without writing optimized CSV")
    ap.add_argument("--desensitize-ip", action="store_true", help="Replace unlicensed IP/brand terms with safe descriptive terms")
    ap.add_argument("--brand-fallback", default="MOC", help="Fallback brand when source Brand/Vendor is Other")
    args = ap.parse_args()

    src = Path(args.input_csv)
    out_dir = Path(args.out_dir) if args.out_dir else src.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    raw = src.read_bytes()
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    nl = "\r\n" if raw.count(b"\r\n") > 0 else "\n"
    text = raw.decode("utf-8-sig" if has_bom else "utf-8")

    rows = list(csv.DictReader(io.StringIO(text, newline="")))
    fieldnames = list(rows[0].keys()) if rows else []

    active_items = []
    skipped = []
    handle_to_safe_name = {}
    for idx, r in enumerate(rows):
        ot = (r.get("Title") or "").strip()
        if not ot:
            continue
        if is_utility_row(r):
            skipped.append({"idx": idx, "handle": r.get("Handle", ""), "vendor": r.get("Vendor", ""), "sku": r.get("Variant SKU", ""), "old_title": ot})
            continue
        meta = extract_meta(r, args.brand_fallback)
        old_s = (r.get("SEO Title") or "").strip()
        if args.score_only:
            new_t, new_s, clean_name = ot, old_s, ot
            was_des = False
        else:
            raw_clean = clean_product_name(ot, meta["brand"], meta["model"], do_desensitize=False)
            new_t, new_s, clean_name = optimize_pair(r, meta, do_desensitize=args.desensitize_ip)
            was_des = args.desensitize_ip and (raw_clean != clean_name)
        handle_to_safe_name[r.get("Handle", "")] = f"{meta['brand']} {meta['model']} {clean_name}"
        active_items.append({
            "idx": idx,
            "handle": r.get("Handle", ""),
            "vendor": r.get("Vendor", ""),
            "type": r.get("Type", ""),
            "meta": meta,
            "old_title": ot,
            "old_seo": old_s,
            "new_title": new_t,
            "new_seo": new_s,
            "was_desensitized": was_des,
        })

    bt_cnt = Counter(x["old_title"].lower() for x in active_items if x["old_title"])
    bs_cnt = Counter(x["old_seo"].lower() for x in active_items if x["old_seo"])
    at_cnt = Counter(x["new_title"].lower() for x in active_items if x["new_title"])
    as_cnt = Counter(x["new_seo"].lower() for x in active_items if x["new_seo"])

    for x in active_items:
        x["before"] = score_item(x["old_title"], x["old_seo"], x["meta"], bt_cnt, bs_cnt)
        x["after"] = score_item(x["new_title"], x["new_seo"], x["meta"], at_cnt, as_cnt)
        if not args.score_only:
            rows[x["idx"]]["Title"] = x["new_title"]
            rows[x["idx"]]["SEO Title"] = x["new_seo"]

    residual_rows = scan_residual_ip(rows, handle_to_safe_name)

    suffix = "_SEO脱敏跑分报告.xlsx" if args.desensitize_ip else "_SEO跑分对比报告.xlsx"
    out_xlsx = out_dir / f"{src.stem}{suffix}"
    write_excel(str(out_xlsx), active_items, skipped, residual_rows, args.desensitize_ip, args.brand_fallback)

    if not args.score_only:
        csv_suffix = "_SEO脱敏优化.csv" if args.desensitize_ip else "_SEO优化.csv"
        out_csv = out_dir / f"{src.stem}{csv_suffix}"
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=fieldnames, lineterminator=nl, quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        w.writerows(rows)
        out_bytes = buf.getvalue().encode("utf-8-sig" if has_bom else "utf-8")
        out_csv.write_bytes(out_bytes)

        orig_rows = list(csv.DictReader(io.StringIO(text, newline="")))
        new_rows = list(csv.DictReader(io.StringIO(out_bytes.decode("utf-8-sig" if has_bom else "utf-8"), newline="")))
        assert len(orig_rows) == len(new_rows), "Row count mismatch!"
        changed_cols = set()
        for o, n in zip(orig_rows, new_rows):
            for k in fieldnames:
                if o[k] != n[k]:
                    changed_cols.add(k)
        assert changed_cols <= {"Title", "SEO Title"}, f"Unexpected columns changed: {changed_cols}"
        print(f"CSV OK: {out_csv} | changed_cols={sorted(changed_cols)} | total_rows={len(new_rows)}")

    b_avg = sum(x["before"]["total"] for x in active_items) / len(active_items)
    a_avg = sum(x["after"]["total"] for x in active_items) / len(active_items)
    a_grades = dict(Counter(x["after"]["grade"] for x in active_items))
    rem_ip = [(x["meta"]["brand"], x["meta"]["model"], x["after"]["ip_hits"], x["new_title"]) for x in active_items if x["after"]["ip_hits"]]
    print(f"XLSX OK: {out_xlsx}")
    print(f"SCORE BEFORE avg={b_avg:.1f} -> AFTER avg={a_avg:.1f} (+{a_avg-b_avg:.1f}) | grades={a_grades}")
    print(f"Desensitized SKUs: {sum(1 for x in active_items if x['was_desensitized'])}")
    print(f"Fallback ({args.brand_fallback}) SKUs: {sum(1 for x in active_items if x['meta']['used_fallback'])}")
    print(f"LEGO_TM after: {sum(1 for x in active_items if 'LEGO_TM' in x['after']['codes'])}")
    print(f"Remaining IP_REVIEW in Title: {len(rem_ip)}")
    for r in rem_ip:
        print("  REMAIN:", r)
    high_res = [x for x in residual_rows if "高危" in x[0]]
    redir = [x for x in residual_rows if x[8]]
    print(f"Residual IP rows (Handle/Tags/Body/Alt): total={len(residual_rows)}, high_risk={len(high_res)}, 301_suggestions={len(redir)}")

    # Print repeated word check
    dup_hits = []
    for x in active_items:
        for col, txt in [("Title", x["new_title"]), ("SEO", x["new_seo"])]:
            if any(p.search(txt) for p in COLLISION_PATTERNS):
                dup_hits.append((x["meta"]["model"], col, txt))
    print(f"Repeated word collisions: {len(dup_hits)}", dup_hits[:8])


if __name__ == "__main__":
    main()
