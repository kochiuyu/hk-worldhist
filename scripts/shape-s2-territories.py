#!/usr/bin/env python3
"""Replace box territory paths with land-clipped historical outlines for S2."""
from __future__ import annotations

import json
import urllib.request
from pathlib import Path

from shapely.geometry import MultiPolygon, Point, Polygon, box, shape
from shapely.ops import unary_union
from shapely.validation import make_valid

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path("/tmp/ne")
SIM_DIR = ROOT / "src" / "data" / "s2" / "simulations"
MAP_DIR = ROOT / "src" / "data" / "simulations"
UA = "hk-worldhist-study/1.0 (educational; https://github.com/kochiuyu/hk-worldhist)"

# Lon/lat rings. Coastal sides run offshore so the Natural Earth clip keeps a crisp coast.
SHAPES: dict[str, dict[str, list[tuple[float, float]]]] = {
    "renaissance-printing-spread": {
        "italy": [
            (6.8, 44.2), (7.6, 45.6), (9.2, 46.2), (11.4, 46.6), (13.6, 46.4),
            (13.8, 45.6), (13.2, 44.8), (14.4, 42.2), (16.2, 41.2), (18.4, 40.2),
            (18.2, 39.8), (16.6, 38.8), (15.6, 38.0), (15.2, 37.6), (12.6, 37.6),
            (12.4, 38.2), (14.2, 40.6), (13.6, 41.2), (12.2, 41.8), (10.4, 42.8),
            (9.6, 43.8), (8.2, 44.0),
        ],
        "france": [
            (-4.8, 48.4), (-4.6, 47.2), (-2.2, 47.0), (-1.4, 46.2), (-1.2, 44.6),
            (-1.6, 43.4), (0.2, 42.6), (3.0, 42.4), (4.6, 43.2), (6.6, 43.2),
            (7.4, 43.8), (6.8, 45.2), (6.2, 46.2), (7.6, 47.6), (7.8, 48.8),
            (6.2, 49.6), (4.2, 50.0), (2.6, 50.8), (1.6, 50.2), (0.2, 49.6),
            (-1.6, 49.4), (-3.2, 48.8),
        ],
        "lowlands": [
            (2.6, 51.0), (3.2, 51.4), (4.2, 51.8), (5.2, 52.6), (6.8, 53.4),
            (7.2, 53.2), (7.0, 52.2), (6.2, 51.4), (6.0, 50.8), (5.4, 50.2),
            (4.4, 49.8), (3.4, 50.4), (2.8, 50.8),
        ],
        "germany": [
            (6.2, 51.0), (6.8, 53.6), (8.4, 54.6), (9.8, 54.8), (10.8, 54.2),
            (12.4, 54.4), (14.2, 54.0), (14.6, 53.2), (14.2, 51.2), (13.4, 50.4),
            (12.2, 49.2), (13.4, 48.6), (12.6, 47.6), (10.2, 47.4), (8.2, 47.6),
            (7.6, 48.6), (6.8, 49.4), (6.4, 50.2),
        ],
        "england": [
            (-5.6, 50.0), (-5.2, 51.6), (-4.8, 53.2), (-3.6, 54.6), (-3.2, 55.8),
            (-2.0, 56.4), (-1.6, 55.6), (-0.2, 54.2), (1.6, 52.8), (1.4, 51.4),
            (0.2, 50.8), (-1.6, 50.6), (-3.4, 50.2),
        ],
    },
    "reformation-religious-map": {
        "italy": [
            (6.8, 44.2), (7.6, 45.6), (9.2, 46.2), (11.4, 46.6), (13.6, 46.4),
            (13.8, 45.6), (13.2, 44.8), (14.4, 42.2), (16.2, 41.2), (18.4, 40.2),
            (18.2, 39.8), (16.6, 38.8), (15.6, 38.0), (15.2, 37.6), (12.6, 37.6),
            (12.4, 38.2), (14.2, 40.6), (13.6, 41.2), (12.2, 41.8), (10.4, 42.8),
            (9.6, 43.8), (8.2, 44.0),
        ],
        "germany": [
            (6.2, 51.0), (6.8, 53.6), (8.4, 54.6), (9.8, 54.8), (10.8, 54.2),
            (12.4, 54.4), (14.2, 54.0), (14.6, 53.2), (14.2, 51.2), (13.4, 50.4),
            (12.2, 49.2), (13.4, 48.6), (12.6, 47.6), (10.2, 47.4), (8.2, 47.6),
            (7.6, 48.6), (6.8, 49.4), (6.4, 50.2),
        ],
        "swiss": [
            (6.0, 46.2), (6.2, 47.4), (7.6, 47.6), (8.8, 47.6), (9.6, 47.4),
            (10.4, 46.8), (10.2, 46.2), (9.2, 45.8), (8.0, 45.8), (7.0, 45.9),
            (6.2, 46.0),
        ],
        "north": [
            (5.2, 58.2), (5.0, 60.4), (6.4, 62.0), (10.2, 63.4), (12.4, 64.2),
            (16.2, 64.0), (18.8, 62.6), (19.4, 60.2), (18.6, 59.2), (16.4, 58.4),
            (14.2, 56.2), (12.6, 55.6), (10.6, 56.4), (8.4, 57.2), (6.4, 57.8),
        ],
        "iberia": [
            (-9.4, 37.0), (-9.2, 38.8), (-8.8, 41.6), (-8.2, 43.4), (-6.4, 43.6),
            (-3.2, 43.4), (-1.8, 43.2), (-0.2, 42.6), (1.6, 42.2), (3.2, 41.8),
            (3.0, 40.6), (0.6, 39.4), (-0.4, 38.2), (-1.6, 37.2), (-2.2, 36.6),
            (-5.4, 36.0), (-6.4, 36.6), (-7.4, 37.0), (-8.8, 37.0),
        ],
        "england": [
            (-5.6, 50.0), (-5.2, 51.6), (-4.8, 53.2), (-3.6, 54.6), (-3.2, 55.8),
            (-2.0, 56.4), (-1.6, 55.6), (-0.2, 54.2), (1.6, 52.8), (1.4, 51.4),
            (0.2, 50.8), (-1.6, 50.6), (-3.4, 50.2),
        ],
    },
    "industrial-napoleonic-europe": {
        "britain": [
            (-5.6, 50.0), (-5.2, 51.6), (-4.8, 53.2), (-3.6, 54.6), (-3.2, 55.8),
            (-2.0, 56.4), (-1.6, 55.6), (-0.2, 54.2), (1.6, 52.8), (1.4, 51.4),
            (0.2, 50.8), (-1.6, 50.6), (-3.4, 50.2),
        ],
        "france": [
            (-4.8, 48.4), (-4.6, 47.2), (-2.2, 47.0), (-1.4, 46.2), (-1.2, 44.6),
            (-1.6, 43.4), (0.2, 42.6), (3.0, 42.4), (4.6, 43.2), (6.6, 43.2),
            (7.4, 43.8), (6.8, 45.2), (6.2, 46.2), (7.6, 47.6), (7.8, 48.8),
            (6.2, 49.6), (4.2, 50.0), (2.6, 50.8), (1.6, 50.2), (0.2, 49.6),
            (-1.6, 49.4), (-3.2, 48.8),
        ],
        "lowlands": [
            (2.6, 51.0), (3.2, 51.4), (4.2, 51.8), (5.2, 52.6), (6.8, 53.4),
            (7.2, 53.2), (7.0, 52.2), (6.2, 51.4), (6.0, 50.8), (5.4, 50.2),
            (4.4, 49.8), (3.4, 50.4), (2.8, 50.8),
        ],
        "germany": [
            (6.2, 51.0), (6.8, 53.6), (8.4, 54.6), (9.8, 54.8), (10.8, 54.2),
            (12.4, 54.4), (14.2, 54.0), (14.6, 53.2), (14.2, 51.2), (13.4, 50.4),
            (12.2, 49.2), (13.4, 48.6), (12.6, 47.6), (10.2, 47.4), (8.2, 47.6),
            (7.6, 48.6), (6.8, 49.4), (6.4, 50.2),
        ],
        "italy": [
            (6.8, 44.2), (7.6, 45.6), (9.2, 46.2), (11.4, 46.6), (13.6, 46.4),
            (13.8, 45.6), (13.2, 44.8), (14.4, 42.2), (16.2, 41.2), (18.4, 40.2),
            (18.2, 39.8), (16.6, 38.8), (15.6, 38.0), (15.2, 37.6), (12.6, 37.6),
            (12.4, 38.2), (14.2, 40.6), (13.6, 41.2), (12.2, 41.8), (10.4, 42.8),
            (9.6, 43.8), (8.2, 44.0),
        ],
        "iberia": [
            (-9.4, 37.0), (-9.2, 38.8), (-8.8, 41.6), (-8.2, 43.4), (-6.4, 43.6),
            (-3.2, 43.4), (-1.8, 43.2), (-0.2, 42.6), (1.6, 42.2), (3.2, 41.8),
            (3.0, 40.6), (0.6, 39.4), (-0.4, 38.2), (-1.6, 37.2), (-2.2, 36.6),
            (-5.4, 36.0), (-6.4, 36.6), (-7.4, 37.0), (-8.8, 37.0),
        ],
    },
    "voyages-tordesillas": {
        "iberia": [
            (-9.4, 37.0), (-9.2, 38.8), (-8.8, 41.6), (-8.2, 43.4), (-6.4, 43.6),
            (-3.2, 43.4), (-1.8, 43.2), (-0.2, 42.6), (1.6, 42.2), (3.2, 41.8),
            (3.0, 40.6), (0.6, 39.4), (-0.4, 38.2), (-1.6, 37.2), (-2.2, 36.6),
            (-5.4, 36.0), (-6.4, 36.6), (-7.4, 37.0), (-8.8, 37.0),
        ],
        "africa": [
            (9.449, 2.225), (9.437, 2.12), (9.382, 2.029), (9.295, 1.969), (9.19, 1.95),
            (3.99, 2.15), (-8.025, 3.351), (-14.109, 6.275), (-17.416, 11.874),
            (-17.649, 14.782), (-17.406, 15.05), (9.093, 4.432), (9.249, 4.225),
        ],
        "caribbean": [
            (-85.2, 22.0), (-82.6, 23.4), (-80.0, 23.2), (-77.6, 22.2), (-75.2, 21.2),
            (-72.8, 20.2), (-70.4, 19.6), (-68.2, 18.8), (-68.0, 17.6), (-70.6, 17.4),
            (-73.4, 17.6), (-76.2, 17.6), (-78.4, 17.8), (-80.8, 19.4), (-82.6, 21.0),
            (-84.8, 21.6),
        ],
        "brazil": [
            (-48.6, -1.2), (-46.2, -1.6), (-43.4, -2.4), (-40.2, -3.2), (-38.2, -4.6),
            (-35.4, -5.6), (-34.8, -7.2), (-35.2, -9.4), (-36.6, -11.8), (-38.4, -13.6),
            (-39.2, -16.4), (-39.6, -19.2), (-40.8, -21.4), (-42.6, -22.8),
            (-44.8, -23.2), (-46.6, -24.0), (-48.2, -25.4), (-48.6, -26.8),
            (-50.2, -25.6), (-51.4, -23.2), (-52.2, -20.4), (-52.8, -17.2),
            (-53.4, -14.0), (-52.6, -10.4), (-51.2, -6.8), (-50.0, -3.6),
        ],
        "mexico": [
            (-96.923, 16.91), (-103.01, 17.1), (-106.216, 20.291), (-107.279, 22.889),
            (-105.268, 27.134), (-104.975, 27.299), (-98.975, 26.799), (-90.14, 21.254),
            (-90.014, 20.909), (-90.714, 18.709), (-90.923, 18.51),
        ],
    },
    "atlantic-triangular-trade": {
        "europe": [
            (1.798, 51.326), (1.597, 51.1), (-10.503, 51.3), (-10.697, 51.533),
            (-10.197, 54.533), (-5.119, 58.361), (-3.039, 58.796), (-1.659, 57.541),
            (1.564, 52.914), (1.598, 52.826),
        ],
        "africa": [
            (9.449, 2.225), (9.437, 2.12), (9.382, 2.029), (9.295, 1.969), (9.19, 1.95),
            (3.99, 2.15), (-8.025, 3.351), (-14.109, 6.275), (-17.416, 11.874),
            (-17.649, 14.782), (-17.406, 15.05), (9.093, 4.432), (9.249, 4.225),
        ],
        "caribbean": [
            (-85.2, 22.0), (-82.6, 23.4), (-80.0, 23.2), (-77.6, 22.2), (-75.2, 21.2),
            (-72.8, 20.2), (-70.4, 19.6), (-68.2, 18.8), (-68.0, 17.6), (-70.6, 17.4),
            (-73.4, 17.6), (-76.2, 17.6), (-78.4, 17.8), (-80.8, 19.4), (-82.6, 21.0),
            (-84.8, 21.6),
        ],
        "brazil": [
            (-48.6, -1.2), (-46.2, -1.6), (-43.4, -2.4), (-40.2, -3.2), (-38.2, -4.6),
            (-35.4, -5.6), (-34.8, -7.2), (-35.2, -9.4), (-36.6, -11.8), (-38.4, -13.6),
            (-39.2, -16.4), (-39.6, -19.2), (-40.8, -21.4), (-42.6, -22.8),
            (-44.8, -23.2), (-46.6, -24.0), (-48.2, -25.4), (-48.6, -26.8),
            (-50.2, -25.6), (-51.4, -23.2), (-52.2, -20.4), (-52.8, -17.2),
            (-53.4, -14.0), (-52.6, -10.4), (-51.2, -6.8), (-50.0, -3.6),
        ],
        "northam": [
            (-82.053, 30.398), (-82.446, 30.647), (-82.008, 31.339), (-74.196, 41.156),
            (-70.156, 44.395), (-67.269, 45.24), (-66.95, 44.999), (-67.017, 44.83),
            (-75.817, 35.33), (-79.841, 32.007), (-79.853, 31.998),
        ],
    },
    "colonial-africa-asia": {
        "india": [
            (68.4, 23.6), (70.2, 22.4), (72.6, 21.2), (72.8, 19.2), (73.4, 16.4),
            (74.6, 14.2), (76.2, 11.6), (77.4, 8.4), (79.2, 9.2), (80.2, 12.4),
            (80.4, 15.6), (82.2, 17.2), (84.6, 19.2), (86.8, 20.6), (88.4, 21.6),
            (89.2, 22.2), (88.2, 24.2), (86.4, 25.6), (84.2, 26.8), (81.4, 27.4),
            (78.6, 28.6), (76.2, 30.2), (74.4, 31.4), (72.6, 30.2), (71.2, 27.6),
            (69.6, 25.4),
        ],
        "africa": [
            (26.212, -34.212), (18.417, -34.23), (-16.236, 9.815), (-17.294, 14.941),
            (-17.134, 15.268), (14.866, 31.268), (21.958, 32.297), (32.134, 27.268),
            (42.25, 12.166), (43.798, 0.037), (42.297, -10.045), (32.262, -28.146),
            (32.212, -28.212),
        ],
        "sea": [
            (115.642, -8.236), (115.341, -8.543), (106.791, -6.453), (103.813, -3.166),
            (98.303, 3.846), (97.757, 5.939), (99.763, 12.079), (105.888, 15.224),
            (108.921, 16.237), (109.197, 16.155), (109.242, 16.064),
        ],
        "china": [
            (108.6, 21.4), (110.2, 20.8), (111.6, 21.2), (113.2, 22.2), (114.6, 22.6),
            (116.4, 23.2), (118.2, 24.2), (119.6, 25.4), (120.8, 27.2), (121.6, 29.4),
            (121.8, 31.2), (121.2, 32.6), (120.2, 33.8), (119.4, 34.6), (118.2, 33.4),
            (116.8, 31.6), (115.2, 29.8), (113.6, 28.2), (112.2, 26.4), (110.8, 24.6),
            (109.4, 22.8),
        ],
        "europe": [
            (-9.368, 36.787), (-9.749, 37.02), (-9.249, 43.22), (-5.439, 55.574),
            (-1.85, 56.445), (8.043, 54.746), (10.061, 54.243), (10.249, 53.974),
            (8.224, 49.888), (1.17, 43.317), (1.132, 43.287),
        ],
    },
    "thirteen-colonies-revolution": {
        "neweng": [
            (-73.6, 41.2), (-72.4, 41.4), (-71.2, 41.6), (-70.2, 41.8), (-69.9, 42.2),
            (-70.4, 43.0), (-70.2, 43.8), (-69.2, 44.2), (-68.2, 44.6), (-67.2, 45.0),
            (-67.4, 45.4), (-68.6, 45.2), (-70.2, 44.6), (-71.4, 43.8), (-72.2, 42.8),
            (-73.2, 42.2), (-73.6, 41.6),
        ],
        "midatl": [
            (-79.8, 38.6), (-77.5, 38.4), (-75.4, 39.0), (-74.0, 40.0), (-73.6, 41.0),
            (-74.6, 41.4), (-76.4, 40.6), (-78.2, 39.8), (-79.6, 39.4),
        ],
        "south": [
            (-81.4, 32.0), (-80.6, 32.6), (-79.4, 33.2), (-78.2, 33.8), (-77.2, 34.6),
            (-76.2, 35.4), (-75.6, 36.2), (-75.8, 37.2), (-76.2, 38.0), (-76.6, 38.6),
            (-77.2, 38.4), (-77.6, 37.6), (-78.2, 36.8), (-79.0, 35.8), (-80.0, 34.6),
            (-80.8, 33.4), (-81.2, 32.4),
        ],
        "canada": [
            (-79.951, 42.955), (-80.249, 43.219), (-80.095, 43.431), (-71.305, 47.041),
            (-67.078, 48.437), (-66.25, 47.216), (-66.396, 46.973), (-69.896, 45.373),
            (-73.928, 44.161), (-78.951, 43.155),
        ],
        "west": [
            (-88.4, 37.2), (-86.6, 37.6), (-84.8, 38.2), (-83.2, 38.8), (-82.2, 39.6),
            (-81.4, 40.4), (-81.2, 41.2), (-82.4, 41.6), (-84.2, 41.4), (-86.0, 40.8),
            (-87.6, 39.6), (-88.6, 38.4),
        ],
    },
    "us-westward-monroe": {
        "east": [
            (-81.6, 31.2), (-80.4, 32.2), (-78.6, 33.8), (-76.8, 35.4), (-75.6, 37.2),
            (-74.6, 39.4), (-73.6, 40.8), (-71.2, 41.6), (-70.0, 42.6), (-69.8, 43.8),
            (-68.2, 44.6), (-67.2, 45.0), (-69.4, 45.2), (-71.6, 44.2), (-73.4, 43.2),
            (-75.2, 42.6), (-76.8, 42.2), (-78.6, 42.6), (-79.8, 42.2), (-80.6, 41.4),
            (-82.4, 41.6), (-83.2, 42.2), (-84.6, 41.6), (-86.2, 41.4), (-87.4, 40.6),
            (-88.2, 38.6), (-89.0, 37.2), (-89.1, 35.6), (-89.2, 34.2), (-89.2, 32.4),
            (-89.0, 30.6), (-88.4, 30.2), (-86.2, 30.4), (-84.2, 29.8), (-82.6, 29.2),
            (-81.4, 30.2),
        ],
        "louisiana": [
            (-91.174, 29.002), (-94.524, 29.401), (-102.596, 33.825), (-103.99, 37.938),
            (-104.599, 43.98), (-104.199, 49.016), (-104.0, 49.2), (-96.5, 49.2),
            (-92.87, 46.152), (-91.012, 41.068), (-90.204, 37.039), (-89.501, 29.418),
            (-89.674, 29.202),
        ],
        "texas": [
            (-106.4, 31.8), (-104.8, 30.6), (-103.2, 29.2), (-101.6, 29.6), (-99.8, 27.8),
            (-97.6, 26.2), (-97.2, 26.0), (-96.4, 27.6), (-95.2, 28.8), (-94.2, 29.6),
            (-93.8, 31.2), (-94.0, 33.4), (-94.4, 34.2), (-96.2, 34.4), (-98.4, 34.2),
            (-100.0, 34.4), (-101.6, 34.6), (-103.0, 34.2), (-104.6, 33.4), (-106.2, 32.2),
        ],
        "oregon": [
            (-124.4, 42.2), (-124.2, 44.6), (-124.0, 46.2), (-123.8, 47.6), (-123.2, 48.4),
            (-122.4, 48.6), (-121.2, 48.8), (-119.6, 48.8), (-117.4, 48.6), (-116.8, 47.6),
            (-116.6, 46.2), (-117.0, 44.6), (-117.2, 43.2), (-118.6, 42.4), (-120.4, 42.2),
            (-122.2, 42.0),
        ],
        "california": [
            (-124.2, 40.2), (-124.0, 41.8), (-122.6, 41.8), (-120.2, 41.6), (-120.0, 39.6),
            (-119.2, 38.2), (-118.4, 36.6), (-117.2, 35.2), (-116.2, 34.2), (-115.2, 32.8),
            (-114.8, 32.6), (-115.6, 32.8), (-117.2, 32.6), (-118.4, 33.6), (-119.6, 34.2),
            (-120.6, 34.6), (-121.8, 36.2), (-122.4, 37.6), (-123.0, 38.8),
        ],
        "native": [
            (-108.6, 37.2), (-107.2, 38.4), (-106.4, 40.2), (-106.2, 42.2), (-106.8, 43.8),
            (-108.4, 44.6), (-110.2, 44.2), (-111.0, 42.6), (-111.2, 40.4), (-110.6, 38.6),
            (-109.4, 37.4),
        ],
    },
    "american-civil-war": {
        "north": [
            (-76.904, 38.665), (-84.509, 38.870), (-86.329, 39.547), (-91.444, 43.463),
            (-91.467, 43.684), (-90.411, 46.984), (-90.205, 47.080), (-69.005, 47.480),
            (-68.775, 47.366), (-67.075, 45.066), (-67.065, 44.748), (-70.918, 42.119),
        ],
        "south": [
            (-79.926, 25.667), (-80.261, 25.489), (-95.441, 29.489), (-95.623, 29.640),
            (-97.053, 32.660), (-97.062, 32.878), (-96.912, 33.037), (-92.402, 35.007),
            (-86.849, 36.431), (-77.295, 37.780), (-76.155, 37.090), (-76.036, 36.757),
        ],
        "border": [
            (-89.364, 36.422), (-94.616, 36.745), (-94.780, 36.989), (-94.842, 39.199),
            (-94.583, 39.380), (-76.613, 39.570), (-75.487, 39.438), (-75.255, 39.250),
            (-75.325, 38.959), (-76.264, 38.122),
        ],
        "west": [
            (-114.6, 32.8), (-112.4, 33.4), (-110.2, 34.2), (-108.4, 35.6), (-106.6, 36.8),
            (-105.2, 38.2), (-104.6, 40.2), (-104.2, 42.4), (-105.4, 44.2), (-107.2, 44.8),
            (-109.4, 44.6), (-111.2, 43.8), (-112.6, 42.2), (-113.8, 40.4), (-114.4, 38.2),
            (-114.8, 36.0), (-114.6, 34.2),
        ],
    },
    "hk-territorial-expansion": {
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
        "nt": [
            (113.896, 22.368), (113.928, 22.352), (113.968, 22.348), (114.012, 22.356),
            (114.048, 22.372), (114.086, 22.392), (114.124, 22.408), (114.162, 22.428),
            (114.198, 22.452), (114.236, 22.478), (114.268, 22.502), (114.292, 22.528),
            (114.276, 22.548), (114.236, 22.556), (114.188, 22.548), (114.142, 22.532),
            (114.098, 22.512), (114.056, 22.488), (114.018, 22.462), (113.982, 22.438),
            (113.946, 22.416), (113.912, 22.392),
        ],
        "mainland": [
            (113.548, 22.368), (113.552, 22.430), (113.556, 22.490), (113.558, 22.540),
            (113.572, 22.562), (113.620, 22.568), (113.690, 22.562), (113.760, 22.556),
            (113.840, 22.560), (113.920, 22.564), (114.000, 22.558), (114.080, 22.550),
            (114.092, 22.536), (114.040, 22.528), (113.970, 22.532), (113.900, 22.524),
            (113.830, 22.508), (113.760, 22.478), (113.700, 22.442), (113.640, 22.408),
            (113.590, 22.378),
        ],
    },
    "hk-victoria-entrepot": {
        "victoria": [
            (114.112, 22.248), (114.136, 22.236), (114.168, 22.228), (114.204, 22.232),
            (114.236, 22.246), (114.258, 22.268), (114.252, 22.292), (114.228, 22.304),
            (114.196, 22.308), (114.164, 22.302), (114.138, 22.292), (114.118, 22.274),
        ],
        "kowloon": [
            (114.148, 22.304), (114.162, 22.298), (114.186, 22.302), (114.208, 22.312),
            (114.214, 22.328), (114.198, 22.338), (114.176, 22.336), (114.156, 22.328),
            (114.146, 22.316),
        ],
        "west": [
            (113.828, 22.198), (113.856, 22.186), (113.892, 22.192), (113.928, 22.208),
            (113.952, 22.232), (113.946, 22.258), (113.918, 22.274), (113.882, 22.268),
            (113.848, 22.248), (113.826, 22.224),
        ],
        "delta": [
            (113.548, 22.368), (113.552, 22.430), (113.556, 22.490), (113.558, 22.540),
            (113.572, 22.562), (113.620, 22.568), (113.690, 22.562), (113.760, 22.556),
            (113.840, 22.560), (113.920, 22.564), (114.000, 22.558), (114.080, 22.550),
            (114.092, 22.536), (114.040, 22.528), (113.970, 22.532), (113.900, 22.524),
            (113.830, 22.508), (113.760, 22.478), (113.700, 22.442), (113.640, 22.408),
            (113.590, 22.378),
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

# Natural Earth admin units. Coastal edges follow country and state boundaries.
ADMIN = {
    "renaissance-printing-spread": {
        "italy": ("admin0", ["Italy"]),
        "france": ("admin0", ["France"]),
        "lowlands": ("admin0", ["Belgium", "Netherlands", "Luxembourg"]),
        "germany": ("admin0", ["Germany"]),
        "england": ("admin0", ["United Kingdom"]),
    },
    "reformation-religious-map": {
        "italy": ("admin0", ["Italy"]),
        "germany": ("admin0", ["Germany"]),
        "swiss": ("admin0", ["Switzerland"]),
        "north": ("admin0", ["Norway", "Sweden", "Denmark"]),
        "iberia": ("admin0", ["Spain", "Portugal"]),
        "england": ("admin0", ["United Kingdom"]),
    },
    "industrial-napoleonic-europe": {
        "britain": ("admin0", ["United Kingdom"]),
        "france": ("admin0", ["France"]),
        "lowlands": ("admin0", ["Belgium", "Netherlands", "Luxembourg"]),
        "germany": ("admin0", ["Germany"]),
        "italy": ("admin0", ["Italy"]),
        "iberia": ("admin0", ["Spain", "Portugal"]),
    },
    "voyages-tordesillas": {
        "iberia": ("admin0", ["Spain", "Portugal"]),
        "africa": ("admin0", ["Senegal", "Gambia", "Guinea-Bissau", "Guinea", "Sierra Leone", "Liberia", "Ivory Coast", "Ghana", "Togo", "Benin", "Nigeria"]),
        "caribbean": ("admin0", ["Cuba", "Jamaica", "Haiti", "Dominican Republic"]),
        "brazil": ("admin0", ["Brazil"]),
        "mexico": ("admin0", ["Mexico"]),
    },
    "atlantic-triangular-trade": {
        "europe": ("admin0", ["United Kingdom", "Ireland"]),
        "africa": ("admin0", ["Senegal", "Gambia", "Guinea-Bissau", "Guinea", "Sierra Leone", "Liberia", "Ivory Coast", "Ghana", "Togo", "Benin", "Nigeria"]),
        "caribbean": ("admin0", ["Cuba", "Jamaica", "Haiti", "Dominican Republic"]),
        "brazil": ("admin0", ["Brazil"]),
        "northam": ("usa", ["North Carolina", "South Carolina", "Georgia"]),
    },
    "colonial-africa-asia": {
        "india": ("admin0", ["India"]),
        "africa": ("continent", ["Africa"]),
        "sea": ("admin0", ["Malaysia", "Indonesia"]),
        "china": ("admin0", ["China"]),
        "europe": ("admin0", ["United Kingdom", "Ireland", "France", "Belgium", "Netherlands", "Spain", "Portugal"]),
    },
    "thirteen-colonies-revolution": {
        "neweng": ("usa", ["Maine", "New Hampshire", "Vermont", "Massachusetts", "Rhode Island", "Connecticut"]),
        "midatl": ("usa", ["New York", "New Jersey", "Pennsylvania", "Delaware", "Maryland"]),
        "south": ("usa", ["Virginia", "North Carolina", "South Carolina", "Georgia"]),
        "canada": ("canada", ["Québec", "New Brunswick", "Nova Scotia", "Prince Edward Island"]),
        "west": ("usa", ["Ohio", "Indiana", "Illinois"]),
    },
    "us-westward-monroe": {
        "east": ("usa", ["Maine", "New Hampshire", "Vermont", "Massachusetts", "Rhode Island", "Connecticut", "New York", "New Jersey", "Pennsylvania", "Delaware", "Maryland", "District of Columbia", "Virginia", "West Virginia", "North Carolina", "South Carolina", "Georgia", "Florida", "Ohio", "Kentucky", "Tennessee", "Alabama", "Mississippi", "Indiana", "Illinois", "Michigan", "Wisconsin"]),
        "louisiana": ("usa", ["Louisiana", "Arkansas", "Missouri", "Iowa", "Minnesota", "North Dakota", "South Dakota", "Nebraska", "Kansas", "Oklahoma"]),
        "texas": ("usa", ["Texas"]),
        "oregon": ("usa", ["Oregon", "Washington", "Idaho"]),
        "california": ("usa", ["California", "Nevada", "Utah", "Arizona"]),
        "native": ("usa", ["Montana", "Wyoming", "Colorado", "New Mexico"]),
    },
    "american-civil-war": {
        "north": ("usa", ["Maine", "New Hampshire", "Vermont", "Massachusetts", "Rhode Island", "Connecticut", "New York", "New Jersey", "Pennsylvania", "Ohio", "Indiana", "Illinois", "Michigan", "Wisconsin", "Iowa", "Minnesota", "District of Columbia"]),
        "south": ("usa", ["Virginia", "North Carolina", "South Carolina", "Georgia", "Florida", "Alabama", "Mississippi", "Tennessee", "Arkansas", "Louisiana", "Texas"]),
        "border": ("usa", ["Delaware", "Maryland", "Kentucky", "Missouri", "West Virginia"]),
        "west": ("usa", ["Colorado", "New Mexico", "Utah", "Nevada", "Arizona", "Wyoming", "Montana"]),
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
        if data["id"] in {"europe-modern", "atlantic-colonial", "afro-asia-colonial", "united-states", "hong-kong-prd"}:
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
                    rounded = Polygon([(round(x, 1), round(y, 1)) for x, y in poly.exterior.coords])
                    kept.extend(polygons_of(make_valid(rounded)))
            if not paths:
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
                raise SystemExit(f"{sim['id']} capital {capital['id']} outside {tid}")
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
