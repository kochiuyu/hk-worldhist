#!/usr/bin/env python3
"""Replace box territory paths with land-clipped historical outlines."""
from __future__ import annotations

import json
from pathlib import Path

from shapely.geometry import MultiPolygon, Point, Polygon, box, shape
from shapely.ops import unary_union
from shapely.validation import make_valid

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path("/tmp/ne")
SIM_DIR = ROOT / "src" / "data" / "s1" / "simulations"
MAP_DIR = ROOT / "src" / "data" / "simulations"

# Lon/lat rings. Coastal sides run offshore so the Natural Earth clip keeps a crisp coast.
# Inland sides follow rivers, ridges, peninsulas, and regional edges.
SHAPES: dict[str, dict[str, list[tuple[float, float]]]] = {
    "stone-age-farming-spread": {
        "africa": [
            (8.2, 1.2), (14.5, -1.5), (24.0, -2.2), (33.5, 1.0), (39.8, 6.5),
            (43.5, 11.8), (42.2, 16.4), (38.0, 18.6), (33.2, 22.4), (31.4, 27.5),
            (27.6, 31.2), (22.0, 32.4), (15.5, 31.0), (10.2, 27.4), (8.0, 20.0),
            (7.4, 12.0), (7.8, 5.5),
        ],
        "levant": [
            (33.4, 29.4), (35.8, 29.2), (37.6, 30.6), (38.8, 33.2), (37.4, 35.6),
            (35.6, 37.2), (33.6, 36.4), (32.6, 34.2), (32.8, 31.6),
        ],
        "europe": [
            (-9.2, 36.6), (-8.4, 42.8), (-4.6, 48.6), (1.2, 51.4), (8.4, 52.6),
            (16.8, 51.2), (22.6, 48.4), (26.4, 44.2), (24.0, 40.2), (18.2, 38.4),
            (12.4, 37.6), (6.0, 38.2), (0.4, 39.4), (-5.2, 37.8),
        ],
        "asia": [
            (68.5, 22.4), (74.0, 20.2), (82.5, 21.6), (90.0, 24.8), (98.5, 22.0),
            (106.0, 20.8), (114.5, 23.4), (120.8, 28.6), (122.4, 34.8), (118.0, 39.6),
            (110.2, 41.4), (100.0, 39.8), (90.5, 36.4), (82.0, 34.2), (74.5, 32.8),
            (69.2, 28.6),
        ],
    },
    "four-river-valley-civilisations": {
        "crescent": [
            (35.6, 31.2), (37.2, 33.8), (38.6, 36.2), (41.4, 37.4), (44.6, 36.6),
            (47.2, 34.4), (48.4, 31.6), (47.0, 29.8), (44.2, 30.6), (41.0, 32.4),
            (38.4, 32.0), (36.4, 30.8),
        ],
        "nile": [
            (29.4, 22.4), (31.0, 22.2), (32.6, 24.0), (32.8, 27.2), (32.2, 29.6),
            (32.6, 31.4), (31.2, 31.8), (29.8, 31.2), (29.6, 28.4), (29.2, 25.2),
        ],
        "indus": [
            (66.6, 24.0), (68.4, 23.6), (70.6, 25.4), (72.4, 28.2), (73.8, 31.2),
            (73.2, 33.4), (71.0, 33.6), (69.2, 31.4), (67.8, 28.6), (66.4, 26.2),
        ],
        "huanghe": [
            (107.6, 33.6), (110.4, 33.2), (113.2, 34.0), (116.4, 35.2), (118.2, 36.8),
            (117.0, 38.4), (114.2, 38.6), (111.0, 37.6), (108.4, 36.2), (107.2, 34.8),
        ],
    },
    "bronze-age-valley-links": {
        "west": [
            (29.2, 23.0), (31.4, 22.6), (33.0, 25.4), (33.2, 29.8), (34.6, 31.6),
            (36.8, 33.4), (39.4, 36.2), (43.2, 37.2), (46.8, 35.4), (48.6, 32.2),
            (47.2, 29.8), (43.6, 30.8), (39.8, 31.6), (36.2, 30.2), (33.4, 28.0),
            (32.4, 25.0), (30.6, 24.2),
        ],
        "indus": [
            (66.4, 23.8), (68.8, 23.4), (71.2, 25.6), (73.4, 28.6), (74.6, 31.6),
            (73.4, 33.8), (70.8, 33.6), (68.6, 31.0), (67.0, 27.8), (66.0, 25.4),
        ],
        "huanghe": [
            (107.6, 33.6), (110.6, 33.2), (113.6, 34.2), (116.6, 35.4), (118.4, 37.0),
            (116.8, 38.6), (113.8, 38.6), (110.6, 37.4), (108.2, 36.0), (107.2, 34.6),
        ],
    },
    "greek-city-states-wars": {
        "attica": [
            (23.15, 37.72), (23.55, 37.62), (24.05, 37.78), (24.12, 38.12),
            (23.82, 38.32), (23.38, 38.22), (23.12, 37.96),
        ],
        "laconia": [
            (22.05, 36.62), (22.48, 36.52), (22.92, 36.72), (23.02, 37.08),
            (22.72, 37.32), (22.28, 37.28), (22.02, 36.96),
        ],
        "ionia": [
            (26.15, 37.35), (26.85, 37.22), (27.55, 37.48), (28.15, 37.92),
            (28.05, 38.42), (27.45, 38.72), (26.75, 38.55), (26.25, 38.05),
        ],
        "persia": [
            (32.2, 30.4), (36.4, 29.8), (40.6, 30.6), (43.2, 33.2), (42.6, 36.6),
            (39.4, 38.2), (35.6, 37.6), (32.8, 35.4), (31.8, 32.8),
        ],
    },
    "roman-expansion-split": {
        "italy": [
            (7.6, 43.8), (9.4, 44.4), (12.2, 44.2), (13.6, 43.2), (14.2, 41.6),
            (16.2, 40.6), (17.8, 40.2), (18.4, 39.6), (16.6, 38.8), (15.6, 38.0),
            (14.2, 40.2), (12.6, 41.4), (11.2, 42.4), (9.6, 43.2), (8.2, 43.6),
            (7.4, 44.2), (10.4, 45.6), (12.8, 46.2), (13.6, 45.4), (12.4, 44.6),
        ],
        "africa": [
            (7.6, 33.2), (9.2, 32.6), (11.2, 33.4), (11.6, 35.4), (10.8, 37.2),
            (9.2, 37.6), (7.8, 36.6), (7.4, 34.8),
        ],
        "hellas": [
            (19.6, 36.4), (21.2, 36.2), (23.2, 36.6), (24.6, 37.6), (24.2, 39.2),
            (23.0, 40.4), (21.4, 40.6), (20.2, 39.4), (19.6, 37.8),
        ],
        "gaul": [
            (-4.6, 43.4), (-1.6, 43.2), (2.4, 43.4), (5.6, 44.2), (7.2, 46.2),
            (6.4, 48.8), (3.2, 50.6), (-0.6, 50.2), (-3.8, 48.6), (-4.8, 46.2),
        ],
        "east": [
            (26.6, 39.8), (28.2, 39.6), (30.4, 40.2), (31.6, 41.2), (30.2, 42.2),
            (28.2, 42.4), (26.8, 41.6), (26.2, 40.6),
        ],
    },
    "germanic-invasions-feudal": {
        "italy": [
            (7.6, 43.8), (9.4, 44.4), (12.2, 44.2), (13.6, 43.2), (14.2, 41.6),
            (16.2, 40.6), (17.8, 40.2), (18.4, 39.6), (16.6, 38.8), (15.6, 38.0),
            (14.2, 40.2), (12.6, 41.4), (11.2, 42.4), (9.6, 43.2), (8.2, 43.6),
            (7.4, 44.2), (10.4, 45.6), (12.8, 46.2), (13.6, 45.4), (12.4, 44.6),
        ],
        "gaul": [
            (-4.6, 43.4), (-1.6, 43.2), (2.4, 43.4), (5.6, 44.2), (7.2, 46.2),
            (6.4, 48.8), (3.2, 50.6), (-0.6, 50.2), (-3.8, 48.6), (-4.8, 46.2),
        ],
        "iberia": [
            (-9.4, 37.0), (-7.2, 36.2), (-4.4, 36.4), (-1.2, 37.2), (0.2, 39.4),
            (-0.6, 42.2), (-3.4, 43.4), (-7.2, 43.6), (-9.2, 42.2), (-9.6, 39.4),
        ],
        "east": [
            (20.4, 36.6), (22.6, 36.4), (25.4, 37.4), (28.2, 38.6), (30.6, 40.2),
            (31.4, 41.6), (28.8, 42.6), (25.2, 42.2), (22.4, 41.2), (20.6, 39.2),
        ],
    },
    "islamic-caliphate-expansion": {
        "arabia": [
            (35.2, 16.4), (38.4, 15.6), (43.6, 16.8), (48.4, 18.6), (51.2, 22.4),
            (50.4, 26.2), (47.2, 28.4), (43.0, 29.2), (39.2, 28.4), (36.4, 25.6),
            (34.8, 21.6), (34.6, 18.4),
        ],
        "syria": [
            (34.4, 32.2), (36.2, 31.8), (38.4, 32.6), (39.6, 34.4), (38.6, 36.4),
            (36.4, 36.8), (34.8, 35.6), (34.2, 33.8),
        ],
        "persia": [
            (46.4, 27.6), (50.2, 27.2), (54.6, 28.4), (58.4, 30.6), (61.2, 33.4),
            (60.4, 36.6), (56.6, 38.2), (52.2, 37.4), (48.6, 35.2), (46.6, 31.8),
        ],
        "egypt": [
            (28.4, 22.4), (31.2, 22.2), (33.4, 24.2), (34.2, 27.6), (33.6, 30.2),
            (32.4, 31.6), (30.2, 31.6), (28.8, 30.2), (28.2, 26.8),
        ],
        "spain": [
            (-9.2, 36.4), (-6.4, 36.0), (-2.2, 36.6), (0.6, 38.4), (0.2, 41.2),
            (-2.8, 43.2), (-6.6, 43.4), (-9.0, 42.0), (-9.6, 39.2),
        ],
        "central": [
            (58.6, 35.2), (62.4, 34.6), (67.2, 36.2), (71.4, 38.4), (72.6, 41.6),
            (69.4, 43.8), (64.6, 43.4), (60.8, 41.2), (58.4, 38.2),
        ],
    },
    "medieval-eurasia-contact-routes": {
        "levant": [
            (34.2, 30.6), (35.6, 30.4), (36.8, 31.6), (36.6, 33.6), (35.6, 35.2),
            (34.4, 34.6), (34.0, 32.6),
        ],
        "baghdad": [
            (42.2, 30.4), (44.6, 30.2), (47.2, 31.4), (47.6, 33.8), (46.2, 35.6),
            (43.6, 35.4), (42.0, 33.4),
        ],
        "europe": [
            (-2.4, 42.4), (1.2, 42.6), (5.6, 43.6), (8.4, 46.2), (7.2, 49.2),
            (3.4, 50.6), (-0.8, 49.8), (-3.2, 47.2), (-3.6, 44.4),
        ],
        "india": [
            (70.2, 18.4), (73.4, 17.6), (76.8, 19.2), (79.4, 22.2), (78.6, 25.6),
            (75.2, 26.8), (72.0, 24.8), (70.0, 21.6),
        ],
        "china": [
            (104.6, 32.4), (108.2, 31.8), (112.4, 32.6), (116.2, 34.4), (118.4, 36.8),
            (116.6, 39.2), (112.2, 39.6), (107.8, 38.2), (104.8, 35.6),
        ],
    },
    "early-hk-clans-communities": {
        "kamtin": [
            (114.035, 22.418), (114.058, 22.412), (114.082, 22.424), (114.086, 22.446),
            (114.068, 22.458), (114.044, 22.452), (114.030, 22.434),
        ],
        "north": [
            (114.092, 22.478), (114.128, 22.470), (114.168, 22.486), (114.196, 22.512),
            (114.178, 22.542), (114.136, 22.548), (114.102, 22.528), (114.086, 22.500),
        ],
        "hills": [
            (114.168, 22.312), (114.214, 22.304), (114.262, 22.328), (114.286, 22.362),
            (114.268, 22.396), (114.222, 22.404), (114.178, 22.382), (114.156, 22.346),
        ],
        "coast": [
            (113.835, 22.195), (113.872, 22.178), (113.918, 22.196), (113.962, 22.228),
            (113.948, 22.262), (113.902, 22.278), (113.856, 22.262), (113.828, 22.228),
        ],
    },
    "early-hk-heritage-sites": {
        "saikung": [
            (114.286, 22.372), (114.318, 22.364), (114.352, 22.382), (114.362, 22.412),
            (114.338, 22.436), (114.302, 22.428), (114.280, 22.400),
        ],
        "shamshuipo": [
            (114.142, 22.322), (114.164, 22.316), (114.186, 22.326), (114.188, 22.346),
            (114.168, 22.356), (114.146, 22.348), (114.138, 22.334),
        ],
        "tuenmun": [
            (113.948, 22.368), (113.976, 22.360), (114.006, 22.374), (114.012, 22.400),
            (113.988, 22.416), (113.958, 22.408), (113.942, 22.386),
        ],
        "taio": [
            (113.838, 22.236), (113.856, 22.228), (113.876, 22.240), (113.878, 22.262),
            (113.860, 22.274), (113.840, 22.264), (113.832, 22.248),
        ],
    },
}

