#!/usr/bin/env python3
"""Fetch building footprints from Overture Maps, once, into data/buildings.json.

    place.csv: footprint = yes    --> the building at the place's point, drawn in gold
               footprint = block  --> its neighbors within RADIUS_M too, in gray

Needs `pip install duckdb`. Reads Overture's public files on S3; no key.
"""
import csv
import json
import math
from pathlib import Path

import duckdb

RELEASE = "2026-11-18.0"
DATA = Path(__file__).resolve().parent.parent / "data"
RADIUS_M, M_PER_DEG = 320, 111320
FLOOR_M, DEFAULT_M = 3.2, 8.0
MATCH_M = 60                       # the place's building must be this near its point
# Overture gives the Wyndham 35 floors and 275 m; the floors are right.
FIXED = {"wyndham": 35 * FLOOR_M}
SQL = """
SELECT id, height, num_floors, ST_AsGeoJSON(ST_SimplifyPreserveTopology(geometry, 0.000005)) AS shape,
       ST_Distance(geometry, ST_Point({lon}, {lat})) AS away
FROM read_parquet('s3://overturemaps-us-west-2/release/{release}/theme=buildings/type=building/*')
WHERE bbox.xmin < {lon} + {dx} AND bbox.xmax > {lon} - {dx} AND bbox.ymin < {lat} + {dy} AND bbox.ymax > {lat} - {dy}
"""


def rings(shape):
    """Outer ring of each polygon, as [lon, lat, lon, lat, ...]."""
    polys = [shape["coordinates"]] if shape["type"] == "Polygon" else shape["coordinates"]
    return [[round(v, 6) for xy in p[0] for v in xy] for p in polys]


if __name__ == "__main__":
    db = duckdb.connect()
    db.execute("INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs; SET s3_region = 'us-west-2'")
    found = {}
    for p in csv.DictReader(open(DATA / "place.csv", encoding="utf-8")):
        if not p["footprint"]:
            continue
        lat, lon = float(p["lat"]), float(p["lon"])
        dy = (RADIUS_M if p["footprint"] == "block" else MATCH_M) / M_PER_DEG
        rows = db.execute(SQL.format(lat=lat, lon=lon, dy=dy, dx=dy / math.cos(math.radians(lat)), release=RELEASE)).fetchall()
        target = min(rows, key=lambda r: r[4], default=None)
        if not target or target[4] * M_PER_DEG > MATCH_M:
            raise SystemExit(f"{p['name']}: no building at its point")
        for bid, height, floors, shape, away in rows if p["footprint"] == "block" else [target]:
            b = found.setdefault(bid, {"h": round(height or (floors or 0) * FLOOR_M or DEFAULT_M, 1), "p": rings(json.loads(shape))})
            if bid == target[0]:
                b["place"] = p["id"]
                b["h"] = FIXED.get(p["id"], b["h"])
        print(f"{p['name']}: {len(rows)} buildings, its own {target[4] * M_PER_DEG:.0f} m away, {found[target[0]]['h']} m high", flush=True)
    (DATA / "buildings.json").write_text(json.dumps(list(found.values()), separators=(",", ":")))
    print(len(found), "buildings")
