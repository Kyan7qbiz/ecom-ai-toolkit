#!/usr/bin/env python3
"""Step 1: Parse, clean, and pre-aggregate scraped e-commerce product reviews."""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any


COL_ALIASES: dict[str, list[str]] = {
    "product_id": ["商品 id", "商品id", "product_id", "product id", "asin", "item_id", "id"],
    "product_name": ["商品名称", "商品标题", "product_name", "product name", "title", "item_name"],
    "author": ["评价人昵称", "买家昵称", "用户名", "author", "reviewer", "user", "nickname"],
    "rating": ["星级", "评分", "rating", "stars", "star", "score"],
    "text": ["买家评价", "评论内容", "评价内容", "review", "content", "body", "comment", "text"],
    "date": ["评价时间", "评论时间", "日期", "date", "time", "created_at", "review_date"],
    "sku": ["sku / 规格", "sku/规格", "sku", "规格", "variant", "variation", "style", "option"],
    "country": ["国家 / 地区", "国家/地区", "国家", "country", "region", "market"],
    "verified": ["已验证购买", "验证购买", "verified", "verified_purchase", "is_verified"],
    "review_id": ["评价 id", "评价id", "评论id", "review_id", "comment_id"],
    "url": ["来源链接", "商品链接", "链接", "url", "link", "source_url"],
    "image": ["商品图", "商品图片", "主图", "图片链接", "image", "image_url", "product_image", "thumbnail", "pic", "img"],
}


def norm_header(h: str) -> str:
    return re.sub(r"\s+", " ", (h or "").strip().lstrip("\ufeff")).lower()


def detect_columns(headers: list[str]) -> dict[str, str]:
    norm_map = {norm_header(h): h for h in headers}
    mapping: dict[str, str] = {}
    for field, aliases in COL_ALIASES.items():
        for alias in aliases:
            if alias in norm_map:
                mapping[field] = norm_map[alias]
                break
    return mapping


def parse_rating(val: Any) -> float | None:
    if val is None:
        return None
    s = str(val).strip()
    if not s:
        return None
    m = re.search(r"(\d+(?:\.\d+)?)", s)
    if not m:
        return None
    num = float(m.group(1))
    if 0 < num <= 5:
        return num
    return None


def parse_date(val: Any) -> tuple[str, str]:
    """Return (YYYY-MM-DD, YYYY-MM) or ('', '')."""
    s = str(val or "").strip()
    if not s:
        return "", ""
    # Try ISO / common formats
    m = re.search(r"(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})", s)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1990 <= y <= 2100 and 1 <= mo <= 12 and 1 <= d <= 31:
            return f"{y:04d}-{mo:02d}-{d:02d}", f"{y:04d}-{mo:02d}"
    for fmt in ("%m/%d/%Y", "%d/%m/%Y", "%b %d, %Y", "%B %d, %Y"):
        try:
            dt = datetime.strptime(s, fmt)
            return dt.strftime("%Y-%m-%d"), dt.strftime("%Y-%m")
        except ValueError:
            pass
    return "", ""


def parse_verified(val: Any) -> bool | None:
    s = str(val or "").strip().lower()
    if not s:
        return None
    if s in {"是", "true", "yes", "1", "verified", "y"}:
        return True
    if s in {"否", "false", "no", "0", "unverified", "n"}:
        return False
    return None


def parse_sku_parts(sku: str) -> dict[str, str]:
    """Split common 'Color, Size' or 'Color / Size' patterns."""
    raw = (sku or "").strip()
    if not raw:
        return {"raw": "未标注", "primary": "未标注", "secondary": ""}
    parts = [p.strip() for p in re.split(r"[,/|;，；]", raw) if p.strip()]
    if len(parts) >= 2:
        return {"raw": raw, "primary": parts[0], "secondary": parts[1]}
    return {"raw": raw, "primary": raw, "secondary": ""}


def load_rows(input_path: Path) -> list[dict[str, Any]]:
    suffix = input_path.suffix.lower()
    if suffix == ".json":
        data = json.loads(input_path.read_text(encoding="utf-8-sig"))
        if isinstance(data, dict):
            for k in ("reviews", "data", "items"):
                if isinstance(data.get(k), list):
                    return data[k]
        if isinstance(data, list):
            return data
        raise ValueError("Unsupported JSON structure: expected a list of review objects.")
    if suffix in {".xlsx", ".xls"}:
        try:
            import openpyxl  # type: ignore
        except ImportError as exc:
            raise RuntimeError(
                "Reading Excel files requires openpyxl (pip install openpyxl), or export to CSV first."
            ) from exc
        wb = openpyxl.load_workbook(input_path, read_only=True, data_only=True)
        ws = wb.active
        rows_iter = ws.iter_rows(values_only=True)
        headers = [str(c or "").strip() for c in next(rows_iter)]
        return [dict(zip(headers, r)) for r in rows_iter]
    # Default: CSV or TSV
    text = input_path.read_text(encoding="utf-8-sig")
    delimiter = "\t" if suffix == ".tsv" else ","
    reader = csv.DictReader(text.splitlines(), delimiter=delimiter)
    return list(reader)


