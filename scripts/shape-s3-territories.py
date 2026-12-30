#!/usr/bin/env python3
"""Replace box territory paths with land-clipped historical outlines for S3."""
from __future__ import annotations

import json
import urllib.request
from pathlib import Path

from shapely.geometry import MultiPolygon, Point, Polygon, box, shape
from shapely.ops import unary_union
from shapely.validation import make_valid

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path("/tmp/ne")
SIM_DIR = ROOT / "src" / "data" / "s3" / "simulations"
MAP_DIR = ROOT / "src" / "data" / "simulations"
UA = "hk-worldhist-study/1.0 (educational; https://github.com/kochiuyu/hk-worldhist)"

# Lon/lat rings. Coastal sides run offshore so the Natural Earth clip keeps a crisp coast.
SHAPES: dict[str, dict[str, list[tuple[float, float]]]] = {
    "hk-urban-growth-20c": {
        "island": [
            (114.112, 22.248), (114.136, 22.236), (114.168, 22.228), (114.204, 22.232),
            (114.236, 22.246), (114.258, 22.268), (114.252, 22.292), (114.228, 22.304),
            (114.196, 22.308), (114.164, 22.302), (114.138, 22.292), (114.118, 22.274),
        ],
        "kowloon": [
            (114.148, 22.304), (114.162, 22.298), (114.186, 22.302), (114.208, 22.312),
            (114.214, 22.328), (114.198, 22.338), (114.176, 22.336), (114.156, 22.328),
            (114.146, 22.316),
        ],
        "tsuennwan": [
            (114.086, 22.352), (114.102, 22.348), (114.128, 22.354), (114.142, 22.368),
            (114.136, 22.386), (114.112, 22.392), (114.092, 22.382), (114.082, 22.366),
        ],
        "shatin": [
            (114.168, 22.362), (114.186, 22.356), (114.214, 22.364), (114.226, 22.382),
            (114.214, 22.402), (114.186, 22.406), (114.164, 22.392), (114.158, 22.374),
        ],
        "tuenmun": [
            (113.948, 22.368), (113.968, 22.362), (113.996, 22.370), (114.008, 22.388),
            (113.994, 22.408), (113.966, 22.412), (113.946, 22.398), (113.940, 22.380),
        ],
        "lantau": [
            (113.828, 22.198), (113.856, 22.186), (113.892, 22.192), (113.928, 22.208),
            (113.962, 22.236), (113.968, 22.286), (113.948, 22.322), (113.912, 22.328),
            (113.878, 22.312), (113.848, 22.278), (113.826, 22.236),
        ],
    },
    "hk-regional-global-role": {
        "hongkong": [
            (113.835, 22.196), (113.868, 22.188), (113.912, 22.198), (113.948, 22.214),
            (113.972, 22.246), (113.986, 22.286), (114.028, 22.268), (114.086, 22.248),
            (114.142, 22.236), (114.198, 22.232), (114.246, 22.248), (114.278, 22.278),
            (114.268, 22.312), (114.228, 22.338), (114.186, 22.356), (114.142, 22.372),
            (114.098, 22.386), (114.048, 22.392), (113.996, 22.378), (113.948, 22.352),
            (113.906, 22.318), (113.868, 22.278), (113.842, 22.236),
        ],
    },
}

LAND_FILE = {
    "hong-kong-prd": "10m-land.geojson",
}

SOURCES = {
    "10m-land": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_land.geojson",
    "50m-land": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson",
    "50m-admin0": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson",
    "50m-admin1": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_1_states_provinces.geojson",
}

