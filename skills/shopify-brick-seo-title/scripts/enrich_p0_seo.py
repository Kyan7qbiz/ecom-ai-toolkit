import argparse
import csv
import hashlib
import html
import io
import re
from collections import Counter
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from optimize_and_score import (
    IP_AUDIT_RE,
    IP_FLAG_RE,
    LEGO_TM_RE,
    desensitize_text,
    extract_meta,
    is_utility_row,
)


def pick_var(seed_str, options):
    h = int(hashlib.md5(seed_str.encode("utf-8")).hexdigest(), 16)
    return options[h % len(options)]


def extract_box_size(body_html):
    m = re.search(r"Color\s*Box:\s*([^<\n]+)", body_html or "", re.I)
    if m:
        return re.sub(r"\s+", " ", m.group(1)).strip()
    return ""


def extract_theme_category(row, title_low):
    typ = (row.get("Type") or "").strip()
    if any(k in title_low for k in ["engine", "turbofan"]):
        return "engine"
    if any(k in title_low for k in ["locomotive", "train", "gwr ", "br 101", "br 221", "br 211", "bb 15000", "class 9000", "norfolk", "big boy"]):
        return "train"
    if any(k in title_low for k in ["motorcycle", "cafe racer", "1000rr", "cruiser", "scooter"]):
        return "motorcycle"
    if any(k in title_low for k in ["crane", "excavator", "loader", "bulldozer", "forklift", "mixer", "grader", "digger", "dump truck"]):
        return "construction"
    if any(k in title_low for k in ["supercar", "hypercar", "sports car", "grand tourer", "formula", "open-wheel", "race car", "gt3", "coupe", "roadster", "convertible", "rv", "truck", "pickup", "suv", "van", "police car", "police cruiser", "mail truck"]):
        return "vehicle"
    if any(k in title_low for k in ["bookend", "book nook"]):
        return "booknook"
    if any(k in title_low for k in ["flower", "rose", "tulip", "orchid", "bouquet", "floral", "succulent", "bonsai", "plant", "potted", "lotus", "lily", "sunflower", "blossom"]):
        return "botanical"
    if any(k in title_low for k in ["castle", "fortress", "keep", "outpost", "citadel", "stronghold", "tower"]):
        return "castle"
    if any(k in title_low for k in ["cathedral", "church", "abbey", "notre dame", "palace", "bank", "opera", "museum", "hall", "temple", "shrine", "pagoda", "bridge", "clock", "library", "hsbc"]):
        return "landmark"
    if any(k in title_low for k in ["bar", "club", "shop", "store", "cafe", "bakery", "tavern", "inn", "house", "mansion", "villa", "cabin", "office", "station", "bedroom", "workshop", "studio", "pharmacy", "cinema", "theater", "restaurant", "market", "bazaar"]):
        return "modular"
    if any(k in title_low for k in ["fighter", "bomber", "helicopter", "aircraft", "chinook", "tomcat", "hawkeye", "flying shark", "rafale", "sr-71", "sr-72", "p-51", "f-14", "f-15", "f-16", "f-18", "f-22", "f-35", "j-15", "j-20", "j-36", "j-50", "su-57", "mig-29", "b-2", "tu-160", "ch-47", "ch-53", "hh-60", "wz-10", "hurricane"]):
        return "aircraft"
    if any(k in title_low for k in ["submarine", "u-boat", "ssn", "jiaolong"]):
        return "submarine"
    if any(k in title_low for k in ["tank", "panzer", "tiger", "leopard", "abrams", "t-34", "t-90", "artillery", "howitzer", "missile", "armored", "carrier", "apc", "ifv", "rocket", "launcher", "gun", "rifle", "pistol", "sniper", "atomic bomb"]):
        return "military_ground"
    if any(k in title_low for k in ["ship", "warship", "battleship", "destroyer", "cruiser", "frigate", "victory", "clipper", "yacht", "boat", "pirate", "vessel", "fleet", "galleon", "schooner"]):
        return "ship"
    if any(k in title_low for k in ["mech", "robot", "trooper", "titan", "reaper", "cyborg", "armor"]):
        return "mech"
    if any(k in title_low for k in ["helmet", "mask"]):
        return "helmet"
    if any(k in title_low for k in ["cat", "dog", "bear", "bee", "ladybug", "mantis", "bird", "parrot", "owl", "fox", "deer", "dragon", "butterfly", "frog", "turtle", "whale", "shark", "fish", "penguin", "rabbit", "animal", "insect"]):
        return "animal"
    if any(k in title_low for k in ["christmas", "santa", "halloween", "haunted"]):
        return "holiday"
    if typ == "Botanical & Decor":
        return "decor"
    if typ == "Architecture":
        return "modular"
    if typ == "Military & Ships":
        return "military_ground"
    if typ == "Fantasy & Sci-Fi":
        return "scifi"
    return "general"


