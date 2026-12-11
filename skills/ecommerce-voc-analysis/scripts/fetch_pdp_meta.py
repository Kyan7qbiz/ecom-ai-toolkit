#!/usr/bin/env python3
"""Step 2: Fetch product thumbnail and verified product-level PDP metadata.

Supports:
- TikTok Shop PDP: parses structured `__MODERN_ROUTER_DATA__` JSON and strictly
  separates product-level metrics (`product_info`, `review_info`) from shop-level
  totals (`shop_info`) so store totals are never mistaken for SKU/product totals.
- Generic PDP (Shopify / Amazon / standalone): parses JSON-LD `Product` and
  OpenGraph (`og:image`, `og:title`) tags.

Never bypasses CAPTCHAs, WAF challenges, or login walls; skips gracefully if gated.
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import mimetypes
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


REGION_LABELS: dict[str, str] = {
    "US": "美国",
    "UK": "英国",
    "GB": "英国",
    "ID": "印尼",
    "MY": "马来西亚",
    "TH": "泰国",
    "VN": "越南",
    "PH": "菲律宾",
    "SG": "新加坡",
    "MX": "墨西哥",
    "DE": "德国",
    "FR": "法国",
    "ES": "西班牙",
    "IT": "意大利",
    "JP": "日本",
}

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/130.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


def to_int(val: Any) -> int | None:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, int):
        return val
    s = re.sub(r"[^\d]", "", str(val).strip())
    return int(s) if s else None


def to_float(val: Any) -> float | None:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, (int, float)):
        return float(val)
    m = re.search(r"\d+(?:\.\d+)?", str(val).strip())
    return float(m.group(0)) if m else None


def extract_meta_tag(page_html: str, prop: str) -> str:
    patterns = [
        rf'<meta[^>]+(?:property|name)=["\']{re.escape(prop)}["\'][^>]+content=["\']([^"\']+)["\']',
        rf'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\']{re.escape(prop)}["\']',
    ]
    for pat in patterns:
        m = re.search(pat, page_html, flags=re.I)
        if m:
            return html_lib.unescape(m.group(1)).strip()
    return ""


def is_gated_page(page_html: str) -> bool:
    head = page_html[:4000].lower()
    if any(tok in head for tok in ("captcha-verify", "tt-captcha", "verify you are human", "robot check")):
        return True
    if "<title>captcha" in head or "<title>access denied" in head:
        return True
    return False


def parse_tiktok_shop_pdp(page_html: str, url: str) -> dict[str, Any] | None:
    m = re.search(
        r'<script[^>]+id=["\']__MODERN_ROUTER_DATA__["\'][^>]*>(.*?)</script>',
        page_html,
        flags=re.S | re.I,
    )
    if not m:
        return None

    try:
        router_data = json.loads(m.group(1))
    except json.JSONDecodeError:
        return None

    loader_data = router_data.get("loaderData") or {}
    pdp_page = None
    for key, val in loader_data.items():
        if isinstance(val, dict) and ("pdp" in key.lower() or "page_config" in val):
            pdp_page = val
            break
    if not isinstance(pdp_page, dict):
        return None

    waf = pdp_page.get("waf_decision")
    if isinstance(waf, dict) and waf.get("action") in {"captcha", "block", "challenge"}:
        return {"_blocked": True, "_reason": f"waf_decision={waf.get('action')}"}

    page_config = pdp_page.get("page_config") or {}
    components = page_config.get("components_map") or []
    comp_data: dict[str, Any] = {}
    for comp in components:
        if isinstance(comp, dict) and comp.get("component_name") == "product_info":
            cd = comp.get("component_data")
            if isinstance(cd, dict) and cd:
                comp_data = cd
                break

    if not comp_data:
        return None

    pi = comp_data.get("product_info") or {}
    ri = comp_data.get("review_info") or {}
    si = comp_data.get("shop_info") or {}
    categories = comp_data.get("categories") or []

    # Product-level identifiers & copy
    prod_id = str(pi.get("product_id") or "").strip()
    prod_name = str(pi.get("title") or "").strip()

    # Market / region
    region_info = pdp_page.get("region_info") or {}
    region_code = str(
        region_info.get("sale_region")
        or region_info.get("real_region")
        or region_info.get("path_region")
        or ""
    ).upper()
    if not region_code:
        um = re.search(r"shop\.tiktok\.com/([a-z]{2})/pdp/", url, flags=re.I)
        if um:
            region_code = um.group(1).upper()
    market = REGION_LABELS.get(region_code, region_code)

    # Category path
    cat_names = [
        str(c.get("category_name") or "").strip()
        for c in categories
        if isinstance(c, dict) and c.get("category_name")
    ]
    category = " > ".join(cat_names)

    # Shop name (explicitly separated from product metrics)
    seller = pi.get("seller") or {}
    shop_name = str(si.get("shop_name") or seller.get("name") or "").strip()

    # Product-level sales (NEVER fall back to shop_info.sold_count)
    product_sales = to_int(pi.get("sold_count"))

    # Product-level price
    price_obj = pi.get("price") or {}
    real_price = str(price_obj.get("real_price") or "").strip()
    sym = str(price_obj.get("currency_symbol") or "$")
    min_p = str(price_obj.get("min_sku_price") or "").strip()
    max_p = str(price_obj.get("max_sku_price") or "").strip()
    orig_p = str(price_obj.get("min_sku_original_price") or "").strip()
    if not real_price and min_p:
        real_price = f"{sym}{min_p}" if (not max_p or max_p == min_p) else f"{sym}{min_p} - {sym}{max_p}"

    # Product-level SKU stock sum
    skus = pi.get("skus") or []
    sku_stocks = [to_int(s.get("stock")) for s in skus if isinstance(s, dict) and s.get("stock") is not None]
    sku_stocks_clean = [x for x in sku_stocks if x is not None and x >= 0]
    total_stock = sum(sku_stocks_clean) if sku_stocks_clean else None

    # Product-level rating & full-population star distribution
    rev_obj = pi.get("review") or {}
    page_rating = to_float(rev_obj.get("product_rating") or rev_obj.get("product_rating_str"))
    page_total_reviews = to_int(rev_obj.get("review_count") or ri.get("total_reviews"))

    star_dist: dict[str, int] = {}
    rr = (ri.get("review_ratings") or {}).get("rating_result") or {}
    if isinstance(rr, dict):
        for star in ("5", "4", "3", "2", "1"):
            val = to_int(rr.get(star))
            if val is not None:
                star_dist[star] = val

    page_pos_rate = None
    page_neg_rate = None
    if len(star_dist) == 5:
        star_sum = sum(star_dist.values())
        if star_sum > 0:
            page_pos_rate = round((star_dist["5"] + star_dist["4"]) / star_sum * 100, 1)
            page_neg_rate = round((star_dist["1"] + star_dist["2"]) / star_sum * 100, 1)
            if page_total_reviews is None:
                page_total_reviews = star_sum

    # Hero image
    image_url = extract_meta_tag(page_html, "og:image")
    if not image_url:
        images = pi.get("images") or []
        if images and isinstance(images[0], dict):
            url_list = images[0].get("url_list") or []
            if url_list:
                image_url = str(url_list[0]).strip()

    # Cross-check rendered DOM sold text (e.g. "364.3K sold") for sanity
    dom_sold_m = re.search(r">([0-9.,]+[KkMm]?\+?)\s+sold<", page_html)
    dom_sold_text = dom_sold_m.group(1) if dom_sold_m else ""

    meta: dict[str, Any] = {
        "source_parser": "tiktok_shop_modern_router",
        "status": "ok",
        "id": prod_id,
        "name": prod_name,
        "market": market,
        "category": category,
        "shop": shop_name,
        "url": url,
        "image_url": image_url,
        "image_local": "",
        "sales": product_sales,
        "sales_dom_display": dom_sold_text,
        "price": real_price or None,
        "min_price": min_p or None,
        "max_price": max_p or None,
        "original_price": orig_p or None,
        "stock": total_stock,
        "sku_count_live": len(skus) if skus else None,
        "page_rating": page_rating,
        "page_total_reviews": page_total_reviews,
        "page_pos_rate": page_pos_rate,
        "page_neg_rate": page_neg_rate,
        "page_star_distribution": star_dist or None,
        # Explicitly namespaced shop totals (reference only; never overwrite product metrics)
        "shop_sales": to_int(si.get("sold_count")),
        "shop_reviews": to_int(si.get("review_count")),
        "shop_product_count": to_int(si.get("on_sell_product_count")),
    }
    return meta


def _find_jsonld_product(node: Any) -> dict[str, Any] | None:
    if isinstance(node, dict):
        t = node.get("@type")
        types = [t] if isinstance(t, str) else (t if isinstance(t, list) else [])
        if any(str(x).lower() == "product" for x in types):
            return node
        for k in ("@graph", "mainEntity", "item"):
            if k in node:
                found = _find_jsonld_product(node[k])
                if found:
                    return found
    elif isinstance(node, list):
        for item in node:
            found = _find_jsonld_product(item)
            if found:
                return found
    return None


def parse_generic_pdp(page_html: str, url: str) -> dict[str, Any]:
    meta: dict[str, Any] = {
        "source_parser": "generic_opengraph_jsonld",
        "status": "ok",
        "url": url,
        "name": extract_meta_tag(page_html, "og:title"),
        "image_url": extract_meta_tag(page_html, "og:image"),
        "image_local": "",
        "shop": extract_meta_tag(page_html, "og:site_name"),
        "price": None,
        "page_rating": None,
        "page_total_reviews": None,
    }

    for raw_ld in re.findall(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        page_html,
        flags=re.S | re.I,
    ):
        try:
            obj = json.loads(raw_ld.strip())
        except json.JSONDecodeError:
            continue
        prod = _find_jsonld_product(obj)
        if not prod:
            continue

        if prod.get("name"):
            meta["name"] = str(prod["name"]).strip()
        if prod.get("category"):
            meta["category"] = str(prod["category"]).strip()

        brand = prod.get("brand")
        if isinstance(brand, dict) and brand.get("name"):
            meta["shop"] = str(brand["name"]).strip()
        elif isinstance(brand, str) and brand.strip():
            meta["shop"] = brand.strip()

        img = prod.get("image")
        if not meta["image_url"] and img:
            if isinstance(img, list) and img:
                first = img[0]
                meta["image_url"] = str(first.get("url") if isinstance(first, dict) else first).strip()
            elif isinstance(img, dict) and img.get("url"):
                meta["image_url"] = str(img["url"]).strip()
            elif isinstance(img, str):
                meta["image_url"] = img.strip()

        offers = prod.get("offers")
        offer_list = offers if isinstance(offers, list) else ([offers] if isinstance(offers, dict) else [])
        prices: list[float] = []
        currency = ""
        for off in offer_list:
            if not isinstance(off, dict):
                continue
            currency = currency or str(off.get("priceCurrency") or "")
            for pk in ("price", "lowPrice", "highPrice"):
                pv = to_float(off.get(pk))
                if pv is not None:
                    prices.append(pv)
        if prices:
            sym = "$" if currency in ("", "USD") else f"{currency} "
            lo, hi = min(prices), max(prices)
            meta["price"] = f"{sym}{lo:.2f}" if lo == hi else f"{sym}{lo:.2f} - {sym}{hi:.2f}"

        agg = prod.get("aggregateRating")
        if isinstance(agg, dict):
            meta["page_rating"] = to_float(agg.get("ratingValue"))
            meta["page_total_reviews"] = to_int(agg.get("reviewCount") or agg.get("ratingCount"))
        break

    return meta


def guess_image_ext(img_url: str, content_type: str) -> str:
    ct = (content_type or "").split(";")[0].strip().lower()
    ext = {
        "image/webp": ".webp",
        "image/jpeg": ".jpg",
        "image/jpg": ".jpg",
        "image/png": ".png",
    }.get(ct, "")
    if not ext:
        path = urllib.parse.urlparse(img_url).path.lower()
        for cand in (".webp", ".png", ".jpg", ".jpeg"):
            if path.endswith(cand):
                ext = ".jpg" if cand == ".jpeg" else cand
                break
    if not ext:
        guessed = mimetypes.guess_extension(ct) or ".webp"
        ext = ".jpg" if guessed == ".jpe" else guessed
    return ext


def download_thumbnail(image_url: str, out_dir: Path, timeout: int = 15) -> str:
    if not image_url:
        return ""
    req = urllib.request.Request(
        image_url,
        headers={"User-Agent": DEFAULT_HEADERS["User-Agent"], "Accept": "image/*,*/*;q=0.8"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
        if not data:
            return ""
        ext = guess_image_ext(image_url, resp.headers.get("Content-Type", ""))
        out_path = out_dir / f"product_thumb{ext}"
        out_path.write_bytes(data)
        return str(out_path.resolve())


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fetch product thumbnail and verified product-level PDP metadata."
    )
    parser.add_argument("--url", default="", help="Product PDP URL (e.g. TikTok Shop, Shopify, Amazon).")
    parser.add_argument(
        "--prep",
        default="",
        help="Optional prep_stats.json path to read product.url if --url is omitted.",
    )
    parser.add_argument("--out-dir", required=True, help="Directory to save product_meta.json and product_thumb.*")
    parser.add_argument("--timeout", type=int, default=15, help="HTTP timeout in seconds (default: 15).")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    meta_out = out_dir / "product_meta.json"

    url = args.url.strip()
    if not url and args.prep:
        prep = json.loads(Path(args.prep).read_text(encoding="utf-8-sig"))
        url = str((prep.get("product") or {}).get("url") or "").strip()

    if not url:
        print("[SKIP] No product URL provided; skipping PDP metadata fetch.", file=sys.stderr)
        return

    req = urllib.request.Request(url, headers=DEFAULT_HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=args.timeout) as resp:
            page_html = resp.read().decode("utf-8", errors="ignore")
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        meta = {"status": "fetch_failed", "error": str(exc), "url": url}
        meta_out.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[WARN] Could not fetch PDP ({exc}); wrote fallback {meta_out}", file=sys.stderr)
        return

    if is_gated_page(page_html):
        meta = {"status": "blocked", "reason": "captcha_or_login_wall", "url": url}
        meta_out.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[WARN] PDP gated by CAPTCHA/anti-bot check; skipped gracefully ({meta_out})", file=sys.stderr)
        return

    meta = parse_tiktok_shop_pdp(page_html, url)
    if meta is not None and meta.get("_blocked"):
        fallback = {"status": "blocked", "reason": meta.get("_reason", "waf_blocked"), "url": url}
        meta_out.write_text(json.dumps(fallback, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[WARN] TikTok Shop WAF blocked PDP ({fallback['reason']}); skipped gracefully.", file=sys.stderr)
        return

    if meta is None:
        meta = parse_generic_pdp(page_html, url)

    if meta.get("image_url"):
        try:
            meta["image_local"] = download_thumbnail(meta["image_url"], out_dir, timeout=args.timeout)
        except Exception as exc:
            print(f"[WARN] Thumbnail download failed ({exc}); keeping remote image_url.", file=sys.stderr)

    # Strip empty strings on optional fields only if missing; keep explicit None/values clean
    meta_out.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    print(
        f"[OK] Fetched PDP ({meta.get('source_parser')}) | "
        f"product_sales={meta.get('sales')} (dom={meta.get('sales_dom_display') or '-'}) | "
        f"reviews={meta.get('page_total_reviews')} | rating={meta.get('page_rating')} | "
        f"pos={meta.get('page_pos_rate')}% neg={meta.get('page_neg_rate')}% | "
        f"price={meta.get('price')} | stock={meta.get('stock')} | "
        f"shop={meta.get('shop')} (shop_sales={meta.get('shop_sales')}) | "
        f"thumb={'saved' if meta.get('image_local') else 'none'}"
    )


if __name__ == "__main__":
    main()