LAND_FILE = {
    "hong-kong-prd": "10m-land.geojson",
}


def load_land(map_id: str):
    name = LAND_FILE.get(map_id, "50m-land.geojson")
    data = json.loads((CACHE / name).read_text())
    geoms = [make_valid(shape(feat["geometry"])) for feat in data["features"]]
    return unary_union(geoms)


def project(lon, lat, proj):
    x = (lon - proj["west"]) / (proj["east"] - proj["west"]) * 960
    y = (proj["north"] - lat) / (proj["north"] - proj["south"]) * 640
    return x, y


def polygons_of(geom):
    if geom.is_empty:
        return []
    if isinstance(geom, Polygon):
        return [geom]
    if isinstance(geom, MultiPolygon):
        return [g for g in geom.geoms if not g.is_empty]
    if hasattr(geom, "geoms"):
        out = []
        for part in geom.geoms:
            out.extend(polygons_of(part))
        return out
    return []


def ring_path(coords):
    pts = []
    for x, y in coords:
        xr, yr = round(x, 1), round(y, 1)
        if not pts or pts[-1] != (xr, yr):
            pts.append((xr, yr))
    if len(pts) > 1 and pts[0] == pts[-1]:
        pts = pts[:-1]
    if len(pts) < 3:
        return ""
    return f"M{pts[0][0]} {pts[0][1]}" + "".join(f"L{x} {y}" for x, y in pts[1:]) + "Z"


