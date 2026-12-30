# 100-Point SEO Title Scoring Rubric (Alt-Brick / Shopify DTC)

Each product is scored deterministically on a **0–100 scale** both **BEFORE** (original `Title` + `SEO Title`) and **AFTER** optimization.

## Grade Bands
| Grade | Score | Meaning |
|---|---|---|
| **S** | 95–100 | Ready to publish & run Google Shopping / SEO immediately |
| **A** | 85–94 | Strong, compliant, minor optional tuning |
| **B** | 70–84 | Acceptable but has noticeable gap (e.g., long SERP title or missing feature/PCS) |
| **C** | 50–69 | Needs optimization (weak keyword intent or missing model number) |
| **D** | 0–49 | Poor / critical defect (typical bare `"The ..."` title or trademark violation) |

## Dimension Weights (Total = 100 pts)

### 1. Core Structure — 25 pts (`Brand + Official Model + Clean Name`)
- **+8**: Real brand present in `Title` (not blank, not `Other`).
- **+10**: Official model number present in `Title` (prefers `Model Number:` from `Body (HTML)` rather than internal prefixed SKUs like `ZZ66807` / `ZY66239`).
- **+7**: Clean product name present (at least 1 meaningful descriptor word, not just brand+number).

*Deduction codes*: `NO_BRAND`, `GENERIC_BRAND(Other)`, `NO_MODEL`, `PREFIXED_SKU_ONLY`, `NO_NAME`.

### 2. Search Intent & Category Keywords — 20 pts
- **+12**: Contains a core transaction/product-type term (`Building Set`, `Building Block Set`, `Building Blocks`, `Building Kit`, `Model Kit`, `Brick Set`).
- **+8**: Contains a specific sub-category / Reddit-style high-intent term (`Technic`, `Supercar`, `Speed Car`, `Race Car`, `Modular`, `Medieval`, `Castle`, `Architecture`, `Botanical`, `Floral`, `Book Nook`, `Bookend`, `Military`, `Fighter`, `Naval`, `Sailing Ship`, `Sci-Fi`, `Mech`, `Fantasy`, `Display`, `LED`, `Light-Up`, `RC`, `Motorized`, `Train`, `Motorcycle`, `Construction`).

*Deduction codes*: `NO_CORE_KW`, `NO_SUBCAT_KW`.

### 3. Specs & Differentiators — 15 pts
- **+10**: Piece count (`PCS` / `Pieces`) present and matches extracted `Brick Count` (if catalog has no piece count at all for that item, marked `NOT_CHECKED` and awarded neutral 7/10 so items without source data aren't unfairly zeroed).
- **+5**: Applicable scale/feature present (if source item specifies `1:8`, `1:16`, `1:125`, `Motorized`/`With Motor`, or `LED Lights`, it must appear in `Title`; if the item has no special scale/motor/LED feature, awards full +5).

*Deduction codes*: `NO_PCS`, `MISSING_SCALE_OR_FEAT`.

### 4. Length & SERP Display Friendliness — 15 pts
*Note (aligned with `claude-seo` v3.0.1): Google publishes no hard title limit; these are display-truncation heuristics.*
- **SEO Title (max 10 pts)**:
  - `35–65` chars: **+10** (sweet spot, minimal truncation risk)
  - `66–70` chars: **+7** (acceptable when keeping full `Brand + Model + Name + PCS`)
  - `25–34` or `71–78` chars: **+4** (short or may truncate in results)
  - Empty / `<25` / `>78` chars: **0**
- **Product H1 Title (max 5 pts)**:
  - `45–100` chars: **+5**
  - `30–44` or `101–125` chars: **+3**
  - Otherwise: **0**

*Deduction codes*: `SEO_EMPTY`, `SEO_SHORT`, `SEO_LONG`, `TITLE_SHORT`, `TITLE_LONG`.

### 5. Catalog Uniqueness / Anti-Cannibalization — 10 pts
- **+5**: `Title` is unique across the entire catalog (case-insensitive).
- **+5**: `SEO Title` is unique across the entire catalog (case-insensitive, non-empty).

*Deduction codes*: `DUP_TITLE`, `DUP_SEO_TITLE`.

### 6. Cleanliness & Readability — 10 pts
- **+4**: No consecutive repeated words (`Engine Engine`, `Halloween Halloween`) and no awkward descriptor collisions (`Lights Light-Up`, `Lighting Kit Light-Up`, `Bookend Book Nook`).
- **+3**: No wasteful leading `"The "` or awkward `"1:16 The ..."`, no double spaces / NBSP.
- **+3**: Proper capitalization (no lowercase trailing core nouns like `fighter`, `supercar`, `bookend`).

*Deduction codes*: `REPEATED_WORD`, `LEADING_THE`, `BAD_SPACING`, `BAD_CASING`.

### 7. Trademark Compliance — 5 pts
- **+5**: Free of `LEGO` / `乐高` / `LEG0` terms in both `Title` and `SEO Title`.
- **0 + `LEGO_TM` critical flag** if found.

### Non-Deducting Ad/IP Review Flag (`IP_REVIEW`)
Flags third-party automotive, movie, or franchise keywords found in the product name so the merchant can review licensing before running Google Shopping or Meta Ads:
`Ferrari`, `Lamborghini`, `Maserati`, `Porsche`, `Bugatti`, `McLaren`, `Mercedes`, `AMG`, `Audi`, `BMW`, `Ford`, `Mustang`, `Dodge`, `Chevy`, `Toyota`, `Mazda`, `Nissan`, `KTM`, `Harry Potter`, `Hogwarts`, `Gryffindor`, `Ravenclaw`, `Hufflepuff`, `Slytherin`, `Lord of the Rings`, `Star Wars`, `Disney`, `Marvel`, `Avengers`, `Batman`, `F1`, `Formula 1`.

## Alt-Brick & Reddit High-Intent Keyword Bank
- **Vehicles & Technic**: `Technic Supercar Building Set`, `Speed Car Building Set`, `Race Car Building Set`, `Engine Model Building Kit`, `Train Model Building Set`, `Motorcycle Model Building Kit`, `RC Construction Building Set`
- **Architecture**: `Modular Building Set`, `Medieval Building Block Set`, `Architecture Display Building Set`
- **Botanical & Decor**: `Botanical Decor Building Set`, `Botanical Flower Building Set`, `Book Nook Building Set`, `Animal Display Building Set`, `Home Decor Building Block Set`
- **Military & Ships**: `Military Model Building Kit`, `Fighter Jet Building Kit`, `Naval Model Building Kit`, `Sailing Ship Building Set`, `Display Model Building Kit`
- **Fantasy & Sci-Fi**: `Sci-Fi Mech Building Kit`, `Sci-Fi Model Building Set`, `Fantasy Display Building Set`, `Collectible Model Building Kit`
