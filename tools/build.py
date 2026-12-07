#!/usr/bin/env python3
"""data/*.csv --> data/evidence.db (schema.sql checks every row) --> data.js

report.json (the UN text) is cut at the phrases in anchor.csv; each piece
carries the moment and camera view it drives as the reader scrolls.
"""
import csv
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DB = DATA / "evidence.db"
GRAPHIC = {91, 94, 95, 96}   # transcripts of the recordings: folded until the reader opens them
VICTIM = "khashoggi"   # travels in movement.csv, but is not one of the team


def rows(name):
    with open(DATA / f"{name}.csv", newline="", encoding="utf-8") as f:
        return [{k: v or None for k, v in r.items()} for r in csv.DictReader(f)]


def insert(db, table, row):
    return db.execute(f"INSERT INTO {table} ({','.join(row)}) VALUES ({','.join('?' * len(row))})", list(row.values())).lastrowid


def load():
    DB.unlink(missing_ok=True)
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    db.executescript((DATA / "schema.sql").read_text())
    for table in ("source", "place", "person"):
        for row in rows(table):
            insert(db, table, row)

    for row in rows("movement"):
        who, cited = row.pop("who"), row.pop("source")
        insert(db, "movement", row)
        for p in (who or "").split(";"):
            if p and p != VICTIM:
                insert(db, "movement_person", {"movement_id": row["id"], "person_id": p})
        for s in cited.split(";"):
            insert(db, "movement_source", {"movement_id": row["id"], "source_id": s})

    for row in rows("event"):
        cited, focus, arrow = row.pop("source"), row.pop("focus"), row.pop("arrow")
        row["arrow_from"], row["arrow_to"] = arrow.split(">") if arrow else (None, None)
        if any(m["start"] == row["time"] and m["start_basis"] == "estimate" for m in rows("movement")):
            row["about"] = "yes"
        eid = insert(db, "event", row)
        for p in focus.split(";"):   # every event must name what the camera shows
            insert(db, "event_focus", {"event_id": eid, "place_id": p})
        for s in cited.split(";"):
            insert(db, "event_source", {"event_id": eid, "source_id": s})
    db.commit()
    return db


def report(events):
    """The UN text as headings and paragraphs, each paragraph a list of pieces."""
    at = {e["time"]: e for e in events}
    cuts = {}
    for a in rows("anchor"):
        e = at[a["event"]] if a["event"] else None
        view = {"event": e["id"]} if e else {"start": a["start"], "end": a["end"] or a["start"], **{k: float(a[k]) for k in ("lat", "lon", "km")}}
        cuts.setdefault(int(a["para"]), []).append((a["phrase"] or "", view))

    out = []
    for p in json.loads((DATA / "report.json").read_text()):
        if "h" in p:
            out.append(p)
            continue
        marks = []
        for phrase, view in cuts.pop(p["n"], []):
            if phrase not in p["t"]:
                raise SystemExit(f"Paragraph {p['n']}: no phrase {phrase!r}")
            marks.append((p["t"].index(phrase), view))
        if not marks or marks[0][0] > 0:
            marks.insert(0, (0, None))
        if marks != sorted(marks, key=lambda m: m[0]):
            raise SystemExit(f"Paragraph {p['n']}: phrases out of order")
        ends = [m[0] for m in marks[1:]] + [len(p["t"])]
        out.append({"n": p["n"], "graphic": p["n"] in GRAPHIC, "parts": [{"t": p["t"][m[0]:end], "v": m[1]} for m, end in zip(marks, ends)]})
    if cuts:
        raise SystemExit(f"Anchors for missing paragraphs: {list(cuts)}")
    while "h" in out[-1]:
        out.pop()
    return out


def with_list(db, table, order, links):
    """Rows of `table`, each with its linked ids: links = [(field, link table, key, value)]."""
    out = []
    for r in db.execute(f"SELECT * FROM {table} ORDER BY {order}"):
        row = dict(r)
        for field, link, key, value in links:
            row[field] = [x[0] for x in db.execute(f"SELECT {value} FROM {link} WHERE {key} = ? ORDER BY rowid", (r["id"],))]
        out.append(row)
    return out


if __name__ == "__main__":
    db = load()
    data = {
        "movements": with_list(db, "movement", "start", [("who", "movement_person", "movement_id", "person_id"), ("sources", "movement_source", "movement_id", "source_id")]),
        "events": with_list(db, "event", "time", [("focus", "event_focus", "event_id", "place_id"), ("sources", "event_source", "event_id", "source_id")]),
        "people": [dict(r) for r in db.execute("SELECT * FROM person ORDER BY rowid")],
        "places": {r["id"]: dict(r) for r in db.execute("SELECT * FROM place")},
        "sources": {r["id"]: dict(r) for r in db.execute("SELECT * FROM source")},
        **json.loads((DATA / "geo.json").read_text()),   # routes, counties
        "buildings": json.loads((DATA / "buildings.json").read_text()),
    }
    data["report"] = report(data["events"])
    (ROOT / "data.js").write_text("var DATA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")

    # Each person must leave from where they last arrived, and not be in two places.
    for p in data["people"]:
        at, until = "riyadh", ""
        for m in data["movements"]:
            if p["id"] not in m["who"]:
                continue
            if m["start"] < until:
                raise SystemExit(f"{p['name']}: {m['id']} starts before the last trip ends")
            if m["origin"] != at:
                print(f"note: {p['name']} starts {m['id']} at {m['origin']}, last seen at {at}")
            at, until = m["dest"], m["end"]
    print(len(data["movements"]), "movements,", len(data["events"]), "events,", len(data["people"]), "people")