THEME_COPY = {
    "vehicle": {
        "label": "Scale Vehicle & Mechanical Set",
        "space": "desks, display cabinets, garages, or collector shelves",
        "audience": "car enthusiasts, teen builders, and adult model collectors",
        "highlights": [
            "Crisp bodywork geometry capturing realistic stance, aero lines, and cabin proportions",
            "Tight-tolerance interlocking ABS elements engineered for sturdy display handling",
            "Rewarding step-by-step mechanical assembly ideal for weekend hobby sessions",
            "Balanced showcase footprint that pairs naturally with companion scale models",
        ],
        "meta_hooks": [
            "Build this {pcs_txt} {short_name} ({brand} {model}) with sharp bodywork lines and tight-fit bricks. Great gift for car fans. Ships worldwide.",
            "Explore detailed mechanical styling in the {brand} {model} {short_name} ({pcs_txt}). Sturdy ABS display kit ready for your shelf.",
            "Add the {pcs_txt} {short_name} to your garage collection. Authentic {brand} {model} proportions, crisp assembly steps, and fast shipping.",
        ],
    },
    "engine": {
        "label": "Mechanical Engine Display Model",
        "space": "home offices, study desks, workshops, or engineering shelves",
        "audience": "gearheads, STEM learners, and mechanical model hobbyists",
        "highlights": [
            "Exposed cylinder layout and driveline geometry for authentic mechanical presence",
            "Precision-molded ABS pins, gears, and structural bricks with reliable clutch power",
            "Engaging technical build that rewards patience and mechanical curiosity",
            "Compact engineering centerpiece tailored for desks and studio shelving",
        ],
        "meta_hooks": [
            "Assemble the {pcs_txt} {short_name} ({brand} {model}) with realistic mechanical architecture. Ideal display kit for gearheads and STEM fans.",
            "Bring engineering home with {brand} {model} ({pcs_txt}). Detailed {short_name} build crafted for desk display and gifting.",
        ],
    },
    "train": {
        "label": "Classic Railway Locomotive Set",
        "space": "mantels, long bookshelves, railway layouts, or collector cases",
        "audience": "rail fans, history buffs, and experienced adult builders",
        "highlights": [
            "Elongated locomotive silhouette with authentic cab, wheel, and carriage detailing",
            "Solid chassis engineering designed to hold up on long shelf displays",
            "Immersive nostalgic build capturing classic rail engineering era character",
            "Easy to pair with matching station scenes and vintage rolling stock",
        ],
        "meta_hooks": [
            "Recreate railway heritage with {brand} {model} {short_name} ({pcs_txt}). Detailed locomotive display set for rail fans. Order today.",
            "Step aboard classic rail craft: {pcs_txt} {short_name} ({brand} {model}) offers crisp detailing and a commanding shelf presence.",
        ],
    },
    "motorcycle": {
        "label": "Motorcycle Scale Model Kit",
        "space": "office desks, bedside shelves, or garage display corners",
        "audience": "motorcycle riders, motorsport fans, and adult hobbyists",
        "highlights": [
            "Sculpted fairing, exhaust, and fork proportions for true-to-life bike attitude",
            "Rigid frame linkage using durable, high-clutch ABS elements",
            "Focused, satisfying build suited to solo evenings or gift unboxing",
            "Shelf-ready proportions that stand out alongside scale supercar kits",
        ],
        "meta_hooks": [
            "Build {brand} {model} {short_name} ({pcs_txt}) with authentic bike stance and sculpted fairing lines. Great gift for riders & collectors.",
            "Park a {pcs_txt} {short_name} on your desk. {brand} {model} combines sturdy ABS engineering with bold two-wheel display style.",
        ],
    },
    "construction": {
        "label": "Heavy Machinery Building Kit",
        "space": "workbench shelves, hobby rooms, or display cabinets",
        "audience": "heavy-equipment enthusiasts, older kids, and adult engineering fans",
        "highlights": [
            "Functional structural frame inspired by real-world jobsite machinery",
            "High-tolerance structural connectors built to stay rigid during posing",
            "Deep multi-stage mechanical build with satisfying moving silhouettes",
            "Standout industrial centerpiece with unmistakable scale presence",
        ],
        "meta_hooks": [
            "Tackle heavy engineering with the {pcs_txt} {short_name} ({brand} {model}). Rugged ABS construction model built for display and play.",
            "Command your shelf with {brand} {model} {short_name} ({pcs_txt}). Rewarding structural build for machinery and engineering fans.",
        ],
    },
    "modular": {
        "label": "Modular Street View Building Set",
        "space": "bookshelves, modular city tables, coffee tables, or glass cabinets",
        "audience": "architecture lovers, modular city builders, and cozy-hobby fans",
        "highlights": [
            "Layered facade textures, signage details, and cozy interior storytelling vignettes",
            "Sturdy base-to-roof construction crafted from smooth, vibrant ABS bricks",
            "Relaxing multi-hour build ideal for winding down after work",
            "Integrates effortlessly into expanding street-view layouts and dioramas",
        ],
        "meta_hooks": [
            "Expand your street scene with {brand} {model} {short_name} ({pcs_txt}). Detailed modular building kit made for cozy display. Shop now.",
            "Build a rich architectural story: {pcs_txt} {short_name} ({brand} {model}) blends layered exterior charm with sturdy shelf-ready design.",
        ],
    },
    "castle": {
        "label": "Medieval Castle Architecture Set",
        "space": "feature shelves, study sideboards, or tabletop diorama tables",
        "audience": "medieval history fans, fantasy enthusiasts, and adult collectors",
        "highlights": [
            "Towering stonework silhouette with battlements, archways, and layered depth",
            "Heavy-duty structural stacking designed for long-term stability",
            "Epic project build delivering hours of tactile, screen-free focus",
            "Dramatic centerpiece that transforms any bookshelf or collector corner",
        ],
        "meta_hooks": [
            "Raise a towering stronghold: {brand} {model} {short_name} ({pcs_txt}). Dramatic medieval display kit built with precision ABS bricks.",
            "Command your tabletop with the {pcs_txt} {short_name} ({brand} {model}). Intricate castle architecture crafted for dedicated builders.",
        ],
    },
    "landmark": {
        "label": "Architectural Landmark Display Set",
        "space": "living room consoles, bookcases, studio desks, or office lobbies",
        "audience": "travelers, architecture admirers, and gift buyers",
        "highlights": [
            "Faithful tiered facade geometry capturing classic spires, arches, and symmetry",
            "Refined color palette and crisp ABS elements for museum-like presentation",
            "Meditative architectural build suited for solo focus or shared weekends",
            "Conversation-starting display sculpture for modern or classic interiors",
        ],
        "meta_hooks": [
            "Display timeless design with {brand} {model} {short_name} ({pcs_txt}). Detailed architecture kit crafted for home or office decor.",
            "Elevate your shelf with the {pcs_txt} {short_name} ({brand} {model}). Refined architectural proportions and rewarding assembly.",
        ],
    },
    "booknook": {
        "label": "Book Nook & Display Bookend Set",
        "space": "between favorite novels on bookcases, bedside tables, or study shelves",
        "audience": "avid readers, cozy-decor lovers, and thoughtful gift shoppers",
        "highlights": [
            "Space-saving vertical diorama framed to slot neatly between hardcover books",
            "Crisp miniature depth creating a window into an imaginative scene",
            "Manageable, joyful build perfect for gifting on birthdays or holidays",
            "Doubles as both a sturdy shelf bookend and a charming miniature art piece",
        ],
        "meta_hooks": [
            "Frame your favorite reads with {brand} {model} {short_name} ({pcs_txt}). Intricate book nook building kit & unique gift for readers.",
            "Turn any bookshelf into a scene: {pcs_txt} {short_name} ({brand} {model}) combines compact diorama art with practical bookend utility.",
        ],
    },
    "botanical": {
        "label": "Botanical Floral Decor Set",
        "space": "dining tables, windowsills, office desks, or bedside nightstands",
        "audience": "plant lovers, interior-decor fans, and anniversary or birthday gift givers",
        "highlights": [
            "Everlasting sculptural petals and foliage requiring zero watering or sunlight",
            "Harmonious decorator color palette molded in smooth, fade-resistant ABS",
            "Calming, creative build experience ideal for unwinding solo or together",
            "Thoughtful year-round floral gift that never wilts on desks or tables",
        ],
        "meta_hooks": [
            "Craft blooms that never fade: {brand} {model} {short_name} ({pcs_txt}). Relaxing botanical decor kit for home desks & thoughtful gifts.",
            "Brighten your space with {pcs_txt} {short_name} ({brand} {model}). Sculptural floral building set designed for effortless year-round style.",
        ],
    },
    "aircraft": {
        "label": "Military Aviation Model Kit",
        "space": "display stands, aviation shelves, home offices, or hobby dens",
        "audience": "aviation enthusiasts, military history buffs, and model collectors",
        "highlights": [
            "Sleek aerodynamic fuselage, wing sweep, and crisp cockpit silhouette",
            "Solid internal spar structure built to stay crisp on shelf displays",
            "Focused technical assembly capturing iconic modern or classic aircraft lines",
            "Ideal solo showcase piece or part of a growing squadron collection",
        ],
        "meta_hooks": [
            "Build an aviation icon: {brand} {model} {short_name} ({pcs_txt}). Sleek military aircraft kit with rigid ABS fit. Fast global shipping.",
            "Add airpower to your shelf with the {pcs_txt} {short_name} ({brand} {model}). Authentic fuselage lines for aviation model fans.",
        ],
    },
    "submarine": {
        "label": "Naval Submarine Display Kit",
        "space": "study desks, collector cabinets, or naval-themed shelves",
        "audience": "naval history buffs, scale modelers, and military collectors",
        "highlights": [
            "Hydrodynamic hull profile featuring sail, rudder, and deck hatch detailing",
            "Dense interlocking brick core built for clean horizontal display",
            "Calm, rewarding build process ideal for evening hobby time",
            "Distinctive maritime centerpiece outside typical vehicle kits",
        ],
        "meta_hooks": [
            "Dive into detailed craft with {brand} {model} {short_name} ({pcs_txt}). Sleek naval submarine display set built for collectors.",
            "Showcase maritime engineering: {pcs_txt} {short_name} ({brand} {model}) features authentic hull lines and sturdy ABS fit.",
        ],
    },
    "military_ground": {
        "label": "Military Scale Model Building Kit",
        "space": "collector shelves, diorama tables, or hobby display rooms",
        "audience": "military history fans, tactical modelers, and adult builders",
        "highlights": [
            "Authentic angular armor proportions and field-ready exterior detailing",
            "Reinforced ABS chassis engineered for crisp silhouette and durability",
            "Engaging tactical build delivering genuine hands-on satisfaction",
            "Pairs seamlessly with aircraft and naval models for themed displays",
        ],
        "meta_hooks": [
            "Assemble {brand} {model} {short_name} ({pcs_txt}). Authentic military model kit with sturdy ABS construction. Shop collectible builds.",
            "Upgrade your tactical collection with {pcs_txt} {short_name} ({brand} {model}). Detailed proportions crafted for display buffs.",
        ],
    },
    "ship": {
        "label": "Display Sailing & Warship Model Kit",
        "space": "wide sideboards, fireplace mantels, libraries, or executive desks",
        "audience": "maritime history fans, tall-ship collectors, and serious builders",
        "highlights": [
            "Sweeping hull curvature, stacked decks, and dramatic mast silhouette",
            "Balanced keel structure crafted for proud shelf presentation",
            "Rich multi-session build ideal for long weekends and gifting milestones",
            "Unmistakable centerpiece bringing classic maritime drama into any room",
        ],
        "meta_hooks": [
            "Set sail on your next project: {brand} {model} {short_name} ({pcs_txt}). Sweeping ship display model crafted with tight-fit ABS bricks.",
            "Anchor your room with the {pcs_txt} {short_name} ({brand} {model}). Dramatic decks and sturdy display presence for ship collectors.",
        ],
    },
    "mech": {
        "label": "Sci-Fi Mech Model Building Kit",
        "space": "gaming desks, PC tower tops, or sci-fi collector shelves",
        "audience": "sci-fi gamers, mecha fans, and adult hobby builders",
        "highlights": [
            "Bold armored silhouettes with sharp layered plates and dynamic stance",
            "Reliable joint and frame bricks designed for sturdy display posing",
            "Creative high-contrast build that pops under desk or LED ambient lighting",
            "Unique alternative to mainstream kits for gamers and anime/sci-fi fans",
        ],
        "meta_hooks": [
            "Deploy the {pcs_txt} {short_name} ({brand} {model}). Bold sci-fi mech building kit crafted for gaming desks and collector shelves.",
            "Power up your setup with {brand} {model} {short_name} ({pcs_txt}). Sharp armored design with sturdy ABS engineering.",
        ],
    },
    "helmet": {
        "label": "Collectible Display Helmet Kit",
        "space": "office desks, bookshelves, gaming setups, or glass cabinets",
        "audience": "sci-fi collectors, history fans, and desktop display enthusiasts",
        "highlights": [
            "Sculpted curved contour panels engineered for striking desktop presence",
            "Compact vertical footprint that fits effortlessly on crowded shelves",
            "Crisp, rewarding build session you can complete over one relaxing weekend",
            "Makes a bold standalone gift for adult collectors and pop-culture fans",
        ],
        "meta_hooks": [
            "Build a bold desk icon: {brand} {model} {short_name} ({pcs_txt}). Sculpted collectible helmet kit with tight-fit ABS bricks.",
            "Elevate your gaming or office desk with {pcs_txt} {short_name} ({brand} {model}). Compact display sculpture crafted for collectors.",
        ],
    },
    "animal": {
        "label": "Animal Display Building Set",
        "space": "windowsills, study desks, bookshelves, or living room accents",
        "audience": "animal lovers, decor enthusiasts, and gift shoppers",
        "highlights": [
            "Expressive sculptural silhouette capturing playful natural charm",
            "Smooth, vivid ABS pieces with dependable clutch for everyday display",
            "Approachable, uplifting build great for solo relaxation or gifting",
            "Fresh conversation piece for desks, nurseries, or cozy home shelves",
        ],
        "meta_hooks": [
            "Add playful charm with {brand} {model} {short_name} ({pcs_txt}). Sculptural animal building kit designed for desks & easy gifting.",
            "Relax and build the {pcs_txt} {short_name} ({brand} {model}). Expressive display set crafted from smooth, tight-fit ABS bricks.",
        ],
    },
    "holiday": {
        "label": "Seasonal Holiday Display Set",
        "space": "entry tables, fireplace mantels, dining centerpieces, or under the tree",
        "audience": "families, holiday decorators, and seasonal gift buyers",
        "highlights": [
            "Festive layered detailing designed to return as a yearly centerpiece",
            "Vibrant seasonal palette molded in durable, reusable ABS elements",
            "Fun group-friendly build to enjoy together during holiday evenings",
            "Ready-to-gift box presentation that delights collectors and hosts alike",
        ],
        "meta_hooks": [
            "Celebrate the season with {brand} {model} {short_name} ({pcs_txt}). Festive display building kit made for mantels & memorable gifting.",
            "Bring holiday charm home: {pcs_txt} {short_name} ({brand} {model}) blends festive detail with sturdy reusable ABS construction.",
        ],
    },
    "decor": {
        "label": "Home Decor Display Building Set",
        "space": "desks, side tables, open shelving, or gaming corners",
        "audience": "design lovers, hobbyists, and thoughtful gift buyers",
        "highlights": [
            "Artful sculptural proportions built to elevate everyday interior shelves",
            "Clean matte-and-gloss ABS finish with dependable snap-fit stability",
            "Calming, screen-free creative build suitable for unwinding after work",
            "Distinctive decorative object that doubles as a memorable gift",
        ],
        "meta_hooks": [
            "Style your shelf with {brand} {model} {short_name} ({pcs_txt}). Creative decor building set crafted for modern desks and gifting.",
            "Unwind with the {pcs_txt} {short_name} ({brand} {model}). Artful display model built with smooth, tight-tolerance ABS bricks.",
        ],
    },
    "scifi": {
        "label": "Sci-Fi & Fantasy Display Set",
        "space": "gaming desks, collector cabinets, or bookshelf vignettes",
        "audience": "fantasy fans, sci-fi hobbyists, and adult brick collectors",
        "highlights": [
            "Imaginative world-building silhouettes with rich layered surface detail",
            "Precision-molded ABS elements engineered for durable display posing",
            "Deep creative build ideal for fans seeking unique original designs",
            "Dramatic display presence that anchors any sci-fi or fantasy shelf",
        ],
        "meta_hooks": [
            "Escape into imaginative building: {brand} {model} {short_name} ({pcs_txt}). Detailed sci-fi & fantasy display set for collectors.",
            "Build something extraordinary with {pcs_txt} {short_name} ({brand} {model}). Crisp layered design made for desks and display cases.",
        ],
    },
    "general": {
        "label": "Collectible Building Block Set",
        "space": "desks, bookshelves, or display cabinets",
        "audience": "adult hobbyists, teens, and creative gift buyers",
        "highlights": [
            "Thoughtful layered design delivering crisp visual detail from every angle",
            "Precision ABS interlocking pieces with consistent clutch power",
            "Rewarding hands-on build experience offering focused, screen-free fun",
            "Sturdy finished model ready to display or gift straight off the table",
        ],
        "meta_hooks": [
            "Build the {pcs_txt} {short_name} ({brand} {model}). Detailed ABS collectible model kit designed for display and gifting.",
            "Discover {brand} {model} {short_name} ({pcs_txt}). Crisp interlocking design crafted for hobbyists and collectors.",
        ],
    },
}