# Natural Earth admin units. Coastal edges follow country boundaries.
ADMIN = {
    "wwi-alliances-fronts": {
        "britain": ("admin0", ["United Kingdom"]),
        "france": ("admin0", ["France"]),
        "germany": ("admin0", ["Germany"]),
        "austria": ("admin0", ["Austria", "Hungary", "Czechia", "Slovakia", "Slovenia", "Croatia", "Bosnia and Herzegovina"]),
        "russia": ("admin0", ["Russia"]),
        "balkans": ("admin0", ["Republic of Serbia"]),
    },
    "interwar-aggression-1930s": {
        "germany": ("admin0", ["Germany"]),
        "italy": ("admin0", ["Italy"]),
        "japan": ("admin0", ["Japan"]),
        "china": ("admin0", ["China"]),
        "ethiopia": ("admin0", ["Ethiopia"]),
        "poland": ("admin0", ["Poland"]),
    },
    "wwii-europe-pacific": {
        "germany": ("admin0", ["Germany"]),
        "ussr": ("admin0", ["Russia"]),
        "britain": ("admin0", ["United Kingdom"]),
        "usa": ("admin0", ["United States of America"]),
        "japan": ("admin0", ["Japan"]),
        "china": ("admin0", ["China"]),
    },
    "post-1945-settlement": {
        "germany": ("admin0", ["Germany"]),
        "ussr": ("admin0", ["Russia"]),
        "usa": ("admin0", ["United States of America"]),
        "china": ("admin0", ["China"]),
        "india": ("admin0", ["India"]),
        "indonesia": ("admin0", ["Indonesia"]),
    },
    "iron-curtain-nato": {
        "uk": ("admin0", ["United Kingdom"]),
        "france": ("admin0", ["France"]),
        "germany": ("admin0", ["Germany"]),
        "poland": ("admin0", ["Poland"]),
        "ussr": ("admin0", ["Russia"]),
        "italy": ("admin0", ["Italy"]),
    },
    "cold-war-flashpoints": {
        "germany": ("admin0", ["Germany"]),
        "korea": ("admin0", ["North Korea", "South Korea"]),
        "cuba": ("admin0", ["Cuba"]),
        "vietnam": ("admin0", ["Vietnam"]),
        "usa": ("admin0", ["United States of America"]),
        "ussr": ("admin0", ["Russia"]),
    },
    "sino-soviet-detente": {
        "usa": ("admin0", ["United States of America"]),
        "ussr": ("admin0", ["Russia"]),
        "china": ("admin0", ["China"]),
        "japan": ("admin0", ["Japan"]),
        "germany": ("admin0", ["Germany"]),
    },
    "eastern-bloc-collapse": {
        "poland": ("admin0", ["Poland"]),
        "hungary": ("admin0", ["Hungary"]),
        "germany": ("admin0", ["Germany"]),
        "ussr": ("admin0", ["Russia"]),
        "romania": ("admin0", ["Romania"]),
        "czechia": ("admin0", ["Czechia", "Slovakia"]),
    },
    "un-cooperation-network": {
        "usa": ("admin0", ["United States of America"]),
        "switzerland": ("admin0", ["Switzerland"]),
        "netherlands": ("admin0", ["Netherlands"]),
        "kenya": ("admin0", ["Kenya"]),
        "france": ("admin0", ["France"]),
    },
    "hk-regional-global-role": {
        "hongkong": ("admin0", ["Hong Kong S.A.R."]),
        "china": ("admin0", ["China"]),
        "japan": ("admin0", ["Japan"]),
        "sea": ("admin0", ["Vietnam", "Thailand", "Malaysia", "Singapore", "Indonesia", "Philippines", "Myanmar", "Cambodia", "Laos"]),
        "korea": ("admin0", ["North Korea", "South Korea"]),
    },
}

def fetch(name: str) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"{name}.geojson"
    if not path.exists() or path.stat().st_size < 1000:
        req = urllib.request.Request(SOURCES[name], headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=180) as resp:
            path.write_bytes(resp.read())


def load_land(map_id: str):
    name = LAND_FILE.get(map_id, "50m-land.geojson")
    fetch(name.replace(".geojson", ""))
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


def load_geojson(name: str):
    fetch(name)
    return json.loads((CACHE / f"{name}.geojson").read_text())


