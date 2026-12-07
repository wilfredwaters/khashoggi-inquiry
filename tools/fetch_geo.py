#!/usr/bin/env python3
"""Fetch road routes (OSRM) and county outlines (US Census) once, into data/geo.json.

Routes are today's shortest drive, not the route taken: the report gives
only the two ends.
"""
import csv
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
AGENT = {"User-Agent": "static-map-build"}
CENSUS = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/State_County/MapServer/1/query"
COUNTIES = {"13121": "fulton", "13089": "dekalb"}   # FIPS code: place id


def get(url, body=None):
    with urllib.request.urlopen(urllib.request.Request(url, body, AGENT), timeout=90) as r:
        return json.load(r)


def routes():
    places = {p["id"]: p for p in csv.DictReader(open(DATA / "place.csv", encoding="utf-8"))}
    out = {}
    for m in csv.DictReader(open(DATA / "movement.csv", encoding="utf-8")):
        if m["kind"] not in ("car", "van", "walk"):
            continue
        a, b = places[m["origin"]], places[m["dest"]]
        key = f"{m['origin']}>{m['dest']}"
        if key in out:
            continue
        url = f"https://router.project-osrm.org/route/v1/driving/{a['lon']},{a['lat']};{b['lon']},{b['lat']}?overview=full&geometries=geojson"
        line = get(url)["routes"][0]["geometry"]["coordinates"]
        out[key] = [[float(a["lon"]), float(a["lat"])]] + line + [[float(b["lon"]), float(b["lat"])]]
        time.sleep(1)
    return out


def counties():
    """Outer ring of each county, as [lon, lat, lon, lat, ...]."""
    ids = ",".join(f"'{g}'" for g in COUNTIES)
    query = urllib.parse.urlencode({"where": f"GEOID IN ({ids})", "outFields": "GEOID", "outSR": 4326, "maxAllowableOffset": 0.002, "geometryPrecision": 4, "f": "geojson"})
    return {COUNTIES[c["properties"]["GEOID"]]: [v for xy in c["geometry"]["coordinates"][0] for v in xy] for c in get(f"{CENSUS}?{query}")["features"]}


if __name__ == "__main__":
    geo = {"routes": routes(), "counties": counties()}
    (DATA / "geo.json").write_text(json.dumps(geo, separators=(",", ":")))
    print(len(geo["routes"]), "routes")
