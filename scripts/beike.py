"""
贝壳找房爬虫（参数化版）
支持租房（zu.ke.com）和二手房（ke.com/ershoufang）

用法:
  # 租房
  python3 beike.py --stations "深大,高新园,桃园" --budget 5000 --mode rent --city sz --cookie "..."

  # 买房（二手房，不需要 cookie）
  python3 beike.py --stations "深大,高新园" --budget 500 --mode buy --city sz
  # budget 买房单位：万元

结果写入 /tmp/house_search_results.json
"""

import argparse
import json
import random
import re
import sys
import time

import requests
from bs4 import BeautifulSoup

# 站名 → 贝壳 URL slug
from station_slugs import get_slug

PROXIES = {
    "http": "http://127.0.0.1:7897",
    "https": "http://127.0.0.1:7897",
}

HEADERS_BASE = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}

MAX_PAGES = 5


def make_headers(cookie=""):
    h = dict(HEADERS_BASE)
    if cookie:
        h["Cookie"] = cookie
    return h


def fetch(url, headers):
    for i in range(3):
        try:
            r = requests.get(url, headers=headers, proxies=PROXIES, timeout=15)
            if "captcha" in r.url or "forbidden" in r.url:
                print(f"   ⚠️  被拦截 ({r.url[:60]})", file=sys.stderr)
                return None
            return r.text
        except Exception as e:
            print(f"   重试 {i+1}/3: {e}", file=sys.stderr)
            time.sleep(2)
    return None


def get_subway_from_html(item_html):
    descs = re.findall(r'<p class="desc">(距[^<]+)</p>', item_html)
    if descs:
        return " | ".join(descs[:2])
    return ""


def parse_rent(html, area_name, max_price):
    soup = BeautifulSoup(html, "html.parser")
    results = []
    for item in soup.select(".content__list--item"):
        try:
            title_el = item.select_one(".content__list--item--title a")
            if not title_el:
                continue
            title = title_el.get_text(strip=True)
            if "合租" in title:
                continue
            href = title_el.get("href", "")
            link = ("https://sz.zu.ke.com" + href) if href.startswith("/") else href

            price_el = item.select_one(".content__list--item-price em")
            if not price_el:
                continue
            price = int("".join(filter(str.isdigit, price_el.get_text())))
            if price == 0 or price > max_price:
                continue

            desc_el = item.select_one(".content__list--item--des")
            desc = re.sub(r"\s+", " ", desc_el.get_text(strip=True, separator=" ")).strip() if desc_el else ""

            tags = [t.get_text(strip=True) for t in item.select(".content__list--item--bottom i") if t.get_text(strip=True)]

            subway = get_subway_from_html(str(item))

            results.append({
                "区域": area_name,
                "标题": title,
                "价格": price,
                "单位": "元/月",
                "描述": desc,
                "地铁": subway,
                "标签": " / ".join(t for t in tags if t),
                "链接": link,
            })
        except Exception:
            continue
    return results


def parse_buy(html, area_name, max_price_wan):
    soup = BeautifulSoup(html, "html.parser")
    results = []
    for item in soup.select(".sellListContent li") or soup.select(".VIEWDATA li"):
        try:
            title_el = item.select_one(".title a") or item.select_one("a.VIEWDATA")
            if not title_el:
                continue
            title = title_el.get_text(strip=True)
            href = title_el.get("href", "")

            price_el = item.select_one(".totalPrice span") or item.select_one(".priceInfo .totalPrice")
            if not price_el:
                continue
            price_text = "".join(filter(lambda c: c.isdigit() or c == ".", price_el.get_text()))
            price = float(price_text) if price_text else 0
            if price == 0 or price > max_price_wan:
                continue

            desc_el = item.select_one(".houseInfo") or item.select_one(".positionInfo")
            desc = desc_el.get_text(strip=True, separator=" ") if desc_el else ""

            results.append({
                "区域": area_name,
                "标题": title,
                "价格": price,
                "单位": "万元",
                "描述": desc,
                "地铁": "",
                "标签": "",
                "链接": href if href.startswith("http") else "https://sz.ke.com" + href,
            })
        except Exception:
            continue
    return results