def admin_claim(kind, names, atlases):
    wanted = set(names)
    geoms = []
    if kind == "admin0":
        for feat in atlases["admin0"]["features"]:
            if feat["properties"].get("ADMIN") in wanted:
                geoms.append(make_valid(shape(feat["geometry"])))
    elif kind == "continent":
        for feat in atlases["admin0"]["features"]:
            if feat["properties"].get("CONTINENT") in wanted:
                geoms.append(make_valid(shape(feat["geometry"])))
    elif kind == "usa":
        for feat in atlases["admin1"]["features"]:
            props = feat["properties"]
            if props.get("adm0_a3") == "USA" and props.get("name") in wanted:
                geoms.append(make_valid(shape(feat["geometry"])))
    elif kind == "canada":
        for feat in atlases["admin1"]["features"]:
            props = feat["properties"]
            if props.get("adm0_a3") == "CAN" and props.get("name") in wanted:
                geoms.append(make_valid(shape(feat["geometry"])))
    if len(geoms) != len(wanted) and kind != "continent":
        raise SystemExit(f"missing admin units for {kind}: {sorted(wanted)} found {len(geoms)}")
    if not geoms:
        raise SystemExit(f"empty admin claim {kind} {names}")
    return unary_union(geoms)


def shape_territory(ring, land, proj, tolerance, claim=None):
    if claim is None:
        span_step = 0.004 if (proj["east"] - proj["west"]) < 2 else 0.18
        ring = densify(ring, span_step)
        claim = Polygon(ring)
    if not claim.is_valid or claim.area <= 0:
        raise SystemExit(f"invalid territory ring: {claim.is_valid} area={claim.area}")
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
        xy = [(min(960, max(0, x)), min(640, max(0, y))) for x, y in xy]
        path = ring_path(xy)
        if path:
            paths.append(path)
            projected.append(Polygon(xy))
    return "".join(paths), projected


def place_label(polys):
    largest = max(polys, key=lambda poly: poly.area)
    pt = largest.representative_point()
    return {"x": round(pt.x, 1), "y": round(pt.y, 1)}


