# ecom-ai-toolkit — E-Commerce AI Skills, Extensions & Dev Toolkit

English | [简体中文](./README.zh-CN.md)

A curated personal workshop for **AI Agent Skills**, **Browser Extensions**, **Standalone Apps**, and **Automation Tools** — built primarily around cross-border e-commerce, data intelligence, and everyday productivity.

---

## Repository Structure

```text
.
├── skills/                     # AI Agent Skills (Antigravity / Claude Code / Cursor / Codex)
│   ├── ecommerce-voc-analysis/ # Decision-grade E-Commerce VOC Review Analysis (HTML + Markdown)
│   └── tk-ugc-creator/         # Western TikTok Shop Real-Human UGC Creator Persona & Photo Sheets
├── extensions/                 # Browser Extensions (Chrome / Edge / Firefox)
├── apps/                       # Standalone Desktop & Web Applications
└── tools/                      # CLI Utilities, Scrapers & Automation Scripts
```

| Category | Directory | Purpose | Status |
| :--- | :--- | :--- | :---: |
| **Agent Skills** | [`skills/`](./skills/README.md) | Modular `SKILL.md` workflows & scripts for AI coding agents | Active (2) |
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

An end-to-end persona and real-life photographic asset workshop for **Western TikTok Shop / UGC real-human creators**, built around four core templates: **Creator Profile (`.md`) → Natural-Light Headshot → Persona-Matched Real-Life Full-Body Photo → Pure-White 16:9 Editorial Identity Board (Turnaround + Living Poses + Details)**.

- **Authentic Real-Human SOOC Realism**: Strictly locks natural daylight and everyday smartphone/35mm unretouched photography — eliminating anime/comic, video-game/3D CGI, photo-studio softbox, and plastic AI-retouched aesthetics.
- **Commercial Persona & Lived-In Bio**: Generates realistic Western identity, non-formulaic lived-in TikTok Bio, hobbies, product-selection DNA (niche, buying motivations, blacklist), and voice/delivery traits ready for downstream video & TTS tools.
- **Dual-Coordinate Anti-Mirror Anchor System**: Explicitly locks asymmetric facial features, earrings, wristwatches, rings, and dominant product-holding hand in both anatomical and front-view coordinates to prevent left/right mirror flips across photos and talking-head videos.
- **Prompt-First Markdown Delivery**: Outputs a single self-contained `<handle>_profile.md` containing the full creator dossier plus ready-to-copy bilingual prompts for all visual stages (no automatic image generation unless explicitly requested).

---

## Roadmap & Conventions

- Every sub-project lives inside its category folder (`skills/`, `extensions/`, `apps/`, `tools/`) with its own `README.md` or `SKILL.md`.
- Private scraped datasets (`*.csv`, `*.xlsx`) and generated client reports are excluded via `.gitignore`.
- Contributions, issue reports, and suggestions are welcome!
