#!/usr/bin/env python3
"""Step 6: Render wide KolSprite-style interactive HTML (with product thumbnail) + concise Markdown VOC reports."""

from __future__ import annotations

import argparse
import base64
import html
import json
import mimetypes
from pathlib import Path
from typing import Any


def esc(val: Any) -> str:
    return html.escape(str(val if val is not None else ""))


def tone_class(tone: str) -> str:
    mapping = {
        "green": "tone-green",
        "red": "tone-red",
        "amber": "tone-amber",
        "orange": "tone-amber",
        "blue": "tone-blue",
        "gray": "tone-gray",
    }
    return mapping.get((tone or "").lower(), "tone-blue")


def level_tone(level: str) -> str:
    if level in {"高", "high", "难以修复"}:
        return "tone-red"
    if level in {"中", "medium"}:
        return "tone-amber"
    if level in {"低", "low", "可修复"}:
        return "tone-green"
    return "tone-blue"


def resolve_product_image_src(prod: dict[str, Any]) -> str:
    """Prefer base64-embedded local image for zero broken links offline, else remote URL."""
    local_path_str = (prod.get("image_local") or "").strip()
    if local_path_str:
        p = Path(local_path_str)
        if p.is_file():
            mime, _ = mimetypes.guess_type(str(p))
            if not mime:
                ext = p.suffix.lower()
                mime = {
                    ".webp": "image/webp",
                    ".png": "image/png",
                    ".jpg": "image/jpeg",
                    ".jpeg": "image/jpeg",
                }.get(ext, "image/png")
            b64 = base64.b64encode(p.read_bytes()).decode("ascii")
            return f"data:{mime};base64,{b64}"
    return (prod.get("image_url") or prod.get("image") or "").strip()


