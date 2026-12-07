#!/usr/bin/env python3
"""data/*.csv --> data/evidence.db (schema.sql checks every row) --> data.js"""
import csv
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DB = DATA / "evidence.db"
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
        cited = row.pop("source")
        eid = insert(db, "event", row)
        for s in cited.split(";"):
            insert(db, "event_source", {"event_id": eid, "source_id": s})
    db.commit()
    return db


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
        "events": with_list(db, "event", "time", [("sources", "event_source", "event_id", "source_id")]),
        "people": [dict(r) for r in db.execute("SELECT * FROM person ORDER BY rowid")],
        "places": {r["id"]: dict(r) for r in db.execute("SELECT * FROM place")},
        "sources": {r["id"]: dict(r) for r in db.execute("SELECT * FROM source")},
        "geo": json.loads((DATA / "geo.json").read_text()),
    }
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
