#!/usr/bin/env python3
"""Step 3: Deterministically aggregate per-review AI tags with prep_stats."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT_CAUSE_LABELS = {
    "seller_product": "卖家 / 生产责任",
    "expectation_gap": "用户期望错位",
    "logistics_fulfillment": "物流 / 配送责任",
    "other_uncontrollable": "其他 / 未归类",
}

AUDIT_FLAG_LABELS = {
    "star_text_mismatch": "星评不符",
    "unused_positive": "未使用即好评",
    "refund_dispute": "差评后联系/退款争议",
    "suspected_wrong_listing": "疑似错链/非本品评论",
    "safety_or_compliance": "安全/卫生/体感风险",
    "repeat_purchase": "复购/多件购买者",
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Aggregate tagged reviews into exact VOC metrics.")
    parser.add_argument("--prep", required=True, help="Path to prep_stats.json")
    parser.add_argument("--reviews", required=True, help="Path to clean_reviews.json")
    parser.add_argument("--tags", required=True, help="Path to tagged_reviews.json")
    parser.add_argument("--out", required=True, help="Output path for aggregated_metrics.json")
    args = parser.parse_args()

    prep = json.loads(Path(args.prep).read_text(encoding="utf-8-sig"))
    reviews = json.loads(Path(args.reviews).read_text(encoding="utf-8-sig"))
    tags = json.loads(Path(args.tags).read_text(encoding="utf-8-sig"))

    review_by_idx = {r["idx"]: r for r in reviews}
    tag_by_idx = {t["idx"]: t for t in tags}

    missing = sorted(set(review_by_idx) - set(tag_by_idx))
    extra = sorted(set(tag_by_idx) - set(review_by_idx))
    if missing:
        raise ValueError(f"tagged_reviews.json is missing idx: {missing[:20]} (total {len(missing)})")
    if extra:
        raise ValueError(f"tagged_reviews.json has unknown idx: {extra[:20]} (total {len(extra)})")

    valid_n = len(reviews)
    pos_reviews = [r for r in reviews if r["polarity"] == "positive"]
    complaint_reviews = [
        r
        for r in reviews
        if r["polarity"] in {"negative", "neutral"} or bool(tag_by_idx[r["idx"]].get("negative_pains"))
    ]

    pos_driver_counts: Counter[str] = Counter()
    pos_driver_examples: dict[str, list[dict[str, Any]]] = defaultdict(list)

    neg_pain_counts: Counter[str] = Counter()
    neg_pain_examples: dict[str, list[dict[str, Any]]] = defaultdict(list)

    root_cause_counts: Counter[str] = Counter()
    root_cause_fixable: dict[str, Counter[str]] = defaultdict(Counter)
    root_cause_pains: dict[str, Counter[str]] = defaultdict(Counter)
    root_cause_examples: dict[str, list[dict[str, Any]]] = defaultdict(list)

    audit_counts: Counter[str] = Counter()
    audit_examples: dict[str, list[dict[str, Any]]] = defaultdict(list)

    polarizing_map: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(
        lambda: {"positive": [], "negative": []}
    )

    discounted_positive_ids: list[int] = []
    wrong_listing_ids: list[int] = []

    for r in reviews:
        idx = r["idx"]
        t = tag_by_idx[idx]
        snippet = {
            "idx": idx,
            "rating": r["rating"],
            "sku": r["sku"],
            "date": r["date"],
            "summary_zh": t.get("summary_zh", ""),
            "quote": r["text"][:220],
        }

        for d in t.get("positive_drivers") or []:
            pos_driver_counts[d] += 1
            if len(pos_driver_examples[d]) < 5:
                pos_driver_examples[d].append(snippet)

        pains = t.get("negative_pains") or []
        for p in pains:
            neg_pain_counts[p] += 1
            if len(neg_pain_examples[p]) < 5:
                neg_pain_examples[p].append(snippet)

        rc = t.get("root_cause")
        if rc and rc in ROOT_CAUSE_LABELS:
            root_cause_counts[rc] += 1
            fix_key = "fixable" if t.get("fixable", True) else "hard_to_fix"
            root_cause_fixable[rc][fix_key] += 1
            for p in pains:
                root_cause_pains[rc][p] += 1
            if len(root_cause_examples[rc]) < 5:
                root_cause_examples[rc].append(snippet)

        flags = set(t.get("audit_flags") or [])
        for fl in flags:
            audit_counts[fl] += 1
            if len(audit_examples[fl]) < 5:
                audit_examples[fl].append(snippet)

        if "suspected_wrong_listing" in flags:
            wrong_listing_ids.append(idx)

        if r["polarity"] == "positive":
            if "unused_positive" in flags or bool(t.get("severe_mismatch")):
                discounted_positive_ids.append(idx)

        ptopic = (t.get("polarizing_topic") or "").strip()
        if ptopic:
            side = "positive" if r["polarity"] == "positive" else "negative"
            if len(polarizing_map[ptopic][side]) < 5:
                polarizing_map[ptopic][side].append(snippet)

    raw_pos_n = len(pos_reviews)
    adj_pos_n = max(0, raw_pos_n - len(discounted_positive_ids))
    sample_pos_rate = round(raw_pos_n / valid_n * 100, 1) if valid_n else 0.0
    adjusted_pos_rate = round(adj_pos_n / valid_n * 100, 1) if valid_n else 0.0

    # Denominator options:
    # positive drivers share of positive reviews (matching KolSprite style), plus share of all valid reviews
    pos_denom = raw_pos_n or 1
    neg_denom = len(complaint_reviews) or 1
    rc_denom = sum(root_cause_counts.values()) or 1

    positive_drivers_out = [
        {
            "label": label,
            "count": cnt,
            "pct_of_positive": round(cnt / pos_denom * 100, 1),
            "pct_of_all": round(cnt / valid_n * 100, 1),
            "examples": pos_driver_examples[label],
        }
        for label, cnt in pos_driver_counts.most_common()
    ]

    negative_pains_out = [
        {
            "label": label,
            "count": cnt,
            "pct_of_complaints": round(cnt / neg_denom * 100, 1),
            "pct_of_all": round(cnt / valid_n * 100, 1),
            "examples": neg_pain_examples[label],
        }
        for label, cnt in neg_pain_counts.most_common()
    ]

    root_causes_out = []
    for rc_key in ("seller_product", "expectation_gap", "logistics_fulfillment", "other_uncontrollable"):
        cnt = root_cause_counts.get(rc_key, 0)
        fix_cnt = root_cause_fixable[rc_key].get("fixable", 0)
        hard_cnt = root_cause_fixable[rc_key].get("hard_to_fix", 0)
        root_causes_out.append(
            {
                "key": rc_key,
                "label": ROOT_CAUSE_LABELS[rc_key],
                "count": cnt,
                "pct": round(cnt / rc_denom * 100, 1) if cnt else 0.0,
                "fixable_count": fix_cnt,
                "hard_to_fix_count": hard_cnt,
                "fixable_label": "可修复" if fix_cnt >= hard_cnt else "难以修复",
                "top_pains": [
                    {"label": p, "count": c} for p, c in root_cause_pains[rc_key].most_common(4)
                ],
                "examples": root_cause_examples[rc_key],
            }
        )

    audits_out = []
    for fl_key, fl_label in AUDIT_FLAG_LABELS.items():
        if audit_counts.get(fl_key, 0) > 0:
            audits_out.append(
                {
                    "key": fl_key,
                    "label": fl_label,
                    "count": audit_counts[fl_key],
                    "examples": audit_examples[fl_key],
                }
            )
    if prep["counts"]["dropped_empty"] + prep["counts"]["dropped_duplicate"] > 0:
        audits_out.append(
            {
                "key": "empty_or_duplicate",
                "label": "空评/无实质内容",
                "count": prep["counts"]["dropped_empty"] + prep["counts"]["dropped_duplicate"],
                "examples": [],
            }
        )
    if prep["counts"]["verified_missing"] + prep["counts"]["verified_false"] > 0:
        audits_out.append(
            {
                "key": "unverified_purchase",
                "label": "未标注/未验证购买",
                "count": prep["counts"]["verified_missing"] + prep["counts"]["verified_false"],
                "examples": [],
            }
        )

    aggregated = {
        "prep_stats": prep,
        "summary_metrics": {
            "valid_total": valid_n,
            "raw_positive_count": raw_pos_n,
            "complaint_review_count": len(complaint_reviews),
            "discounted_positive_count": len(discounted_positive_ids),
            "discounted_positive_ids": discounted_positive_ids,
            "wrong_listing_ids": wrong_listing_ids,
            "sample_pos_rate": sample_pos_rate,
            "adjusted_pos_count": adj_pos_n,
            "adjusted_pos_rate": adjusted_pos_rate,
            "adjusted_formula": (
                f"有效好评 {raw_pos_n} 条 - 水分/严重星评不符好评 {len(discounted_positive_ids)} 条 "
                f"= {adj_pos_n} 条；{adj_pos_n} / {valid_n} = {adjusted_pos_rate}%"
            ),
        },
        "positive_drivers": positive_drivers_out,
        "negative_pains": negative_pains_out,
        "root_causes": root_causes_out,
        "audits": audits_out,
        "polarizing_topics": polarizing_map,
    }

    Path(args.out).write_text(json.dumps(aggregated, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"[OK] Aggregated {valid_n} tagged reviews | "
        f"sample_pos={sample_pos_rate}% -> adjusted_pos={adjusted_pos_rate}% "
        f"(discounted={len(discounted_positive_ids)}, wrong_listing={len(wrong_listing_ids)})"
    )


if __name__ == "__main__":
    main()