def main():
    lands = {}
    maps = {}
    for path in sorted(MAP_DIR.glob("*-base-map.json")):
        data = json.loads(path.read_text())
        maps[data["id"]] = data
        if data["id"] in {"europe-wars", "world-conflicts", "asia-pacific", "hong-kong-prd"}:
            lands[data["id"]] = load_land(data["id"])
    atlases = {"admin0": load_geojson("50m-admin0"), "admin1": load_geojson("50m-admin1")}

    for sim_path in sorted(SIM_DIR.glob("*.json")):
        sim = json.loads(sim_path.read_text())
        shapes = SHAPES.get(sim["id"], {})
        admin = ADMIN.get(sim["id"], {})
        base = maps[sim["baseMapId"]]
        proj = base["projection"]
        span = max(proj["east"] - proj["west"], proj["north"] - proj["south"])
        tolerance = 0.00025 if span < 2 else (0.018 if span < 70 else 0.045)
        land = lands[sim["baseMapId"]]
        built = {}
        for territory in sim["territories"]:
            if territory["id"] in admin:
                kind, names = admin[territory["id"]]
                claim = admin_claim(kind, names, atlases)
                d, polys = shape_territory(None, land, proj, tolerance, claim=claim)
            else:
                ring = shapes[territory["id"]]
                d, polys = shape_territory(ring, land, proj, tolerance)
            if not d:
                raise SystemExit(f"{sim['id']} {territory['id']} produced an empty path")
            claimed = unary_union([poly for group in built.values() for poly in group]) if built else None
            if claimed is not None and not claimed.is_empty:
                polys = polygons_of(unary_union(polys).difference(claimed))
            built[territory["id"]] = polys
        for capital in sim["capitals"]:
            tid = capital.get("territoryId")
            if not tid:
                continue
            pt = Point(capital["x"], capital["y"])
            if any(poly.covers(pt) for poly in built[tid]):
                continue
            nearest = min(built[tid], key=lambda poly: poly.distance(pt))
            if nearest.distance(pt) > 14:
                raise SystemExit(f"{sim['id']} capital {capital['id']} outside {tid} dist={nearest.distance(pt):.1f}")
            # Keep the historical outline. A buffer would spill across nearby borders on small maps.
            interior = nearest.representative_point()
            capital["x"] = round(interior.x, 1)
            capital["y"] = round(interior.y, 1)
            if not nearest.covers(Point(capital["x"], capital["y"])):
                capital["x"] = round(interior.x, 2)
                capital["y"] = round(interior.y, 2)
        for territory in sim["territories"]:
            polys = [poly for poly in built[territory["id"]] if poly.area >= 6 or any(
                poly.covers(Point(cap["x"], cap["y"])) for cap in sim["capitals"] if cap.get("territoryId") == territory["id"]
            )]
            if not polys:
                polys = built[territory["id"]]
            paths = []
            kept = []
            for poly in polys:
                rounded = Polygon([(round(x, 1), round(y, 1)) for x, y in poly.exterior.coords])
                repaired = make_valid(rounded.buffer(0)).simplify(0.35, preserve_topology=True)
                for clean in polygons_of(repaired):
                    path = ring_path(list(clean.exterior.coords))
                    if path:
                        paths.append(path)
                        kept.extend(polygons_of(make_valid(Polygon([(round(x, 1), round(y, 1)) for x, y in clean.exterior.coords]))))
            if not paths:
                raise SystemExit(f"{sim['id']} {territory['id']} produced an empty path")
            prior = unary_union([poly for tid, group in built.items() if tid != territory["id"] for poly in group]) if any(tid != territory["id"] for tid in built) else None
            if prior is not None and not prior.is_empty:
                kept = polygons_of(unary_union(kept).difference(prior))
                paths = []
                cleaned = []
                for poly in kept:
                    path = ring_path(list(poly.exterior.coords))
                    if path:
                        paths.append(path)
                        cleaned.extend(polygons_of(make_valid(Polygon([(round(x, 1), round(y, 1)) for x, y in poly.exterior.coords]))))
                kept = cleaned
            if not paths or not kept:
                raise SystemExit(f"{sim['id']} {territory['id']} produced an empty path")
            territory["d"] = "".join(paths)
            label = place_label(kept)
            territory["label"] = label
            territory["labelEn"] = label
            built[territory["id"]] = kept
            print(f"{sim['id']} {territory['id']}: {territory['d'].count('L') + territory['d'].count('M')} points, {len(kept)} ring(s)")
        for capital in sim["capitals"]:
            tid = capital.get("territoryId")
            if not tid:
                continue
            if not any(poly.covers(Point(capital["x"], capital["y"])) for poly in built[tid]):
                nearest = min(built[tid], key=lambda poly: poly.distance(Point(capital["x"], capital["y"])))
                interior = nearest.representative_point()
                capital["x"] = round(interior.x, 2)
                capital["y"] = round(interior.y, 2)
            if not any(poly.covers(Point(capital["x"], capital["y"])) for poly in built[tid]):
                raise SystemExit(f"{sim['id']} capital {capital['id']} outside {tid}")
        if sim["id"] == "hk-regional-global-role" and "hongkong" in built and "china" in built:
            gap = unary_union(built["hongkong"]).buffer(0.9)
            built["china"] = polygons_of(unary_union(built["china"]).difference(gap))
            china = next(territory for territory in sim["territories"] if territory["id"] == "china")
            china["d"] = "".join(ring_path(list(poly.exterior.coords)) for poly in built["china"] if ring_path(list(poly.exterior.coords)))
        ids = list(built)
        for i, a in enumerate(ids):
            for b in ids[i + 1 :]:
                overlap = sum(make_valid(pa).intersection(make_valid(pb)).area for pa in built[a] for pb in built[b])
                smaller = min(sum(p.area for p in built[a]), sum(p.area for p in built[b]))
                if smaller and overlap / smaller > 0.002:
                    raise SystemExit(f"{sim['id']} overlap {a}/{b}: {overlap / smaller:.4f}")
        sim_path.write_text(json.dumps(sim, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