def densify(ring, step):
    pts = list(ring)
    if pts[0] != pts[-1]:
        pts.append(pts[0])
    out = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        out.append((x1, y1))
        dist = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        n = max(1, int(dist / step))
        for i in range(1, n):
            t = i / n
            out.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t))
    return out


def shape_territory(ring, land, proj, tolerance):
    span_step = 0.004 if (proj["east"] - proj["west"]) < 2 else 0.18
    ring = densify(ring, span_step)
    claim = Polygon(ring)
    if not claim.is_valid:
        claim = make_valid(claim)
    frame = box(proj["west"], proj["south"], proj["east"], proj["north"])
    clipped = claim.intersection(land).intersection(frame)
    clipped = make_valid(clipped)
    simplified = clipped.simplify(tolerance, preserve_topology=True)
    parts = polygons_of(simplified)
    paths = []
    projected = []
    for poly in parts:
        lonlat = list(poly.exterior.coords)
        xy = [project(lon, lat, proj) for lon, lat in lonlat]
        # Keep every vertex inside the frame after rounding.
        xy = [(min(960, max(0, x)), min(640, max(0, y))) for x, y in xy]
        path = ring_path(xy)
        if path:
            paths.append(path)
            projected.append(Polygon(xy))
    return "".join(paths), projected


