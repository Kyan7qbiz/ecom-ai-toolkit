# Schemas, Audit Rubric & Concise Copy Budgets

## 1. Strict Copywriting Length Budgets (KolSprite Scannability Standard)

Every text field MUST be tight, scannable, and non-repetitive. Target these Chinese character ranges:

| Field / Section | Target Length | Style Rule |
| :--- | :--- | :--- |
| `executive_summary` | **55–85 字** | 最多 2 行：销量/评分 + 核心卖点 + 最大缺口 + 1 句切入建议 |
| `verdict.headline` | **16–26 字** | 一句话直给核心矛盾（如：需求真实，但「XXX」是竞品最大缺口） |
| `verdict.summary` | **35–60 字** | 1 句业务判断，不重复顶部摘要 |
| `verdict.confidence_reason` | **35–60 字** | 1 句说明样本量、抽样偏差与缺失字段 |
| `kpis` (8 items, 4×2) | 值 + **4–8 字标签** | 保持干净（`sub` 可留空或 ≤8 字，如 `38.5K 条评价`） |
| `data_boundary.summary` | **45–75 字** | 直接点明样本偏差、时间集中度与异常评论 |
| `operational_signal.body` | **50–85 字** | 2–3 个短分句（库销比 / 放量 / 复购或履约信号） |
| `01 竞品优势` (3 cards) | 每卡 **28–48 字** | 1 句话 = 关键数字 + 业务价值 |
| `02 风险信号` (3 cards) | 每卡 **28–48 字** | 1 句话 = 风险事实 + 直接后果 |
| `03 评论信号` (每条) | 每条 **18–34 字** | 1 句短说明 + 1 个简短原声词 |
| `04 差评责任归因` (4 cards) | `issues` ≤ 16 字；`detail` **24–42 字** | 结论先行，不展开长背景 |
| `05 极化反馈` (2–3 cards) | 好/差各 **18–32 字**；`insight` ≤ 36 字 | 强对比原声 + 1 句点破本质 |
| `06 SKU 维度` (4–6 rows) | `summary` ≤ 60 字；每行 `note` **20–36 字** | 直接点出异常规格与主因 |
| `07 时间维度` | `summary` **40–65 字** | 点出起量节点与差评抬头拐点 |
| `08 评价真实性` | `methodology` ≤ 60 字；每行 `detail` **18–34 字** | 1 行说完，严禁段落堆砌 |
| `09 品质缺口与验收清单` | `root_cause` ≤ 22 字；`acceptance_criteria` **24–45 字** | 直接给可测试量化指标 |
| `10 推荐差异化方向` (3 cards) | `action` **28–45 字**；`reason` **20–36 字** | 动词开头，直接可执行 |
| `11 进入与放弃条件` (各 3 条) | 每条 **18–32 字** | 一眼扫完的硬门槛 |
| `12 待补信息` (5–6 pills) | 每条 **10–18 字** | 短名词标签 |

---

## 2. Review Polarity & Audit Definitions

- **Raw star polarity**: Positive `>= 4★`, Neutral `== 3★`, Negative `<= 2★`.
- **Audit flags**:
  - `star_text_mismatch`: `4-5★` with explicit defect/damage/feature failure; or `1-3★` complaining only about shipping while liking product.
  - `unused_positive`: `4-5★` stating buyer hasn't tried/used it yet.
  - `refund_dispute`: Explicit refund/replacement request, appeal denial, or return intent.
  - `suspected_wrong_listing`: Text clearly describes an unrelated product.
  - `safety_or_compliance`: Physical injury/welts/irritation, used-item hygiene risk, or medical recovery claims.
  - `repeat_purchase`: Explicit multi-unit ownership, reorder, or referral.
- **Adjusted positive rate**:
  - `adjusted_positive_count = raw_positive_count - count(rating >= 4 with unused_positive OR severe_mismatch)`
  - `adjusted_positive_rate = adjusted_positive_count / valid_reviews * 100`

---

## 3. Tagging Schema (`tagged_reviews.json`)

```json
[
  {
    "idx": 1,
    "positive_drivers": ["舒适透气/全天好穿"],
    "negative_pains": ["做工破损/热封粘连"],
    "root_cause": "seller_product",
    "fixable": true,
    "audit_flags": ["refund_dispute"],
    "severe_mismatch": false,
    "polarizing_topic": "收腹塑形与尺码",
    "summary_zh": "热封包装袋粘连并损伤面料和缝线，要求退款。"
  }
]
```

