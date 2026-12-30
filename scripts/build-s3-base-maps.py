#!/usr/bin/env python3
"""Build 960×640 Natural Earth base maps for S3 interactive simulations."""
from __future__ import annotations

import json
import math
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path("/tmp/ne")
OUT = ROOT / "src" / "data" / "simulations"
UA = "hk-worldhist-study/1.0 (educational; https://github.com/kochiuyu/hk-worldhist)"
WIDTH, HEIGHT = 960, 640

SOURCES = {
    "50m-land": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson",
    "10m-land": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_land.geojson",
    "50m-rivers": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_rivers_lake_centerlines.geojson",
    "10m-rivers": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_rivers_lake_centerlines.geojson",
}

MAPS = {
    "europe-wars": {
        "id": "europe-wars",
        "west": -14, "east": 48, "north": 70, "south": 34,
        "land": "50m-land",
        "rivers": ["Rhine", "Danube", "Seine", "Thames"],
        "waters": [
            ("atlantic", {"en": "Atlantic Ocean", "zh-HK": "大西洋", "zh-CN": "大西洋"}, -10.2, 48.4),
            ("northsea", {"en": "North Sea", "zh-HK": "北海", "zh-CN": "北海"}, 3.2, 56.8),
            ("med", {"en": "Mediterranean Sea", "zh-HK": "地中海", "zh-CN": "地中海"}, 14.6, 37.6),
            ("baltic", {"en": "Baltic Sea", "zh-HK": "波羅的海", "zh-CN": "波罗的海"}, 19.8, 58.2),
        ],
    },
    "world-conflicts": {
        "id": "world-conflicts",
        "west": -170, "east": 180, "north": 75, "south": -48,
        "land": "50m-land",
        "rivers": [],
        "waters": [
            ("atlantic", {"en": "Atlantic Ocean", "zh-HK": "大西洋", "zh-CN": "大西洋"}, -32.0, 18.0),
            ("pacific", {"en": "Pacific Ocean", "zh-HK": "太平洋", "zh-CN": "太平洋"}, -150.0, 8.0),
            ("indian", {"en": "Indian Ocean", "zh-HK": "印度洋", "zh-CN": "印度洋"}, 78.0, -18.0),
        ],
    },
    "asia-pacific": {
        "id": "asia-pacific",
        "west": 98, "east": 148, "north": 46, "south": -6,
        "land": "50m-land",
        "rivers": ["Yangtze"],
        "waters": [
            ("pacific", {"en": "Pacific Ocean", "zh-HK": "太平洋", "zh-CN": "太平洋"}, 140.0, 16.0),
            ("scs", {"en": "South China Sea", "zh-HK": "南海", "zh-CN": "南海"}, 114.0, 12.0),
            ("eastchina", {"en": "East China Sea", "zh-HK": "東海", "zh-CN": "东海"}, 126.0, 28.0),
        ],
    },
}

RIVER_LABELS = {
    "Rhine": {"en": "Rhine", "zh-HK": "萊茵河", "zh-CN": "莱茵河"},
    "Danube": {"en": "Danube", "zh-HK": "多瑙河", "zh-CN": "多瑙河"},
    "Seine": {"en": "Seine", "zh-HK": "塞納河", "zh-CN": "塞纳河"},
    "Thames": {"en": "Thames", "zh-HK": "泰晤士河", "zh-CN": "泰晤士河"},
    "Yangtze": {"en": "Yangtze", "zh-HK": "長江", "zh-CN": "长江"},
}


def fetch(name: str) -> dict:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"{name}.geojson"
    if not path.exists() or path.stat().st_size < 1000:
        req = urllib.request.Request(SOURCES[name], headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=180) as resp:
            path.write_bytes(resp.read())
    return json.loads(path.read_text())


def project(lon: float, lat: float, box: dict) -> tuple[float, float]:
    x = (lon - box["west"]) / (box["east"] - box["west"]) * WIDTH
    y = (box["north"] - lat) / (box["north"] - box["south"]) * HEIGHT
    return x, y