def scrape_rent(stations, budget, cookie, city_prefix):
    headers = make_headers(cookie)
    base_url = f"https://{city_prefix}.zu.ke.com/zufang"
    all_results = []
    seen_links = set()

    for station in stations:
        slug = get_slug(station)
        if not slug:
            print(f"[beike] 跳过 {station}：未找到 URL slug", file=sys.stderr)
            continue

        area_results = []
        for page in range(1, MAX_PAGES + 1):
            pg = f"pg{page}/" if page > 1 else ""
            url = f"{base_url}/{slug}/rp{budget}/{pg}"
            print(f"[beike] 抓取 {station} p{page}: {url}", file=sys.stderr)
            html = fetch(url, headers)
            if not html:
                break
            listings = parse_rent(html, station, budget)
            new = [r for r in listings if r["链接"] not in seen_links]
            for r in new:
                seen_links.add(r["链接"])
            area_results.extend(new)
            if len(listings) < 10:
                break
            time.sleep(random.uniform(1.5, 3))

        print(f"[beike] {station}: {len(area_results)} 条", file=sys.stderr)
        all_results.extend(area_results)
        time.sleep(random.uniform(2, 4))

    return all_results


def scrape_buy(stations, budget_wan, city_prefix):
    headers = make_headers()
    base_url = f"https://{city_prefix}.ke.com/ershoufang"
    all_results = []
    seen_links = set()

    for station in stations:
        slug = get_slug(station)
        if not slug:
            print(f"[beike] 跳过 {station}：未找到 URL slug", file=sys.stderr)
            continue

        area_results = []
        for page in range(1, MAX_PAGES + 1):
            pg = f"pg{page}" if page > 1 else ""
            url = f"{base_url}/{slug}/{pg}/"
            print(f"[beike] 抓取(买) {station} p{page}: {url}", file=sys.stderr)
            html = fetch(url, headers)
            if not html:
                break
            listings = parse_buy(html, station, budget_wan)
            new = [r for r in listings if r["链接"] not in seen_links]
            for r in new:
                seen_links.add(r["链接"])
            area_results.extend(new)
            if len(listings) < 20:
                break
            time.sleep(random.uniform(1.5, 3))

        print(f"[beike] {station}(买): {len(area_results)} 条", file=sys.stderr)
        all_results.extend(area_results)
        time.sleep(random.uniform(2, 4))

    return all_results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stations", required=True, help="逗号分隔的站名，如 深大,高新园,桃园")
    parser.add_argument("--budget", required=True, type=float, help="预算（租房元/月，买房万元）")
    parser.add_argument("--mode", required=True, choices=["rent", "buy"])
    parser.add_argument("--city", default="sz", help="城市前缀，如 sz bj sh")
    parser.add_argument("--cookie", default="", help="贝壳登录 Cookie（租房必填）")
    parser.add_argument("--output", default="/tmp/house_search_results.json")
    args = parser.parse_args()

    stations = [s.strip() for s in args.stations.split(",") if s.strip()]

    if args.mode == "rent":
        if not args.cookie:
            print("[beike] 租房模式需要提供 --cookie", file=sys.stderr)
            sys.exit(1)
        results = scrape_rent(stations, int(args.budget), args.cookie, args.city)
    else:
        results = scrape_buy(stations, args.budget, args.city)

    results.sort(key=lambda x: x["价格"])

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n[beike] 共 {len(results)} 条，已保存到 {args.output}")

    # 简要预览
    for r in results[:5]:
        print(f"  [{r['价格']}{r['单位']}] {r['标题']} — {r.get('地铁','')}")


if __name__ == "__main__":
    main()
