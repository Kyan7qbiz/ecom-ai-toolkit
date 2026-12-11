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
- If `product.image` is already present in CSV or `--meta`, use it.
- If `product.image` is empty and `product.url` is provided (e.g., TikTok Shop / Amazon / Shopify PDP), retrieve the primary product image (`og:image` or hero `<img>` URL) and any visible basic page metrics (price, shop name, total rating/reviews, sold count) — **never bypass CAPTCHAs or login walls**; if blocked, skip gracefully.
- Download the thumbnail to `<work_dir>/product_thumb.<ext>` and pass its local path in `product.image_local` (alongside `product.image_url`) so `render_reports.py` embeds it as a base64 data URI inside the standalone HTML (preventing signed CDN URLs from expiring).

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
