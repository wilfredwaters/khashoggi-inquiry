#!/usr/bin/env python3
"""Fetch road routes (OSRM) and buildings (OpenStreetMap) once, into data/.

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
OVERPASS = ("https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter",
            "https://maps.mail.ru/osm/tools/overpass/api/interpreter")
AREAS = [(41.0864, 29.0110, 330), (41.0055, 28.9768, 260)]   # consulate and residence; Blue Mosque (lat, lon, m)
FLOOR_M, DEFAULT_M = 3.2, 8.0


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


def height(tags):
    try:
        return float(tags["height"].split()[0])
    except (KeyError, ValueError):
        pass
    try:
        return float(tags["building:levels"]) * FLOOR_M
    except (KeyError, ValueError):
        return DEFAULT_M


def buildings():
    q = "".join(f'way["building"](around:{r},{lat},{lon});' for lat, lon, r in AREAS)
    body = urllib.parse.urlencode({"data": f"[out:json][timeout:60];({q});out geom tags;"}).encode()
    for host in OVERPASS:
        try:
            found = get(host, body)["elements"]
            break
        except Exception as e:
            print(host, e)
    else:
        raise SystemExit("No Overpass server answered")
    return [{"h": round(height(w["tags"]), 1), "c": "Suudi" in w["tags"].get("name", ""),
             "p": [round(v, 6) for g in w["geometry"] for v in (g["lon"], g["lat"])]} for w in found]


if __name__ == "__main__":
    geo = {"routes": routes(), "buildings": buildings()}
    (DATA / "geo.json").write_text(json.dumps(geo, separators=(",", ":")))
    print(len(geo["routes"]), "routes,", len(geo["buildings"]), "buildings,", sum(b["c"] for b in geo["buildings"]), "marked as the consulate")
