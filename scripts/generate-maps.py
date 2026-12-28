#!/usr/bin/env python3
"""Build schematic SVG map backgrounds from Natural Earth public-domain GeoJSON."""
from __future__ import annotations

import json
import math
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path("/tmp/ne")
OUT = ROOT / "public" / "maps"
UA = "hk-worldhist-study/1.0 (educational; https://github.com/kochiuyu/hk-worldhist)"

SOURCES = {
    "50m-land": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson",
    "10m-land": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_land.geojson",
    "50m-rivers": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_rivers_lake_centerlines.geojson",
}

MAPS = {
    "asian": {"west": 93, "east": 134, "north": 31, "south": -12, "land": "50m-land", "rivers": []},
    "sez": {"west": 111, "east": 120, "north": 26, "south": 20, "land": "50m-land", "rivers": []},
    "pacific": {"west": 110, "east": 163, "north": 46, "south": 3, "land": "50m-land", "rivers": []},
    "northsea": {"west": -10, "east": 17, "north": 62, "south": 47, "land": "50m-land", "rivers": []},
    "central": {"west": -10, "east": 32, "north": 58, "south": 39, "land": "50m-land", "rivers": []},
    "congobase": {"west": 6, "east": 39, "north": 6, "south": -17, "land": "50m-land", "rivers": []},

    "china": {"west": 96, "east": 135, "north": 50, "south": 20, "land": "50m-land", "rivers": []},
    "japan": {"west": 124, "east": 146, "north": 43, "south": 28, "land": "50m-land", "rivers": []},
    "levant": {"west": 27, "east": 41, "north": 37, "south": 26, "land": "50m-land", "rivers": []},
    "adriatic": {"west": 12, "east": 25, "north": 48, "south": 40, "land": "50m-land", "rivers": []},
    "southern": {"west": 14, "east": 36, "north": -21, "south": -36, "land": "50m-land", "rivers": []},

    "hk-stone-age": {"west": 113.82, "east": 114.45, "north": 22.58, "south": 22.15, "land": "10m-land", "rivers": []},
    "hong-kong": {"west": 113.82, "east": 114.45, "north": 22.58, "south": 22.15, "land": "10m-land", "rivers": []},
    "rivers": {
        "west": -12, "east": 126, "north": 52, "south": 8, "land": "50m-land",
        "rivers": ["Nile", "Tigris", "Euphrates", "Indus", "Huang"],
    },
    "greece": {"west": 19.0, "east": 28.6, "north": 41.7, "south": 34.5, "land": "50m-land", "rivers": []},
    "greece-rome": {"west": 19.0, "east": 28.6, "north": 41.7, "south": 34.5, "land": "50m-land", "rivers": []},
    "roman-empire": {
        "west": -11, "east": 42, "north": 56.5, "south": 28, "land": "50m-land",
        "rivers": ["Nile", "Danube", "Rhine"],
    },
    "medieval-europe": {
        "west": -11, "east": 32, "north": 60, "south": 35, "land": "50m-land",
        "rivers": ["Danube", "Rhine"],
    },
    "islamic-spread": {
        "west": -12, "east": 62, "north": 46, "south": 12, "land": "50m-land",
        "rivers": ["Nile", "Tigris", "Euphrates"],
    },
    "islamic-eurasia": {
        "west": -8, "east": 124, "north": 52, "south": 12, "land": "50m-land",
        "rivers": ["Nile", "Tigris", "Euphrates", "Amu  Darya", "Huang", "Indus"],
    },
    "renaissance-europe": {
        "west": -12, "east": 32, "north": 60, "south": 35, "land": "50m-land",
        "rivers": ["Danube", "Rhine", "Po"],
    },
    "industrial-europe": {
        "west": -12, "east": 20, "north": 59, "south": 36, "land": "50m-land",
        "rivers": ["Thames", "Seine", "Rhine"],
    },
    "voyages-discovery": {
        "west": -90, "east": 150, "north": 62, "south": -40, "land": "50m-land",
        "rivers": [],
    },
    "colonial-world": {
        "west": -130, "east": 150, "north": 62, "south": -40, "land": "50m-land",
        "rivers": [],
    },
    "thirteen-colonies": {
        "west": -84, "east": -66, "north": 48, "south": 30, "land": "50m-land",
        "rivers": ["Mississippi", "Hudson"],
    },
    "united-states": {
        "west": -126, "east": -66, "north": 50, "south": 24, "land": "50m-land",
        "rivers": ["Mississippi", "Missouri", "Ohio"],
    },
    "mughal-ottoman": {
        "west": 18, "east": 92, "north": 46, "south": 6, "land": "50m-land",
        "rivers": ["Nile", "Tigris", "Euphrates", "Indus", "Ganges"],
    },
    "wwi-europe": {
        "west": -12, "east": 40, "north": 60, "south": 35, "land": "50m-land",
        "rivers": ["Rhine", "Danube"],
    },
    "wwii-europe": {
        "west": -12, "east": 48, "north": 62, "south": 34, "land": "50m-land",
        "rivers": ["Rhine", "Danube"],
    },
    "wwii-pacific": {
        "west": 95, "east": 150, "north": 50, "south": -12, "land": "50m-land",
        "rivers": [],
    },
    "cold-war-europe": {
        "west": -12, "east": 42, "north": 62, "south": 35, "land": "50m-land",
        "rivers": [],
    },
    "cold-war-world": {
        "west": -170, "east": 180, "north": 72, "south": -40, "land": "50m-land",
        "rivers": [],
    },
    "international-orgs": {
        "west": -130, "east": 150, "north": 62, "south": -40, "land": "50m-land",
        "rivers": [],
    },
    "hong-kong-20c": {
        "west": 113.82, "east": 114.45, "north": 22.58, "south": 22.15, "land": "10m-land",
        "rivers": [],
    },
    "pearl-river-delta": {
        "west": 112.8, "east": 114.6, "north": 23.4, "south": 21.9, "land": "10m-land",
        "rivers": [],
    },
}