def short_name_from_title(new_title, brand, model):
    base = new_title.split("|")[0].strip()
    if brand and base.lower().startswith(brand.lower() + " "):
        base = base[len(brand):].strip()
    if model and base.lower().startswith(model.lower() + " "):
        base = base[len(model):].strip()
    # Strip trailing generic suffix so SEO Description doesn't repeat Title verbatim
    base = re.sub(
        r"\s+(?:Mechanical|Technic|RC|LED|Light-Up|Botanical|Modular|Medieval|Architecture|Fantasy|Sci-Fi|Military|Naval|Sailing|Vehicle|Train|Motorcycle|Speed\s+Car|Race\s+Car|Gift|Home\s+Decor|Animal|Collectible|Display|Decor|Flower|Ship|Model|Supercar|Construction|Building|Block|Set|Kit|&)+(?:\s+(?:Mechanical|Technic|RC|LED|Light-Up|Botanical|Modular|Medieval|Architecture|Fantasy|Sci-Fi|Military|Naval|Sailing|Vehicle|Train|Motorcycle|Speed\s+Car|Race\s+Car|Gift|Home\s+Decor|Animal|Collectible|Display|Decor|Flower|Ship|Model|Supercar|Construction|Building|Block|Set|Kit|&)+)*$",
        "",
        base,
        flags=re.I,
    ).strip()
    return base or new_title.split("|")[0].strip()