def build_svg_trend(series: list[dict[str, Any]]) -> str:
    if not series:
        return '<div class="empty-note">暂无按月时间维度数据</div>'

    width, height = 960, 225
    pad_l, pad_r, pad_t, pad_b = 42, 24, 20, 36
    plot_w = width - pad_l - pad_r
    plot_h = height - pad_t - pad_b

    max_val = max(
        max(int(p.get("positive", 0)), int(p.get("negative", 0)), int(p.get("neutral", 0)))
        for p in series
    )
    max_y = max(4, ((max_val + 3) // 4) * 4)
    mid_y = max_y // 2
    n = len(series)

    def x_at(i: int) -> float:
        if n == 1:
            return pad_l + plot_w / 2
        return pad_l + (plot_w * i) / (n - 1)

    def y_at(v: int) -> float:
        return pad_t + plot_h * (1 - v / max_y)

    pos_pts = [(x_at(i), y_at(int(p.get("positive", 0)))) for i, p in enumerate(series)]
    neg_pts = [(x_at(i), y_at(int(p.get("negative", 0)))) for i, p in enumerate(series)]
    neu_pts = [(x_at(i), y_at(int(p.get("neutral", 0)))) for i, p in enumerate(series)]

    def poly(pts: list[tuple[float, float]]) -> str:
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)

    def area_path(pts: list[tuple[float, float]]) -> str:
        base_y = pad_t + plot_h
        d = [f"M {pts[0][0]:.1f} {base_y:.1f}"]
        for x, y in pts:
            d.append(f"L {x:.1f} {y:.1f}")
        d.append(f"L {pts[-1][0]:.1f} {base_y:.1f} Z")
        return " ".join(d)

    grid_lines = []
    for gv in (0, mid_y, max_y):
        gy = y_at(gv)
        grid_lines.append(
            f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{width - pad_r}" y2="{gy:.1f}" stroke="#e5eaf5" stroke-dasharray="3 3" />'
            f'<text x="{pad_l - 8}" y="{gy + 4:.1f}" text-anchor="end" font-size="11" fill="#94a3b8">{gv}</text>'
        )

    x_labels = []
    step = max(1, (n + 11) // 12)
    for i, p in enumerate(series):
        if i % step == 0 or i == n - 1:
            lx = x_at(i)
            x_labels.append(
                f'<text x="{lx:.1f}" y="{height - 10}" text-anchor="middle" font-size="11" fill="#64748b">{esc(p["month"])}</text>'
            )

    hit_targets = []
    dots = []
    for i, p in enumerate(series):
        px, py = pos_pts[i]
        nx, ny = neg_pts[i]
        mx, my = neu_pts[i]
        pos_v = int(p.get("positive", 0))
        neu_v = int(p.get("neutral", 0))
        neg_v = int(p.get("negative", 0))
        tot_v = int(p.get("total", pos_v + neu_v + neg_v))
        dots.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.8" fill="#10b981" stroke="#fff" stroke-width="1.6" />')
        dots.append(f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="3.8" fill="#ef4444" stroke="#fff" stroke-width="1.6" />')
        dots.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="2.6" fill="#f59e0b" stroke="#fff" stroke-width="1.2" />')
        col_w = max(32.0, plot_w / max(n, 1))
        hit_targets.append(
            f'<rect class="trend-hit" x="{px - col_w / 2:.1f}" y="{pad_t}" width="{col_w:.1f}" height="{plot_h}" '
            f'fill="transparent" data-month="{esc(p["month"])}" data-pos="{pos_v}" data-neu="{neu_v}" '
            f'data-neg="{neg_v}" data-total="{tot_v}" data-x="{px:.1f}" />'
        )

    return f"""
<div class="trend-wrap">
  <div class="trend-legend">
    <span><i class="dot dot-green"></i>好评数 (4-5★)</span>
    <span><i class="dot dot-red"></i>差评数 (1-2★)</span>
    <span><i class="dot dot-amber"></i>中评数 (3★)</span>
  </div>
  <div class="trend-stage">
    <svg class="trend-svg" viewBox="0 0 {width} {height}" role="img" aria-label="月度好差评趋势图">
      <defs>
        <linearGradient id="gradPos" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#10b981" stop-opacity="0.18" />
          <stop offset="100%" stop-color="#10b981" stop-opacity="0.01" />
        </linearGradient>
        <linearGradient id="gradNeg" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#ef4444" stop-opacity="0.15" />
          <stop offset="100%" stop-color="#ef4444" stop-opacity="0.01" />
        </linearGradient>
      </defs>
      {''.join(grid_lines)}
      <path d="{area_path(pos_pts)}" fill="url(#gradPos)" />
      <path d="{area_path(neg_pts)}" fill="url(#gradNeg)" />
      <polyline points="{poly(pos_pts)}" fill="none" stroke="#10b981" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round" />
      <polyline points="{poly(neg_pts)}" fill="none" stroke="#ef4444" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round" />
      <polyline points="{poly(neu_pts)}" fill="none" stroke="#f59e0b" stroke-width="1.6" stroke-dasharray="4 3" stroke-linejoin="round" />
      <line id="trendCrosshair" x1="0" y1="{pad_t}" x2="0" y2="{pad_t + plot_h}" stroke="#94a3b8" stroke-dasharray="3 3" opacity="0" />
      {''.join(dots)}
      {''.join(x_labels)}
      {''.join(hit_targets)}
    </svg>
    <div class="trend-tooltip" id="trendTooltip" hidden></div>
  </div>
</div>
"""


def render_html(data: dict[str, Any]) -> str:
    meta = data.get("report_meta", {})
    prod = data.get("product", {})
    verdict = data.get("verdict", {})
    kpis = data.get("kpis", [])
    boundary = data.get("data_boundary", {})
    op_sig = data.get("operational_signal", {})

    img_src = resolve_product_image_src(prod)
    if img_src:
        thumb_inner = f'<img id="prodImg" src="{esc(img_src)}" alt="{esc(prod.get("name", "商品主图"))}" />'
    else:
        thumb_inner = (
            '<div class="thumb-placeholder" id="prodPlaceholder">'
            '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="#94a3b8" stroke-width="1.7">'
            '<rect x="3" y="3" width="18" height="18" rx="3"/><circle cx="8.5" cy="8.5" r="1.5"/>'
            '<path d="M21 15l-5-5L5 21"/></svg><span>点击传图</span></div>'
        )

    verdict_tone = (verdict.get("badge_tone") or "green").lower()
    verdict_box_cls = {
        "green": "verdict-box-green",
        "amber": "verdict-box-amber",
        "orange": "verdict-box-amber",
        "red": "verdict-box-red",
    }.get(verdict_tone, "verdict-box-green")

    kpi_html = "".join(
        f"""
        <div class="kpi-card">
          <div class="kpi-val">{esc(k.get("value"))}</div>
          <div class="kpi-label">{esc(k.get("label"))}</div>
          {f'<div class="kpi-sub">{esc(k.get("sub"))}</div>' if k.get("sub") else ''}
        </div>"""
        for k in kpis
    )

    sec01_html = "".join(
        f"""
        <div class="soft-card">
          <div class="soft-title">{esc(item.get("title"))}</div>
          <p class="soft-text">{esc(item.get("detail"))}</p>
        </div>"""
        for item in data.get("sec01_advantages", [])
    )

    sec02_html = "".join(
        f"""
        <div class="soft-card">
          <div class="soft-head">
            <span class="pill {level_tone(item.get('level', ''))}">{esc(item.get("level"))}</span>
            <span class="soft-title">{esc(item.get("title"))}</span>
          </div>
          <p class="soft-text">{esc(item.get("detail"))}</p>
        </div>"""
        for item in data.get("sec02_risks", [])
    )

    def render_signal_bars(items: list[dict[str, Any]], bar_cls: str) -> str:
        if not items:
            return '<div class="empty-note">暂无显著信号</div>'
        max_pct = max((float(x.get("pct", 0)) for x in items), default=100.0) or 100.0
        rows = []
        for it in items:
            pct = float(it.get("pct", 0))
            w = min(100.0, max(6.0, pct / max(max_pct, 1.0) * 100.0))
            rows.append(
                f"""
                <div class="bar-item">
                  <div class="bar-head">
                    <span class="bar-label">{esc(it.get("label"))}</span>
                    <span class="bar-stat">{esc(it.get("count"))}条 / {pct:.1f}%</span>
                  </div>
                  <div class="bar-track"><div class="bar-fill {bar_cls}" style="width:{w:.1f}%"></div></div>
                  <div class="bar-desc">{esc(it.get("summary"))}</div>
                </div>"""
            )
        return "".join(rows)

    sec03 = data.get("sec03_signals", {})
    pos_bars_html = render_signal_bars(sec03.get("positive_drivers", []), "bar-green")
    neg_bars_html = render_signal_bars(sec03.get("negative_pains", []), "bar-red")

    sec04_html = "".join(
        f"""
        <div class="rc-card {tone_class(rc.get('tone', 'blue'))}-top">
          <div class="rc-head">
            <div class="rc-title">{esc(rc.get("category"))}</div>
            <span class="pill {level_tone(rc.get('fixable_label', ''))}">{esc(rc.get("fixable_label"))}</span>
          </div>
          <div class="rc-meta">{esc(rc.get("count"))} 条 · 占问题评论 {esc(rc.get("pct"))}%</div>
          <div class="rc-issues">{esc(rc.get("issues"))}</div>
          <p class="soft-text">{esc(rc.get("detail"))}</p>
        </div>"""
        for rc in data.get("sec04_root_causes", [])
    )

    sec05_html = "".join(
        f"""
        <div class="polar-card">
          <div class="polar-head">
            <span class="pill tone-purple">{esc(p.get("topic"))}</span>
            <span class="polar-insight-inline"><strong>分化本质：</strong>{esc(p.get("insight"))}</span>
          </div>
          <div class="polar-grid">
            <div class="polar-col polar-pos">
              <span class="polar-tag-pos">好评一侧</span>
              <p>{esc(p.get("positive_side"))}</p>
            </div>
            <div class="polar-col polar-neg">
              <span class="polar-tag-neg">差评一侧</span>
              <p>{esc(p.get("negative_side"))}</p>
            </div>
          </div>
        </div>"""
        for p in data.get("sec05_polarized", [])
    )

    sec06 = data.get("sec06_sku", {})
    sec06_rows_html = "".join(
        f"""
        <div class="sku-card">
          <div class="sku-top">
            <div class="sku-name">{esc(r.get("sku"))}</div>
            <span class="pill {tone_class(r.get('tag_tone', 'blue'))}">{esc(r.get("tag"))}</span>
          </div>
          <div class="sku-metrics">样本 {esc(r.get("total"))} 条 · 好评 {esc(r.get("pos_rate"))}% · 差评 {esc(r.get("neg_rate"))}%</div>
          <div class="sku-note">{esc(r.get("note"))}</div>
        </div>"""
        for r in sec06.get("rows", [])
    )

    sec07 = data.get("sec07_time", {})
    svg_trend = build_svg_trend(sec07.get("series", []))

    sec08 = data.get("sec08_authenticity", {})
    audits_html = "".join(
        f"""
        <div class="audit-strip">
          <span class="audit-pill">{esc(a.get("tag"))}</span>
          <span class="audit-cnt">{esc(a.get("count"))} 条</span>
          <span class="audit-detail">{esc(a.get("detail"))}</span>
        </div>"""
        for a in sec08.get("audits", [])
    )
    rate_cards_html = "".join(
        f"""
        <div class="rate-card {tone_class(c.get('tone', 'blue'))}-pastel">
          <div class="rate-val">{esc(c.get("value"))}</div>
          <div class="rate-label">{esc(c.get("label"))}</div>
        </div>"""
        for c in sec08.get("rate_cards", [])
    )

    sec09_html = "".join(
        f"""
        <div class="qa-card">
          <div class="qa-head">
            <div class="qa-title">{esc(q.get("issue"))}</div>
            <div class="qa-tags">
              <span class="pill {level_tone(q.get('severity', ''))}">{esc(q.get("severity"))}</span>
              <span class="pill tone-gray">{esc(q.get("evidence_count"))} 条证据</span>
            </div>
          </div>
          <div class="qa-body">
            <div><span class="qa-k">归因：</span>{esc(q.get("root_cause"))}</div>
            <div><span class="qa-k">验收：</span>{esc(q.get("acceptance_criteria"))}</div>
          </div>
        </div>"""
        for q in data.get("sec09_qa_checklist", [])
    )

    sec10_html = "".join(
        f"""
        <div class="diff-card">
          <div class="diff-head">
            <span class="diff-rank">{esc(d.get("rank"))}</span>
            <div class="diff-title">{esc(d.get("title"))}</div>
          </div>
          <p class="diff-action">{esc(d.get("action"))}</p>
          <div class="diff-reason"><strong>依据：</strong>{esc(d.get("reason"))}</div>
        </div>"""
        for d in data.get("sec10_differentiation", [])
    )

    sec11 = data.get("sec11_go_nogo", {})
    go_lis = "".join(f"<li>{esc(x)}</li>" for x in sec11.get("go_conditions", []))
    nogo_lis = "".join(f"<li>{esc(x)}</li>" for x in sec11.get("nogo_conditions", []))

    sec12_pills = "".join(
        f'<span class="missing-pill">{esc(x)}</span>' for x in data.get("sec12_missing_info", [])
    )

    prod_url = prod.get("url", "")
    url_cta = (
        f'<a class="cta-btn" href="{esc(prod_url)}" target="_blank" rel="noopener noreferrer">{esc(meta.get("source_platform", "原平台"))} 商品页</a>'
        if prod_url
        else ""
    )

    copy_text = (
        f"【{verdict.get('badge', '')}】{prod.get('name', '')}\n"
        f"核心结论：{verdict.get('headline', '')}\n"
        f"摘要：{data.get('executive_summary', '')}"
    )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(meta.get("title", "TikTok Shop 竞品选品分析"))} - {esc(prod.get("name", "")[:42])}</title>
  <style>
    :root {{
      --bg: #f4f7fb;
      --surface: #ffffff;
      --soft: #f8fafd;
      --text: #111827;
      --muted: #4b5563;
      --subtle: #6b7280;
      --border: #e5eaf5;
      --brand: #3b6ef8;
      --brand-dark: #2554d8;
      --green: #10b981;
      --green-tx: #059669;
      --green-bg: #ecfdf5;
      --green-bd: #a7f3d0;
      --red: #ef4444;
      --red-tx: #dc2626;
      --red-bg: #fef2f2;
      --red-bd: #fecaca;
      --amber: #f59e0b;
      --amber-tx: #d97706;
      --amber-bg: #fffbeb;
      --amber-bd: #fde68a;
      --blue-bg: #eff5ff;
      --blue-bd: #cfe0ff;
      --purple-tx: #7c3aed;
      --purple-bg: #f5f3ff;
      --purple-bd: #ddd6fe;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 24px 20px 60px;
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
      font-size: 13.5px;
      line-height: 1.6;
      -webkit-font-smoothing: antialiased;
    }}
    .sheet {{
      max-width: 1080px;
      margin: 0 auto;
      background: var(--surface);
      border: 1px solid var(--border);
      border-top: 3px solid var(--brand);
      border-radius: 14px;
      box-shadow: 0 6px 28px rgba(37, 99, 235, 0.06);
      overflow: hidden;
    }}

    /* Header Banner - KolSprite airy blue tint */
    .sheet-header {{
      background: linear-gradient(180deg, #eff5ff 0%, #f8fbff 62%, #ffffff 100%);
      padding: 26px 36px 20px;
      border-bottom: 1px solid #eef2fa;
    }}
    .header-top {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 8px;
    }}
    .eyebrow {{
      display: inline-flex;
      align-items: center;
      gap: 7px;
      font-size: 12px;
      font-weight: 700;
      color: var(--brand);
      letter-spacing: 0.06em;
    }}
    .eyebrow-dot {{
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: var(--brand);
    }}
    .header-actions {{ display: flex; gap: 8px; }}
    .action-btn {{
      border: 1px solid #d7e0f2;
      background: #ffffff;
      color: #334155;
      padding: 5px 12px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
    }}
    .action-btn:hover {{ border-color: var(--brand); color: var(--brand); background: #f8fbff; }}
    .sheet-header h1 {{
      margin: 0 0 8px;
      font-size: 26px;
      font-weight: 800;
      letter-spacing: -0.015em;
      color: #0f172a;
      line-height: 1.25;
    }}
    .hero-summary {{
      margin: 0;
      font-size: 13.5px;
      color: var(--muted);
      line-height: 1.65;
      max-width: 960px;
    }}

    .sheet-body {{
      padding: 22px 36px 36px;
      display: flex;
      flex-direction: column;
      gap: 28px;
    }}

    /* Product Strip with Thumbnail */
    .product-strip {{
      display: flex;
      align-items: center;
      gap: 16px;
      padding: 14px 18px;
      border: 1px solid var(--border);
      border-radius: 12px;
      background: #ffffff;
      box-shadow: 0 1px 4px rgba(15, 23, 42, 0.03);
    }}
    .thumb-box {{
      width: 76px;
      height: 76px;
      border-radius: 10px;
      border: 1px solid var(--border);
      overflow: hidden;
      flex-shrink: 0;
      background: #f8fafc;
      position: relative;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
    }}
    .thumb-box img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      display: block;
    }}
    .thumb-box:hover::after {{
      content: "换图";
      position: absolute;
      inset: 0;
      background: rgba(15, 23, 42, 0.55);
      color: #fff;
      font-size: 11px;
      font-weight: 600;
      display: flex;
      align-items: center;
      justify-content: center;
    }}
    .thumb-placeholder {{
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 3px;
      font-size: 10px;
      color: #94a3b8;
    }}
    .product-info {{ flex: 1; min-width: 0; }}
    .product-title {{
      font-size: 14.5px;
      font-weight: 700;
      color: var(--text);
      line-height: 1.45;
      margin-bottom: 6px;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }}
    .product-meta {{
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
      font-size: 12px;
      color: var(--subtle);
    }}
    .market-pill {{
      background: var(--blue-bg);
      color: var(--brand);
      border: 1px solid var(--blue-bd);
      padding: 1px 8px;
      border-radius: 999px;
      font-weight: 700;
      font-size: 11.5px;
    }}
    .shop-name {{ color: var(--brand); font-weight: 600; }}
    .product-actions {{
      display: flex;
      flex-direction: column;
      align-items: flex-end;
      gap: 5px;
      flex-shrink: 0;
    }}
    .cta-btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      background: var(--brand);
      color: #ffffff;
      text-decoration: none;
      padding: 7px 16px;
      border-radius: 999px;
      font-size: 12.5px;
      font-weight: 600;
      white-space: nowrap;
      transition: background 0.15s ease;
    }}
    .cta-btn:hover {{ background: var(--brand-dark); }}
    .prod-id-note {{ font-size: 11px; color: #94a3b8; }}

    /* Verdict + KPI + Callout Overview */
    .verdict-banner {{
      display: flex;
      align-items: flex-start;
      gap: 18px;
      margin-bottom: 18px;
    }}
    .verdict-square {{
      width: 122px;
      min-height: 76px;
      border-radius: 12px;
      color: #ffffff;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      padding: 10px 8px;
      flex-shrink: 0;
    }}
    .verdict-box-green {{ background: linear-gradient(135deg, #10b981, #059669); }}
    .verdict-box-amber {{ background: linear-gradient(135deg, #f59e0b, #d97706); }}
    .verdict-box-red {{ background: linear-gradient(135deg, #ef4444, #dc2626); }}
    .verdict-sub {{ font-size: 11px; opacity: 0.9; font-weight: 500; }}
    .verdict-main {{ font-size: 15.5px; font-weight: 800; margin-top: 2px; line-height: 1.25; }}
    .verdict-copy {{ flex: 1; min-width: 0; }}
    .verdict-headline {{
      margin: 0 0 6px;
      font-size: 18px;
      font-weight: 800;
      color: var(--text);
      line-height: 1.35;
    }}
    .verdict-text {{ margin: 0 0 6px; color: #374151; font-size: 13.5px; }}
    .verdict-conf {{ margin: 0; color: var(--subtle); font-size: 12.5px; }}

    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 12px;
      margin-bottom: 14px;
    }}
    .kpi-card {{
      background: #ffffff;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px 16px;
    }}
    .kpi-val {{
      font-size: 22px;
      font-weight: 800;
      color: #0f172a;
      line-height: 1.2;
      font-variant-numeric: tabular-nums;
    }}
    .kpi-label {{
      font-size: 12px;
      color: var(--subtle);
      margin-top: 4px;
    }}
    .kpi-sub {{
      font-size: 11px;
      color: #94a3b8;
      margin-top: 2px;
    }}

    .callout {{
      border-radius: 10px;
      padding: 11px 15px;
      font-size: 12.5px;
      line-height: 1.6;
      margin-top: 9px;
    }}
    .callout-amber {{ background: var(--amber-bg); border: 1px solid var(--amber-bd); color: #78350f; }}
    .callout-blue {{ background: var(--blue-bg); border: 1px solid var(--blue-bd); color: #1e3a8a; }}
    .callout-meta {{ margin-top: 4px; font-size: 11.5px; opacity: 0.85; }}

    /* Section Headers - KolSprite blue pill number */
    .section {{ display: flex; flex-direction: column; gap: 14px; }}
    .sec-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }}
    .sec-title-wrap {{ display: flex; align-items: center; gap: 10px; }}
    .sec-badge {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-width: 30px;
      height: 24px;
      padding: 0 7px;
      border-radius: 6px;
      background: var(--brand);
      color: #ffffff;
      font-size: 12.5px;
      font-weight: 800;
      font-variant-numeric: tabular-nums;
    }}
    .sec-title {{
      margin: 0;
      font-size: 17.5px;
      font-weight: 800;
      color: #0f172a;
    }}

    /* Grids */
    .grid-3 {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }}
    .grid-2 {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }}
    .grid-4 {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }}

    .soft-card {{
      background: var(--soft);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px 16px;
    }}
    .soft-head {{ display: flex; align-items: center; gap: 8px; margin-bottom: 6px; flex-wrap: wrap; }}
    .soft-title {{ font-weight: 700; font-size: 14px; color: var(--text); }}
    .soft-text {{ margin: 5px 0 0; font-size: 13px; color: var(--muted); line-height: 1.58; }}

    /* Pills */
    .pill {{
      display: inline-flex;
      align-items: center;
      padding: 2px 9px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 700;
      white-space: nowrap;
    }}
    .tone-green {{ background: var(--green-bg); color: var(--green-tx); border: 1px solid var(--green-bd); }}
    .tone-red {{ background: var(--red-bg); color: var(--red-tx); border: 1px solid var(--red-bd); }}
    .tone-amber {{ background: var(--amber-bg); color: var(--amber-tx); border: 1px solid var(--amber-bd); }}
    .tone-blue {{ background: var(--blue-bg); color: var(--brand); border: 1px solid var(--blue-bd); }}
    .tone-purple {{ background: var(--purple-bg); color: var(--purple-tx); border: 1px solid var(--purple-bd); }}
    .tone-gray {{ background: #f1f5f9; color: #475569; border: 1px solid #cbd5e1; }}

    /* Section 03 Bars */
    .signal-panel {{
      background: var(--soft);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px 18px;
    }}
    .signal-panel-title {{
      font-size: 14px;
      font-weight: 800;
      margin-bottom: 12px;
      display: flex;
      align-items: center;
      gap: 6px;
    }}
    .bar-item {{ margin-bottom: 12px; }}
    .bar-item:last-child {{ margin-bottom: 0; }}
    .bar-head {{ display: flex; justify-content: space-between; gap: 8px; font-size: 13px; margin-bottom: 5px; }}
    .bar-label {{ font-weight: 700; color: var(--text); }}
    .bar-stat {{ font-weight: 700; color: var(--subtle); font-variant-numeric: tabular-nums; white-space: nowrap; }}
    .bar-track {{ height: 7px; background: #e2e8f0; border-radius: 999px; overflow: hidden; margin-bottom: 4px; }}
    .bar-fill {{ height: 100%; border-radius: 999px; }}
    .bar-green {{ background: linear-gradient(90deg, #34d399, #10b981); }}
    .bar-red {{ background: linear-gradient(90deg, #f87171, #ef4444); }}
    .bar-desc {{ font-size: 12px; color: var(--muted); }}

    /* Section 04 Root Cause 4-col */
    .rc-card {{
      background: #ffffff;
      border: 1px solid var(--border);
      border-top-width: 3px;
      border-radius: 12px;
      padding: 14px 15px;
    }}
    .tone-red-top {{ border-top-color: var(--red); }}
    .tone-amber-top {{ border-top-color: var(--amber); }}
    .tone-blue-top {{ border-top-color: var(--brand); }}
    .tone-green-top {{ border-top-color: var(--green); }}
    .tone-gray-top {{ border-top-color: #94a3b8; }}
    .rc-head {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; }}
    .rc-title {{ font-weight: 700; font-size: 13.5px; color: var(--text); }}
    .rc-meta {{ font-size: 11.5px; color: var(--subtle); margin-top: 4px; }}
    .rc-issues {{ font-size: 12.5px; font-weight: 700; color: #1e293b; margin-top: 8px; }}

    /* Section 05 Polarized */
    .polar-card {{
      background: var(--soft);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px 16px;
    }}
    .polar-head {{
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
      margin-bottom: 10px;
    }}
    .polar-insight-inline {{ font-size: 12.5px; color: #334155; }}
    .polar-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
    .polar-col {{
      background: #ffffff;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 13px;
      font-size: 12.5px;
    }}
    .polar-col p {{ margin: 4px 0 0; color: var(--muted); }}
    .polar-pos {{ border-left: 3px solid var(--green); }}
    .polar-neg {{ border-left: 3px solid var(--red); }}
    .polar-tag-pos {{ font-size: 11px; font-weight: 800; color: var(--green-tx); }}
    .polar-tag-neg {{ font-size: 11px; font-weight: 800; color: var(--red-tx); }}

    /* Section 06 SKU */
    .sec-intro {{ margin: 0; font-size: 13px; color: var(--muted); }}
    .sku-card {{
      background: var(--soft);
      border: 1px solid var(--border);
      border-radius: 11px;
      padding: 12px 15px;
    }}
    .sku-top {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
    .sku-name {{ font-weight: 700; font-size: 13.5px; color: var(--text); }}
    .sku-metrics {{ font-size: 12px; color: var(--subtle); margin-top: 3px; }}
    .sku-note {{ font-size: 12.5px; color: var(--muted); margin-top: 6px; }}

    /* Section 07 Trend */
    .trend-wrap {{ margin-top: 2px; }}
    .trend-legend {{ display: flex; gap: 16px; font-size: 12px; color: var(--muted); margin-bottom: 8px; flex-wrap: wrap; }}
    .dot {{ display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 5px; vertical-align: middle; }}
    .dot-green {{ background: var(--green); }}
    .dot-red {{ background: var(--red); }}
    .dot-amber {{ background: var(--amber); }}
    .trend-stage {{ position: relative; background: var(--soft); border: 1px solid var(--border); border-radius: 12px; padding: 12px; }}
    .trend-svg {{ width: 100%; height: auto; display: block; }}
    .trend-tooltip {{
      position: absolute;
      top: 12px;
      right: 12px;
      background: rgba(15, 23, 42, 0.92);
      color: #fff;
      font-size: 12px;
      padding: 6px 11px;
      border-radius: 8px;
      pointer-events: none;
      white-space: nowrap;
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.16);
    }}

    /* Section 08 Authenticity - Exact KolSprite style */
    .auth-box {{
      background: #ffffff;
      border: 1px solid var(--border);
      border-left: 3px solid var(--brand);
      border-radius: 12px;
      padding: 18px 20px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .auth-method {{ font-size: 13px; color: var(--muted); margin: 0; }}
    .audit-list {{ display: flex; flex-direction: column; gap: 8px; margin-top: 4px; }}
    .audit-strip {{
      display: flex;
      align-items: center;
      gap: 10px;
      background: #f5f7fb;
      border-radius: 9px;
      padding: 9px 14px;
      font-size: 13px;
    }}
    .audit-pill {{
      background: #ffffff;
      color: var(--amber-tx);
      border: 1px solid #fcd34d;
      padding: 2px 10px;
      border-radius: 999px;
      font-size: 11.5px;
      font-weight: 700;
      white-space: nowrap;
      flex-shrink: 0;
    }}
    .audit-cnt {{
      font-weight: 800;
      color: #64748b;
      white-space: nowrap;
      min-width: 40px;
      font-variant-numeric: tabular-nums;
    }}
    .audit-detail {{ color: #374151; }}
    .rate-grid {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }}
    .rate-card {{ border-radius: 12px; padding: 18px 16px; text-align: center; border: 1px solid transparent; }}
    .tone-blue-pastel {{ background: #eef4ff; border-color: #dbe8ff; color: #3b6ef8; }}
    .tone-amber-pastel {{ background: #fff7ed; border-color: #ffedd5; color: #d97706; }}
    .tone-red-pastel {{ background: #fef2f2; border-color: #fee2e2; color: #dc2626; }}
    .tone-green-pastel {{ background: #ecfdf5; border-color: #d1fae5; color: #059669; }}
    .rate-val {{ font-size: 28px; font-weight: 800; line-height: 1.15; }}
    .rate-label {{ font-size: 12px; color: var(--subtle); margin-top: 6px; }}

    /* Section 09 QA 2-col */
    .qa-card {{
      background: var(--soft);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px 16px;
    }}
    .qa-head {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; margin-bottom: 8px; }}
    .qa-title {{ font-weight: 700; font-size: 13.5px; color: var(--text); }}
    .qa-tags {{ display: flex; gap: 6px; flex-shrink: 0; }}
    .qa-body {{ font-size: 12.5px; color: var(--muted); display: flex; flex-direction: column; gap: 4px; }}
    .qa-k {{ font-weight: 700; color: #334155; }}

    /* Section 10 Differentiation 3-col */
    .diff-card {{
      background: var(--soft);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 15px 16px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }}
    .diff-head {{ display: flex; align-items: center; gap: 9px; }}
    .diff-rank {{
      width: 24px;
      height: 24px;
      border-radius: 50%;
      background: var(--brand);
      color: #ffffff;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-size: 12px;
      font-weight: 800;
      flex-shrink: 0;
    }}
    .diff-title {{ font-weight: 800; font-size: 14px; color: var(--text); line-height: 1.35; }}
    .diff-action {{ margin: 0; font-size: 13px; color: #1e293b; }}
    .diff-reason {{ font-size: 12px; color: var(--muted); padding-top: 6px; border-top: 1px dashed #dde5f2; }}

    /* Section 11 Go / No-Go */
    .gate-box {{ border-radius: 12px; padding: 16px 18px; }}
    .gate-go {{ background: var(--green-bg); border: 1px solid var(--green-bd); }}
    .gate-nogo {{ background: var(--red-bg); border: 1px solid var(--red-bd); }}
    .gate-title {{ font-weight: 800; font-size: 14px; margin-bottom: 8px; }}
    .gate-go .gate-title {{ color: #065f46; }}
    .gate-nogo .gate-title {{ color: #991b1b; }}
    .gate-box ul {{ margin: 0; padding-left: 18px; font-size: 13px; color: #1f2937; }}
    .gate-box li {{ margin-bottom: 6px; }}
    .gate-box li:last-child {{ margin-bottom: 0; }}

    /* Section 12 Missing info */
    .missing-wrap {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .missing-pill {{
      background: var(--blue-bg);
      color: #1e40af;
      border: 1px solid var(--blue-bd);
      padding: 5px 12px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 600;
    }}
    .empty-note {{ font-size: 13px; color: var(--subtle); }}
    .footer-note {{
      text-align: center;
      font-size: 11.5px;
      color: #94a3b8;
      padding-top: 8px;
      border-top: 1px solid #eef2fa;
    }}

    @media (max-width: 900px) {{
      .grid-4 {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .grid-3 {{ grid-template-columns: 1fr; }}
      .sheet-header, .sheet-body {{ padding-left: 20px; padding-right: 20px; }}
    }}
    @media (max-width: 680px) {{
      body {{ padding: 10px 8px 36px; }}
      .product-strip {{ flex-direction: column; align-items: flex-start; }}
      .product-actions {{ align-items: flex-start; }}
      .verdict-banner {{ flex-direction: column; }}
      .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .grid-2, .grid-4, .polar-grid, .rate-grid {{ grid-template-columns: 1fr; }}
      .audit-strip {{ flex-wrap: wrap; }}
    }}
    @media print {{
      body {{ background: #fff; padding: 0; }}
      .sheet {{ border: none; box-shadow: none; max-width: 100%; }}
      .header-actions {{ display: none; }}
      .section {{ break-inside: avoid; }}
    }}
  </style>
</head>
<body>
  <article class="sheet">
    <header class="sheet-header">
      <div class="header-top">
        <div class="eyebrow"><span class="eyebrow-dot"></span>{esc(meta.get("eyebrow", "VOC · 竞品选品观察"))}</div>
        <div class="header-actions">
          <button class="action-btn" id="copyBtn" type="button">复制结论</button>
          <button class="action-btn" type="button" onclick="window.print()">导出 PDF</button>
        </div>
      </div>
      <h1>{esc(meta.get("title", "TikTok Shop 竞品选品分析"))}</h1>
      <p class="hero-summary">{esc(data.get("executive_summary", ""))}</p>
    </header>

    <div class="sheet-body">
      <section class="product-strip">
        <div class="thumb-box" id="thumbBox" title="点击可替换为本地商品图">
          {thumb_inner}
          <input type="file" id="thumbInput" accept="image/*" hidden />
        </div>
        <div class="product-info">
          <div class="product-title">{esc(prod.get("name", ""))}</div>
          <div class="product-meta">
            {f'<span class="market-pill">{esc(prod.get("market"))}</span>' if prod.get("market") else ''}
            {f'<span>{esc(prod.get("category"))}</span>' if prod.get("category") else ''}
            {f'<span>店铺：<span class="shop-name">{esc(prod.get("shop"))}</span></span>' if prod.get("shop") else ''}
          </div>
        </div>
        <div class="product-actions">
          {url_cta}
          {f'<span class="prod-id-note">ID: {esc(prod.get("id"))}</span>' if prod.get("id") else ''}
        </div>
      </section>

      <section>
        <div class="verdict-banner">
          <div class="verdict-square {verdict_box_cls}">
            <span class="verdict-sub">选品结论</span>
            <span class="verdict-main">{esc(verdict.get("badge", ""))}</span>
          </div>
          <div class="verdict-copy">
            <h2 class="verdict-headline">{esc(verdict.get("headline", ""))}</h2>
            <p class="verdict-text">{esc(verdict.get("summary", ""))}</p>
            <p class="verdict-conf">置信度：{esc(verdict.get("confidence", "中"))}。{esc(verdict.get("confidence_reason", ""))}</p>
          </div>
        </div>

        <div class="kpi-grid">{kpi_html}</div>

        <div class="callout callout-amber">
          <strong>数据边界：</strong>{esc(boundary.get("summary", ""))}
          <div class="callout-meta">{esc(boundary.get("meta_line", ""))}</div>
        </div>
        <div class="callout callout-blue">
          <strong>{esc(op_sig.get("title", "经营与履约信号"))}：</strong>{esc(op_sig.get("body", ""))}
        </div>
      </section>

      <section class="section">
        <div class="sec-head"><div class="sec-title-wrap"><span class="sec-badge">01</span><h2 class="sec-title">竞品优势</h2></div></div>
        <div class="grid-3">{sec01_html}</div>
      </section>

      <section class="section">
        <div class="sec-head"><div class="sec-title-wrap"><span class="sec-badge">02</span><h2 class="sec-title">风险信号</h2></div></div>
        <div class="grid-3">{sec02_html}</div>
      </section>

      <section class="section">
        <div class="sec-head"><div class="sec-title-wrap"><span class="sec-badge">03</span><h2 class="sec-title">评论里最明确的信号</h2></div></div>
        <div class="grid-2">
          <div class="signal-panel">
            <div class="signal-panel-title" style="color:var(--green-tx);">▲ 好评驱动</div>
            {pos_bars_html}
          </div>
          <div class="signal-panel">
            <div class="signal-panel-title" style="color:var(--red-tx);">▼ 差评痛点</div>
            {neg_bars_html}
          </div>
        </div>
      </section>

      <section class="section">
        <div class="sec-head"><div class="sec-title-wrap"><span class="sec-badge">04</span><h2 class="sec-title">差评责任归因</h2></div></div>
        <div class="grid-4">{sec04_html}</div>
      </section>

      <section class="section">
        <div class="sec-head"><div class="sec-title-wrap"><span class="sec-badge">05</span><h2 class="sec-title">极化反馈</h2></div></div>
        {sec05_html}
      </section>

      <section class="section">
        <div class="sec-head">
          <div class="sec-title-wrap"><span class="sec-badge">06</span><h2 class="sec-title">SKU 维度</h2></div>
          <span class="pill tone-blue">{esc(sec06.get("status_tag", ""))}</span>
        </div>
        <p class="sec-intro">{esc(sec06.get("summary", ""))}</p>
        <div class="grid-2">{sec06_rows_html}</div>
      </section>

      <section class="section">
        <div class="sec-head">
          <div class="sec-title-wrap"><span class="sec-badge">07</span><h2 class="sec-title">时间维度</h2></div>
          <span class="pill tone-gray">{esc(sec07.get("range_tag", ""))}</span>
        </div>
        <p class="sec-intro">{esc(sec07.get("summary", ""))}</p>
        {svg_trend}
      </section>

      <section class="section">
        <div class="sec-head">
          <div class="sec-title-wrap"><span class="sec-badge">08</span><h2 class="sec-title">评价真实性</h2></div>
        </div>
        <div class="auth-box">
          <div><span class="pill {level_tone(sec08.get('risk_level', ''))}">{esc(sec08.get("risk_level", "中"))}</span></div>
          <p class="auth-method"><strong>估算口径：</strong>{esc(sec08.get("methodology", ""))}</p>
          <div class="audit-list">{audits_html}</div>
        </div>
        <div class="rate-grid">{rate_cards_html}</div>
      </section>

      <section class="section">
        <div class="sec-head"><div class="sec-title-wrap"><span class="sec-badge">09</span><h2 class="sec-title">品质缺口与验收清单</h2></div></div>
        <div class="grid-2">{sec09_html}</div>
      </section>

      <section class="section">
        <div class="sec-head"><div class="sec-title-wrap"><span class="sec-badge">10</span><h2 class="sec-title">推荐的差异化方向</h2></div></div>
        <div class="grid-3">{sec10_html}</div>
      </section>

      <section class="section">
        <div class="sec-head"><div class="sec-title-wrap"><span class="sec-badge">11</span><h2 class="sec-title">进入与放弃条件</h2></div></div>
        <div class="grid-2">
          <div class="gate-box gate-go">
            <div class="gate-title">✓ 满足这些条件，可以进入测试</div>
            <ul>{go_lis}</ul>
          </div>
          <div class="gate-box gate-nogo">
            <div class="gate-title">✕ 出现这些情况，建议放弃</div>
            <ul>{nogo_lis}</ul>
          </div>
        </div>
      </section>

      <section class="section">
        <div class="sec-head"><div class="sec-title-wrap"><span class="sec-badge">12</span><h2 class="sec-title">待补信息</h2></div></div>
        <div class="missing-wrap">{sec12_pills}</div>
      </section>

      <div class="footer-note">生成日期 {esc(meta.get("generated_at", ""))} · ecommerce-voc-analysis Skill · 所有量化指标均由样本聚合脚本精确校验</div>
    </div>
  </article>

  <script>
    (function() {{
      const tip = document.getElementById('trendTooltip');
      const cross = document.getElementById('trendCrosshair');
      document.querySelectorAll('.trend-hit').forEach(el => {{
        el.addEventListener('mouseenter', () => {{
          if (!tip) return;
          tip.hidden = false;
          tip.textContent = `${{el.dataset.month}} · 好评 ${{el.dataset.pos}} · 中评 ${{el.dataset.neu}} · 差评 ${{el.dataset.neg}} · 共 ${{el.dataset.total}}`;
          if (cross) {{
            cross.setAttribute('x1', el.dataset.x);
            cross.setAttribute('x2', el.dataset.x);
            cross.setAttribute('opacity', '1');
          }}
        }});
        el.addEventListener('mouseleave', () => {{
          if (tip) tip.hidden = true;
          if (cross) cross.setAttribute('opacity', '0');
        }});
      }});

      const copyBtn = document.getElementById('copyBtn');
      const summaryText = {json.dumps(copy_text, ensure_ascii=False)};
      if (copyBtn) {{
        copyBtn.addEventListener('click', async () => {{
          try {{
            await navigator.clipboard.writeText(summaryText);
            copyBtn.textContent = '已复制 ✓';
            setTimeout(() => copyBtn.textContent = '复制结论', 1800);
          }} catch (e) {{
            copyBtn.textContent = '请手动复制';
          }}
        }});
      }}

      const thumbBox = document.getElementById('thumbBox');
      const thumbInput = document.getElementById('thumbInput');
      if (thumbBox && thumbInput) {{
        thumbBox.addEventListener('click', () => thumbInput.click());
        thumbInput.addEventListener('change', (e) => {{
          const file = e.target.files && e.target.files[0];
          if (!file) return;
          const reader = new FileReader();
          reader.onload = () => {{
            let img = document.getElementById('prodImg');
            if (!img) {{
              thumbBox.innerHTML = '';
              img = document.createElement('img');
              img.id = 'prodImg';
              thumbBox.appendChild(img);
              thumbBox.appendChild(thumbInput);
            }}
            img.src = reader.result;
          }};
          reader.readAsDataURL(file);
        }});
      }}
    }})();
  </script>
</body>
</html>
"""


def render_markdown(data: dict[str, Any]) -> str:
    meta = data.get("report_meta", {})
    prod = data.get("product", {})
    verdict = data.get("verdict", {})
    boundary = data.get("data_boundary", {})
    op_sig = data.get("operational_signal", {})

    lines: list[str] = []
    lines.append(f"# {meta.get('title', 'TikTok Shop 竞品选品分析')}")
    lines.append("")
    lines.append(
        f"> **{meta.get('eyebrow', 'VOC · 竞品选品观察')}** | {meta.get('source_platform', '-')} · "
        f"{prod.get('market', '-')} | {meta.get('generated_at', '-')}"
    )
    lines.append("")
    lines.append(data.get("executive_summary", ""))
    lines.append("")

    lines.append("## 商品信息")
    if prod.get("image_url"):
        lines.append(f"![商品主图]({prod['image_url']})")
        lines.append("")
    lines.append(f"- **商品**：{prod.get('name', '-')}")
    info_bits = []
    if prod.get("market"):
        info_bits.append(f"市场：{prod['market']}")
    if prod.get("category"):
        info_bits.append(f"类目：{prod['category']}")
    if prod.get("shop"):
        info_bits.append(f"店铺：{prod['shop']}")
    if prod.get("id"):
        info_bits.append(f"ID：`{prod['id']}`")
    if info_bits:
        lines.append(f"- {' | '.join(info_bits)}")
    if prod.get("url"):
        lines.append(f"- **链接**：{prod['url']}")
    lines.append("")

    lines.append(f"## 选品结论：`{verdict.get('badge', '')}`（置信度：{verdict.get('confidence', '中')}）")
    lines.append(f"**{verdict.get('headline', '')}**")
    lines.append("")
    lines.append(f"{verdict.get('summary', '')}")
    lines.append(f"- *置信度说明*：{verdict.get('confidence_reason', '')}")
    lines.append("")

    lines.append("| 指标 | 数值 | 说明 |")
    lines.append("| :--- | :--- | :--- |")
    for k in data.get("kpis", []):
        lines.append(f"| {k.get('label', '')} | **{k.get('value', '')}** | {k.get('sub', '')} |")
    lines.append("")
    lines.append(f"> **数据边界**：{boundary.get('summary', '')}  ")
    lines.append(f"> `{boundary.get('meta_line', '')}`")
    lines.append("")
    lines.append(f"> **{op_sig.get('title', '经营信号')}**：{op_sig.get('body', '')}")
    lines.append("")

    lines.append("## 01 竞品优势")
    for item in data.get("sec01_advantages", []):
        lines.append(f"- **{item.get('title', '')}**：{item.get('detail', '')}")
    lines.append("")

    lines.append("## 02 风险信号")
    for item in data.get("sec02_risks", []):
        lines.append(f"- **[{item.get('level', '')}] {item.get('title', '')}**：{item.get('detail', '')}")
    lines.append("")

    sec03 = data.get("sec03_signals", {})
    lines.append("## 03 评论里最明确的信号")
    lines.append("### 好评驱动")
    lines.append("| 标签 | 条数 | 占比 | 摘要 |")
    lines.append("| :--- | ---: | ---: | :--- |")
    for it in sec03.get("positive_drivers", []):
        lines.append(f"| **{it.get('label', '')}** | {it.get('count', 0)} | {float(it.get('pct', 0)):.1f}% | {it.get('summary', '')} |")
    lines.append("")
    lines.append("### 差评痛点")
    lines.append("| 标签 | 条数 | 占比 | 摘要 |")
    lines.append("| :--- | ---: | ---: | :--- |")
    for it in sec03.get("negative_pains", []):
        lines.append(f"| **{it.get('label', '')}** | {it.get('count', 0)} | {float(it.get('pct', 0)):.1f}% | {it.get('summary', '')} |")
    lines.append("")

    lines.append("## 04 差评责任归因")
    lines.append("| 责任方 | 条数 | 占比 | 可修复性 | 问题与成因 |")
    lines.append("| :--- | ---: | ---: | :---: | :--- |")
    for rc in data.get("sec04_root_causes", []):
        lines.append(
            f"| **{rc.get('category', '')}** | {rc.get('count', 0)} | {rc.get('pct', 0)}% | "
            f"`{rc.get('fixable_label', '')}` | {rc.get('issues', '')}：{rc.get('detail', '')} |"
        )
    lines.append("")

    lines.append("## 05 极化反馈")
    for p in data.get("sec05_polarized", []):
        lines.append(f"- **{p.get('topic', '')}**（{p.get('insight', '')}）")
        lines.append(f"  - 好评：{p.get('positive_side', '')}")
        lines.append(f"  - 差评：{p.get('negative_side', '')}")
    lines.append("")

    sec06 = data.get("sec06_sku", {})
    lines.append(f"## 06 SKU 维度（{sec06.get('status_tag', '')}）")
    lines.append(sec06.get("summary", ""))
    lines.append("")
    if sec06.get("rows"):
        lines.append("| 规格 | 样本 | 好评率 | 差评率 | 状态 | 备注 |")
        lines.append("| :--- | ---: | ---: | ---: | :---: | :--- |")
        for r in sec06["rows"]:
            lines.append(
                f"| **{r.get('sku', '')}** | {r.get('total', 0)} | {r.get('pos_rate', 0)}% | "
                f"{r.get('neg_rate', 0)}% | `{r.get('tag', '')}` | {r.get('note', '')} |"
            )
        lines.append("")

    sec07 = data.get("sec07_time", {})
    lines.append(f"## 07 时间维度（{sec07.get('range_tag', '')}）")
    lines.append(sec07.get("summary", ""))
    lines.append("")
    if sec07.get("series"):
        lines.append("| 月份 | 好评 | 中评 | 差评 | 合计 |")
        lines.append("| :--- | ---: | ---: | ---: | ---: |")
        for s in sec07["series"]:
            lines.append(
                f"| {s.get('month', '')} | {s.get('positive', 0)} | {s.get('neutral', 0)} | "
                f"{s.get('negative', 0)} | {s.get('total', 0)} |"
            )
        lines.append("")

    sec08 = data.get("sec08_authenticity", {})
    lines.append(f"## 08 评价真实性（风险：{sec08.get('risk_level', '中')}）")
    lines.append(f"估算口径：{sec08.get('methodology', '')}")
    lines.append("")
    for a in sec08.get("audits", []):
        lines.append(f"- **`{a.get('tag', '')}`**（{a.get('count', 0)} 条）：{a.get('detail', '')}")
    lines.append("")
    lines.append("| 口径 | 数值 |")
    lines.append("| :--- | ---: |")
    for c in sec08.get("rate_cards", []):
        lines.append(f"| {c.get('label', '')} | **{c.get('value', '')}** |")
    lines.append("")

    lines.append("## 09 品质缺口与验收清单")
    for q in data.get("sec09_qa_checklist", []):
        lines.append(
            f"- **[{q.get('severity', '')} · {q.get('evidence_count', 0)}条] {q.get('issue', '')}** — "
            f"归因：{q.get('root_cause', '')}；验收：{q.get('acceptance_criteria', '')}"
        )
    lines.append("")

    lines.append("## 10 推荐的差异化方向")
    for d in data.get("sec10_differentiation", []):
        lines.append(f"{d.get('rank', '')}. **{d.get('title', '')}**：{d.get('action', '')}（依据：{d.get('reason', '')}）")
    lines.append("")

    sec11 = data.get("sec11_go_nogo", {})
    lines.append("## 11 进入与放弃条件")
    lines.append("**可以进入测试**")
    for x in sec11.get("go_conditions", []):
        lines.append(f"- [ ] {x}")
    lines.append("")
    lines.append("**建议放弃**")
    for x in sec11.get("nogo_conditions", []):
        lines.append(f"- [ ] {x}")
    lines.append("")

    lines.append("## 12 待补信息")
    lines.append(" · ".join(f"`{x}`" for x in data.get("sec12_missing_info", [])))
    lines.append("")

    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render KolSprite-style HTML and concise Markdown VOC reports.")
    parser.add_argument("--data", required=True, help="Path to report_data.json")
    parser.add_argument("--out-html", required=True, help="Output HTML file path")
    parser.add_argument("--out-md", required=True, help="Output Markdown file path")
    args = parser.parse_args()

    data = json.loads(Path(args.data).read_text(encoding="utf-8-sig"))

    out_html = Path(args.out_html)
    out_md = Path(args.out_md)
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_md.parent.mkdir(parents=True, exist_ok=True)

    out_html.write_text(render_html(data), encoding="utf-8")
    out_md.write_text(render_markdown(data), encoding="utf-8")

    print(f"[OK] Rendered HTML: {out_html} ({out_html.stat().st_size} bytes)")
    print(f"[OK] Rendered Markdown: {out_md} ({out_md.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
