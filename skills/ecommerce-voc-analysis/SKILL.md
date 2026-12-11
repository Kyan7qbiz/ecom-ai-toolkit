---
name: ecommerce-voc-analysis
description: >-
  Generate decision-grade e-commerce Voice of Customer (VOC) product selection
  and competitor analysis reports (HTML + Markdown dual output) from scraped
  product reviews (CSV, TSV, Excel, JSON, or pasted text from TikTok Shop,
  Amazon, Shopify, etc.). Use whenever the user asks to analyze product reviews,
  build a VOC report, audit review authenticity, attribute negative review root
  causes, or evaluate product selection / differentiation opportunities from
  customer reviews.
---

# E-Commerce VOC Decision Analysis Skill

Turn raw e-commerce product reviews (with or without optional product-level metadata) into a **KolSprite-style 12-module decision-grade VOC report** delivered in **both wide single-sheet interactive HTML (with product thumbnail) and concise Markdown**.

Core principles:
1. **Code handles cleaning & arithmetic; AI handles taxonomy, semantic tagging, and decision synthesis.** Never eyeball percentages.
2. **Executive brevity over walls of text.** Match KolSprite's scannable rhythm — follow the strict character budgets in [schema_and_rubric.md](./references/schema_and_rubric.md) so every card reads in 3–5 seconds.
3. **Always populate the product thumbnail** when a product URL, CSV image column, or local image is available.

## Workflow

Read [schema_and_rubric.md](./references/schema_and_rubric.md) for JSON schemas, audit formulas, and strict copywriting length budgets before writing JSON.

### Step 1: Prepare & Clean Raw Reviews

Save pasted review CSV/text to a local file if needed, then run [prep_reviews.py](./scripts/prep_reviews.py):

```bash
python "<SKILL_DIR>/scripts/prep_reviews.py" --input "<reviews.csv>" --out-dir "<work_dir>" [--meta "<product_meta.json>"]
```

### Step 2: Obtain Product Thumbnail & Basic Page Metadata (When URL Is Present)

Check `prep_stats.json` → `product.image` and `product.url`:
- If `product.image` and operational metadata are already provided via CSV or `--meta`, reuse them.
- Otherwise, when `product.url` is present (TikTok Shop, Shopify, Amazon, etc.), run [fetch_pdp_meta.py](./scripts/fetch_pdp_meta.py) instead of writing ad-hoc regex parsers:

```bash
python "<SKILL_DIR>/scripts/fetch_pdp_meta.py" --prep "<work_dir>/prep_stats.json" --out-dir "<work_dir>"
```

- `fetch_pdp_meta.py` parses structured SSR JSON (`__MODERN_ROUTER_DATA__` on TikTok Shop, JSON-LD/OpenGraph on generic PDPs), strictly separates **product-level** (`sales`, `page_total_reviews`, `page_star_distribution`, `price`, `stock`) from **shop-level** (`shop_sales`, `shop_reviews`), downloads `<work_dir>/product_thumb.<ext>` for offline base64 embedding, and skips gracefully if gated by a CAPTCHA or login wall (**never bypass CAPTCHAs or login walls**).
- After `product_meta.json` is written with `"status": "ok"`, re-run Step 1 with `--meta "<work_dir>/product_meta.json"` so `prep_stats.json` incorporates all verified live PDP metrics.

### Step 3: Fixed Tag Taxonomy & Per-Review Tagging

1. Read `clean_reviews.json` (for >300 reviews, define taxonomy on a stratified sample first, then tag in batches).
2. Define **4–5 positive driver tags** and **4–6 negative pain tags** tailored to the category (normalize multilingual reviews such as English/Spanish into Chinese tags).
3. Write `<work_dir>/tagged_reviews.json` covering every `idx` in `clean_reviews.json`, including `root_cause`, `fixable`, `audit_flags`, `severe_mismatch`, and `polarizing_topic`.

### Step 4: Deterministic Aggregation

Run [aggregate_tags.py](./scripts/aggregate_tags.py):

```bash
python "<SKILL_DIR>/scripts/aggregate_tags.py" --prep "<work_dir>/prep_stats.json" --reviews "<work_dir>/clean_reviews.json" --tags "<work_dir>/tagged_reviews.json" --out "<work_dir>/aggregated_metrics.json"
```

### Step 5: Synthesize Concise 12-Module Decision JSON

Read `aggregated_metrics.json` and produce `<work_dir>/report_data.json` strictly obeying:
- **Grounding**: Every number, date range, SKU stat, and audit count must come verbatim from `aggregated_metrics.json` or verified live PDP facts. Mark missing operational fields as `待补充` and list them in `12 待补信息`.
- **Conciseness**: Obey every character budget in [schema_and_rubric.md](./references/schema_and_rubric.md). Cut filler words, avoid repeating the same stat across adjacent blocks, and keep each bullet/card to 1–2 punchy sentences.

### Step 6: Render Dual Outputs (HTML + Markdown) & Verify

Run [render_reports.py](./scripts/render_reports.py):

```bash
python "<SKILL_DIR>/scripts/render_reports.py" --data "<work_dir>/report_data.json" --out-html "<output_dir>/<slug>_voc_report.html" --out-md "<output_dir>/<slug>_voc_report.md"
```

Verification checklist:
1. Confirm both `.html` and `.md` exist and are non-empty.
2. Confirm the HTML embeds the product thumbnail (base64 data URI or valid image URL) when available.
3. Confirm numbers match `aggregated_metrics.json` identically in both HTML and Markdown and copy stays crisp and scannable.
