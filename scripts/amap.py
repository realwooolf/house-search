"""
高德地图 API 工具
根据工作地点找到满足通勤条件的地铁站列表

用法:
  python3 amap.py --address "深圳光启未来中心" --mode metro --distance 5 --city 深圳
  python3 amap.py --address "深圳光启未来中心" --mode walk --distance 3 --city 深圳
  python3 amap.py --address "深圳光启未来中心" --mode bike --distance 5 --city 深圳
"""

import argparse
import json
import math
import os
import sys
import time

import requests

AMAP_KEY = os.environ.get("AMAP_KEY", "")
PROXIES = None

# 自动检测代理（127.0.0.1:7897 是 Clash 默认端口）
def _detect_proxy():
    try:
        r = requests.get(
            "https://restapi.amap.com/v3/geocode/geo",
            params={"address": "北京", "key": AMAP_KEY, "output": "JSON"},
            proxies={"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"},
            timeout=5,
        )
        if r.status_code == 200:
            return {"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"}
    except Exception:
        pass
    return None


def _get(url, params, timeout=10):
    try:
        r = requests.get(url, params=params, proxies=PROXIES, timeout=timeout)
        return r.json()
    except Exception as e:
        print(f"[amap] 请求失败: {e}", file=sys.stderr)
        return {}


def geocode(address, city=""):
    data = _get(
        "https://restapi.amap.com/v3/geocode/geo",
        {"address": address, "city": city, "key": AMAP_KEY, "output": "JSON"},
    )
    if data.get("status") == "1" and data.get("geocodes"):
        loc = data["geocodes"][0]["location"]
        return loc  # "lng,lat"
    return None


def find_metro_stations_nearby(location, radius=20000, limit=50):
    """在 location 周边 radius 米内搜索地铁站，返回 [{name, location, distance}]"""
    data = _get(
        "https://restapi.amap.com/v3/place/around",
        {
            "location": location,
            "keywords": "地铁站",
            "types": "150500",
            "key": AMAP_KEY,
            "radius": radius,
            "offset": limit,
            "sortrule": "distance",
            "output": "JSON",
        },
    )
    stations = []
    seen = set()
    for poi in data.get("pois", []):
        name = poi["name"].replace("地铁", "").replace("站", "").strip()
        if name in seen:
            continue
        seen.add(name)
        stations.append(
            {
                "name": name,
                "location": poi["location"],
                "distance_m": int(poi.get("distance", 0)),
            }
        )
    return stations


def count_transit_stops(origin_loc, dest_loc, city="深圳"):
    """
    用高德公交路线 API 计算两点之间的最少换乘+站数。
    返回 (stops, transfers)，stops 是途经站数（含换乘在内的总站数）。
    """
    data = _get(
        "https://restapi.amap.com/v3/direction/transit/integrated",
        {
            "origin": origin_loc,
            "destination": dest_loc,
            "city": city,
            "extensions": "all",
            "key": AMAP_KEY,
            "output": "JSON",
        },
    )
    transits = data.get("route", {}).get("transits", [])
    if not transits:
        return None, None

    best_stops = float("inf")
    best_transfers = float("inf")

    for route in transits:
        segments = route.get("segments", [])
        total_stops = 0
        transfers = 0
        is_metro_only = True

        for seg in segments:
            buslines = seg.get("bus", {}).get("buslines", [])
            for line in buslines:
                # 只统计地铁/轻轨线路（type 以 1 开头，如 1000、1100）
                line_type = line.get("type", "")
                if not line_type.startswith("1"):
                    is_metro_only = False
                via_num = int(line.get("via_num", 0))
                total_stops += via_num + 1  # via_num 是中间站，+1 算到达站
            if buslines:
                transfers += 1

        transfers = max(0, transfers - 1)  # segment 数 - 1 = 换乘次数

        if total_stops < best_stops or (
            total_stops == best_stops and transfers < best_transfers
        ):
            best_stops = total_stops
            best_transfers = transfers

    if best_stops == float("inf"):
        return None, None
    return best_stops, best_transfers


