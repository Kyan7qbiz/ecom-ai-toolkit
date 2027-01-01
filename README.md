# ecom-ai-toolkit — E-Commerce AI Skills, Extensions & Dev Toolkit

English | [简体中文](./README.zh-CN.md)

A curated personal workshop for **AI Agent Skills**, **Browser Extensions**, **Standalone Apps**, and **Automation Tools** — built primarily around cross-border e-commerce, data intelligence, and everyday productivity.

---

## Repository Structure

```text
.
├── skills/                     # AI Agent Skills (Antigravity / Claude Code / Cursor / Codex)
│   ├── ecommerce-voc-analysis/ # Decision-grade E-Commerce VOC Review Analysis (HTML + Markdown)
│   ├── tk-ugc-creator/         # Western TikTok Shop Real-Human UGC Creator Persona & Photo Sheets
│   └── shopify-brick-seo-title/# Shopify Alt-Brick SEO Title Optimizer, IP Desensitizer & 100-Pt Scorer
├── extensions/                 # Browser Extensions (Chrome / Edge / Firefox)
├── apps/                       # Standalone Desktop & Web Applications
└── tools/                      # CLI Utilities, Scrapers & Automation Scripts
```

| Category | Directory | Purpose | Status |
| :--- | :--- | :--- | :---: |
| **Agent Skills** | [`skills/`](./skills/README.md) | Modular `SKILL.md` workflows & scripts for AI coding agents | Active (3) |
| **Browser Extensions** | [`extensions/`](./extensions/README.md) | Chrome / Edge productivity & e-commerce helper extensions | Planned |
| **Applications** | [`apps/`](./apps/README.md) | Standalone web / desktop software projects | Planned |
| **CLI & Scripts** | [`tools/`](./tools/README.md) | Lightweight Python / Node automation utilities | Planned |

---

## Featured Projects

### 1. `ecommerce-voc-analysis` (AI Agent Skill)
> Path: [`skills/ecommerce-voc-analysis/`](./skills/ecommerce-voc-analysis/SKILL.md)

Turns raw scraped product reviews (CSV / TSV / JSON / Excel from TikTok Shop, Amazon, Shopify, etc.) into a **12-module decision-grade VOC report** with **dual output (wide interactive HTML with embedded product thumbnail + concise Markdown)**.

- **Deterministic Python Pipeline**: Code cleans empty/duplicate rows, computes SKU & monthly trends, and aggregates tagged counts — zero LLM arithmetic hallucinations.
- **Review Authenticity Audit**: Detects star/text mismatch, unused-item 5-star reviews, refund disputes, hygiene/safety risks, and wrong-listing review pollution, outputting an **Adjusted Positive Rate**.
- **Actionable Product Decisions**: Root-cause attribution (`fixable` vs `hard to fix`), QA factory acceptance checklist, 3 differentiation directions, and Go/No-Go gates.
- **Zero External Dependencies**: Runs out-of-the-box with Python 3 standard library.

#### Quick Install (Agent Skill)
```bash
# Option 1: Install via skills CLI
npx skills add Kyan7qbiz/ecom-ai-toolkit

# Option 2: Manual install (Antigravity / Claude Code / Cursor)
# Copy skills/<skill-name> into ~/.agents/skills/ (or ~/.gemini/config/skills/ for Antigravity global)
```

### 2. `tk-ugc-creator` (AI Agent Skill)
> Path: [`skills/tk-ugc-creator/`](./skills/tk-ugc-creator/SKILL.md)

An end-to-end persona and real-life photographic asset workshop for **Western TikTok Shop / UGC real-human creators**, built around four core templates (standalone full-body photo removed): **Creator Profile (`.md`) → Natural-Light Headshot → Pure-White 16:9 Full-Body Turnaround Identity Board → Visual Try-On / Post-Wear Slimming Photo (optional per SKU/colorway)**.

- **Authentic Real-Human SOOC Realism**: Strictly locks natural daylight and everyday smartphone/35mm unretouched photography — eliminating anime/comic, video-game/3D CGI, photo-studio softbox, and plastic AI-retouched aesthetics.
- **Commercial Persona & Lived-In Bio**: Generates realistic Western identity, non-formulaic lived-in TikTok Bio, hobbies, product-selection DNA (niche, buying motivations, blacklist), and voice/delivery traits ready for downstream video & TTS tools.
- **Dual-Coordinate Anti-Mirror Anchor System**: Explicitly locks asymmetric facial features, earrings, wristwatches, rings, and dominant product-holding hand in both anatomical and front-view coordinates to prevent left/right mirror flips across photos and talking-head videos.
- **Visual Try-On Module (`03_tryon_<SKU>_<color>`)**: Adds an optional 9:16 single-frame candid home try-on photo template (no Before/After split screen, targeted waist compression while preserving natural arms/face/thighs, 1:1 garment cut lock) with naming natively aligned to Vidoom's one-click smart importer.
- **Prompt-First Markdown Delivery**: Outputs a single self-contained `<handle>_profile.md` containing the full creator dossier plus ready-to-copy bilingual prompts for all visual stages (no automatic image generation unless explicitly requested).

### 3. `shopify-brick-seo-title` (AI Agent Skill)
> Path: [`skills/shopify-brick-seo-title/`](./skills/shopify-brick-seo-title/SKILL.md)

Optimizes, IP-desensitizes, enriches, and **deterministically scores (0–100)** Shopify building-block / alt-brick CSV catalogs (`native Shopify CSV` or `Matrixify`) — fusing rules from [`AgriciDaniel/claude-seo`](https://github.com/AgriciDaniel/claude-seo) (`seo-shopify`, `seo-ecommerce`, `seo-page`) with real alt-brick DTC conventions.

- **Exact `Brand + Official Model + Name + Category SEO Keyword | PCS` Formula**: Extracts true `Brand`, `Model Number`, and `Brick Count` from `Body (HTML)` instead of prefixed internal SKUs, strips wasteful `The ` prefixes, and prevents duplicate words and cannibalization.
- **100-Point BEFORE vs AFTER Scoring Engine**: Scores 7 deterministic dimensions (core structure, search keywords, specs, SERP length heuristics, uniqueness, cleanliness, trademark compliance) and exports a multi-sheet Excel QA report.
- **IP Desensitization & Residual 301 Audit**: Optional `--desensitize-ip` replaces unlicensed automotive/entertainment/`F1`/`Technic` terms with safe descriptive wording, and audits `Handle`, `Tags`, `Body (HTML)`, and `Image Alt Text` with ready-to-use 301 redirect suggestions.
- **Optional P0 Content Enrichment**: Companion `enrich_p0_seo.py` fills unique `SEO Description` (125–158 chars) and 200+ word structured `Body (HTML)` (`<h2>`, spec table, display/gifting context, FAQ) without breaking `Handle`, variants, prices, or image rows.

---

## Roadmap & Conventions

- Every sub-project lives inside its category folder (`skills/`, `extensions/`, `apps/`, `tools/`) with its own `README.md` or `SKILL.md`.
- Private scraped datasets (`*.csv`, `*.xlsx`) and generated client reports are excluded via `.gitignore`.
- Contributions, issue reports, and suggestions are welcome!
