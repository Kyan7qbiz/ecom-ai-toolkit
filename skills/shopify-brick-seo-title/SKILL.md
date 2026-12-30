---
name: shopify-brick-seo-title
description: >-
  Optimize and score Shopify building-block / alt-brick product titles and SEO
  titles in bulk from exported CSV catalogs (native Shopify CSV or Matrixify).
  Fuses AgriciDaniel/claude-seo (seo-shopify & seo-ecommerce) best practices
  with the strict "Brand + Official Model Number + Product Name + Category SEO
  Keyword | PCS" formula, forbids LEGO trademark terms, eliminates duplicate
  words and cannibalization, preserves all non-title columns/Handles for safe
  re-import, and runs a deterministic 100-point BEFORE vs AFTER scoring engine
  with Excel diagnostics. Use whenever the user uploads a Shopify/Matrixify
  product CSV for building blocks, asks to optimize/audit/score SEO titles,
  or mentions 积木SEO标题优化 / 标题跑分 / 品牌+货号+产品名.
---

# Shopify Brick SEO Title Optimizer & Scorer

Optimize and deterministically score Shopify alt-brick / building-block catalogs (`Title` + `SEO Title`) without breaking Handles, variants, images, or Matrixify/Shopify re-import compatibility.

Distilled from:
- Upstream [`AgriciDaniel/claude-seo`](https://github.com/AgriciDaniel/claude-seo) `seo-shopify`, `seo-ecommerce`, and `seo-page` (v3.0.1) — see [references/upstream-claude-seo-notes.md](references/upstream-claude-seo-notes.md)
- Brick DTC catalog standards (`品牌 + 官方货号 + 产品名 + 分品类热词 | 颗粒数 PCS`, zero `LEGO`, zero repeated words, IP/trademark warnings)

## When to Use
- User uploads or points to a Shopify / Matrixify exported product CSV (`products_export*.csv`).
- User asks to optimize, rewrite, audit, or **score (跑分)** product titles / SEO titles for building blocks, Technic cars, modular buildings, botanicals, military/ships, or MOC sets.
- User wants a safe re-importable CSV plus BEFORE/AFTER comparison Excel report.

## Workflow

1. **Run the bundled optimizer + 100-point scorer**
   ```bash
   python scripts/optimize_and_score.py "<input.csv>" --out-dir "<output-dir>"
   ```
   Useful flags:
   - `--score-only`: Audit & score the current CSV without modifying titles (great for benchmarking existing stores or post-edit checks).
   - `--desensitize-ip`: Replace unlicensed automotive, entertainment, `F1`, and `Technic` trademarks in `Title` & `SEO Title` with natural safe descriptors (`Italian Grand Tourer Sports Car`, `Wizard Academy`, `Mechanical`, etc.) — see [references/ip-desensitization.md](references/ip-desensitization.md).
   - `--brand-fallback MOC`: Brand used when source `Vendor` / `Brand` is `Other` or blank (default: `MOC`; pass your own brand name as needed).

2. **Review outputs**
   The script writes two files into `--out-dir`:
   - `<stem>_SEO优化.csv`: Drop-in Shopify/Matrixify re-importable CSV. **Only `Title` and `SEO Title` are modified**; exact encoding (UTF-8 / BOM), line endings (`LF`/`CRLF`), column headers, row count, `Handle`, variants, and image rows stay untouched.
   - `<stem>_SEO跑分对比报告.xlsx`: Four sheets:
     - `总览与得分分布`: Store-level BEFORE vs AFTER average score, S/A/B/C/D grade distribution, 7-dimension average breakdown, trademark/IP warning counts, skipped Utility count.
     - `逐品跑分对比明细`: Side-by-side old vs new `Title` & `SEO Title`, exact BEFORE/AFTER scores & delta, all 7 sub-scores, exact deduction reason codes (`DUP_WORD`, `MISSING_MODEL`, `NO_PCS`, `SEO_LONG`, `LEGO_TM`, etc.), and `IP_REVIEW` flag.
     - `待人工复核清单`: Auto-filtered queue of any SKU scoring `< 85` after optimization, any fallback-brand items, any remaining `IP_REVIEW` terms, and skipped `Utility` rows.
     - `IP残留与301重定向清单`: Scans **`Handle`**, **`Tags`**, **`Body (HTML)`**, and **`Image Alt Text`** across all rows for lingering IP terms, and outputs ready-to-use `Redirect from` → `Redirect to` 301 redirect suggestions without mutating live Handles.

3. **Interpret & communicate the score honestly**
   - Always report exact display-truncation phrasing: say *"may be truncated in search results"* (Google publishes no hard title length limit; `35–65` chars is the practical SERP heuristic).
   - Distinguish **hard compliance block** (`LEGO_TM` — never emit `LEGO`) from **ad-review warning** (`IP_REVIEW` — e.g., `Ferrari`, `Lamborghini`, `Maserati`, `Harry Potter`, `Star Wars` kept from the source name so merchant decides on licensing/desensitization).
   - Remind the user on Shopify import to check **"Overwrite products with matching handles"** (or import via **Matrixify** using `Handle` matching).

## Optional Step: P0 Content Enrichment (`SEO Description` + `Body (HTML)`)
When the catalog has empty `SEO Description` or thin `Body (HTML)` (< 200 words), run the companion script right after title optimization (keeps `Handle`, prices, variants, images, and `Title`/`SEO Title` untouched):
```bash
python scripts/enrich_p0_seo.py "<title-optimized.csv>" --out-dir "<output-dir>" --brand-fallback MOC
```
Outputs:
- `<stem>_P0完整优化.csv`: Drop-in Shopify/Matrixify CSV with unique 125–158 char `SEO Description` + 200–280 word structured `Body (HTML)` (`<h2>` sections, spec table, display/gifting context, compatibility & replacement-parts FAQ), strictly preserving real source specs (`Brand`, `Model Number`, `Brick Count`, `Color Box`, `scale`, `motor`/`LED`).
- `<stem>_P0内容扩写质检表.xlsx`: Length, word-count, uniqueness, H2-count, and IP-leak audit across all products.

## Hard Rules (Non-Negotiable)
1. **Never touch `Handle`, `Variant SKU`, `Image Src`, `Body (HTML)`, prices, or continuation rows.**
2. **Never output `LEGO` / `乐高`** in `Title` or `SEO Title` (replace with `Brick` / `Building Block` if encountered).
3. **Never ship `Engine Engine`, `Lights Light-Up`, `Halloween Halloween`, or duplicate `Title`/`SEO Title`** — the script checks & collapses repeated words and verifies uniqueness across the whole catalog.
4. **Never fabricate piece counts or scale numbers** — only emit `PCS` extracted from `Body (HTML)`/`Title`/`Tags`.
5. **Skip `Utility` rows** (`Extra Shipping Fee`, `Test Link Only`, etc.) cleanly and mark them `SKIP(Utility)`.

## 100-Point Scoring Summary
See [references/scoring-rubric.md](references/scoring-rubric.md) for full rules & deduction codes:
- Core Structure (`Brand + Official Model + Clean Name`): **25 pts**
- Category Search Keywords & Intent: **20 pts**
- Specs & Differentiators (`PCS` + scale/feature when applicable): **15 pts**
- Length & SERP Display Friendliness: **15 pts**
- Catalog Uniqueness (Anti-Cannibalization): **10 pts**
- Cleanliness & Readability: **10 pts**
- Trademark Compliance (`LEGO`-free): **5 pts**
- Separate non-deducting warning flag: `IP_REVIEW` (third-party car/entertainment IP words).