def clip_poly(points, box):
    def clip_edge(pts, inside, intersect):
        if not pts:
            return []
        out = []
        prev = pts[-1]
        prev_in = inside(prev)
        for cur in pts:
            cur_in = inside(cur)
            if cur_in:
                if not prev_in:
                    out.append(intersect(prev, cur))
                out.append(cur)
            elif prev_in:
                out.append(intersect(prev, cur))
            prev, prev_in = cur, cur_in
        return out

    west, east, south, north = box["west"], box["east"], box["south"], box["north"]

    def ix(p, q, x):
        if q[0] == p[0]:
            return (x, p[1])
        t = (x - p[0]) / (q[0] - p[0])
        return (x, p[1] + t * (q[1] - p[1]))

    def iy(p, q, y):
        if q[1] == p[1]:
            return (p[0], y)
        t = (y - p[1]) / (q[1] - p[1])
        return (p[0] + t * (q[0] - p[0]), y)

    pts = points
    pts = clip_edge(pts, lambda p: p[0] >= west, lambda a, b: ix(a, b, west))
    pts = clip_edge(pts, lambda p: p[0] <= east, lambda a, b: ix(a, b, east))
    pts = clip_edge(pts, lambda p: p[1] >= south, lambda a, b: iy(a, b, south))
    pts = clip_edge(pts, lambda p: p[1] <= north, lambda a, b: iy(a, b, north))
    return pts


def simplify(points, tol):
    if len(points) < 3:
        return points
    kept = [points[0]]
    for pt in points[1:-1]:
        if math.hypot(pt[0] - kept[-1][0], pt[1] - kept[-1][1]) >= tol:
            kept.append(pt)
    kept.append(points[-1])
    return kept


def rings_from_geom(geom):
    gtype = geom["type"]
    coords = geom["coordinates"]
    rings = []
    if gtype == "Polygon":
        rings.extend(coords)
    elif gtype == "MultiPolygon":
        for poly in coords:
            rings.extend(poly)
    return [[(float(x), float(y)) for x, y in ring] for ring in rings]


def lines_from_geom(geom):
    gtype = geom["type"]
    coords = geom["coordinates"]
    if gtype == "LineString":
        return [[(float(x), float(y)) for x, y in coords]]
    if gtype == "MultiLineString":
        return [[(float(x), float(y)) for x, y in line] for line in coords]
    return []


def path_from_ring(ring, box, tol):
    clipped = clip_poly(ring, box)
    if len(clipped) < 3:
        return None
    projected = [project(lon, lat, box) for lon, lat in clipped]
    projected = simplify(projected, tol)
    if len(projected) < 3:
        return None
    cmds = [f"M{projected[0][0]:.1f} {projected[0][1]:.1f}"]
    cmds.extend(f"L{x:.1f} {y:.1f}" for x, y in projected[1:])
    cmds.append("Z")
    return "".join(cmds)


def path_from_line(line, box, tol):
    projected = []
    for lon, lat in line:
        if box["west"] - 1 <= lon <= box["east"] + 1 and box["south"] - 1 <= lat <= box["north"] + 1:
            projected.append(project(lon, lat, box))
        elif projected:
            break
    projected = simplify(projected, tol)
    if len(projected) < 2:
        return None
    cmds = [f"M{projected[0][0]:.1f} {projected[0][1]:.1f}"]
    cmds.extend(f"L{x:.1f} {y:.1f}" for x, y in projected[1:])
    return "".join(cmds), projected


def river_name(props):
    return props.get("name") or props.get("name_en") or ""


def river_key(name: str, wanted: list[str]) -> str | None:
    for item in wanted:
        if name == item or name.startswith(item):
            return item
    return None


def grid_path() -> str:
    parts = []
    for x in range(80, WIDTH, 80):
        parts.append(f"M{x} 0V{HEIGHT}")
    for y in range(80, HEIGHT, 80):
        parts.append(f"M0 {y}H{WIDTH}")
    return "".join(parts)