def fetch(name: str) -> dict:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"{name}.geojson"
    if not path.exists() or path.stat().st_size < 1000:
        req = urllib.request.Request(SOURCES[name], headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as resp:
            path.write_bytes(resp.read())
    return json.loads(path.read_text())


def project(lon: float, lat: float, box: dict) -> tuple[float, float]:
    x = (lon - box["west"]) / (box["east"] - box["west"]) * 400
    y = (box["north"] - lat) / (box["north"] - box["south"]) * 310
    return x, y


def clip_poly(points: list[tuple[float, float]], box: dict) -> list[tuple[float, float]]:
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


def simplify(points: list[tuple[float, float]], tol: float) -> list[tuple[float, float]]:
    if len(points) < 3:
        return points
    kept = [points[0]]
    for pt in points[1:-1]:
        if math.hypot(pt[0] - kept[-1][0], pt[1] - kept[-1][1]) >= tol:
            kept.append(pt)
    kept.append(points[-1])
    return kept


def rings_from_geom(geom: dict) -> list[list[tuple[float, float]]]:
    gtype = geom["type"]
    coords = geom["coordinates"]
    rings = []
    if gtype == "Polygon":
        rings.extend(coords)
    elif gtype == "MultiPolygon":
        for poly in coords:
            rings.extend(poly)
    return [[(float(x), float(y)) for x, y in ring] for ring in rings]


def lines_from_geom(geom: dict) -> list[list[tuple[float, float]]]:
    gtype = geom["type"]
    coords = geom["coordinates"]
    if gtype == "LineString":
        return [[(float(x), float(y)) for x, y in coords]]
    if gtype == "MultiLineString":
        return [[(float(x), float(y)) for x, y in line] for line in coords]
    return []


def path_from_ring(ring: list[tuple[float, float]], box: dict, tol: float) -> str | None:
    clipped = clip_poly(ring, box)
    if len(clipped) < 3:
        return None
    projected = [project(lon, lat, box) for lon, lat in clipped]
    projected = simplify(projected, tol)
    if len(projected) < 3:
        return None
    cmds = [f"M{projected[0][0]:.1f},{projected[0][1]:.1f}"]
    cmds.extend(f"L{x:.1f},{y:.1f}" for x, y in projected[1:])
    cmds.append("Z")
    return "".join(cmds)


def path_from_line(line: list[tuple[float, float]], box: dict, tol: float) -> str | None:
    # Keep segments that intersect the box by clipping consecutive points loosely.
    projected = []
    for lon, lat in line:
        if box["west"] - 1 <= lon <= box["east"] + 1 and box["south"] - 1 <= lat <= box["north"] + 1:
            projected.append(project(lon, lat, box))
        elif projected:
            break
    projected = simplify(projected, tol)
    if len(projected) < 2:
        return None
    cmds = [f"M{projected[0][0]:.1f},{projected[0][1]:.1f}"]
    cmds.extend(f"L{x:.1f},{y:.1f}" for x, y in projected[1:])
    return "".join(cmds)


def river_name(props: dict) -> str:
    return props.get("name") or props.get("name_en") or ""


def build_svg(box: dict, land: dict, rivers: dict | None) -> str:
    land_paths = []
    tol = 0.7 if box["land"].startswith("10m") else 1.1
    for feature in land["features"]:
        for ring in rings_from_geom(feature["geometry"]):
            d = path_from_ring(ring, box, tol)
            if d:
                land_paths.append(d)
    river_paths = []
    if rivers and box["rivers"]:
        wanted = set(box["rivers"])
        for feature in rivers["features"]:
            name = river_name(feature["properties"])
            if name not in wanted and not any(name.startswith(item) for item in wanted):
                continue
            for line in lines_from_geom(feature["geometry"]):
                d = path_from_line(line, box, 1.0)
                if d:
                    river_paths.append(d)
    land_d = "".join(land_paths)
    river_d = "".join(river_paths)
    grid = (
        "M40 0V310M80 0V310M120 0V310M160 0V310M200 0V310M240 0V310M280 0V310M320 0V310M360 0V310"
        "M0 35H400M0 75H400M0 115H400M0 155H400M0 195H400M0 235H400M0 275H400"
    )
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 310">',
        "  <!-- Simplified from Natural Earth (public domain), land and river data. -->",
        '  <rect width="400" height="310" fill="#c4dfe0"/>',
        f'  <path fill="#f6efdb" stroke="#7ea49f" stroke-width="1" fill-rule="evenodd" d="{land_d}"/>',
        f'  <path fill="none" stroke="#507873" stroke-opacity=".13" stroke-width=".75" d="{grid}"/>',
    ]
    if river_d:
        parts.append(
            f'  <path fill="none" stroke="#5d939f" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" d="{river_d}"/>'
        )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    land50 = fetch("50m-land")
    land10 = fetch("10m-land")
    rivers = fetch("50m-rivers")
    lands = {"50m-land": land50, "10m-land": land10}
    for name, box in MAPS.items():
        svg = build_svg(box, lands[box["land"]], rivers)
        dest = OUT / f"{name}.svg"
        dest.write_text(svg)
        print(f"{dest.name}: {dest.stat().st_size} bytes")


if __name__ == "__main__":
    main()