def haversine_km(loc1, loc2):
    """计算两个经纬度字符串之间的直线距离（公里）"""
    lng1, lat1 = map(float, loc1.split(","))
    lng2, lat2 = map(float, loc2.split(","))
    r = 6371
    d_lat = math.radians(lat2 - lat1)
    d_lng = math.radians(lng2 - lng1)
    a = math.sin(d_lat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(
        math.radians(lat2)
    ) * math.sin(d_lng / 2) ** 2
    return r * 2 * math.asin(math.sqrt(a))


def find_stations_metro_mode(workplace_loc, n_stops, city):
    print(f"[amap] 搜索 {n_stops} 站范围内的地铁站...", file=sys.stderr)
    # 先找工作地点最近的地铁站（作为起点站）
    nearest = find_metro_stations_nearby(workplace_loc, radius=2000, limit=5)
    if not nearest:
        print("[amap] 未找到附近地铁站，扩大搜索半径", file=sys.stderr)
        nearest = find_metro_stations_nearby(workplace_loc, radius=5000, limit=5)

    if not nearest:
        print("[amap] 找不到附近地铁站", file=sys.stderr)
        return []

    origin_station = nearest[0]
    print(f"[amap] 起点站: {origin_station['name']}（{origin_station['distance_m']}m）", file=sys.stderr)

    # 在更大范围内找候选站（N站×平均站距约1km，给2倍余量）
    search_radius = min(n_stops * 2000, 25000)
    candidates = find_metro_stations_nearby(workplace_loc, radius=search_radius, limit=80)

    results = []
    origin_loc = origin_station["location"]

    # 起点站本身算 0 站
    results.append(
        {
            "name": origin_station["name"],
            "distance_m": origin_station["distance_m"],
            "stops": 0,
            "transfers": 0,
        }
    )

    print(f"[amap] 检查 {len(candidates)} 个候选站...", file=sys.stderr)
    for i, station in enumerate(candidates):
        if station["name"] == origin_station["name"]:
            continue
        stops, transfers = count_transit_stops(origin_loc, station["location"], city)
        if stops is not None and stops <= n_stops:
            results.append(
                {
                    "name": station["name"],
                    "distance_m": station["distance_m"],
                    "stops": stops,
                    "transfers": transfers,
                }
            )
        # 适当延迟，避免请求过快
        time.sleep(0.15)

    results.sort(key=lambda x: (x["stops"], x["distance_m"]))
    return results


def find_stations_distance_mode(workplace_loc, max_km, mode):
    print(f"[amap] 搜索 {max_km}km {mode} 范围内的地铁站...", file=sys.stderr)
    radius_m = int(max_km * 1000 * 1.3)  # 留 30% 余量（直线距离 < 实际路程）
    candidates = find_metro_stations_nearby(workplace_loc, radius=radius_m, limit=80)

    results = []
    for station in candidates:
        straight_km = haversine_km(workplace_loc, station["location"])
        if straight_km <= max_km * 1.3:
            results.append(
                {
                    "name": station["name"],
                    "distance_m": station["distance_m"],
                    "straight_km": round(straight_km, 1),
                }
            )

    results.sort(key=lambda x: x["distance_m"])
    return results


def main():
    global PROXIES
    parser = argparse.ArgumentParser()
    parser.add_argument("--address", required=True, help="工作地点地址")
    parser.add_argument("--mode", required=True, choices=["metro", "walk", "bike"], help="通勤方式")
    parser.add_argument("--distance", required=True, type=float, help="站数（metro）或公里数（walk/bike）")
    parser.add_argument("--city", default="深圳", help="城市名")
    args = parser.parse_args()

    if not AMAP_KEY:
        print(json.dumps({"error": "AMAP_KEY 环境变量未设置"}))
        sys.exit(1)

    PROXIES = _detect_proxy()

    loc = geocode(args.address, args.city)
    if not loc:
        print(json.dumps({"error": f"无法定位地址: {args.address}"}))
        sys.exit(1)

    print(f"[amap] 地址定位: {args.address} → {loc}", file=sys.stderr)

    if args.mode == "metro":
        stations = find_stations_metro_mode(loc, int(args.distance), args.city)
    else:
        stations = find_stations_distance_mode(loc, args.distance, args.mode)

    print(json.dumps(stations, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