def main():
    lands = {}
    maps = {}
    for path in sorted(MAP_DIR.glob("*-base-map.json")):
        data = json.loads(path.read_text())
        maps[data["id"]] = data
        lands[data["id"]] = load_land(data["id"])

    for sim_path in sorted(SIM_DIR.glob("*.json")):
        sim = json.loads(sim_path.read_text())
        shapes = SHAPES[sim["id"]]
        base = maps[sim["baseMapId"]]
        proj = base["projection"]
        span = max(proj["east"] - proj["west"], proj["north"] - proj["south"])
        tolerance = 0.00025 if span < 2 else (0.018 if span < 70 else 0.045)
        land = lands[sim["baseMapId"]]
        built = {}
        for territory in sim["territories"]:
            ring = shapes[territory["id"]]
            d, polys = shape_territory(ring, land, proj, tolerance)
            if not d:
                raise SystemExit(f"{sim['id']} {territory['id']} produced an empty path")
            claimed = unary_union([poly for group in built.values() for poly in group]) if built else None
            if claimed is not None and not claimed.is_empty:
                polys = polygons_of(unary_union(polys).difference(claimed))
            built[territory["id"]] = polys
        # A capital can sit a pixel off the simplified coast. Keep it inside its territory.
        for capital in sim["capitals"]:
            tid = capital.get("territoryId")
            if not tid:
                continue
            pt = Point(capital["x"], capital["y"])
            if any(poly.covers(pt) for poly in built[tid]):
                continue
            nearest = min(built[tid], key=lambda poly: poly.distance(pt))
            if nearest.distance(pt) > 8:
                raise SystemExit(f"{sim['id']} capital {capital['id']} outside {tid}")
            merged = unary_union([*built[tid], pt.buffer(3.2, resolution=8)])
            built[tid] = polygons_of(merged)
        for territory in sim["territories"]:
            polys = [poly for poly in built[territory["id"]] if poly.area >= 6 or any(
                poly.covers(Point(cap["x"], cap["y"])) for cap in sim["capitals"] if cap.get("territoryId") == territory["id"]
            )]
            if not polys:
                polys = built[territory["id"]]
            paths = []
            kept = []
            for poly in polys:
                path = ring_path(list(poly.exterior.coords))
                if path:
                    paths.append(path)
                    kept.append(Polygon([(round(x, 1), round(y, 1)) for x, y in poly.exterior.coords]))
            if not paths:
                raise SystemExit(f"{sim['id']} {territory['id']} produced an empty path")
            territory["d"] = "".join(paths)
            built[territory["id"]] = kept
            print(f"{sim['id']} {territory['id']}: {territory['d'].count('L') + territory['d'].count('M')} points, {len(kept)} ring(s)")
        for capital in sim["capitals"]:
            tid = capital.get("territoryId")
            if not tid:
                continue
            if not any(poly.covers(Point(capital["x"], capital["y"])) for poly in built[tid]):
                raise SystemExit(f"{sim['id']} capital {capital['id']} outside {tid}")
        ids = list(built)
        for i, a in enumerate(ids):
            for b in ids[i + 1 :]:
                overlap = sum(pa.intersection(pb).area for pa in built[a] for pb in built[b])
                smaller = min(sum(p.area for p in built[a]), sum(p.area for p in built[b]))
                if smaller and overlap / smaller > 0.002:
                    raise SystemExit(f"{sim['id']} overlap {a}/{b}: {overlap / smaller:.4f}")
        sim_path.write_text(json.dumps(sim, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