def is_substantive_text(text: str) -> bool:
    stripped = re.sub(r"[\s\W_]+", "", text, flags=re.UNICODE)
    return len(stripped) >= 2


def polarity(rating: float | None) -> str:
    if rating is None:
        return "unknown"
    if rating >= 4:
        return "positive"
    if rating <= 2:
        return "negative"
    return "neutral"


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean and pre-aggregate product reviews.")
    parser.add_argument("--input", required=True, help="Path to CSV/TSV/JSON/XLSX review file.")
    parser.add_argument("--out-dir", required=True, help="Directory to write clean_reviews.json and prep_stats.json.")
    parser.add_argument("--meta", default="", help="Optional path to product_meta.json (sales, price, stock, page_total_reviews, page_pos_rate, page_neg_rate, shop, category).")
    args = parser.parse_args()

    input_path = Path(args.input)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    raw_rows = load_rows(input_path)
    if not raw_rows:
        raise ValueError("Input file has 0 review rows.")

    col_map = detect_columns(list(raw_rows[0].keys()))
    if "text" not in col_map:
        raise ValueError(f"Could not detect review text column from headers: {list(raw_rows[0].keys())}")

    external_meta: dict[str, Any] = {}
    if args.meta:
        external_meta = json.loads(Path(args.meta).read_text(encoding="utf-8-sig"))

    clean_reviews: list[dict[str, Any]] = []
    dropped_empty = 0
    dropped_duplicate = 0
    seen_keys: set[tuple[str, str, str]] = set()

    product_ids: Counter[str] = Counter()
    product_names: Counter[str] = Counter()
    countries: Counter[str] = Counter()
    urls: Counter[str] = Counter()
    images: Counter[str] = Counter()

    for raw_i, row in enumerate(raw_rows, start=1):
        pid = str(row.get(col_map.get("product_id", ""), "") or "").strip()
        pname = str(row.get(col_map.get("product_name", ""), "") or "").strip()
        author = str(row.get(col_map.get("author", ""), "") or "").strip()
        rating = parse_rating(row.get(col_map.get("rating", "")))
        text = str(row.get(col_map.get("text", ""), "") or "").strip()
        date_str, month_str = parse_date(row.get(col_map.get("date", "")))
        sku = str(row.get(col_map.get("sku", ""), "") or "").strip()
        country = str(row.get(col_map.get("country", ""), "") or "").strip()
        verified = parse_verified(row.get(col_map.get("verified", "")))
        review_id = str(row.get(col_map.get("review_id", ""), "") or "").strip()
        url = str(row.get(col_map.get("url", ""), "") or "").strip()
        img = str(row.get(col_map.get("image", ""), "") or "").strip()

        if pid:
            product_ids[pid] += 1
        if pname:
            product_names[pname] += 1
        if country:
            countries[country] += 1
        if url:
            urls[url] += 1
        if img:
            images[img] += 1

        if not text or not is_substantive_text(text):
            dropped_empty += 1
            continue

        dedup_key = (author.lower(), date_str, re.sub(r"\s+", " ", text.lower()))
        if dedup_key in seen_keys:
            dropped_duplicate += 1
            continue
        seen_keys.add(dedup_key)

        sku_parts = parse_sku_parts(sku)
        clean_reviews.append(
            {
                "idx": len(clean_reviews) + 1,
                "source_row": raw_i,
                "review_id": review_id,
                "author": author,
                "rating": rating,
                "polarity": polarity(rating),
                "text": text,
                "date": date_str,
                "month": month_str,
                "sku": sku_parts["raw"],
                "sku_primary": sku_parts["primary"],
                "sku_secondary": sku_parts["secondary"],
                "country": country,
                "verified": verified,
            }
        )

    valid_n = len(clean_reviews)
    ratings = [r["rating"] for r in clean_reviews if r["rating"] is not None]
    star_dist = Counter(int(round(x)) for x in ratings)
    pos_n = sum(1 for r in clean_reviews if r["polarity"] == "positive")
    neu_n = sum(1 for r in clean_reviews if r["polarity"] == "neutral")
    neg_n = sum(1 for r in clean_reviews if r["polarity"] == "negative")
    verified_true = sum(1 for r in clean_reviews if r["verified"] is True)
    verified_missing = sum(1 for r in clean_reviews if r["verified"] is None)
    verified_false = sum(1 for r in clean_reviews if r["verified"] is False)

    dates = sorted(r["date"] for r in clean_reviews if r["date"])
    monthly: dict[str, dict[str, int]] = defaultdict(lambda: {"positive": 0, "neutral": 0, "negative": 0, "total": 0})
    sku_stats: dict[str, dict[str, int]] = defaultdict(lambda: {"positive": 0, "neutral": 0, "negative": 0, "total": 0})
    primary_stats: dict[str, dict[str, int]] = defaultdict(lambda: {"positive": 0, "neutral": 0, "negative": 0, "total": 0})
    secondary_stats: dict[str, dict[str, int]] = defaultdict(lambda: {"positive": 0, "neutral": 0, "negative": 0, "total": 0})

    for r in clean_reviews:
        pol = r["polarity"] if r["polarity"] in {"positive", "neutral", "negative"} else "neutral"
        if r["month"]:
            monthly[r["month"]][pol] += 1
            monthly[r["month"]]["total"] += 1
        sku_stats[r["sku"]][pol] += 1
        sku_stats[r["sku"]]["total"] += 1
        primary_stats[r["sku_primary"]][pol] += 1
        primary_stats[r["sku_primary"]]["total"] += 1
        if r["sku_secondary"]:
            secondary_stats[r["sku_secondary"]][pol] += 1
            secondary_stats[r["sku_secondary"]]["total"] += 1

    def format_group(d: dict[str, dict[str, int]]) -> list[dict[str, Any]]:
        out = []
        for k, v in sorted(d.items(), key=lambda kv: (-kv[1]["total"], kv[0])):
            tot = v["total"]
            out.append(
                {
                    "key": k,
                    "total": tot,
                    "positive": v["positive"],
                    "neutral": v["neutral"],
                    "negative": v["negative"],
                    "pos_rate": round(v["positive"] / tot * 100, 1) if tot else 0.0,
                    "neg_rate": round(v["negative"] / tot * 100, 1) if tot else 0.0,
                }
            )
        return out

    monthly_series = [
        {"month": m, **monthly[m]}
        for m in sorted(monthly.keys())
    ]

    product_info = {
        "id": external_meta.get("id") or (product_ids.most_common(1)[0][0] if product_ids else ""),
        "name": external_meta.get("name") or (product_names.most_common(1)[0][0] if product_names else input_path.stem),
        "market": external_meta.get("market") or (countries.most_common(1)[0][0] if countries else ""),
        "url": external_meta.get("url") or (urls.most_common(1)[0][0] if urls else ""),
        "image_url": external_meta.get("image_url") or external_meta.get("image") or (images.most_common(1)[0][0] if images else ""),
        "image_local": external_meta.get("image_local", ""),
        "category": external_meta.get("category", ""),
        "shop": external_meta.get("shop", ""),
        "sales": external_meta.get("sales"),
        "price": external_meta.get("price"),
        "stock": external_meta.get("stock"),
        "sku_count_live": external_meta.get("sku_count_live"),
        "page_total_reviews": external_meta.get("page_total_reviews"),
        "page_rating": external_meta.get("page_rating"),
        "page_pos_rate": external_meta.get("page_pos_rate"),
        "page_neg_rate": external_meta.get("page_neg_rate"),
        "page_star_distribution": external_meta.get("page_star_distribution"),
        "shop_sales": external_meta.get("shop_sales"),
        "shop_reviews": external_meta.get("shop_reviews"),
        "shop_product_count": external_meta.get("shop_product_count"),
    }

    prep_stats = {
        "input_file": str(input_path),
        "detected_columns": col_map,
        "product": product_info,
        "has_operational_meta": any(
            product_info.get(k) is not None for k in ("sales", "price", "stock", "page_total_reviews")
        ),
        "counts": {
            "raw_total": len(raw_rows),
            "valid_total": valid_n,
            "dropped_empty": dropped_empty,
            "dropped_duplicate": dropped_duplicate,
            "positive": pos_n,
            "neutral": neu_n,
            "negative": neg_n,
            "verified_true": verified_true,
            "verified_false": verified_false,
            "verified_missing": verified_missing,
        },
        "rates": {
            "avg_rating": round(sum(ratings) / len(ratings), 2) if ratings else None,
            "sample_pos_rate": round(pos_n / valid_n * 100, 1) if valid_n else 0.0,
            "sample_neu_rate": round(neu_n / valid_n * 100, 1) if valid_n else 0.0,
            "sample_neg_rate": round(neg_n / valid_n * 100, 1) if valid_n else 0.0,
            "verified_rate": round(verified_true / valid_n * 100, 1) if valid_n else 0.0,
        },
        "star_distribution": {str(s): star_dist.get(s, 0) for s in (5, 4, 3, 2, 1)},
        "date_range": {
            "start": dates[0] if dates else "",
            "end": dates[-1] if dates else "",
            "months_covered": len(monthly_series),
        },
        "sku_count": len(sku_stats),
        "sku_breakdown": format_group(sku_stats),
        "sku_primary_breakdown": format_group(primary_stats),
        "sku_secondary_breakdown": format_group(secondary_stats),
        "monthly_series": monthly_series,
    }

    (out_dir / "clean_reviews.json").write_text(
        json.dumps(clean_reviews, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (out_dir / "prep_stats.json").write_text(
        json.dumps(prep_stats, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(
        f"[OK] Prepared {valid_n}/{len(raw_rows)} valid reviews "
        f"(dropped empty={dropped_empty}, dup={dropped_duplicate}) | "
        f"pos={prep_stats['rates']['sample_pos_rate']}% neg={prep_stats['rates']['sample_neg_rate']}% | "
        f"SKUs={len(sku_stats)} | Range={prep_stats['date_range']['start']}..{prep_stats['date_range']['end']}"
    )


if __name__ == "__main__":
    main()