Allowed `root_cause` values: `"seller_product"`, `"expectation_gap"`, `"logistics_fulfillment"`, `"other_uncontrollable"`, or `null` (pure positive).

---

## 4. Final Report Schema (`report_data.json`)

```json
{
  "report_meta": {
    "eyebrow": "VOC · 竞品选品观察",
    "title": "TikTok Shop 竞品选品分析",
    "generated_at": "2026-12-11",
    "source_platform": "TikTok Shop"
  },
  "product": {
    "id": "1732352660592628585",
    "name": "Product Name",
    "market": "美国",
    "category": "Category > Subcategory",
    "shop": "Shop Name",
    "url": "https://...",
    "image_local": "C:/path/to/product_thumb.webp",
    "image_url": "https://..."
  },
  "executive_summary": "60–85 字极简总览...",
  "verdict": {
    "badge": "值得继续验证",
    "badge_tone": "green",
    "headline": "需求真实，但「XXX」是竞品最大缺口",
    "summary": "1 句核心依据（≤60 字）",
    "confidence": "中",
    "confidence_reason": "1 句样本/缺失说明（≤60 字）"
  },
  "kpis": [
    {"value": "364.2K", "label": "竞品累计销量", "sub": ""},
    {"value": "4.5 / 5", "label": "38.5K 条评价", "sub": ""}
  ],
  "data_boundary": {
    "summary": "45–75 字边界说明",
    "meta_line": "样本 139 条 · 有效 139 条 · 2026-06-25 至 2026-12-10 · 已剔除 0 条"
  },
  "operational_signal": {
    "title": "库存 / 经营信号",
    "body": "50–85 字精炼信号"
  },
  "sec01_advantages": [{"title": "短标题", "detail": "28–48 字"}],
  "sec02_risks": [{"level": "高", "title": "短标题", "detail": "28–48 字"}],
  "sec03_signals": {
    "positive_drivers": [{"label": "标签", "count": 60, "pct": 65.2, "summary": "18–34 字"}],
    "negative_pains": [{"label": "标签", "count": 35, "pct": 45.5, "summary": "18–34 字"}]
  },
  "sec04_root_causes": [
    {"category": "用户期望错位", "tone": "amber", "fixable_label": "可修复", "count": 38, "pct": 49.4, "issues": "≤16 字", "detail": "24–42 字"}
  ],
  "sec05_polarized": [
    {"topic": "主题", "positive_side": "18–32 字", "negative_side": "18–32 字", "insight": "≤36 字"}
  ],
  "sec06_sku": {
    "status_tag": "存在显著规格差异",
    "summary": "≤60 字总览",
    "rows": [{"sku": "Black（单件）", "total": 64, "pos_rate": 76.6, "neg_rate": 17.2, "tag": "主力稳健", "tag_tone": "green", "note": "20–36 字"}]
  },
  "sec07_time": {
    "range_tag": "2026-06-25 至 2026-12-10",
    "summary": "40–65 字趋势观察",
    "series": [{"month": "2026-10", "positive": 23, "neutral": 2, "negative": 5, "total": 30}]
  },
  "sec08_authenticity": {
    "risk_level": "中",
    "methodology": "≤60 字估算口径",
    "audits": [{"tag": "星评不符", "count": 8, "detail": "18–34 字"}],
    "rate_cards": [
      {"label": "页面全量评分（展示值）", "value": "4.5 / 5", "tone": "blue"},
      {"label": "样本好评率（4-5★）", "value": "66.2%", "tone": "amber"},
      {"label": "调整后好评率", "value": "60.4%", "tone": "red"}
    ]
  },
  "sec09_qa_checklist": [
    {"issue": "缺口短标题", "severity": "高", "evidence_count": 35, "root_cause": "≤22 字", "acceptance_criteria": "24–45 字量化验收"}
  ],
  "sec10_differentiation": [
    {"rank": 1, "title": "短标题", "action": "28–45 字", "reason": "20–36 字"}
  ],
  "sec11_go_nogo": {
    "go_conditions": ["18–32 字"],
    "nogo_conditions": ["18–32 字"]
  },
  "sec12_missing_info": ["10–18 字短标签"]
}
```