def build_map(box: dict, land: dict, rivers: dict | None) -> dict:
    land_paths = []
    tol = 0.55 if box["land"].startswith("10m") else 1.15
    for feature in land["features"]:
        for ring in rings_from_geom(feature["geometry"]):
            d = path_from_ring(ring, box, tol)
            if d:
                land_paths.append(d)
    river_items = []
    used = set()
    if rivers and box["rivers"]:
        for feature in rivers["features"]:
            key = river_key(river_name(feature["properties"]), box["rivers"])
            if not key or key in used:
                continue
            best = None
            for line in lines_from_geom(feature["geometry"]):
                result = path_from_line(line, box, 1.0)
                if not result:
                    continue
                d, projected = result
                if best is None or len(projected) > len(best[1]):
                    best = (d, projected)
            if not best:
                continue
            used.add(key)
            d, projected = best
            mid = projected[len(projected) // 2]
            river_items.append({
                "id": key.lower().replace(" ", "-"),
                "name": RIVER_LABELS.get(key, {"en": key, "zh-HK": key, "zh-CN": key}),
                "d": d,
                "segments": [{"d": d, "strokeWidth": 2.2}],
                "label": {"x": round(mid[0], 1), "y": round(mid[1] - 8, 1)},
                "labelEn": {"x": round(mid[0], 1), "y": round(mid[1] - 8, 1)},
                "hideLabel": True,
            })
    waters = []
    for wid, name, lon, lat in box["waters"]:
        x, y = project(lon, lat, box)
        if 24 < x < WIDTH - 24 and 28 < y < HEIGHT - 20:
            waters.append({"id": wid, "name": name, "x": round(x, 1), "y": round(y, 1), "hideLabel": True})
    land_d = "".join(land_paths)
    return {
        "id": box["id"],
        "kind": "projected-historical-atlas",
        "viewBox": "0 0 960 640",
        "mobileViewBox": "36 12 888 600",
        "width": WIDTH,
        "height": HEIGHT,
        "schematic": True,
        "projection": {
            "type": "equirectangular",
            "west": box["west"],
            "east": box["east"],
            "north": box["north"],
            "south": box["south"],
            "source": "Natural Earth public-domain land and river data",
        },
        "disclaimer": {
            "en": "Coasts and rivers use Natural Earth geography. Coloured regions are teaching schematics, not precise historical borders.",
            "zh-HK": "海岸與河流按 Natural Earth 地理資料繪製。色塊只作教學示意，並非精確歷史界線。",
            "zh-CN": "海岸与河流按 Natural Earth 地理资料绘制。色块只作教学示意，并非精确历史界线。",
        },
        "badge": {
            "en": "Schematic Historical Map",
            "zh-HK": "歷史示意圖",
            "zh-CN": "历史示意图",
        },
        "sea": {"fill": "#d5e3ea", "shallow": "#c3d4dc"},
        "land": {
            "d": land_d,
            "coast": land_d,
            "fill": "#f4efe4",
            "stroke": "#6d7f78",
            "strokeWidth": 1.05,
        },
        "lakes": [],
        "grid": {"d": grid_path(), "stroke": "#7a8f88", "opacity": 0.16},
        "rivers": river_items,
        "terrain": [],
        "waters": waters,
        "places": {},
        "passes": [],
        "north": {
            "x": 918,
            "y": 42,
            "label": {"en": "N", "zh-HK": "北", "zh-CN": "北"},
        },
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    land50 = fetch("50m-land")
    rivers50 = fetch("50m-rivers")
    for name, box in MAPS.items():
        data = build_map(box, land50, rivers50)
        dest = OUT / f"{name}-base-map.json"
        dest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        print(f"{dest.name}: {dest.stat().st_size} bytes, rivers={len(data['rivers'])}, land={len(data['land']['d'])}")


if __name__ == "__main__":
    main()