def trim_meta_desc(s, max_len=158):
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) <= max_len:
        return s
    # Prefer cutting cleanly at the last full sentence boundary inside max_len
    sentences = re.split(r"(?<=[.!?])\s+", s)
    acc = ""
    for sent in sentences:
        cand = f"{acc} {sent}".strip() if acc else sent
        if len(cand) <= max_len:
            acc = cand
        else:
            break
    if len(acc) >= 95:
        return acc
    cut = s[:max_len - 1].rsplit(" ", 1)[0].rstrip(",;:-—")
    # Strip trailing dangling prepositions/conjunctions/modifiers repeatedly
    prev = None
    while cut != prev:
        prev = cut
        cut = re.sub(r"\s+(?:and|or|with|for|of|in|to|the|a|an|fast|sharp|crisp|tight-fit|tight|great|stunning|ready)$", "", cut, flags=re.I).rstrip(",;:-—")
    if not cut.endswith((".", "!", "?")):
        cut += "."
    return cut


def build_seo_desc(row, meta, theme_key, short_name):
    cfg = THEME_COPY[theme_key]
    brand, model, pcs_int = meta["brand"], meta["model"], meta["pcs_int"]
    pcs_txt = f"{pcs_int:,} PCS" if pcs_int else "multi-piece"
    seed = f"{brand}-{model}-desc"
    tmpl = pick_var(seed, cfg["meta_hooks"])
    desc = tmpl.format(brand=brand, model=model, short_name=short_name, pcs_txt=pcs_txt)

    # Inject verified extra feature when present and room allows
    extras = []
    if meta["has_motor"] and "motor" not in desc.lower() and "rc" not in desc.lower():
        extras.append("Motorized")
    if meta["has_led"] and "led" not in desc.lower() and "light" not in desc.lower():
        extras.append("LED lights")
    if meta["scale"] and meta["scale"] not in desc:
        extras.append(f"{meta['scale']} scale")
    if extras and len(desc) + 20 <= 156:
        desc = desc.rstrip(".") + f" Features {', '.join(extras)}."

    desc = desensitize_text(desc)
    desc = LEGO_TM_RE.sub("Brick", desc)
    return trim_meta_desc(desc, 158)


