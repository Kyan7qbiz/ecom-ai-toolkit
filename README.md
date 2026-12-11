# ecom-ai-toolkit — E-Commerce AI Skills, Extensions & Dev Toolkit

English | [简体中文](./README.zh-CN.md)

A curated personal workshop for **AI Agent Skills**, **Browser Extensions**, **Standalone Apps**, and **Automation Tools** — built primarily around cross-border e-commerce, data intelligence, and everyday productivity.

---

## Repository Structure

```text
.
├── skills/                     # AI Agent Skills (Antigravity / Claude Code / Cursor / Codex)
│   └── ecommerce-voc-analysis/ # Decision-grade E-Commerce VOC Review Analysis (HTML + Markdown)
├── extensions/                 # Browser Extensions (Chrome / Edge / Firefox)
├── apps/                       # Standalone Desktop & Web Applications
└── tools/                      # CLI Utilities, Scrapers & Automation Scripts
```

| Category | Directory | Purpose | Status |
| :--- | :--- | :--- | :---: |
| **Agent Skills** | [`skills/`](./skills/README.md) | Modular `SKILL.md` workflows & scripts for AI coding agents | Active (1) |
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
# Copy skills/ecommerce-voc-analysis into ~/.agents/skills/ (global) or <project>/.agents/skills/
```

---

## Roadmap & Conventions

- Every sub-project lives inside its category folder (`skills/`, `extensions/`, `apps/`, `tools/`) with its own `README.md` or `SKILL.md`.
- Private scraped datasets (`*.csv`, `*.xlsx`) and generated client reports are excluded via `.gitignore`.
- Contributions, issue reports, and suggestions are welcome!