def build_body_html(row, meta, theme_key, short_name, box_size):
    cfg = THEME_COPY[theme_key]
    brand, model, pcs_int = meta["brand"], meta["model"], meta["pcs_int"]
    pcs_str = f"{pcs_int:,} pcs" if pcs_int else "See manual"
    seed = f"{brand}-{model}-body"
    color_val = (row.get("颜色 (product.metafields.shopify.color-pattern)") or "").strip()
    age_val = (row.get("推荐年龄段 (product.metafields.shopify.recommended-age-group)") or "").strip()

    # Translate simple Chinese metafield tokens if present
    age_en = "14+ Years (Teens & Adults)"
    if age_val:
        if any(x in age_val.lower() for x in ["adult", "成人", "18", "16"]):
            age_en = "14+ / Adult Collectors"
        elif "12" in age_val:
            age_en = "12+ Years"
        elif "8" in age_val or "6" in age_val:
            age_en = "8+ Years"

    intro_opts = [
        f"The <strong>{html.escape(brand)} {html.escape(model)} {html.escape(short_name)}</strong> is a {html.escape(pcs_str)} {html.escape(cfg['label'].lower())} created for {cfg['audience']}. Designed as a rewarding, screen-free project, it balances striking shelf presence with solid snap-fit construction from start to finish.",
        f"Bring lasting display character to your space with the <strong>{html.escape(brand)} {html.escape(model)} {html.escape(short_name)}</strong>. Packing {html.escape(pcs_str)} precision-molded ABS elements, this {html.escape(cfg['label'].lower())} appeals to {cfg['audience']} seeking distinctive non-mainstream builds.",
        f"Crafted for hands-on focus and proud display, the <strong>{html.escape(brand)} {html.escape(model)} {html.escape(short_name)}</strong> brings together {html.escape(pcs_str)} interlocking bricks in a polished {html.escape(cfg['label'].lower())}. It makes an ideal centerpiece or memorable gift for {cfg['audience']}.",
    ]
    intro = pick_var(seed, intro_opts)

    extra_bullets = []
    if meta["has_motor"]:
        extra_bullets.append("Includes motorized mechanical functionality for dynamic display and hands-on operation")
    if meta["has_led"]:
        extra_bullets.append("Built-in lighting elements elevate evening visibility and cozy shelf ambiance")
    if meta["scale"]:
        extra_bullets.append(f"Built to an impressive {meta['scale']} scale silhouette for realistic collector proportions")
    bullets = list(cfg["highlights"])
    if extra_bullets:
        bullets = extra_bullets + bullets[:3]
    bullets_html = "\n".join(f"  <li>{html.escape(b)}</li>" for b in bullets)

    spec_rows = [
        ("Brand", brand),
        ("Model Number", model),
        ("Brick Count", pcs_str),
        ("Color Box", box_size or "Standard protective packaging"),
        ("Recommended Age", age_en),
        ("Material", "Eco-friendly ABS plastic (compatible with standard major brick systems)"),
    ]
    if meta["scale"]:
        spec_rows.insert(3, ("Scale", meta["scale"]))
    if color_val and re.fullmatch(r"[A-Za-z0-9 ,/\-]+", color_val):
        spec_rows.insert(3, ("Color Theme", color_val))
    specs_html = "\n".join(
        f'  <tr><th style="text-align:left;padding:6px 10px;border:1px solid #e2e8f0;background:#f8fafc;">{html.escape(k)}</th>'
        f'<td style="padding:6px 10px;border:1px solid #e2e8f0;">{html.escape(v)}</td></tr>'
        for k, v in spec_rows
    )

    faq_pcs_ans = f"Yes, it contains {pcs_str} packed with step-by-step instructions. If any piece is ever missing during your build, contact our support team for free replacement parts." if pcs_int else "Step-by-step instructions are included. If any piece is ever missing during your build, reach out to our support team for complimentary replacement parts."

    out = f"""<p>{intro}</p>

<h2>Key Highlights</h2>
<ul>
{bullets_html}
</ul>

<h2>Specifications</h2>
<table style="width:100%;border-collapse:collapse;font-size:14px;">
<tbody>
{specs_html}
</tbody>
</table>

<h2>Display &amp; Gifting</h2>
<p>Once assembled, this model sits naturally on {cfg['space']}. Whether you are adding to an existing collector lineup or choosing a thoughtful birthday, holiday, or Father's Day gift, the {html.escape(brand)} {html.escape(model)} delivers hours of focused building satisfaction and long-term visual appeal.</p>

<h2>Quick FAQ</h2>
<p><strong>Are bricks compatible with standard building systems?</strong><br>Yes — the ABS elements follow standard interlocking stud tolerances so you can integrate or expand your collection easily.</p>
<p><strong>What if a piece is missing?</strong><br>{html.escape(faq_pcs_ans)}</p>"""

    # Double-check IP safety on rendered text (preserve HTML tags)
    out = re.sub(r"\b(lego|leg0)\b", "brick", out, flags=re.I)
    return out


def main():
    ap = argparse.ArgumentParser(description="Generate unique P0 SEO Descriptions & structured Body (HTML) for Shopify brick CSV")
    ap.add_argument("input_csv", help="Path to already title-optimized Shopify CSV")
    ap.add_argument("--out-dir", default="", help="Output directory")
    ap.add_argument("--brand-fallback", default="MOC")
    args = ap.parse_args()

    src = Path(args.input_csv)
    out_dir = Path(args.out_dir) if args.out_dir else src.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    raw = src.read_bytes()
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    nl = "\r\n" if raw.count(b"\r\n") > 0 else "\n"
    text = raw.decode("utf-8-sig" if has_bom else "utf-8")
    rows = list(csv.DictReader(io.StringIO(text, newline="")))
    fieldnames = list(rows[0].keys())

    report_rows = []
    seen_descs = {}
    wc_list = []
    dlen_list = []
    ip_leak = []

    for idx, r in enumerate(rows):
        title = (r.get("Title") or "").strip()
        if not title:
            continue
        if is_utility_row(r):
            continue
        old_body = r.get("Body (HTML)") or ""
        old_desc = r.get("SEO Description") or ""
        box_size = extract_box_size(old_body)
        meta = extract_meta(r, args.brand_fallback)
        theme_key = extract_theme_category(r, title.lower())
        short_name = short_name_from_title(title, meta["brand"], meta["model"])

        new_desc = build_seo_desc(r, meta, theme_key, short_name)
        # Ensure 100% unique SEO Description across catalog
        if new_desc.lower() in seen_descs:
            extra = f" Model {meta['model']}."
            cand = trim_meta_desc(new_desc.rstrip(".") + extra, 158)
            if cand.lower() in seen_descs:
                cand = trim_meta_desc(f"{meta['brand']} {meta['model']}: " + new_desc, 158)
            new_desc = cand
        seen_descs[new_desc.lower()] = meta["model"]

        new_body = build_body_html(r, meta, theme_key, short_name, box_size)

        # Strip tags for word count & IP check
        plain_body = re.sub(r"<[^>]+>", " ", new_body)
        plain_body = re.sub(r"\s+", " ", html.unescape(plain_body)).strip()
        wc = len(plain_body.split())
        wc_list.append(wc)
        dlen_list.append(len(new_desc))

        ip_d = IP_FLAG_RE.findall(new_desc)
        ip_b = IP_FLAG_RE.findall(plain_body)
        lego_d = LEGO_TM_RE.findall(new_desc)
        lego_b = LEGO_TM_RE.findall(plain_body)
        if ip_d or ip_b or lego_d or lego_b:
            ip_leak.append((meta["brand"], meta["model"], ip_d, ip_b, lego_d, lego_b))

        r["SEO Description"] = new_desc
        r["Body (HTML)"] = new_body

        report_rows.append([
            r.get("Handle", ""),
            meta["brand"],
            meta["model"],
            theme_key,
            meta["pcs_int"] or "",
            box_size,
            len(new_desc),
            new_desc,
            wc,
            len(re.findall(r"<h2\b", new_body, re.I)),
            "OK" if (not ip_d and not ip_b and not lego_d and not lego_b) else "IP_CHECK",
        ])

    out_csv = out_dir / f"{src.stem}_P0完整优化.csv"
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fieldnames, lineterminator=nl, quoting=csv.QUOTE_MINIMAL)
    w.writeheader()
    w.writerows(rows)
    out_bytes = buf.getvalue().encode("utf-8-sig" if has_bom else "utf-8")
    out_csv.write_bytes(out_bytes)

    # Strict integrity check vs input CSV
    orig_rows = list(csv.DictReader(io.StringIO(text, newline="")))
    new_rows = list(csv.DictReader(io.StringIO(out_bytes.decode("utf-8-sig" if has_bom else "utf-8"), newline="")))
    assert len(orig_rows) == len(new_rows), "Row count mismatch!"
    changed_cols = set()
    for o, n in zip(orig_rows, new_rows):
        for k in fieldnames:
            if o[k] != n[k]:
                changed_cols.add(k)
    assert changed_cols <= {"SEO Description", "Body (HTML)"}, f"Unexpected columns changed: {changed_cols}"

    # Write Excel audit report
    out_xlsx = out_dir / f"{src.stem}_P0内容扩写质检表.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "P0描述与正文质检"
    headers = ["Handle (未改)", "品牌", "货号", "内容模板类目", "颗粒数", "彩盒尺寸", "Meta描述字数", "新 SEO Description", "正文词数", "H2数量", "IP检查"]
    widths = [26, 13, 10, 15, 8, 19, 12, 62, 10, 8, 10]
    thin = Side(border_style="thin", color="D9D9D9")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    hdr_font = Font(name="Microsoft YaHei", size=10, bold=True, color="FFFFFF")
    hdr_fill = PatternFill("solid", fgColor="1F4E78")
    body_font = Font(name="Microsoft YaHei", size=9.5)
    center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    left = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.append(headers)
    for ci, (h, wi) in enumerate(zip(headers, widths), 1):
        c = ws.cell(row=1, column=ci)
        c.font = hdr_font
        c.fill = hdr_fill
        c.alignment = center
        c.border = border
        ws.column_dimensions[get_column_letter(ci)].width = wi
    ws.row_dimensions[1].height = 26
    ws.freeze_panes = "D2"
    for ri, rr in enumerate(report_rows, 2):
        ws.append(rr)
        for ci in range(1, len(headers) + 1):
            c = ws.cell(row=ri, column=ci)
            c.border = border
            c.font = body_font
            c.alignment = left if ci in (1, 8) else center
            if ci == 11:
                c.fill = PatternFill("solid", fgColor="D9EAD3" if rr[10] == "OK" else "FCE4D6")
        ws.row_dimensions[ri].height = 30
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(report_rows)+1}"
    wb.save(str(out_xlsx))

    desc_uniq = len(set(r[7].lower() for r in report_rows))
    print(f"CSV OK:  {out_csv} ({len(out_bytes)}B) | changed_cols={sorted(changed_cols)} | rows={len(new_rows)}")
    print(f"XLSX OK: {out_xlsx}")
    print(f"Products enriched: {len(report_rows)}")
    print(f"SEO Description len: min={min(dlen_list)}, avg={sum(dlen_list)/len(dlen_list):.1f}, max={max(dlen_list)} | unique={desc_uniq}/{len(report_rows)}")
    print(f"Body (HTML) words:   min={min(wc_list)}, avg={sum(wc_list)/len(wc_list):.1f}, max={max(wc_list)} | >=200w: {sum(1 for x in wc_list if x>=200)}/{len(wc_list)}")
    print(f"IP/LEGO leaks in Description or Body: {len(ip_leak)}", ip_leak[:8])


if __name__ == "__main__":
    main()
